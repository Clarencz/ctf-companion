# CTF Companion v3.0 - MCP Edition

**The ultimate AI-powered CTF assistant with autonomous tool execution**

Walk into any CTF and let AI collaborate with you to dominate challenges. Features Model Context Protocol (MCP) for true AI-human collaboration.

##  What Makes This Legendary

- **🤖 Multi-AI Support**: Claude, GPT-4, Gemini working together
- **⚡ Autonomous Execution**: AI finds tools, requests permission, executes, and analyzes results
- **Smart Tool Discovery**: Scans 100+ Kali tools automatically
- **Warp-Style TUI**: Beautiful terminal interface with real-time updates
- **Intelligent Chaining**: AI chains multiple tools based on results
- **Challenge Tracking**: Track flags, tools used, and commands executed
- **Hot-Swap Models**: Switch between AI models mid-challenge
- **Permission System**: You approve every command before execution

## Quick Start

### Automated Installation

```bash
# 1. Clone or download the project
cd ~/ctf-companion

# 2. Make install script executable
chmod +x install.sh

# 3. Run installer
./install.sh

# 4. Run setup
source venv/bin/activate
ctf setup

# 5. Launch!
ctf
```

### Manual Installation

```bash
# 1. Create structure
mkdir -p ctf_companion/{core,ai,ui,utils}
touch ctf_companion/__init__.py
touch ctf_companion/{core,ai,ui,utils}/__init__.py

# 2. Save all artifacts to their locations (see structure below)

# 3. Create venv and install
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -e .

# 4. Setup
ctf setup

# 5. Launch
ctf
```


## Usage

### First Time Setup

```bash
ctf setup
```

You'll configure your AI models (you need at least one):
- **Claude API**: https://console.anthropic.com/
- **OpenAI API**: https://platform.openai.com/api-keys
- **Gemini API**: https://makersuite.google.com/app/apikey

### Launching

```bash
# Activate venv (every time)
source venv/bin/activate

# Launch
ctf
```

### Inside the App

**Basic Flow:**
1. Describe your CTF challenge
2. AI suggests commands using available tools
3. Permission dialog appears
4. Press `y` to approve or `n` to deny
5. AI reads output and suggests next steps
6. Repeat until flag is captured!

**Example Session:**
```
You: I have a web login form at http://target.com/admin

AI: Let me check for SQL injection vulnerabilities
[ACTION:EXECUTE] sqlmap -u "http://target.com/admin" --forms --batch

[Permission Dialog]
Tool: sqlmap
Status: ✓ Found at /usr/bin/sqlmap
Press 'y' to ALLOW, 'n' to DENY

[You press 'y']

[Command executes...]
[AI analyzes output...]

AI: Found SQLi! The backend is MySQL. Let me dump the database structure
[ACTION:EXECUTE] sqlmap -u "http://target.com/admin" --dbs

[Permission Dialog appears again...]
```

### Keyboard Shortcuts

- `y` - Approve AI's command
- `n` - Deny AI's command (AI suggests alternatives)
- `Ctrl+S` - Swap AI model
- `Ctrl+N` - Start new challenge
- `Ctrl+C` - Quit

### Special Commands

- `/tools` - List all available tools by category
- `/clear` - Clear screens
- `/reset` - Reset AI conversation
- `/flag CTF{...}` - Log a captured flag
- `/help` - Show help

## Configuration

Config file location: `~/.ctf-companion/config.json`

```json
{
  "models": {
    "claude": {
      "api_key": "sk-ant-...",
      "model": "claude-sonnet-4-5-20250929"
    },
    "openai": {
      "api_key": "sk-...",
      "model": "gpt-4o"
    },
    "gemini": {
      "api_key": "AI...",
      "model": "gemini-2.0-flash-exp"
    }
  },
  "theme": "default",
  "command_timeout": 60
}
```

## Themes

Available themes:
- `default` - Clean, professional
- `cyberpunk` - Neon pink/cyan
- `matrix` - Classic green on black
- `dark-blue` - GitHub dark

Change theme in config:
```json
{
  "theme": "matrix"
}
```

## Supported Tools

**Automatically scans for 100+ tools including:**

**Network**: nmap, netcat, wireshark, tcpdump, masscan  
**Web**: nikto, gobuster, ffuf, sqlmap, burpsuite  
**Crypto**: john, hashcat, hydra, crunch  
**Stego**: steghide, binwalk, zsteg, exiftool  
**Exploitation**: metasploit, msfvenom, searchsploit  
**Forensics**: volatility, foremost, strings  
**Reverse**: gdb, radare2, ghidra, objdump  

And many more!

##  Advanced Usage

### Adding New AI Models

```python
# 1. Create ai/your_model.py
from .base import BaseAIAgent

class YourModelAgent(BaseAIAgent):
    async def query(self, prompt: str) -> str:
        # Your implementation
        pass

# 2. Add to config.py setup wizard
# 3. Add to ui/app.py create_ai_agent()
```

### Customizing Prompts

Edit `ctf_companion/ai/prompts.py`:

```python
BASE_SYSTEM_PROMPT = """
Your custom CTF expert behavior here...
"""
```

### Adding Tool Categories

Edit `ctf_companion/core/mcp.py`:

```python
TOOL_CATEGORIES = {
    "your_category": ["tool1", "tool2", "tool3"],
    # ...
}
```

##  Troubleshooting

**"No module named 'ctf_companion'"**
```bash
cd ~/ctf-companion
source venv/bin/activate
pip install -e .
```

**"Command 'ctf' not found"**
```bash
# Use full command
python -m ctf_companion.main

# OR activate venv first
source venv/bin/activate
ctf
```

**"externally-managed-environment" error**
```bash
# Always use venv!
python3 -m venv venv
source venv/bin/activate
```

**Config file location**
```bash
cat ~/.ctf-companion/config.json
```

## Example Challenges

**Web Exploitation:**
```
You: Found a web app at http://target.com with /admin endpoint

AI: [Scans for vulnerabilities]
→ Finds SQLi
→ Dumps database
→ Cracks password hashes
→ Logs in
→ Captures flag
```

**Steganography:**
```
You: I have an image file that might contain hidden data

AI: [Analyzes image]
→ Checks EXIF data
→ Tries steghide
→ Runs binwalk
→ Extracts hidden zip
→ Unzips flag
```

**Network:**
```
You: Target IP is 192.168.1.100

AI: [Reconnaissance]
→ Port scans with nmap
→ Enumerates services
→ Exploits vulnerability
→ Gets shell
→ Privilege escalation
→ Captures flag
```

##  Contributing

Want to add features? The modular structure makes it easy:

- Add AI models in `ai/`
- Add tools in `core/mcp.py`
- Add themes in `ui/styles.py`
- Add widgets in `ui/widgets.py`

## License

MIT


---


```bash
# Start a session
ctf

# Inside the session:
/swap      # Switch AI model
/all       # Ask all models (consensus mode)
/upload    # Upload a file for analysis
/context   # Show current challenge context
/reset     # Reset session
/exit      # Exit
```

### Example Session

```
$ ctf

CTF Companion

Available models:
  1. claude
  2. openai
  3. gemini
  4. ollama

Select model: 1

[claude] I found a suspicious PHP file. Can you help analyze it?

> I'll analyze it! First, let me check the file structure:

```bash
file suspicious.php
```

Execute this command? (y/n): y

Command Output:
suspicious.php: PHP script, ASCII text

> The file is a PHP script. Let's check for common web shells:

```bash
grep -i "eval\|base64\|system\|exec" suspicious.php
```

Execute this command? (y/n): y
...
```

### Hot-Swapping Models

```
[claude] /swap

Available models:
  1. claude
  2. openai

Select model: 2

[openai] Now using GPT-4! What's next?
```

### Consensus Mode

```
[claude] /all

Question for all models: What's the best way to fuzz this endpoint?

╭─ Model Responses ──────────────────────────────╮
│ Model   │ Response                             │
├─────────┼──────────────────────────────────────┤
│ claude  │ I recommend ffuf with a custom...    │
│ openai  │ Use wfuzz with the following...      │
│ gemini  │ Try dirb for directory brute...      │
│ ollama  │ Consider gobuster with these...      │
╰─────────┴──────────────────────────────────────╯
```

## Model Strengths

- **Claude**: Complex reasoning, tool chaining, steganography
- **GPT-4**: Code analysis, web exploits, rapid responses
- **Gemini**: Multimodal analysis, respectable backup option
- **Ollama** (local): Quick tasks, privacy-sensitive work, offline use

## Configuration

Config stored in: `~/.ctf-companion/config.json`
Session stored in: `~/.ctf-companion/session.json`

### Manual Config Edit

```json
{
  "models": {
    "claude": {
      "api_key": "sk-ant-...",
      "model": "claude-sonnet-4-5-20250929"
    },
    "openai": {
      "api_key": "sk-...",
      "model": "gpt-4o"
    },
    "gemini": {
      "api_key": "AI...",
      "model": "gemini-2.0-flash-exp"
    },
    "ollama": {
      "model": "llama3.2",
      "base_url": "http://localhost:11434"
    }
  }
}
```


## Security Notes

- API keys stored locally in `~/.ctf-companion/`
- All commands require manual approval before execution
- No data sent to AI without your action
- Session data stays local

##  Troubleshooting

### "No module named 'ctf_companion'"
```bash
pip install -e .
```

### "Ollama not found"
```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama3.2
```

### "API key invalid"
```bash
# Re-run setup
rm ~/.ctf-companion/config.json
ctf
```

## Advanced Usage

### Custom System Prompts

Edit `main.py` to customize the AI's expertise for specific CTF types.

### Add More Models

The architecture supports any API-compatible model. Fork and extend!

### Tool Integration

The AI can detect and suggest ANY tool in your PATH. Works perfectly with:
- Kali Linux tools
- Custom scripts
- Docker containers
- Remote tools via SSH
