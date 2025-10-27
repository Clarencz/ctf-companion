"""Local LLM Integration via Ollama
Supports any Ollama model - llama3.2, mistral, codellama, etc.
"""

import requests
from typing import Optional, Dict
from .base import BaseAIAgent


class LocalLLMAgent(BaseAIAgent):
    """Local LLM agent using Ollama"""
    
    def __init__(self, config: dict):
        super().__init__(config)
        self.model = config.get("model", "llama3.2")
        self.base_url = config.get("base_url", "http://localhost:11434")
        self.api_endpoint = f"{self.base_url}/api/generate"
        self.chat_endpoint = f"{self.base_url}/api/chat"
    
    def check_ollama_available(self) -> bool:
        """Check if Ollama is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False
    
    def list_available_models(self) -> list:
        """List all available Ollama models"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                data = response.json()
                return [model["name"] for model in data.get("models", [])]
            return []
        except:
            return []
    
    async def query(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Query local LLM via Ollama"""
        
        # Check if Ollama is running
        if not self.check_ollama_available():
            return "❌ Ollama is not running. Start it with: ollama serve"
        
        # Build system prompt
        system = system_prompt or self.build_system_prompt()
        
        try:
            # Use chat endpoint for better conversation handling
            messages = []
            
            # Add system message
            messages.append({
                "role": "system",
                "content": system
            })
            
            # Add conversation history
            messages.extend(self.conversation_history)
            
            # Add current prompt
            messages.append({
                "role": "user",
                "content": prompt
            })
            
            # Make request to Ollama
            response = requests.post(
                self.chat_endpoint,
                json={
                    "model": self.model,
                    "messages": messages,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "num_predict": 2048
                    }
                },
                timeout=120  # Local models can be slower
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("message", {}).get("content", "No response from model")
            elif response.status_code == 404:
                available = self.list_available_models()
                if available:
                    return f"❌ Model '{self.model}' not found. Available models: {', '.join(available)}\n\nPull it with: ollama pull {self.model}"
                else:
                    return f"❌ Model '{self.model}' not found. Pull it with: ollama pull {self.model}"
            else:
                return f"❌ Ollama error (HTTP {response.status_code}): {response.text}"
        
        except requests.exceptions.Timeout:
            return "⏱️ Request timed out. Local model might be too large or slow."
        except requests.exceptions.ConnectionError:
            return "❌ Cannot connect to Ollama. Make sure it's running: ollama serve"
        except Exception as e:
            return f"❌ Error querying local LLM: {str(e)}"
    
    def get_model_info(self) -> Dict:
        """Get information about the current model"""
        try:
            response = requests.post(
                f"{self.base_url}/api/show",
                json={"name": self.model},
                timeout=5
            )
            
            if response.status_code == 200:
                return response.json()
            return {}
        except:
            return {}


class OllamaManager:
    """Utility class for managing Ollama models"""
    
    def __init__(self, base_url: str = "http://localhost:11434"):
        self.base_url = base_url
    
    def is_running(self) -> bool:
        """Check if Ollama is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=2)
            return response.status_code == 200
        except:
            return False
    
    def list_models(self) -> list:
        """List installed models"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                data = response.json()
                return [
                    {
                        "name": model["name"],
                        "size": model.get("size", 0),
                        "modified": model.get("modified_at", "")
                    }
                    for model in data.get("models", [])
                ]
            return []
        except:
            return []
    
    def pull_model(self, model_name: str) -> bool:
        """Pull a model from Ollama library"""
        try:
            # This is a streaming endpoint, but we'll just check if it starts
            response = requests.post(
                f"{self.base_url}/api/pull",
                json={"name": model_name},
                timeout=5
            )
            return response.status_code == 200
        except:
            return False
    
    def delete_model(self, model_name: str) -> bool:
        """Delete a model"""
        try:
            response = requests.delete(
                f"{self.base_url}/api/delete",
                json={"name": model_name},
                timeout=5
            )
            return response.status_code == 200
        except:
            return False
    
    def get_recommended_ctf_models(self) -> list:
        """Get recommended models for CTF work"""
        return [
            {
                "name": "llama3.2",
                "size": "2GB",
                "description": "Fast and efficient, good for quick analysis",
                "command": "ollama pull llama3.2"
            },
            {
                "name": "llama3.1:8b",
                "size": "4.7GB",
                "description": "Balanced performance and capability",
                "command": "ollama pull llama3.1:8b"
            },
            {
                "name": "codellama",
                "size": "3.8GB",
                "description": "Specialized for code analysis and reverse engineering",
                "command": "ollama pull codellama"
            },
            {
                "name": "mistral",
                "size": "4.1GB",
                "description": "Great reasoning, good for crypto challenges",
                "command": "ollama pull mistral"
            },
            {
                "name": "deepseek-coder",
                "size": "3.8GB",
                "description": "Excellent for binary analysis and exploits",
                "command": "ollama pull deepseek-coder"
            }
        ]