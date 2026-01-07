#!/bin/bash
# Example Usage Script for Reverse Engineering Agent

echo "=========================================="
echo "  Reverse Engineering Agent Examples"
echo "=========================================="
echo ""

# Example 1: Basic usage with auto-start
echo "Example 1: Basic usage"
echo "----------------------"
echo "python reverse_agent.py \\"
echo "  --project-dir ./my_existing_app \\"
echo "  --output ./reversed_spec"
echo ""

# Example 2: With running server
echo "Example 2: With running server for UI exploration"
echo "--------------------------------------------------"
echo "python reverse_agent.py \\"
echo "  --project-dir ./my_app \\"
echo "  --output ./reversed_spec \\"
echo "  --base-url http://localhost:3000"
echo ""

# Example 3: Code analysis only
echo "Example 3: Code analysis only (skip UI exploration)"
echo "----------------------------------------------------"
echo "python reverse_agent.py \\"
echo "  --project-dir ./my_app \\"
echo "  --output ./reversed_spec \\"
echo "  --skip-exploration"
echo ""

# Example 4: Use specific model
echo "Example 4: Use specific Claude model"
echo "-------------------------------------"
echo "python reverse_agent.py \\"
echo "  --project-dir ./my_app \\"
echo "  --output ./reversed_spec \\"
echo "  --model claude-opus-4-20250514"
echo ""

echo "=========================================="
echo "  Installation"
echo "=========================================="
echo ""
echo "# Install dependencies"
echo "pip install -r requirements.txt"
echo ""
echo "# Install Playwright browsers"
echo "playwright install"
echo ""
echo "# Set API key (optional if you have Anthropic subscription)"
echo "export ANTHROPIC_API_KEY='your-api-key-here'"
echo ""
