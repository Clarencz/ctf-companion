"""
Main Textual Application - UI Layer
"""

from datetime import datetime
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Header, Footer, Input, Button, Label
from textual.binding import Binding

from ..config import Config
from ..core.mcp import MCPTool, ToolStatus
from ..ai.base import BaseAIAgent
from ..ai.claude import ClaudeAgent
from ..ai.openai import OpenAIAgent
from ..ai.gemini import GeminiAgent
from ..ai.llm import LocalLLMAgent
from ..utils.file_handler import FileHandler
from .widgets import (
    PermissionDialog, ChallengeTracker, ToolStats,
    AIResponseLog, CommandOutput, FileUploadDialog
)
from .styles import Styles


class CTFCompanionApp(App):
    """Main MCP-enabled CTF Companion application"""
    
    BINDINGS = [
        Binding("ctrl+c", "quit", "Quit"),
        Binding("ctrl+n", "new_challenge", "New Challenge"),
        Binding("ctrl+s", "swap_model", "Swap Model"),
        Binding("ctrl+u", "upload_file", "Upload File"),
        Binding("y", "approve_action", "Approve", show=False),
        Binding("n", "deny_action", "Deny", show=False),
        Binding("e", "edit_command", "Edit", show=False),
    ]
    
    def __init__(self):
        super().__init__()
        
        # Load configuration
        self.config = Config()
        theme = self.config.get("theme", "default")
        self.CSS = Styles.get_theme(theme)
        
        # Initialize MCP tools
        self.mcp_tools = MCPTool()
        
        # Initialize file handler
        self.file_handler = FileHandler()
        
        # Initialize AI agent
        self.current_model = self.config.get_default_model()
        self.ai_agent = self.create_ai_agent(self.current_model)
        
        # Set available tools for AI
        if self.ai_agent:
            self.ai_agent.set_available_tools(list(self.mcp_tools.tool_paths.keys()))
        
        # Track pending actions
        self.pending_action = None
        self.uploaded_files = []
    
    def create_ai_agent(self, model_name: str) -> BaseAIAgent:
        """Create AI agent for the specified model"""
        if not model_name:
            return None
        
        model_config = self.config.get_model_config(model_name)
        if not model_config:
            return None
        
        if model_name == "claude":
            return ClaudeAgent(model_config)
        elif model_name == "openai":
            return OpenAIAgent(model_config)
        elif model_name == "gemini":
            return GeminiAgent(model_config)
        elif model_name == "ollama":
            return LocalLLMAgent(model_config)
        
        return None
    
    def compose(self) -> ComposeResult:
        """Create the UI layout"""
        yield Header(show_clock=True)
        
        with Container(id="main-container"):
            with Horizontal():
                # Left Panel - Challenge Info & Controls
                with Vertical(id="left-panel"):
                    yield ChallengeTracker()
                    yield ToolStats()
                    
                    yield Label("AI Models", classes="section-label")
                    
                    # Model buttons
                    for model in self.config.list_models():
                        yield Button(
                            model.upper(),
                            id=f"btn-{model}",
                            classes="model-button"
                        )
                    
                    yield Button(" Rescan Tools", id="btn-scan", classes="action-button")
                    yield Button(" Upload File", id="btn-upload", classes="action-button")
                    yield Button(" New Challenge", id="btn-new", classes="action-button")
                    yield Button(" Clear History", id="btn-clear", classes="danger-button")
                
                # Right Panel - AI & Output
                with Vertical(id="right-panel"):
                    yield PermissionDialog()
                    yield FileUploadDialog()
                    yield AIResponseLog()
                    yield CommandOutput()
        
        # Bottom - Command Input
        yield Input(
            placeholder="Ask AI or type /help for commands...",
            id="command-input"
        )
        yield Footer()
    
    def on_mount(self) -> None:
        """Called when app starts"""
        # Update ToolStats widget with initial values
        tool_stats = self.query_one(ToolStats)
        stats = self.mcp_tools.get_stats()
        tool_stats.total_tools = len(self.mcp_tools.get_all_tools())
        tool_stats.available_tools = stats["available_tools"]
        tool_stats.categories = stats["by_category"]
        
        if not self.current_model:
            self.notify("⚠️ No AI models configured! Run: ctf setup", severity="warning", timeout=10)
        else:
            tool_count = len(self.mcp_tools.tool_paths)
            self.notify(
                f" MCP Active | {tool_count} tools | {self.current_model.upper()} ready",
                severity="information",
                timeout=5
            )
            
            # Welcome message
            ai_log = self.query_one(AIResponseLog)
            ai_log.write("""[bold cyan]Welcome to CTF Companion v3.0 - MCP Edition![/bold cyan]

I can autonomously execute tools on your system with your permission.
Just describe your CTF challenge and I'll help you pwn it!

Quick tips:
- I'll request permission before running commands
- Press 'y' to approve, 'n' to deny, 'e' to edit
- Type /help for special commands
- Use Ctrl+N to start a new challenge
- Use Ctrl+U to upload files (images, binaries, pcaps, etc.)
- Click and drag to select/copy text from AI or output panels

Ready when you are! 🔥
""")
    
    async def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle user input"""
        user_input = event.value.strip()
        if not user_input:
            return
        
        # Clear input
        self.query_one("#command-input", Input).value = ""
        
        # Handle special commands
        if user_input.startswith("/"):
            await self.handle_special_command(user_input)
            return
        
        # Query AI with MCP
        await self.query_ai_with_mcp(user_input)
    
    async def query_ai_with_mcp(self, prompt: str) -> None:
        """Query AI and process MCP actions"""
        ai_log = self.query_one(AIResponseLog)
        ai_log.write(f"\n[bold cyan]You:[/bold cyan] {prompt}\n")
        
        if not self.ai_agent:
            ai_log.write("[red]No AI model selected! Run: ctf setup[/red]\n")
            return
        
        ai_log.write(f"[dim]🤔 {self.current_model} thinking...[/dim]\n")
        
        try:
            # Query AI
            response = await self.ai_agent.query(prompt)
            
            # Display response
            ai_log.write(f"[bold green]🤖 {self.current_model.upper()}:[/bold green]\n{response}\n")
            
            # Update conversation history
            self.ai_agent.add_to_history("user", prompt)
            self.ai_agent.add_to_history("assistant", response)
            
            # Extract and process actions
            actions = self.ai_agent.extract_actions(response)
            if actions:
                await self.process_actions(actions)
            
        except Exception as e:
            ai_log.write(f"[red]❌ Error: {str(e)}[/red]\n")
            self.notify(f"Error: {str(e)}", severity="error")
    
    async def process_actions(self, actions: list) -> None:
        """Process AI-requested actions"""
        # For now, process one action at a time
        if actions:
            action = actions[0]
            if action.type == "execute":
                await self.request_permission(action.command)
    
    async def request_permission(self, command: str) -> None:
        """Request permission to execute command"""
        # Extract tool name
        tool_name = command.split()[0] if command else "unknown"
        
        # Check tool availability
        status, path = self.mcp_tools.find_tool(tool_name)
        
        if status == ToolStatus.FOUND:
            status_text = f"[green]✓ Found at {path}[/green]"
        elif status == ToolStatus.NOT_FOUND:
            status_text = f"[yellow]⚠ Not found. Install: sudo apt install {tool_name}[/yellow]"
        else:
            status_text = f"[red]✗ Permission denied[/red]"
        
        # Show permission dialog
        dialog = self.query_one(PermissionDialog)
        dialog.tool_name = tool_name
        dialog.command = command
        dialog.tool_status = status_text
        
        # Store pending action
        self.pending_action = command
        
        self.notify("Press 'y' to approve,'n' to deny,'e' to edit", severity="information")
    
    async def action_approve_action(self) -> None:
        """Approve pending action (y key)"""
        if not self.pending_action:
            return
        
        dialog = self.query_one(PermissionDialog)
        dialog.command = ""
        
        await self.execute_approved_command(self.pending_action)
        self.pending_action = None
    
    async def action_deny_action(self) -> None:
        """Deny pending action (n key)"""
        if not self.pending_action:
            return
        
        dialog = self.query_one(PermissionDialog)
        ai_log = self.query_one(AIResponseLog)
        
        ai_log.write(f"[yellow]⛔ User denied: {self.pending_action}[/yellow]\n")
        
        # Ask AI for alternative
        if self.ai_agent:
            alt_response = await self.ai_agent.handle_permission_denied(self.pending_action)
            ai_log.write(f"[bold green]{self.current_model.upper()}:[/bold green]\n{alt_response}\n")
            
            self.ai_agent.add_to_history("user", f"Command denied: {self.pending_action}")
            self.ai_agent.add_to_history("assistant", alt_response)
        
        dialog.command = ""
        self.pending_action = None
    
    async def execute_approved_command(self, command: str) -> None:
        """Execute user-approved command"""
        output_log = self.query_one(CommandOutput)
        ai_log = self.query_one(AIResponseLog)
        
        output_log.write(f"\n[bold green]✓ EXECUTING:[/bold green] [cyan]{command}[/cyan]\n")
        self.notify("Executing...", severity="information")
        
        # Execute
        success, stdout, stderr = await self.mcp_tools.execute_tool(command, timeout=60)
        
        # Display output
        if stdout:
            output_log.write(stdout[:5000])  # Limit output
        if stderr:
            output_log.write(f"[yellow]{stderr[:1000]}[/yellow]")
        
        # Update tracker
        tracker = self.query_one(ChallengeTracker)
        tracker.commands_executed += 1
        tool_name = command.split()[0]
        if tool_name not in tracker.tools_used:
            tracker.tools_used = tracker.tools_used + [tool_name]
        
        # Feed results back to AI
        if self.ai_agent:
            ai_log.write("[dim]Analyzing results...[/dim]\n")
            analysis = await self.ai_agent.analyze_command_result(
                command, stdout, stderr, success
            )
            ai_log.write(f"[bold green] {self.current_model.upper()}:[/bold green]\n{analysis}\n")
            
            # Update history
            self.ai_agent.add_to_history("user", f"Command executed: {command}\nOutput: {stdout[:500]}")
            self.ai_agent.add_to_history("assistant", analysis)
            
            # Check for more actions
            actions = self.ai_agent.extract_actions(analysis)
            if actions:
                await self.process_actions(actions)
    
    async def handle_special_command(self, cmd: str) -> None:
        """Handle special commands"""
        ai_log = self.query_one(AIResponseLog)
        
        if cmd == "/tools":
            stats = self.mcp_tools.get_stats()
            tools_by_cat = self.mcp_tools.get_available_tools_by_category()
            
            ai_log.write(f"\n[bold cyan]Available Tools ({stats['available_tools']}):[/bold cyan]\n\n")
            for cat, tools in tools_by_cat.items():
                if tools:
                    ai_log.write(f"[yellow]{cat.upper()}:[/yellow] {', '.join(tools[:10])}\n")
        
        elif cmd == "/clear":
            ai_log.clear()
            self.query_one(CommandOutput).clear()
            self.notify("Screens cleared", severity="information")
        
        elif cmd == "/reset":
            if self.ai_agent:
                self.ai_agent.clear_history()
            ai_log.write("[green]✓ Conversation reset[/green]\n")
        
        elif cmd == "/help":
            ai_log.write("""
[bold cyan]CTF Companion Commands:[/bold cyan]

[yellow]/tools[/yellow]  - List available tools by category
[yellow]/clear[/yellow]  - Clear AI and output screens
[yellow]/reset[/yellow]  - Reset AI conversation
[yellow]/flag[/yellow]   - Log a flag: /flag CTF{example}
[yellow]/upload[/yellow] - Upload a file for analysis
[yellow]/files[/yellow]  - List uploaded files
[yellow]/help[/yellow]   - Show this help message

[bold cyan]Keyboard Shortcuts:[/bold cyan]
[yellow]y[/yellow]        - Approve AI command
[yellow]n[/yellow]        - Deny AI command
[yellow]e[/yellow]        - Edit AI command before running
[yellow]Ctrl+U[/yellow]   - Upload file
[yellow]Ctrl+S[/yellow]   - Swap AI model
[yellow]Ctrl+N[/yellow]   - New challenge
[yellow]Ctrl+C[/yellow]   - Quit

[bold cyan]Text Selection:[/bold cyan]
Click and drag in AI or Output panels to select text
Selected text can be copied with Ctrl+Shift+C
""")
        
        elif cmd.startswith("/flag"):
            parts = cmd.split(maxsplit=1)
            if len(parts) > 1:
                flag = parts[1]
                tracker = self.query_one(ChallengeTracker)
                tracker.flags_found += 1
                ai_log.write(f"\n[bold green]🚩 FLAG CAPTURED: {flag}[/bold green]\n")
                self.notify("🎉 FLAG CAPTURED!", severity="information", timeout=5)
            else:
                ai_log.write("[yellow]Usage: /flag CTF{your_flag_here}[/yellow]\n")
        
        elif cmd == "/upload" or cmd.startswith("/upload "):
            parts = cmd.split(maxsplit=1)
            if len(parts) > 1:
                # File path provided directly
                await self.handle_file_upload(parts[1])
            else:
                # Show upload dialog
                await self.action_upload_file()
        
        elif cmd == "/files":
            if not self.uploaded_files:
                ai_log.write("[yellow]No files uploaded yet. Use /upload or Ctrl+U[/yellow]\n")
            else:
                ai_log.write("\n[bold cyan]📁 Uploaded Files:[/bold cyan]\n\n")
                for i, file_info in enumerate(self.uploaded_files, 1):
                    ai_log.write(f"{i}. {file_info['name']} ({file_info['size_human']}) - {file_info['category']}\n")
                    ai_log.write(f"   Path: {file_info['path']}\n\n")
    
    async def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button clicks"""
        button_id = event.button.id
        
        # Model selection buttons
        if button_id.startswith("btn-") and button_id.replace("btn-", "") in self.config.list_models():
            new_model = button_id.replace("btn-", "")
            self.current_model = new_model
            self.ai_agent = self.create_ai_agent(new_model)
            
            if self.ai_agent:
                self.ai_agent.set_available_tools(list(self.mcp_tools.tool_paths.keys()))
            
            self.notify(f"Switched to {new_model.upper()}", severity="information")
        
        elif button_id == "btn-scan":
            self.mcp_tools.tool_cache.clear()
            self.mcp_tools.scan_system_tools()
            
            tool_stats = self.query_one(ToolStats)
            stats = self.mcp_tools.get_stats()
            tool_stats.available_tools = stats["available_tools"]
            tool_stats.categories = stats["by_category"]
            
            if self.ai_agent:
                self.ai_agent.set_available_tools(list(self.mcp_tools.tool_paths.keys()))
            
            self.notify(f"Scanned: {stats['available_tools']} tools found", severity="information")
        
        elif button_id == "btn-upload":
            await self.action_upload_file()
        
        elif button_id == "btn-new":
            tracker = self.query_one(ChallengeTracker)
            challenge_name = f"CTF_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            tracker.challenge_name = challenge_name
            tracker.flags_found = 0
            tracker.tools_used = []
            tracker.commands_executed = 0
            
            if self.ai_agent:
                self.ai_agent.clear_history()
            
            ai_log = self.query_one(AIResponseLog)
            ai_log.clear()
            self.query_one(CommandOutput).clear()
            
            self.notify(f"New challenge: {challenge_name}", severity="information")
        
        elif button_id == "btn-clear":
            if self.ai_agent:
                self.ai_agent.clear_history()
            
            self.query_one(AIResponseLog).clear()
            self.query_one(CommandOutput).clear()
            self.notify("History cleared", severity="information")
    
    def action_swap_model(self) -> None:
        """Swap to next available model (Ctrl+S)"""
        models = self.config.list_models()
        if not models:
            self.notify("No models configured!", severity="warning")
            return
        
        current_idx = models.index(self.current_model) if self.current_model in models else -1
        next_idx = (current_idx + 1) % len(models)
        next_model = models[next_idx]
        
        self.current_model = next_model
        self.ai_agent = self.create_ai_agent(next_model)
        
        if self.ai_agent:
            self.ai_agent.set_available_tools(list(self.mcp_tools.tool_paths.keys()))
        
        self.notify(f"Switched to {next_model.upper()}", severity="information")
    
    def action_new_challenge(self) -> None:
        """Start a new challenge (Ctrl+N)"""
        tracker = self.query_one(ChallengeTracker)
        challenge_name = f"CTF_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        tracker.challenge_name = challenge_name
        tracker.flags_found = 0
        tracker.tools_used = []
        tracker.commands_executed = 0
        
        if self.ai_agent:
            self.ai_agent.clear_history()
        
        self.notify(f"Started: {challenge_name}", severity="information")


    async def action_upload_file(self) -> None:
        """Upload file action (Ctrl+U)"""
        dialog = self.query_one(FileUploadDialog)
        dialog.visible = True
        dialog.file_info = "Enter file path (or paste):"
        
        # Focus on command input for file path entry
        command_input = self.query_one("#command-input", Input)
        command_input.placeholder = "Enter file path... (or press ESC to cancel)"
        command_input.focus()
        
        self.notify("Enter file path in the input box", severity="information")
    
    async def handle_file_upload(self, file_path: str) -> None:
        """Handle file upload processing"""
        ai_log = self.query_one(AIResponseLog)
        dialog = self.query_one(FileUploadDialog)
        
        # Hide dialog
        dialog.visible = False
        dialog.file_path = ""
        
        # Reset input placeholder
        command_input = self.query_one("#command-input", Input)
        command_input.placeholder = "Ask AI or type /help for commands..."
        
        # Validate file
        valid, message = self.file_handler.validate_file(file_path)
        if not valid:
            ai_log.write(f"[red]❌ Upload failed: {message}[/red]\n")
            self.notify(f"Upload failed: {message}", severity="error")
            return
        
        # Get file info
        file_info = self.file_handler.get_file_info(file_path)
        self.uploaded_files.append(file_info)
        
        # Show file info
        ai_log.write(f"\n[bold green]✅ File uploaded successfully![/bold green]\n\n")
        ai_log.write(f"[cyan]Name:[/cyan] {file_info['name']}\n")
        ai_log.write(f"[cyan]Size:[/cyan] {file_info['size_human']}\n")
        ai_log.write(f"[cyan]Type:[/cyan] {file_info['category']}\n")
        ai_log.write(f"[cyan]Path:[/cyan] {file_info['path']}\n\n")
        
        # Get AI analysis
        if self.ai_agent:
            summary = self.file_handler.create_file_summary(file_path)
            ai_log.write("[dim]Analyzing file...[/dim]\n")
            
            prompt = f"A file has been uploaded:\n\n{summary}\n\nPlease analyze this file and suggest what tools we should use to examine it for the CTF challenge."
            
            response = await self.ai_agent.query(prompt)
            ai_log.write(f"[bold green]{self.current_model.upper()}:[/bold green]\n{response}\n")
            
            self.ai_agent.add_to_history("user", prompt)
            self.ai_agent.add_to_history("assistant", response)
            
            # Check for actions
            actions = self.ai_agent.extract_actions(response)
            if actions:
                await self.process_actions(actions)
        
        self.notify(f"Uploaded: {file_info['name']}", severity="information")
    
    def action_edit_command(self) -> None:
        """Edit command before execution (e key)"""
        if not self.pending_action:
            return
        
        ai_log = self.query_one(AIResponseLog)
        command_input = self.query_one("#command-input", Input)
        
        # Put command in input for editing
        command_input.value = self.pending_action
        command_input.focus()
        
        # Clear pending
        dialog = self.query_one(PermissionDialog)
        dialog.command = ""
        
        ai_log.write(f"[yellow]✏️  Edit command in input box, then press Enter to execute[/yellow]\n")
        self.notify("Edit command and press Enter", severity="information")
        
        # Clear pending so it doesn't auto-execute
        self.pending_action = None