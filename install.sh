#!/bin/bash
# Installation script for iv-cvgen

echo "🚀 Installing iv-cvgen..."
echo "=" | tr '=' '=' | head -c 50
echo ""

# Check Python version
python_version=$(python --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Install the package
echo ""
echo "📦 Installing package..."
pip install -e .

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Installation completed successfully!"
    echo ""
    echo "You can now use 'iv-cvgen' from anywhere:"
    echo "  iv-cvgen --help"
    echo "  iv-cvgen generate-resume --llm-provider cursor"
    echo "  iv-cvgen viewer"
    echo ""
else
    echo ""
    echo "❌ Installation failed. Please check the error messages above."
    exit 1
fi
