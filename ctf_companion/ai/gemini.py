"""
Google Gemini Integration
"""

import google.generativeai as genai
from typing import Optional
from .base import BaseAIAgent


class GeminiAgent(BaseAIAgent):
    """Gemini AI agent implementation"""
    
    def __init__(self, config: dict):
        super().__init__(config)
        genai.configure(api_key=config["api_key"])
        self.model_name = config.get("model", "gemini-2.5-flash")
        self.model = genai.GenerativeModel(self.model_name)
    
    async def query(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Query Gemini API"""
        # Gemini doesn't have separate system prompt, so we prepend it
        system = system_prompt or self.build_system_prompt()
        
        # Build full context
        full_context = [f"System Instructions: {system}\n\n"]
        
        # Add conversation history
        for msg in self.conversation_history:
            role = "User" if msg["role"] == "user" else "Assistant"
            full_context.append(f"{role}: {msg['content']}\n\n")
        
        # Add current prompt
        full_context.append(f"User: {prompt}")
        
        try:
            response = self.model.generate_content("".join(full_context))
            return response.text
            
        except Exception as e:
            return f"Error querying Gemini: {str(e)}"