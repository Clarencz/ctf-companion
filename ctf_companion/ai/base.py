"""
Base AI Agent class
All AI models inherit from this
"""

import re
import asyncio
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from .prompts import PromptTemplates


class AIAction:
    """Represents an action requested by the AI"""
    
    def __init__(self, action_type: str, command: str, explanation: str = ""):
        self.type = action_type  # "execute", "upload", "analyze"
        self.command = command
        self.explanation = explanation
    
    def __repr__(self):
        return f"AIAction(type={self.type}, command={self.command})"


class BaseAIAgent(ABC):
    """Abstract base class for AI agents"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.conversation_history: List[Dict] = []
        self.available_tools: List[str] = []
    
    @abstractmethod
    async def query(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """Query the AI model"""
        pass
    
    def set_available_tools(self, tools: List[str]):
        """Update list of available tools"""
        self.available_tools = tools
    
    def build_system_prompt(self) -> str:
        """Build system prompt with available tools"""
        return PromptTemplates.build_system_prompt(self.available_tools)
    
    def add_to_history(self, role: str, content: str):
        """Add message to conversation history"""
        self.conversation_history.append({
            "role": role,
            "content": content
        })
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
    
    def extract_actions(self, response: str) -> List[AIAction]:
        """Extract action requests from AI response"""
        actions = []
        
        # Pattern 1: [ACTION:EXECUTE] command
        execute_pattern = r'\[ACTION:EXECUTE\]\s*([^\n]+)'
        matches = re.findall(execute_pattern, response)
        
        for match in matches:
            actions.append(AIAction(
                action_type="execute",
                command=match.strip()
            ))
        
        # Pattern 2: Code blocks with bash/sh
        code_blocks = re.findall(
            r'```(?:bash|sh)\n(.*?)\n```',
            response,
            re.DOTALL
        )
        
        for block in code_blocks:
            # Split multi-line commands
            for line in block.strip().split('\n'):
                line = line.strip()
                # Skip comments and empty lines
                if line and not line.startswith('#'):
                    actions.append(AIAction(
                        action_type="execute",
                        command=line
                    ))
        
        return actions
    
    async def run_actions(self, response: str):
        """Execute and analyze real command outputs and feed them back into context."""
        actions = self.extract_actions(response)
        results = []

        for action in actions:
            if action.type == "execute":
                # Actually run the command
                proc = await asyncio.create_subprocess_shell(
                    action.command,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE
                )
                stdout, stderr = await proc.communicate()
                success = proc.returncode == 0

                out = stdout.decode(errors="replace").strip()
                err = stderr.decode(errors="replace").strip()

                # Feed the *real command output* back into conversation history
                self.add_to_history("user", f"$ {action.command}")
                self.add_to_history("assistant", f"[stdout]\n{out}\n\n[stderr]\n{err}")

                # Then analyze based on the true result
                analysis = await self.analyze_command_result(
                    action.command,
                    out,
                    err,
                    success
                )

                # And store the model’s analysis too
                self.add_to_history("assistant", analysis)
                results.append((action.command, analysis))

        return results


    def truncate_output(self, output: str, max_chars: int = 4096) -> str:
        """Truncate long output for AI context"""
        if len(output) <= max_chars:
            return output
        
        return output[:max_chars] + f"\n\n[... truncated {len(output) - max_chars} characters ...]"
    
    async def analyze_command_result(
        self,
        command: str,
        output: str,
        stderr: str,
        success: bool
    ) -> str:
        """Ask AI to analyze command results"""
        analysis_prompt = PromptTemplates.build_result_analysis_prompt(
            command,
            self.truncate_output(output),
            self.truncate_output(stderr, 500)
        )
        
        return await self.query(analysis_prompt)
    
    async def handle_tool_not_found(self, tool_name: str) -> str:
        """Ask AI for alternatives when tool is missing"""
        prompt = PromptTemplates.build_tool_not_found_prompt(tool_name)
        return await self.query(prompt)
    
    async def handle_permission_denied(self, command: str) -> str:
        """Ask AI for alternatives when permission denied"""
        prompt = PromptTemplates.build_permission_denied_prompt(command)
        return await self.query(prompt)
    
    def get_conversation_summary(self) -> str:
        """Get a summary of the conversation"""
        if not self.conversation_history:
            return "No conversation yet"
        
        summary = []
        for msg in self.conversation_history[-5:]:  # Last 5 messages
            role = "You" if msg["role"] == "user" else "AI"
            content = msg["content"][:100] + "..." if len(msg["content"]) > 100 else msg["content"]
            summary.append(f"{role}: {content}")
        
        return "\n".join(summary)