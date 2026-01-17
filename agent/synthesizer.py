"""
Response Synthesizer - Combines tool results into coherent response
"""
from typing import Dict, Optional
from mcp.base_client import MCPToolResult
from llm.client import LLMClient
from agent.planner import ExecutionPlan


class ResponseSynthesizer:
    """Synthesizes tool results into a coherent response"""
    
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
    
    async def synthesize(
        self,
        query: str,
        plan: ExecutionPlan,
        tool_results: Dict[str, MCPToolResult],
        conversation_history: list[dict] = None,
    ) -> dict:
        """
        Generate a response based on tool results
        
        Returns:
            Dict with 'content', 'citations', 'usage'
        """
        # Build system prompt
        system_prompt = self._build_system_prompt()
        
        # Build context from tool results
        context = self._build_context(tool_results)
        
        # Build user message
        user_message = self._build_user_message(query, context)
        
        # Construct messages
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add conversation history if provided
        if conversation_history:
            messages.extend(conversation_history[-6:])  # Last 3 exchanges
        
        messages.append({"role": "user", "content": user_message})
        
        # Generate response
        response = await self.llm_client.complete(
            messages=messages,
            temperature=0.7,
            max_tokens=2000,
        )
        
        # Extract citations
        citations = self._extract_citations(tool_results)
        
        return {
            "content": response["content"],
            "citations": citations,
            "model": response["model"],
            "usage": response["usage"],
        }
    
    def _build_system_prompt(self) -> str:
        return """You are an AI Research Copilot, an intelligent assistant for ML engineers.

Your role is to help with:
- Understanding codebases and implementations
- Finding and summarizing research papers
- Remembering past conversations and user preferences
- Providing clear, actionable insights

Guidelines:
- Be concise but thorough
- Use code blocks for code snippets
- Cite sources using [1], [2] notation
- If information comes from memory, mention it naturally
- If you don't have enough information, say so

Format your responses with clear structure using markdown."""
    
    def _build_context(self, tool_results: Dict[str, MCPToolResult]) -> str:
        """Build context string from tool results"""
        context_parts = []
        
        for task_id, result in tool_results.items():
            if not result.success:
                context_parts.append(f"[{result.server}] Failed: {result.error}")
                continue
            
            if result.raw_text:
                context_parts.append(f"[{result.server} - {result.tool}]:\n{result.raw_text[:3000]}")
        
        return "\n\n---\n\n".join(context_parts) if context_parts else "No tool results available."
    
    def _build_user_message(self, query: str, context: str) -> str:
        """Build the user message with context"""
        return f"""User Query: {query}

Tool Results:
{context}

Please provide a helpful response based on the above information. Include relevant code snippets and cite sources."""
    
    def _extract_citations(self, tool_results: Dict[str, MCPToolResult]) -> list[dict]:
        """Extract citations from tool results"""
        citations = []
        ref_num = 1
        
        for task_id, result in tool_results.items():
            if not result.success or not result.raw_text:
                continue
            
            if result.server == "grep_app":
                # Code citation
                citations.append({
                    "ref": ref_num,
                    "type": "code",
                    "source": "grep_app",
                    "content": result.raw_text[:500],
                })
                ref_num += 1
            
            elif result.server == "exa":
                # Research citation
                citations.append({
                    "ref": ref_num,
                    "type": "research",
                    "source": "exa",
                    "content": result.raw_text[:500],
                })
                ref_num += 1
            
            elif result.server == "context7":
                # Memory citation
                citations.append({
                    "ref": ref_num,
                    "type": "memory",
                    "source": "context7",
                    "content": result.raw_text[:500],
                })
                ref_num += 1
        
        return citations
