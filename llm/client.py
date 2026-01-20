"""
LLM Client - OpenAI API integration
"""
from typing import Optional, AsyncGenerator
from openai import AsyncOpenAI

from app.config import settings


class LLMClient:
    """Client for LLM completions via OpenAI API"""
    
    def __init__(self, model: str = "gpt-4o-mini"):
        self.model = model
        # Validate API key
        if not settings.OPENAI_API_KEY or settings.OPENAI_API_KEY.startswith("sk-your-"):
            raise ValueError(
                "❌ Invalid OpenAI API key. Please set a valid OPENAI_API_KEY in your .env file. "
                "Get your API key from https://platform.openai.com/api-keys"
            )
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    
    async def complete(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> dict:
        """
        Generate a completion from the LLM
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
        
        Returns:
            Dict with 'content', 'model', 'usage'
        """
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            
            return {
                "content": response.choices[0].message.content,
                "model": response.model,
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens,
                }
            }
        except Exception as e:
            raise ValueError(f"OpenAI API error: {str(e)}")
    
    async def stream(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> AsyncGenerator[str, None]:
        """
        Stream completion tokens from the LLM
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
        
        Yields:
            String tokens as they are generated
        """
        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )
        
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    
    async def classify_intent(self, query: str) -> dict:
        """
        Classify user intent to determine which tools to use
        
        Returns:
            Dict with 'intents' list and 'reasoning'
        """
        messages = [
            {
                "role": "system",
                "content": """You are an intent classifier. Analyze the user's query and determine which tools should be used.

Available tools:
- CODE_SEARCH: For questions about code, implementations, finding files, debugging
- WEB_RESEARCH: For finding papers, news, tutorials, external information
- MEMORY_RECALL: For remembering past conversations, user preferences, stored facts
- GENERAL: For general questions that don't need external tools

Respond in JSON format:
{
    "intents": ["INTENT1", "INTENT2"],
    "reasoning": "Brief explanation"
}"""
            },
            {
                "role": "user",
                "content": query
            }
        ]
        
        response = await self.complete(messages, temperature=0.3, max_tokens=200)
        
        # Parse JSON response
        import json
        try:
            content = response["content"]
            # Handle markdown code blocks
            if "```" in content:
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
            return json.loads(content.strip())
        except:
            return {"intents": ["GENERAL"], "reasoning": "Failed to parse"}
