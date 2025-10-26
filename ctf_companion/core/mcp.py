"""
Model Context Protocol (MCP) - Tool Management
Handles tool discovery, validation, and execution
"""

import shutil
import os
import asyncio
import subprocess
from enum import Enum
from typing import Optional, Dict, Tuple
from pathlib import Path


class ToolStatus(Enum):
    """Tool availability status"""
    FOUND = "found"
    NOT_FOUND = "not_found"
    PERMISSION_DENIED = "permission_denied"
    ERROR = "error"


class MCPTool:
    """Model Context Protocol Tool Manager"""
    
    # Common CTF tools to scan for
    TOOL_CATEGORIES = {
        "network": [
            "nmap", "netcat", "nc", "wireshark", "tcpdump", "masscan",
            "arp-scan", "netdiscover", "zenmap"
        ],
        "web": [
            "nikto", "dirb", "dirbuster", "gobuster", "ffuf", "wfuzz",
            "sqlmap", "burpsuite", "zaproxy", "commix", "whatweb"
        ],
        "crypto": [
            "john", "hashcat", "hydra", "crunch", "cewl", "hash-identifier",
            "hashid", "fcrackzip"
        ],
        "steganography": [
            "steghide", "stegcracker", "zsteg", "binwalk", "foremost",
            "exiftool", "stegseek", "outguess", "stegdetect"
        ],
        "exploitation": [
            "metasploit", "msfconsole", "msfvenom", "searchsploit",
            "exploit-db", "armitage"
        ],
        "enumeration": [
            "enum4linux", "smbclient", "rpcclient", "ldapsearch",
            "snmpwalk", "nbtscan"
        ],
        "forensics": [
            "volatility", "autopsy", "sleuthkit", "foremost", "scalpel",
            "bulk_extractor"
        ],
        "reverse": [
            "gdb", "radare2", "r2", "ghidra", "ida", "objdump",
            "strings", "ltrace", "strace", "pwndbg", "gef"
        ],
        "files": [
            "strings", "file", "xxd", "hexdump", "dd", "binwalk",
            "hexedit", "bless"
        ],
        "utilities": [
            "wget", "curl", "python", "python3", "git", "docker",
            "nc", "socat", "tmux", "screen"
        ]
    }
    
    def __init__(self):
        self.tool_cache: Dict[str, Tuple[ToolStatus, Optional[str]]] = {}
        self.tool_paths: Dict[str, str] = {}
        self.scan_system_tools()
    
    def get_all_tools(self) -> list:
        """Get flat list of all tools"""
        tools = []
        for category in self.TOOL_CATEGORIES.values():
            tools.extend(category)
        return list(set(tools))  # Remove duplicates
    
    def scan_system_tools(self) -> Dict[str, str]:
        """Scan system for available CTF tools"""
        self.tool_paths = {}
        
        for tool in self.get_all_tools():
            path = shutil.which(tool)
            if path:
                self.tool_paths[tool] = path
        
        return self.tool_paths
    
    def find_tool(self, tool_name: str) -> Tuple[ToolStatus, Optional[str]]:
        """Find a tool in the system"""
        # Check cache first
        if tool_name in self.tool_cache:
            return self.tool_cache[tool_name]
        
        # Try to find it
        tool_path = shutil.which(tool_name)
        
        if tool_path:
            # Check if executable
            if os.access(tool_path, os.X_OK):
                result = (ToolStatus.FOUND, tool_path)
            else:
                result = (ToolStatus.PERMISSION_DENIED, tool_path)
        else:
            result = (ToolStatus.NOT_FOUND, None)
        
        # Cache it
        self.tool_cache[tool_name] = result
        return result
    
    def get_tool_category(self, tool_name: str) -> Optional[str]:
        """Get the category a tool belongs to"""
        for category, tools in self.TOOL_CATEGORIES.items():
            if tool_name in tools:
                return category
        return None
    
    def get_tools_by_category(self, category: str) -> list:
        """Get all tools in a category"""
        return self.TOOL_CATEGORIES.get(category, [])
    
    def get_available_tools_by_category(self) -> Dict[str, list]:
        """Get available tools organized by category"""
        available = {}
        for category, tools in self.TOOL_CATEGORIES.items():
            available[category] = [t for t in tools if t in self.tool_paths]
        return available
    
    def get_tool_help(self, tool_name: str) -> Optional[str]:
        """Get help text for a tool"""
        status, path = self.find_tool(tool_name)
        if status != ToolStatus.FOUND:
            return None
        
        # Try common help flags
        for flag in ["--help", "-h", "-help", "help"]:
            try:
                result = subprocess.run(
                    [tool_name, flag],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                output = result.stdout or result.stderr
                if output:
                    return output
            except:
                continue
        
        return None
    
    async def execute_tool(
        self,
        command: str,
        timeout: int = 30,
        cwd: Optional[str] = None
    ) -> Tuple[bool, str, str]:
        """Execute a tool command"""
        try:
            process = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=cwd
            )
            
            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=timeout
                )
                
                return (
                    process.returncode == 0,
                    stdout.decode() if stdout else "",
                    stderr.decode() if stderr else ""
                )
            except asyncio.TimeoutError:
                process.kill()
                return (False, "", f"Command timed out after {timeout}s")
                
        except Exception as e:
            return (False, "", str(e))
    
    def validate_command(self, command: str) -> Tuple[bool, str]:
        """Validate a command before execution"""
        if not command or not command.strip():
            return (False, "Empty command")
        
        # Extract tool name
        parts = command.strip().split()
        if not parts:
            return (False, "Invalid command")
        
        tool_name = parts[0]
        
        # Check if tool exists
        status, path = self.find_tool(tool_name)
        
        if status == ToolStatus.NOT_FOUND:
            return (False, f"Tool '{tool_name}' not found")
        elif status == ToolStatus.PERMISSION_DENIED:
            return (False, f"Permission denied for '{tool_name}'")
        
        # Check for dangerous commands
        dangerous = ["rm -rf", "dd if=/dev/zero", "mkfs", ":(){ :|:& };:"]
        for danger in dangerous:
            if danger in command:
                return (False, f"Dangerous command detected: {danger}")
        
        return (True, "Valid")
    
    def get_stats(self) -> Dict:
        """Get tool statistics"""
        total_tools = len(self.get_all_tools())
        available_tools = len(self.tool_paths)
        
        by_category = self.get_available_tools_by_category()
        category_stats = {
            cat: len(tools) for cat, tools in by_category.items()
        }
        
        return {
            "total_known_tools": total_tools,
            "available_tools": available_tools,
            "by_category": category_stats
        }