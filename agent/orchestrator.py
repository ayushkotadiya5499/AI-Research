"""
Agent Orchestrator - Main coordinator for the AI Research Copilot
"""
import uuid
from typing import AsyncGenerator, Optional
from datetime import datetime

from agent.planner import TaskPlanner, ExecutionPlan
from agent.tool_router import ToolRouter
from agent.synthesizer import ResponseSynthesizer
from mcp.client_manager import MCPClientManager
from llm.client import LLMClient
from storage.database import get_db_session
from storage.models import Session, Message, ToolCall, Memory


class AgentOrchestrator:
    """Main agent that coordinates planning, execution, and synthesis"""
    
    def __init__(
        self,
        mcp_manager: MCPClientManager,
        llm_client: LLMClient,
    ):
        self.mcp_manager = mcp_manager
        self.llm_client = llm_client
        self.planner = TaskPlanner()  # No arguments needed
        self.router = ToolRouter(mcp_manager)
        self.synthesizer = ResponseSynthesizer(llm_client)
    
    async def process_message(
        self,
        session_id: str,
        user_message: str,
    ) -> dict:
        """
        Process a user message and return a complete response
        
        Returns:
            Dict with 'response', 'tool_calls', 'plan', 'citations'
        """
        try:
            # 1. Get conversation history
            history = await self._get_conversation_history(session_id)
            
            # 2. Create execution plan
            plan = self.planner.analyze_query(user_message)
            
            # 3. Execute the plan (only if tools are available)
            tool_results = {}
            if self.mcp_manager._clients:
                tool_results = await self.router.execute_plan(plan)
            else:
                print("  ⚠️  No MCP clients available, skipping tool execution")
            
            # 4. Synthesize response
            synthesis = await self.synthesizer.synthesize(
                query=user_message,
                plan=plan,
                tool_results=tool_results,
                conversation_history=history,
            )
            
            # 5. Store message and response
            await self._store_interaction(
                session_id=session_id,
                user_message=user_message,
                assistant_response=synthesis["content"],
                tool_results=tool_results,
                plan=plan,
            )
            
            # 6. Auto-memorize if needed
            await self._auto_memorize(session_id, user_message, synthesis["content"])
            
            return {
                "response": synthesis["content"],
                "citations": synthesis["citations"],
                "tool_calls": [
                    {
                        "server": r.server,
                        "tool": r.tool,
                        "success": r.success,
                        "latency_ms": r.latency_ms,
                    }
                    for r in tool_results.values()
                ],
                "plan": {
                    "intent": plan.intents[0].value if plan.intents else "GENERAL",
                    "tasks": [
                        {
                            "id": t.id,
                            "server": t.server,
                            "tool": t.tool,
                            "priority": t.priority,
                        }
                        for t in plan.tasks
                    ],
                },
                "model": synthesis.get("model"),
                "usage": synthesis.get("usage"),
            }
        except Exception as e:
            # Log error and raise with context
            import traceback
            print(f"\u274c Error in process_message: {str(e)}")
            print(traceback.format_exc())
            raise
    
    async def process_message_stream(
        self,
        session_id: str,
        user_message: str,
    ) -> AsyncGenerator[dict, None]:
        """
        Process a message with streaming response
        
        Yields:
            Dicts with 'type' and data (planning, tool_call, token, done)
        """
        # 1. Get conversation history
        history = await self._get_conversation_history(session_id)
        
        # 2. Create execution plan
        yield {"type": "planning", "status": "creating_plan"}
        plan = self.planner.analyze_query(user_message)
        yield {"type": "planning", "status": "plan_created", "intent": plan.intents[0].value if plan.intents else "GENERAL"}
        
        # 3. Execute tasks with updates
        tool_results = {}
        for task in sorted(plan.tasks, key=lambda t: t.priority):
            yield {
                "type": "tool_call",
                "status": "executing",
                "server": task.server,
                "tool": task.tool,
            }
            
            result = await self.router.execute_single_task(task)
            tool_results[task.id] = result
            
            yield {
                "type": "tool_call",
                "status": "completed" if result.success else "failed",
                "server": task.server,
                "tool": task.tool,
                "latency_ms": result.latency_ms,
            }
        
        # 4. Stream response synthesis
        yield {"type": "synthesis", "status": "generating"}
        
        # Build context
        context = self.synthesizer._build_context(tool_results)
        system_prompt = self.synthesizer._build_system_prompt()
        user_msg = self.synthesizer._build_user_message(user_message, context)
        
        messages = [{"role": "system", "content": system_prompt}]
        if history:
            messages.extend(history[-6:])
        messages.append({"role": "user", "content": user_msg})
        
        full_response = ""
        async for chunk in self.llm_client.stream(messages):
            full_response += chunk
            yield {"type": "token", "content": chunk}
        
        # 5. Store interaction
        await self._store_interaction(
            session_id=session_id,
            user_message=user_message,
            assistant_response=full_response,
            tool_results=tool_results,
            plan=plan,
        )
        
        # 6. Extract citations
        citations = self.synthesizer._extract_citations(tool_results)
        
        yield {
            "type": "done",
            "citations": citations,
            "tool_calls": [
                {
                    "server": r.server,
                    "tool": r.tool,
                    "success": r.success,
                    "latency_ms": r.latency_ms,
                }
                for r in tool_results.values()
            ],
        }
    
    async def _get_conversation_history(
        self,
        session_id: str,
        limit: int = 10,
    ) -> list[dict]:
        """Get recent conversation history for context"""
        async with get_db_session() as db:
            result = await db.execute(
                Message.__table__.select()
                .where(Message.session_id == session_id)
                .order_by(Message.created_at.desc())
                .limit(limit)
            )
            messages = result.fetchall()
        
        # Convert to OpenAI message format
        history = []
        for msg in reversed(messages):
            history.append({
                "role": msg.role,
                "content": msg.content,
            })
        
        return history
    
    async def _store_interaction(
        self,
        session_id: str,
        user_message: str,
        assistant_response: str,
        tool_results: dict,
        plan: ExecutionPlan,
    ):
        """Store the interaction in the database"""
        async with get_db_session() as db:
            # Store user message
            user_msg = Message(
                id=str(uuid.uuid4()),
                session_id=session_id,
                role="user",
                content=user_message,
            )
            db.add(user_msg)
            
            # Store assistant message
            assistant_msg = Message(
                id=str(uuid.uuid4()),
                session_id=session_id,
                role="assistant",
                content=assistant_response,
            )
            db.add(assistant_msg)
            
            # Store tool calls
            for task_id, result in tool_results.items():
                tool_call = ToolCall(
                    id=str(uuid.uuid4()),
                    session_id=session_id,
                    message_id=assistant_msg.id,
                    server_name=result.server,
                    tool_name=result.tool,
                    input_params={},  # Could be enhanced to store params
                    output=result.data if result.success else None,
                    error=result.error,
                    latency_ms=result.latency_ms,
                    success=result.success,
                )
                db.add(tool_call)
            
            # Update session timestamp
            await db.execute(
                Session.__table__.update()
                .where(Session.id == session_id)
                .values(updated_at=datetime.utcnow())
            )
            
            await db.commit()
    
    async def _auto_memorize(
        self,
        session_id: str,
        user_message: str,
        response: str,
    ):
        """Auto-memorize important information"""
        # Check if this looks like preference or important info
        memory_keywords = [
            "remember", "prefer", "always", "never", "i like", "i want",
            "my project", "i'm working on", "my goal", "i need",
        ]
        
        should_memorize = any(
            kw in user_message.lower()
            for kw in memory_keywords
        )
        
        if should_memorize and self.mcp_manager.is_available("context7"):
            try:
                context7 = self.mcp_manager.get_client("context7")
                await context7.call_tool(
                    "store_memory",
                    {
                        "content": f"User said: {user_message}\nContext: {response[:500]}",
                        "namespace": session_id,
                    }
                )
            except Exception:
                pass  # Silent fail for auto-memory


# Singleton pattern removed - use dependency injection via get_agent()
