#!/bin/bash
# CTF Companion v3.0 - Installation Script

set -e

echo "🚀 CTF Companion v3.0 - MCP Edition Installer"
echo "=============================================="
echo ""

# Check if running on Linux
if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    echo "⚠️  Warning: This tool is designed for Linux (Kali)"
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Check Python version
echo "📋 Checking Python version..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found! Please install Python 3.8+"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(".".join(map(str, sys.version_info[:2])))')
echo "✓ Found Python $PYTHON_VERSION"

# Check if in project directory
if [ ! -f "requirements.txt" ]; then
    echo "❌ requirements.txt not found!"
    echo "Please run this script from the ctf-companion directory"
    exit 1
fi

# Create directory structure
echo ""
echo "📁 Creating directory structure..."
mkdir -p ctf_companion/{core,ai,ui,utils}
touch ctf_companion/__init__.py
touch ctf_companion/core/__init__.py
touch ctf_companion/ai/__init__.py
touch ctf_companion/ui/__init__.py
touch ctf_companion/utils/__init__.py
echo "✓ Structure created"

# Create virtual environment
echo ""
echo "🔧 Creating virtual environment..."
if [ -d "venv" ]; then
    echo "⚠️  venv already exists, skipping..."
else
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi

# Activate virtual environment
echo ""
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "⬆️  Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
echo "✓ Pip upgraded"

# Install dependencies
echo ""
echo "📦 Installing dependencies..."
pip install -r requirements.txt
echo "✓ Dependencies installed"

# Install package
echo ""
echo "🔨 Installing CTF Companion..."
pip install -e .
echo "✓ Package installed"

# Check installation
echo ""
echo "🧪 Testing installation..."
if python -c "import ctf_companion" 2>/dev/null; then
    echo "✓ Package imports successfully"
else
    echo "❌ Package import failed"
    exit 1
fi

# Create launcher script
echo ""
echo "🎯 Creating launcher script..."
cat > ctf-launcher.sh << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
source venv/bin/activate
python -m ctf_companion.main "$@"
EOF
chmod +x ctf-launcher.sh
echo "✓ Launcher created"

# Summary
echo ""
echo "=============================================="
echo "✅ Installation complete!"
echo "=============================================="
echo ""
echo "📝 Next steps:"
echo ""
echo "1. Activate the virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "2. Run setup to configure AI models:"
echo "   ctf setup"
echo ""
echo "3. Launch CTF Companion:"
echo "   ctf"
echo ""
echo "OR use the launcher script from any directory:"
echo "   ./ctf-launcher.sh"
echo ""
echo "📚 Quick tips:"
echo "  - Press Ctrl+S to swap AI models"
echo "  - Press y/n to approve/deny commands"
echo "  - Type /help for all commands"
echo ""
echo "🔥 Happy hacking!"