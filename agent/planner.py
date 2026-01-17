"""
Task Planner - Analyzes queries and creates execution plans
"""
import re
from dataclasses import dataclass
from typing import Optional
from enum import Enum


class Intent(Enum):
    CODE_SEARCH = "CODE_SEARCH"
    WEB_RESEARCH = "WEB_RESEARCH"
    MEMORY_RECALL = "MEMORY_RECALL"
    MEMORY_STORE = "MEMORY_STORE"
    GENERAL = "GENERAL"


@dataclass
class Task:
    """A single task to execute"""
    id: str
    intent: Intent
    description: str
    server: Optional[str]
    tool: Optional[str]
    arguments: dict
    depends_on: list[str]
    priority: int = 1


@dataclass
class ExecutionPlan:
    """Plan for executing a query"""
    query: str
    intents: list[Intent]
    tasks: list[Task]
    reasoning: str


class TaskPlanner:
    """Plans task execution based on query analysis"""
    
    # Pattern-based intent detection
    CODE_PATTERNS = [
        r"\b(code|implementation|function|class|method|file|repo|codebase)\b",
        r"\b(find|search|show|where)\b.*\b(in|the)\b.*\b(code|file|repo)\b",
        r"\b(how|does|is)\b.*\b(implemented|defined|work)\b",
        r"\.(py|js|ts|java|cpp|go)\b",
        r"\b(debug|error|bug|fix)\b",
    ]
    
    RESEARCH_PATTERNS = [
        r"\b(paper|research|arxiv|study|article|blog|tutorial)\b",
        r"\b(latest|recent|new|state.of.the.art|sota)\b",
        r"\b(compare|comparison|vs|versus|difference)\b.*\b(paper|approach)\b",
        r"\b(what.is|explain|how.does)\b.*\b(work|mean)\b",
        r"\b(20\d{2})\b",  # Year mentions
    ]
    
    MEMORY_RECALL_PATTERNS = [
        r"\b(remember|recall|what.did|last.time|previously|earlier)\b",
        r"\b(you.said|we.discussed|i.told.you|i.mentioned)\b",
        r"\b(my|i.have|i.use|i.prefer)\b.*\b(gpu|setup|config|preference)\b",
    ]
    
    MEMORY_STORE_PATTERNS = [
        r"\b(remember|save|note|store|keep.track)\b.*\b(that|this)\b",
        r"\b(don.t.forget|for.later|for.next.time)\b",
    ]
    
    def analyze_query(self, query: str) -> ExecutionPlan:
        """
        Analyze a query and create an execution plan
        """
        query_lower = query.lower()
        intents = []
        tasks = []
        reasoning_parts = []
        
        # Check for memory store intent (highest priority)
        if self._matches_patterns(query_lower, self.MEMORY_STORE_PATTERNS):
            intents.append(Intent.MEMORY_STORE)
            reasoning_parts.append("User wants to store information")
        
        # Check for memory recall intent
        if self._matches_patterns(query_lower, self.MEMORY_RECALL_PATTERNS):
            intents.append(Intent.MEMORY_RECALL)
            reasoning_parts.append("User referencing past information")
            tasks.append(Task(
                id="memory_search",
                intent=Intent.MEMORY_RECALL,
                description="Search for relevant memories",
                server="context7",
                tool="search",
                arguments={"query": query, "limit": 5},
                depends_on=[],
                priority=1,
            ))
        
        # Check for code search intent
        if self._matches_patterns(query_lower, self.CODE_PATTERNS):
            intents.append(Intent.CODE_SEARCH)
            reasoning_parts.append("Query mentions code/implementation")
            
            # Extract search query
            search_query = self._extract_code_query(query)
            tasks.append(Task(
                id="code_search",
                intent=Intent.CODE_SEARCH,
                description="Search codebase",
                server="grep_app",
                tool="search_code",
                arguments={"query": search_query, "maxResults": 10},
                depends_on=[],
                priority=2,
            ))
        
        # Check for research intent
        if self._matches_patterns(query_lower, self.RESEARCH_PATTERNS):
            intents.append(Intent.WEB_RESEARCH)
            reasoning_parts.append("Query asks for external research")
            
            # Build research query
            research_query = self._extract_research_query(query)
            tasks.append(Task(
                id="web_research",
                intent=Intent.WEB_RESEARCH,
                description="Search for papers/articles",
                server="exa",
                tool="web_search",
                arguments={"query": research_query, "numResults": 5},
                depends_on=[],
                priority=2,
            ))
        
        # Default to general if no specific intent
        if not intents:
            intents.append(Intent.GENERAL)
            reasoning_parts.append("General query, no specific tools needed")
        
        # Always add synthesis task
        tasks.append(Task(
            id="synthesize",
            intent=Intent.GENERAL,
            description="Synthesize results into response",
            server=None,
            tool=None,
            arguments={},
            depends_on=[t.id for t in tasks if t.id != "synthesize"],
            priority=10,
        ))
        
        return ExecutionPlan(
            query=query,
            intents=intents,
            tasks=sorted(tasks, key=lambda t: t.priority),
            reasoning="; ".join(reasoning_parts) if reasoning_parts else "General query",
        )
    
    def _matches_patterns(self, text: str, patterns: list[str]) -> bool:
        """Check if text matches any of the patterns"""
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False
    
    def _extract_code_query(self, query: str) -> str:
        """Extract the key terms for code search"""
        # Remove common words
        stopwords = {"find", "search", "show", "me", "the", "in", "code", "codebase", 
                     "where", "is", "how", "does", "what", "file", "repo", "repository"}
        
        words = re.findall(r'\b\w+\b', query.lower())
        filtered = [w for w in words if w not in stopwords and len(w) > 2]
        
        return " ".join(filtered[:5]) if filtered else query
    
    def _extract_research_query(self, query: str) -> str:
        """Extract the key terms for research search"""
        # Keep the query mostly intact for research
        # Just clean up a bit
        query = re.sub(r'\b(find|search|show|me|the|please|can you)\b', '', query, flags=re.IGNORECASE)
        return query.strip()
