#!/bin/bash

# Deployment script for MCP Client Tool to dev environment
# This script installs the tool and its dependencies for development

set -e  # Exit on error

echo "🚀 Deploying MCP Client Tool to Dev Environment"
echo "================================================"

# Check Python version
echo "📋 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Check if we're in the right directory
if [ ! -f "pyproject.toml" ]; then
    echo "❌ Error: pyproject.toml not found. Please run this script from the project root."
    exit 1
fi

# Install uv if not already installed
if ! command -v uv &> /dev/null; then
    echo "📦 Installing uv..."
    pip install uv
    echo "✓ uv installed"
else
    echo "✓ uv already installed"
fi

# Install dependencies using crewai
echo "📦 Installing dependencies..."
if command -v crewai &> /dev/null; then
    crewai install
    echo "✓ Dependencies installed via crewai"
else
    echo "⚠️  crewai CLI not found, installing dependencies via pip..."
    pip install -r requirements.txt
    echo "✓ Dependencies installed via pip"
fi

# Install the package in editable mode
echo "📦 Installing mcp_client_tool in editable mode..."
pip install -e .
echo "✓ mcp_client_tool installed"

# Verify installation
echo "🔍 Verifying installation..."
python3 -c "from mcp_client_tool import McpClientTool, McpClientToolSimple; print('✓ Import successful')"

# Summary
echo ""
echo "✅ Deployment Complete!"
echo "================================================"
echo ""
echo "You can now use the MCP Client Tool in your CrewAI projects:"
echo ""
echo "  from mcp_client_tool import McpClientTool"
echo ""
echo "See examples/ directory for usage examples."
echo ""
echo "To run an example:"
echo "  python examples/basic_example.py"
echo ""


