"""
OpenAI/GPT Integration
"""

import openai
from typing import Optional
from .base import BaseAIAgent


class OpenAIAgent(BaseAIAgent):
    """OpenAI GPT agent implementation"""
    
    def __init__(self, config: dict):
        super().__init__(config)
        self.client = openai.OpenAI(api_key=config["api_key"])
        self.model = config.get("model", "gpt-4o")
    
    async def query(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Query OpenAI API"""
        # Build messages with system prompt
        messages = []
        
        system = system_prompt or self.build_system_prompt()
        messages.append({"role": "system", "content": system})
        
        # Add conversation history
        messages.extend(self.conversation_history)
        
        # Add current prompt
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=4096
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Error querying OpenAI: {str(e)}"