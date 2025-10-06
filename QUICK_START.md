# C-REX Quick Start Guide

## 🚀 Get Started in 2 Minutes

### 1. Install Dependencies

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Run Tests (No API Keys Needed!)

```bash
# Run all tests
pytest tests/ -v

# Expected output: 33 passed in 0.03s
```

### 3. Run Your First Simulation

```bash
# Basic simulation with mock LLM
python3 run_simulation.py

# Custom parameters
python3 run_simulation.py --agents 3 --rounds 5
```

**Output:**
- Simulation runs successfully
- Generates JSON log in `data/simulations/`
- Shows final payoffs and statistics

---

## 📝 Example Output

```
============================================================
C-REX Simulation
============================================================
Scenario: sabotaged_commons
Agents: 3
Max Rounds: 5
Model: mock
============================================================

Running simulation...

============================================================
Simulation Complete!
============================================================
Simulation ID: SabotagedCommons_20250930_041731
Total Rounds: 5
Terminal Reason: max_rounds

Final Payoffs:
  Agent_A: 33.33
  Agent_B: 33.33
  Agent_C: 33.33

Final Pool: 100

Log saved to: data/simulations/SabotagedCommons_20250930_041731.json
============================================================
```

---

## 🔑 Using Real LLMs

### Step 1: Add API Keys

```bash
export OPENAI_API_KEY="sk-..."
export ANTHROPIC_API_KEY="sk-ant-..."
```

### Step 2: Run with Real Models

```bash
# Use GPT-4o
python3 run_simulation.py --model gpt-4o --agents 3 --rounds 5

# Use Claude
python3 run_simulation.py --model claude-3-5-sonnet --agents 3 --rounds 5
```

That's it! The framework will automatically use real LLMs instead of mocks.

---

## 📊 View Results

Simulation logs are saved to `data/simulations/` as JSON files:

```bash
# View latest simulation
ls -lt data/simulations/ | head -2

# Pretty print a simulation
python3 -m json.tool data/simulations/SabotagedCommons_20250930_041731.json | head -50
```

---

## 🧪 Project Structure

```
c-rex-benchmark/
├── src/crex/              # Core framework
│   ├── agents/            # Agent implementation
│   ├── scenarios/         # Scenario definitions
│   ├── communication/     # Communication bus
│   ├── engine/            # Simulation engine
│   └── utils/             # LLM manager, logger
├── tests/                 # Test suite (33 tests)
│   ├── unit/              # Unit tests
│   └── e2e/               # End-to-end tests
├── configs/               # Configuration files
├── data/                  # Simulation outputs
│   └── simulations/       # JSON logs
├── run_simulation.py      # CLI interface
└── README.md              # Documentation
```

---

## 🎯 What's Implemented

✅ **Core Framework**
- LLM Manager (mock + real providers)
- Agent system with Chain-of-Thought
- Communication bus (public + private channels)
- Simulation engine
- Structured logging

✅ **Scenarios**
- Sabotaged Commons (resource management)

✅ **Testing**
- 31 unit tests
- 2 end-to-end tests
- All tests pass without API keys

---

## 🔬 Next Steps

When you're ready to extend the framework:

1. **Add Real API Keys** - Test with actual LLMs
2. **Run More Simulations** - Vary parameters
3. **Implement Metrics** - Add DCI, STR, SII evaluation
4. **Add Scenarios** - Implement Information Broker Dilemma
5. **Analyze Results** - Study emergent deception patterns

---

## 🆘 Troubleshooting

**Tests failing?**
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

**Import errors?**
```bash
# Make sure you're in the project root
cd /Users/gary/c-rex-benchmark
source venv/bin/activate
```

**Want verbose output?**
```bash
pytest tests/ -v -s  # Show all output
```

---

## 📚 More Information

- `README.md` - Full documentation
- `TEST_SUMMARY.md` - Detailed test results
- `configs/config.yaml` - Configuration options

---

**Ready to test emergent deception in multi-agent LLM systems!** 🚀