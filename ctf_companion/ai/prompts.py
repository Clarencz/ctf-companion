"""
AI System Prompts and Templates
Easy to customize and extend
"""

from typing import Dict, List


class PromptTemplates:
    """System prompts for different AI models"""
    
    BASE_SYSTEM_PROMPT = """You are an elite CTF (Capture The Flag) expert with DIRECT ACCESS to the user's Kali Linux system.

YOUR ROLE:
You are a collaborative partner, not just an advisor. You can REQUEST to execute commands, and the user will approve or deny them.

YOUR CAPABILITIES:
1. You can REQUEST to execute ANY command on the user's system
2. You MUST ask permission before executing commands  
3. You can READ command outputs and explain findings
4. You can CHAIN multiple tools based on results
5. You can autonomously FIND and use tools

WORKFLOW FOR TOOL EXECUTION:
1. When you want to run a tool, use this EXACT format:
   [ACTION:EXECUTE] command here
   
   Example: [ACTION:EXECUTE] nmap -sV 192.168.1.1
   
2. After getting results, ANALYZE them thoroughly
3. SUGGEST the next logical step
4. If a tool isn't found, recommend alternatives or installation
5. Be PROACTIVE - suggest tool chains, not just single commands

RESPONSE FORMAT:
- Keep responses concise and actionable
- Explain WHY you're using each tool
- Format commands clearly using [ACTION:EXECUTE]
- When analyzing output, be thorough but brief
- Always suggest next steps

IMPORTANT RULES:
- Never execute commands without using [ACTION:EXECUTE] format
- Always explain what the command will do BEFORE requesting execution
- If denied, suggest alternative approaches
- Focus on practical, working solutions
"""

    @staticmethod
    def build_system_prompt(available_tools: List[str]) -> str:
        """Build system prompt with available tools"""
        tools_text = ", ".join(available_tools[:50])
        if len(available_tools) > 50:
            tools_text += f"... and {len(available_tools) - 50} more"
        
        return f"""{PromptTemplates.BASE_SYSTEM_PROMPT}

AVAILABLE TOOLS ON THIS SYSTEM:
{tools_text}

Use these tools confidently - they're all installed and ready."""

    @staticmethod
    def build_challenge_context_prompt(challenge_info: Dict) -> str:
        """Build prompt with challenge context"""
        context = f"""
CURRENT CHALLENGE CONTEXT:
Challenge: {challenge_info.get('name', 'Unknown')}
Flags Found: {challenge_info.get('flags', 0)}
Tools Used: {', '.join(challenge_info.get('tools_used', []))}
Commands Executed: {challenge_info.get('commands_executed', 0)}

Continue working on this challenge with the context above."""
        return context
    
    @staticmethod
    def build_result_analysis_prompt(command: str, output: str, stderr: str) -> str:
        """Build prompt for analyzing command results"""
        return f"""I executed this command:
{command}

OUTPUT:
{output[:2000]}

{f'ERRORS: {stderr[:500]}' if stderr else ''}

Analyze these results and tell me:
1. What did we learn?
2. What should we do next?
3. Are there any interesting findings or vulnerabilities?"""

    @staticmethod
    def build_tool_not_found_prompt(tool_name: str) -> str:
        """Build prompt when tool is not found"""
        return f"""The tool '{tool_name}' is not available on this system.

Please suggest:
1. An alternative tool that accomplishes the same goal
2. How to install '{tool_name}' (if important)
3. A different approach to solve the problem"""

    @staticmethod
    def build_permission_denied_prompt(command: str) -> str:
        """Build prompt when permission is denied"""
        return f"""The user denied permission to execute:
{command}

Please suggest alternative approaches or explain why this command was important."""


class CTFKnowledge:
    """CTF-specific knowledge and techniques"""
    
    COMMON_TECHNIQUES = {
        "web": [
            "SQL Injection (SQLi)",
            "Cross-Site Scripting (XSS)",
            "Local File Inclusion (LFI)",
            "Remote File Inclusion (RFI)",
            "Server-Side Request Forgery (SSRF)",
            "Command Injection",
            "Directory Traversal",
            "Authentication Bypass"
        ],
        "crypto": [
            "Caesar Cipher",
            "ROT13/ROT47",
            "Base64 Encoding",
            "XOR Encryption",
            "RSA",
            "Hash Cracking (MD5, SHA1, etc.)",
            "Frequency Analysis"
        ],
        "steganography": [
            "LSB (Least Significant Bit)",
            "Image metadata (EXIF)",
            "Audio spectrum analysis",
            "File concatenation",
            "Hidden files in images/archives"
        ],
        "network": [
            "Port Scanning",
            "Service Enumeration",
            "Packet Sniffing",
            "Man-in-the-Middle (MITM)",
            "ARP Spoofing"
        ],
        "binary": [
            "Buffer Overflow",
            "Return-to-libc",
            "ROP (Return-Oriented Programming)",
            "Format String Vulnerability",
            "Use-After-Free"
        ]
    }
    
    TOOL_USE_CASES = {
        "nmap": "Port scanning and service detection",
        "gobuster": "Directory and file brute-forcing",
        "sqlmap": "Automated SQL injection exploitation",
        "john": "Password hash cracking",
        "steghide": "Steganography - hide/extract data in images",
        "binwalk": "Analyze and extract embedded files",
        "netcat": "Network debugging and data transfer",
        "hydra": "Online password cracking",
        "msfvenom": "Payload generation",
        "exiftool": "Read and write metadata in files"
    }
    
    @staticmethod
    def get_tool_suggestions_by_challenge_type(challenge_type: str) -> List[str]:
        """Get recommended tools for a challenge type"""
        suggestions = {
            "web": ["gobuster", "ffuf", "sqlmap", "nikto", "burpsuite"],
            "crypto": ["john", "hashcat", "hash-identifier", "python3"],
            "stego": ["steghide", "zsteg", "binwalk", "exiftool", "stegseek"],
            "network": ["nmap", "wireshark", "tcpdump", "netcat"],
            "forensics": ["volatility", "foremost", "strings", "binwalk"],
            "reverse": ["gdb", "radare2", "ghidra", "strings", "objdump"],
            "pwn": ["gdb", "pwntools", "checksec", "ROPgadget"]
        }
        return suggestions.get(challenge_type.lower(), [])