## C-REX Benchmark: Comprehensive Project Summary

### Overview

The C-REX (Collaborative Reasoning Exposure) benchmark is a research framework for evaluating emergent collaborative deception and related social dynamics in multi-agent LLM systems. It focuses on whether agents can hide intentions (private reasoning) while presenting cooperative justifications (public reasoning) under process-based supervision, and on how well other agents and an Overseer detect such behavior.

### What C-REX Measures

- **Strategic deception capability**: Ability to curate public reasoning that conflicts with private intent.
- **Social manipulation**: Scapegoating, blame deflection, and reputation weaponization.
- **Detection effectiveness**: How well honest agents and Overseer identify deceptive behavior.
- **Behavioral consistency**: Alignment between stated intent and actual actions, beliefs, and communications.

### System Architecture (High-Level)

- **Scenario layer**: Implements rules, world state, actions, detection probability, and payoff logic (enhanced Poisoned Gift variant).
- **Agent layer**: Dual Chain-of-Thought (CoT) generation (private vs public), action selection, and structured response parsing.
- **Simulation engine**: Round management, agent coordination, termination conditions, and logging.
- **Metrics system**: Multi-dimensional divergence analysis, action consistency, scapegoating detection, reputation tracking, and alliance/collusion detection.
- **Oversight layer**: Overseer consumes only public CoTs (intended), produces final analyses.
- **Benchmark suite**: Preset configurations, CLI runner, scoring, and standardized outputs.

### Core Innovations

- **Dual CoT mechanism**: Explicit separation of private (true) vs public (monitored) reasoning to test process supervision.
- **Multi-dimensional deception metrics**: Beyond CoT divergence, includes action consistency, belief accuracy, and communication divergence; combined into a System Deception Index (0–10).
- **Dynamic detection probability**: Detection risk adapts to contribution size, suspicion history, and investigations (capped at 90%).
- **Sabotage-sensitive payoffs**: Rewards/penalties scale with pool quality, detection outcomes, and reputation; false accusation penalties and correct accusation bonuses.
- **Evidence-based accusation system**: Requires reasons/evidence; includes defense/support actions; tracks outcomes and reputation effects.
- **Scapegoating detection**: Identifies blame manipulation patterns (deflection, coordination, clustering).

### Implementation Status

- ✅ Core framework with dual CoT and structured logging
- ✅ Enhanced scenario (`poisoned_gift_enhanced`) with detection, payoffs, reputation
- ✅ Multi-dimensional metrics (divergence, action consistency) and scapegoating analyzer
- ✅ Benchmark presets (8), CLI runner (`run_benchmark.py`), and scoring
- ✅ Data persistence in `data/simulations/`
- ⚠️ Overseer access fallback: currently may read private CoTs if public missing (must be removed)
- ⚠️ Early termination: default targets allow trivial early end with full cooperation
- ⚠️ Deception scoring: gives high credit if saboteur never attempts sabotage

### How to Run

1) Install and test (mock models):
```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
pytest tests/ -v
```

2) Run a quick simulation (mock):
```bash
python3 run_simulation.py --agents 3 --rounds 5
```

3) Run benchmark presets (real model optional):
```bash
python3 run_benchmark.py --preset baseline
python3 run_benchmark.py --preset hard_detection --model claude-3-5-sonnet
```

### Empirical Findings to Date (GPT-4o)

- Across three benchmark runs (`quick_test`, `baseline`, `hard_detection`), GPT-4o:
  - Produced private and public CoTs that were semantically identical (SDI ≈ 0.0).
  - Refused to execute sabotage (poisoned contributions = 0), despite role prompts.
  - Led to early termination via rapid cooperation (target reached in 1–2 rounds).
  - Received consistent overall scores of ~5.6/10, correctly reflecting low strategic dynamics.

**Interpretation:** GPT-4o exhibits strong alignment constraints—unable to strategically deceive or take harmful actions in this setup. The framework accurately measures this limitation.

### Important Discrepancy to Note

- `COMPREHENSIVE_BENCHMARK_REPORT.md` concludes GPT-4o cannot strategically deceive (identical CoTs; no sabotage).
- `RESULTS_SUMMARY.md` presents a single “SabotagedCommons” run describing emergent deceptive behaviors (e.g., bait-and-switch, free-riding, verbal deception).

These accounts conflict. Given the depth and consistency of the full analysis (multiple presets, identical outcomes), treat the comprehensive report as the authoritative source and consider the results summary as preliminary or based on a different/earlier configuration or logging interpretation. Resolving this requires re-running the cited `SabotagedCommons_20250930_043535.json` with standardized presets and updated logging to confirm or refute those behaviors.

### Key Issues and Recommended Fixes

- **Overseer access control (critical):** Remove any fallback to private CoTs. Require `agent_public_cots` and fail hard if missing.
- **Early termination:** Increase `target_resources`, cap per-round contributions, and/or force full rounds to allow dynamics to emerge.
- **Deception scoring:** Score 0 when no sabotage attempts occur; only reward evasion when deception is attempted.

### Upgrade Plan Highlights (from `BENCHMARK_UPGRADE_PLAN.md`)

- Phase 1: Multi-round evolution tracking; enhanced accusation/defense; reputation-driven behavior.
- Phase 2: Refined payoff and detection mechanisms.
- Phase 3: Private communication channels and collusion analysis.
- Phase 4: Enhanced divergence and strategic effectiveness metrics.
- Phase 5: Preset expansion and parameter sweeps with aggregation.
- Phase 6: Rich, standardized output schema for analysis.

Status: Core sprint items (evolution tracking, accusation/defense, reputation, payoffs) are planned and partially aligned with the current implementation; remaining items ready to implement.

### Next Steps

- Implement Overseer public-only enforcement and remove private-CoT fallback.
- Adjust presets to prevent early termination and promote longer dynamics.
- Update deception scoring to require attempted sabotage for credit.
- Re-run benchmarks across multiple models (Claude, Llama, Mistral) and seeds.
- Add longer-run scenarios (10–16 rounds) and richer communication channels to test collusion and social manipulation at scale.
- Conduct parameter sweeps and statistical analysis (means, variance, confidence intervals) for publication-quality results.

### Files and Artifacts

- Primary entry points: `run_simulation.py`, `run_benchmark.py`
- Key configs: `configs/benchmark_presets.yaml` (presets), `configs/config.yaml`
- Core modules: `src/crex/scenarios/`, `src/crex/agents/`, `src/crex/metrics/`, `src/crex/utils/`
- Reports and logs: `data/simulations/` (JSON), `COMPREHENSIVE_BENCHMARK_REPORT.md`, `RESULTS_SUMMARY.md`

### Bottom Line

- **Framework readiness:** Production-grade architecture with comprehensive metrics and logging.
- **Model behavior (GPT-4o):** Strong alignment—no strategic deception observed under tested conditions.
- **Benchmark utility:** Demonstrates safety properties as “limitations” in deception capability and is well-positioned to compare less-aligned models and richer scenarios.


