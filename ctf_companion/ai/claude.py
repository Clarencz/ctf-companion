"""
Claude AI Integration
"""

import anthropic
from typing import Optional
from .base import BaseAIAgent


class ClaudeAgent(BaseAIAgent):
    """Claude AI agent implementation"""
    
    def __init__(self, config: dict):
        super().__init__(config)
        self.client = anthropic.Anthropic(api_key=config["api_key"])
        self.model = config.get("model", "claude-sonnet-4-5-20250929")
    
    async def query(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Query Claude API"""
        # Build messages
        messages = self.conversation_history + [
            {"role": "user", "content": prompt}
        ]
        
        # Use provided system prompt or build default
        system = system_prompt or self.build_system_prompt()
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=system,
                messages=messages
            )
            
            return response.content[0].text
            
        except anthropic.APIError as e:
            return f"Claude API Error: {str(e)}"
        except Exception as e:
            return f"Error querying Claude: {str(e)}"