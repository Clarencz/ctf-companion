#!/usr/bin/env python3
"""
CTF Companion v3.0 - Main Entry Point
Model Context Protocol (MCP) Edition
"""

import sys
from pathlib import Path

# Add package to path if running directly
if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent.parent))

from ctf_companion.config import Config, setup_wizard
from ctf_companion.ui.app import CTFCompanionApp


def main():
    """Main entry point"""
    config_file = Path.home() / ".ctf-companion" / "config.json"
    
    # Check if we need to run setup
    if not config_file.exists() or (len(sys.argv) > 1 and sys.argv[1] == "setup"):
        config = setup_wizard()
        if not config.has_models():
            print("\n⚠️  Setup incomplete. You need at least one AI model configured.")
            sys.exit(1)
        return
    
    # Check for other commands
    if len(sys.argv) > 1:
        if sys.argv[1] == "config":
            print(f"Config location: {config_file}")
            return
        elif sys.argv[1] == "help":
            print("""
CTF Companion v3.0 - MCP Edition

Commands:
  ctf              - Launch the application
  ctf setup        - Run setup wizard
  ctf config       - Show config file location
  ctf help         - Show this help message

Keyboard Shortcuts (in app):
  y                - Approve AI's command request
  n                - Deny AI's command request
  Ctrl+S           - Swap AI model
  Ctrl+N           - New challenge
  Ctrl+C           - Quit

Special Commands (in chat):
  /tools           - List available tools
  /clear           - Clear screens
  /reset           - Reset conversation
  /flag CTF{...}   - Log a captured flag
""")
            return
    
    # Launch the app
    try:
        app = CTFCompanionApp()
        app.run()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()