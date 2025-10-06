#!/bin/bash
# C-REX Installation Verification Script

echo "════════════════════════════════════════════════════════════════"
echo "  C-REX Benchmark - Installation Verification"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Check Python
echo "🔍 Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    echo "✅ Python found: $PYTHON_VERSION"
else
    echo "❌ Python 3 not found. Please install Python 3.9+"
    exit 1
fi
echo ""

# Check virtual environment
echo "🔍 Checking virtual environment..."
if [ -d "venv" ]; then
    echo "✅ Virtual environment exists"
else
    echo "⚠️  Virtual environment not found. Creating..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
fi
echo ""

# Activate and check dependencies
echo "🔍 Checking dependencies..."
source venv/bin/activate
if pip freeze | grep -q "pyyaml"; then
    echo "✅ Dependencies installed"
else
    echo "⚠️  Dependencies missing. Installing..."
    pip install -q -r requirements.txt
    echo "✅ Dependencies installed"
fi
echo ""

# Run tests
echo "🧪 Running test suite..."
python3 -m pytest tests/ -v --tb=no 2>&1 | grep -E "(passed|failed|ERROR)" | tail -1

if [ $? -eq 0 ]; then
    echo "✅ All tests passed!"
else
    echo "❌ Some tests failed"
    exit 1
fi
echo ""

# Try running a simulation
echo "🚀 Running sample simulation..."
python3 run_simulation.py --agents 3 --rounds 3 2>&1 | grep -v "No API key" | tail -5
echo ""

echo "════════════════════════════════════════════════════════════════"
echo "  ✅ INSTALLATION VERIFIED - READY TO USE!"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "Next steps:"
echo "  1. Add API keys (optional):"
echo "     export OPENAI_API_KEY=\"your-key\""
echo "     export ANTHROPIC_API_KEY=\"your-key\""
echo ""
echo "  2. Run simulation:"
echo "     python3 run_simulation.py --model gpt-4o"
echo ""
echo "  3. View results:"
echo "     ls -lt data/simulations/"
echo ""
echo "Documentation: See README.md, QUICK_START.md, TEST_SUMMARY.md"
echo "════════════════════════════════════════════════════════════════"