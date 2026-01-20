"""
Tool Router - Executes tasks by routing to appropriate MCP servers
"""
import asyncio
from typing import Dict, List

from mcp.client_manager import MCPClientManager, ToolCall
from mcp.base_client import MCPToolResult
from agent.planner import Task, ExecutionPlan


class ToolRouter:
    """Routes tasks to appropriate MCP tools and executes them"""
    
    def __init__(self, mcp_manager: MCPClientManager):
        self.mcp_manager = mcp_manager
    
    async def execute_plan(self, plan: ExecutionPlan) -> Dict[str, MCPToolResult]:
        """
        Execute all tasks in the plan
        
        Groups independent tasks for parallel execution
        """
        results: Dict[str, MCPToolResult] = {}
        
        # Separate tasks by dependencies
        executable = []
        pending = []
        
        for task in plan.tasks:
            if task.server is None:  # Skip non-tool tasks (like synthesis)
                continue
            
            if not task.depends_on:
                executable.append(task)
            else:
                pending.append(task)
        
        # Execute independent tasks in parallel
        if executable:
            parallel_results = await self._execute_parallel(executable)
            results.update(parallel_results)
        
        # Execute dependent tasks sequentially
        for task in pending:
            # Check if dependencies are satisfied
            deps_satisfied = all(
                dep_id in results and results[dep_id].success
                for dep_id in task.depends_on
                if dep_id in [t.id for t in plan.tasks if t.server]
            )
            
            if deps_satisfied:
                result = await self._execute_task(task)
                results[task.id] = result
        
        return results
    
    async def _execute_parallel(self, tasks: List[Task]) -> Dict[str, MCPToolResult]:
        """Execute multiple tasks in parallel"""
        calls = [
            ToolCall(
                server=task.server,
                tool=task.tool,
                arguments=task.arguments,
                id=task.id,
            )
            for task in tasks
        ]
        
        return await self.mcp_manager.call_tools_parallel(calls)
    
    async def _execute_task(self, task: Task) -> MCPToolResult:
        """Execute a single task"""
        return await self.mcp_manager.call_tool(
            task.server,
            task.tool,
            task.arguments,
        )
    
    async def execute_single(
        self,
        server: str,
        tool: str,
        arguments: dict
    ) -> MCPToolResult:
        """Execute a single tool call directly"""
        return await self.mcp_manager.call_tool(server, tool, arguments)
    
    async def execute_single_task(self, task: Task) -> MCPToolResult:
        """Execute a single task object"""
        if task.server is None:
            # Return a placeholder result for non-tool tasks
            return MCPToolResult(
                server="internal",
                tool="synthesis",
                success=True,
                data={"message": "Non-tool task completed"},
                raw_text="",
                latency_ms=0
            )
        return await self._execute_task(task)
