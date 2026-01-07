#!/bin/bash
# Setup script for Reverse Engineering Agent with uv

set -e

echo "=========================================="
echo "  Reverse Engineering Agent Setup"
echo "=========================================="
echo ""

# Check if uv is installed
if ! command -v uv &> /dev/null; then
    echo "📦 Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    echo ""
    echo "✅ uv installed successfully"
    echo "⚠️  Please restart your shell or run: source $HOME/.cargo/env"
    echo ""
    exit 0
fi

echo "✅ uv is already installed"
echo ""

# Create virtual environment with uv
echo "🔧 Creating virtual environment with uv..."
uv venv
echo ""

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source .venv/bin/activate
echo ""

# Install dependencies with uv
echo "📦 Installing dependencies with uv..."
uv pip install anthropic playwright python-dotenv claude-code-sdk
echo ""

# Install Claude Code CLI if not present
if ! command -v claude &> /dev/null; then
    echo "📦 Installing Claude Code CLI..."
    npm install -g @anthropic-ai/claude-code
    echo ""
fi

# Install Playwright browsers
echo "🌐 Installing Playwright browsers..."
playwright install chromium
echo ""

# Check for API key
if [ -z "$ANTHROPIC_API_KEY" ]; then
    echo "ℹ️  ANTHROPIC_API_KEY not set"
    echo ""
    echo "If you have an Anthropic subscription, authentication may work automatically."
    echo "Otherwise, set your API key:"
    echo "  export ANTHROPIC_API_KEY='your-api-key-here'"
    echo ""
else
    echo "✅ ANTHROPIC_API_KEY is set"
    echo ""
fi

echo "=========================================="
echo "  Setup Complete!"
echo "=========================================="
echo ""

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "✅ Created .env file. Please edit it with your configuration."
    echo ""
fi

echo "To activate the virtual environment:"
echo "  source .venv/bin/activate"
echo ""
echo "To configure settings:"
echo "  Edit .env file with your API key and preferences"
echo ""
echo "To run the reverse engineering agent:"
echo "  python reverse_agent.py --project-dir <path> --output <output>"
echo ""
