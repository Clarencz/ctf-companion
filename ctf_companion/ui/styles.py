"""
UI Styling and Themes for CTF Companion
"""


class Styles:
    """CSS styling for the application"""
    
    DEFAULT = """
    Screen {
        background: $surface;
    }
    
    #main-container {
        height: 100%;
    }
    
    #left-panel {
        width: 30%;
        border: solid $primary;
        background: $panel;
    }
    
    #right-panel {
        width: 70%;
    }
    
    #command-input {
        dock: bottom;
        height: 3;
        border: solid $accent;
        background: $surface;
    }
    
    PermissionDialog {
        height: auto;
        background: $panel;
        border: solid $warning;
        padding: 1;
        margin: 1;
    }
    
    ChallengeTracker {
        height: 9;
        border: solid $success;
        background: $panel;
        padding: 1;
        margin-bottom: 1;
    }
    
    ToolStats {
        height: 8;
        border: solid $primary;
        background: $panel;
        padding: 1;
        margin-bottom: 1;
    }
    
    AIResponseLog {
        height: 50%;
        border: solid $primary;
        background: $surface;
    }
    
    CommandOutput {
        height: 50%;
        border: solid $warning;
        background: $surface;
    }
    
    Button {
        margin: 1;
        min-width: 10;
    }
    
    .model-button {
        min-width: 12;
        background: $primary;
    }
    
    .model-button:hover {
        background: $accent;
    }
    
    .action-button {
        background: $success;
    }
    
    .action-button:hover {
        background: $success-darken-1;
    }
    
    .danger-button {
        background: $error;
    }
    
    Label {
        padding: 1;
        color: $text;
    }
    
    .section-label {
        background: $primary;
        color: $text;
        padding: 1;
        text-align: center;
    }
    """
    
    CYBERPUNK = """
    Screen {
        background: #0a0e27;
    }
    
    #left-panel {
        border: solid #00ffff;
        background: #1a1e37;
    }
    
    AIResponseLog {
        border: solid #ff00ff;
        background: #0a0e27;
    }
    
    CommandOutput {
        border: solid #ffff00;
        background: #0a0e27;
    }
    
    Button {
        background: #ff00ff;
        color: #000000;
    }
    
    Button:hover {
        background: #00ffff;
    }
    """
    
    MATRIX = """
    Screen {
        background: #000000;
    }
    
    #left-panel {
        border: solid #00ff00;
        background: #001a00;
    }
    
    AIResponseLog {
        border: solid #00ff00;
        background: #000000;
        color: #00ff00;
    }
    
    CommandOutput {
        border: solid #00ff00;
        background: #000000;
        color: #00ff00;
    }
    
    Button {
        background: #00ff00;
        color: #000000;
    }
    """
    
    DARK_BLUE = """
    Screen {
        background: #0d1117;
    }
    
    #left-panel {
        border: solid #58a6ff;
        background: #161b22;
    }
    
    AIResponseLog {
        border: solid #58a6ff;
        background: #0d1117;
    }
    
    CommandOutput {
        border: solid #f78166;
        background: #0d1117;
    }
    
    Button {
        background: #238636;
    }
    
    Button:hover {
        background: #2ea043;
    }
    """
    
    @staticmethod
    def get_theme(theme_name: str = "default") -> str:
        """Get theme CSS by name"""
        themes = {
            "default": Styles.DEFAULT,
            "cyberpunk": Styles.DEFAULT + Styles.CYBERPUNK,
            "matrix": Styles.DEFAULT + Styles.MATRIX,
            "dark-blue": Styles.DEFAULT + Styles.DARK_BLUE
        }
        return themes.get(theme_name.lower(), Styles.DEFAULT)