"""
Configuration management for CTF Companion
"""

import json
from pathlib import Path
from typing import Dict, Optional
from rich.console import Console

console = Console()


class Config:
    """Manage application configuration"""
    
    def __init__(self):
        self.config_dir = Path.home() / ".ctf-companion"
        self.config_file = self.config_dir / "config.json"
        self.config_dir.mkdir(exist_ok=True)
        self._config = self.load()
    
    def load(self) -> Dict:
        """Load configuration from file"""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                return json.load(f)
        return self.create_default()
    
    def save(self):
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(self._config, f, indent=2)
    
    def create_default(self) -> Dict:
        """Create default configuration"""
        return {
            "models": {},
            "theme": "cyberpunk",
            "auto_approve": False,
            "command_timeout": 60,
            "max_output_lines": 1000
        }
    
    def get(self, key: str, default=None):
        """Get config value"""
        return self._config.get(key, default)
    
    def set(self, key: str, value):
        """Set config value"""
        self._config[key] = value
        self.save()
    
    def get_model_config(self, model_name: str) -> Optional[Dict]:
        """Get specific model configuration"""
        return self._config.get("models", {}).get(model_name)
    
    def set_model_config(self, model_name: str, config: Dict):
        """Set model configuration"""
        if "models" not in self._config:
            self._config["models"] = {}
        self._config["models"][model_name] = config
        self.save()
    
    def list_models(self) -> list:
        """List configured models"""
        return list(self._config.get("models", {}).keys())
    
    def has_models(self) -> bool:
        """Check if any models are configured"""
        return bool(self._config.get("models"))
    
    def get_default_model(self) -> Optional[str]:
        """Get first configured model"""
        models = self.list_models()
        return models[0] if models else None


def setup_wizard() -> Config:
    """Interactive setup wizard"""
    console.print("""
[bold cyan]╔══════════════════════════════════════════════╗
║  CTF Companion v3.0 - MCP Edition Setup      ║
╚══════════════════════════════════════════════╝[/bold cyan]

Configure AI models for autonomous tool execution!
""")
    
    config = Config()
    
    # Claude setup
    if input("\n[1/4] Setup Claude (Anthropic)? [y/N]: ").lower() == 'y':
        console.print("\n[dim]Get your API key from: https://console.anthropic.com/[/dim]")
        api_key = input("Claude API key: ").strip()
        if api_key:
            config.set_model_config("claude", {
                "api_key": api_key,
                "model": "claude-sonnet-4-5-20250929"
            })
            console.print("[green]✓ Claude configured![/green]")
    
    # OpenAI setup
    if input("\n[2/4] Setup GPT (OpenAI)? [y/N]: ").lower() == 'y':
        console.print("\n[dim]Get your API key from: https://platform.openai.com/api-keys[/dim]")
        api_key = input("OpenAI API key: ").strip()
        if api_key:
            model = input("Model name [gpt-4o]: ").strip() or "gpt-4o"
            config.set_model_config("openai", {
                "api_key": api_key,
                "model": model
            })
            console.print("[green]✓ OpenAI configured![/green]")
    
    # Gemini setup
    if input("\n[3/4] Setup Gemini (Google)? [y/N]: ").lower() == 'y':
        console.print("\n[dim]Get your API key from: https://makersuite.google.com/app/apikey[/dim]")
        api_key = input("Gemini API key: ").strip()
        if api_key:
            model = input("Model name [gemini-2.0-flash-exp]: ").strip() or "gemini-2.0-flash-exp"
            config.set_model_config("gemini", {
                "api_key": api_key,
                "model": model
            })
            console.print("[green]✓ Gemini configured![/green]")

    #Local LLM (ollama) setup
    if input("\n[4/4] Setup Local LLM (ollama)? [y/N]: ").lower() == 'y':
        console.print("\n[dim]Using Ollama for local, private AI models[/dim]")

    #Check if ollama is installed
    import shutil
    if not shutil.which("ollama"):
        console.print("[red]'⚠️ Ollama is not installed.[/red]")
        console.print("Install: curl -fsSL https://ollama.com/install.sh | sh")
        if input("continue setup anyway? [y/N]: ").lower() != 'y':
            console.print("[yellow]Skipped Ollama Setup[/yellow]")
        else:
            model = input("Model name [llama3.2]: ").sstrip() or "llama3.2"
            config.set_model_config("ollama",{ 
                "model":model,
                "base_url":"http://localhost:11434"
            })
            console.print(f"[green]✓ Ollama configured! Pull model with: ollama pull {model} [/green]")
    else:
        console.print("[green]✓ Ollama found![/green]")

        #check available models
        try:
            from ..ai.llm import OllamaManager
            manager = OllamaManager()

            if manager.is_running():
                models = manager.list_models()
                if models:
                    console.print(f"\n[cyan]Installed models: [/cyan]")
                    for i,m in enumerate(models,1):
                        console.print(f" {i}. {m['name']}")

                    model = input("\nModel to use [llama3.2]: ").strip() or "llama3.2"
                else:
                    console.print("\n[yellow]No models installed yet[/yellow]")
                    console.print("\nRecommended CTF models")
                    console.print(" - llama3.2 (fast, 4GB)")
                    console.print(" - codellama (code analysis, 3.8GB)")
                    console.print(" - mistral (reasoning, 8GB)")

                    model = input("\nModel to use [llama3.2]: ").strip() or "llama3.2"
                    console.print(f"\n[yellow]Pull it with: ollama pull {model}[/yellow]")
            else:
                console.print("\n[yellow]⚠️ Ollama not running. Start with: ollama serve[/yellow]")
                model = input("Model name [llama3.2]: ").strip() or "llama3.2"
        except:
            model = input("Model name [llama3.2]: ").strip() or "llama3.2"

        config.set_model_config("ollama", {
            "model": model,
            "base_url":"http://localhost:11434"
        })
        console.print("[green]✓ Ollama configured![/green]")
        

    if not config.has_models():
        console.print("\n[yellow]⚠️  No models configured! You'll need at least one to use CTF Companion.[/yellow]")
    else:
        console.print("\n[bold green]🎯 Setup complete! Launch with: ctf[/bold green]")
    
    return config