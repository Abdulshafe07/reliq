#!/bin/bash

# RELIQ Setup Script
# Autonomous AI-Driven Self-Healing CI/CD Pipeline System

echo "=================================================="
echo "🚀 RELIQ Setup - Self-Healing CI/CD Pipeline"
echo "=================================================="
echo ""

# Check Python version
echo "📌 Checking Python version..."
python3 --version
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "🔧 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate
echo ""

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip --quiet
echo "✅ pip upgraded"
echo ""

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt
echo "✅ Dependencies installed"
echo ""

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  IMPORTANT: Please edit .env and add your OPENAI_API_KEY"
    echo ""
else
    echo "✅ .env file already exists"
    echo ""
fi

# Display next steps
echo "=================================================="
echo "✅ Setup Complete!"
echo "=================================================="
echo ""
echo "📋 Next Steps:"
echo ""
echo "1. Edit .env file and add your OpenAI API key:"
echo "   OPENAI_API_KEY=your_api_key_here"
echo ""
echo "2. Activate the virtual environment:"
echo "   source venv/bin/activate"
echo ""
echo "3. List available scenarios:"
echo "   python main.py --list-scenarios"
echo ""
echo "4. Run analysis on a scenario:"
echo "   python main.py --scenario 1"
echo ""
echo "5. Run tests:"
echo "   python -m pytest tests/ -v"
echo ""
echo "=================================================="
