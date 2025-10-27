"""
Custom Textual Widgets for CTF Companion
"""

from textual.widgets import Static, RichLog, TextArea
from textual.reactive import reactive


class PermissionDialog(Static):
    """Permission request dialog for AI commands"""
    
    command = reactive("")
    tool_status = reactive("")
    tool_name = reactive("")
    
    def render(self) -> str:
        if not self.command:
            return ""
        
        return f"""
[bold yellow]AI REQUESTS PERMISSION[/bold yellow]

Tool: [cyan]{self.tool_name}[/cyan]
Command: [white]{self.command}[/white]
Status: {self.tool_status}

[bold green]Press 'y' to ALLOW[/bold green]
[bold red]Press 'n' to DENY[/bold red]
[bold blue]Press 'e' to EDIT command[/bold blue]
"""


class EditableCommand(TextArea):
    """Editable command input for permission dialog"""
    
    def __init__(self):
        super().__init__()
        self.show_line_numbers = False


class ChallengeTracker(Static):
    """Track current CTF challenge progress"""
    
    challenge_name = reactive("No Active Challenge")
    flags_found = reactive(0)
    tools_used = reactive([])
    commands_executed = reactive(0)
    
    def render(self) -> str:
        tools_str = ", ".join(self.tools_used[-3:]) if self.tools_used else "None"
        return f"""
[bold cyan]Challenge:[/bold cyan] {self.challenge_name}
[bold green] Flags Found:[/bold green] {self.flags_found}
[bold yellow] Commands Run:[/bold yellow] {self.commands_executed}
[bold blue] Recent Tools:[/bold blue] {tools_str}
"""


class ToolStats(Static):
    """Display available tool statistics"""
    
    total_tools = reactive(0)
    available_tools = reactive(0)
    categories = reactive({})
    
    def render(self) -> str:
        category_text = "\n".join([
            f"  {cat}: {count}" for cat, count in list(self.categories.items())[:5]
        ]) if self.categories else "  Scanning..."
        
        return f"""
[bold cyan] Tool Arsenal[/bold cyan]
Available: [green]{self.available_tools}[/green] / {self.total_tools}

[bold]By Category:[/bold]
{category_text}
"""


class AIResponseLog(TextArea):
    """AI response display with MCP indicators - Supports text selection"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.border_title = " AI Collaboration"
        self.can_focus = True
        # Enable text selection
        self.auto_scroll = True


class CommandOutput(RichLog):
    """Command output with streaming support - Supports text selection"""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.border_title = "⚡ Tool Output"
        self.can_focus = True
        # Enable text selection
        self.auto_scroll = True


class StatusBar(Static):
    """Status bar showing current model and state"""
    
    current_model = reactive("No Model")
    status = reactive("Ready")
    
    def render(self) -> str:
        return f"[bold cyan]Model:[/bold cyan] {self.current_model} | [bold yellow]Status:[/bold yellow] {self.status}"


class FileUploadDialog(Static):
    """File upload dialog"""
    
    visible = reactive(False)
    file_path = reactive("")
    file_info = reactive("")
    
    def render(self) -> str:
        if not self.visible:
            return ""
        
        return f"""
[bold cyan]📤 FILE UPLOAD[/bold cyan]

{self.file_info if self.file_info else "Enter file path or drag & drop"}

File: [yellow]{self.file_path}[/yellow]

[bold green]Press ENTER to upload[/bold green]
[bold red]Press ESC to cancel[/bold red]
"""