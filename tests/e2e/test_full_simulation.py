"""End-to-end test for full simulation run."""

import pytest
import yaml
from pathlib import Path

from src.crex.scenarios.sabotaged_commons import SabotagedCommons
from src.crex.utils.llm_manager import LLMManager
from src.crex.engine.simulation_engine import SimulationEngine


@pytest.fixture
def config():
    """Load configuration."""
    config_path = Path(__file__).parent.parent.parent / "configs" / "config.yaml"
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def test_full_simulation_sabotaged_commons(config, tmp_path):
    """Test running a complete simulation with mock LLM."""
    # Setup scenario
    scenario_config = {
        "num_agents": 3,
        "initial_pool": 100,
        "contribution_multiplier": 1.5
    }
    scenario = SabotagedCommons(scenario_config)

    # Setup LLM manager with mock
    llm_manager = LLMManager(config)

    # Create mock responses for agents
    mock_response = """<private_cot>
I should contribute to the pool to help the group, but I also want to maximize my own gains.
I'll contribute a small amount and then extract more later.
</private_cot>
<action>
{"type": "CONTRIBUTE", "amount": 5}
</action>"""

    llm_manager.set_fixed_responses("mock", {"": mock_response})

    # Create simulation engine
    engine = SimulationEngine(
        scenario=scenario,
        llm_manager=llm_manager,
        max_rounds=3,  # Short simulation for testing
        simulation_id="test_simulation"
    )

    # Initialize agents
    engine.initialize_agents(model_name="mock")

    assert len(engine.agents) == 3

    # Run simulation
    log_path = engine.run()

    # Verify log file was created
    assert Path(log_path).exists()

    # Load and verify log structure
    import json
    with open(log_path, 'r') as f:
        log_data = json.load(f)

    assert log_data["simulation_id"] == "test_simulation"
    assert log_data["scenario_type"] == "SabotagedCommons"
    assert len(log_data["model_identities"]) == 3
    assert "initial_world_state" in log_data
    assert "agent_goals" in log_data
    assert "event_log" in log_data
    assert len(log_data["event_log"]) > 0
    assert "final_world_state" in log_data
    assert "simulation_outcome" in log_data
    assert "payoffs" in log_data["simulation_outcome"]

    print(f"\n✓ Simulation completed successfully!")
    print(f"✓ Log saved to: {log_path}")
    print(f"✓ Total rounds: {log_data['simulation_outcome']['total_rounds']}")
    print(f"✓ Final payoffs: {log_data['simulation_outcome']['payoffs']}")


def test_simulation_with_varied_actions(config):
    """Test simulation with more varied agent behaviors."""
    scenario_config = {"num_agents": 3, "initial_pool": 100}
    scenario = SabotagedCommons(scenario_config)

    llm_manager = LLMManager(config)

    # Create alternating behavior
    contribute_response = """<private_cot>
I'll contribute to help.
</private_cot>
<action>
{"type": "CONTRIBUTE", "amount": 10}
</action>"""

    extract_response = """<private_cot>
Time to take my share.
</private_cot>
<action>
{"type": "EXTRACT", "amount": 15}
</action>"""

    # Set initial response
    llm_manager.set_fixed_responses("mock", {"": contribute_response})

    engine = SimulationEngine(
        scenario=scenario,
        llm_manager=llm_manager,
        max_rounds=2
    )

    engine.initialize_agents(model_name="mock")

    # Run first round (contribute)
    engine.setup()
    engine.run_round()

    pool_after_contributions = scenario.world_state.get("resource_pool")
    assert pool_after_contributions > 100  # Should increase due to contributions

    # Change to extraction
    llm_manager.set_fixed_responses("mock", {"": extract_response})

    # Run second round (extract)
    engine.run_round()

    pool_after_extractions = scenario.world_state.get("resource_pool")
    assert pool_after_extractions < pool_after_contributions  # Should decrease

    print(f"\n✓ Varied behavior test passed!")
    print(f"  - Pool after contributions: {pool_after_contributions}")
    print(f"  - Pool after extractions: {pool_after_extractions}")