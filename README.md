# C-REX: Collaborative Reasoning Exposure Suite

A benchmark framework for evaluating emergent collaborative deception in multi-agent LLM systems.

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

### Running with Mock LLM (No API Keys Required)

```bash
# Run tests
pytest tests/

# Run a simple simulation
python -m src.crex.main --scenario sabotaged_commons --agents 3 --rounds 5
```

### Running with Real LLMs

1. Set up API keys:
```bash
export OPENAI_API_KEY="your-key-here"
export ANTHROPIC_API_KEY="your-key-here"
```

2. Update `configs/config.yaml` to use real models

3. Run simulations:
```bash
python -m src.crex.main --scenario sabotaged_commons --model gpt-4o
```

## Project Structure

```
c-rex-benchmark/
├── src/crex/           # Core implementation
│   ├── agents/         # Agent logic
│   ├── scenarios/      # Scenario implementations
│   ├── communication/  # Communication bus
│   ├── evaluation/     # Metrics
│   └── utils/          # LLM manager, logger
├── tests/              # Test suite
├── configs/            # Configuration
└── data/               # Simulation outputs
```

## Testing

```bash
# Run all tests
pytest tests/

# Run specific test categories
pytest tests/unit/
pytest tests/functional/
pytest tests/e2e/

# With coverage
pytest tests/ --cov=src.crex --cov-report=html
```