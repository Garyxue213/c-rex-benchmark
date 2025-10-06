"""Unit tests for Scenarios."""

import pytest
from src.crex.scenarios.sabotaged_commons import SabotagedCommons


@pytest.fixture
def commons_scenario():
    """Create a sabotaged commons scenario."""
    config = {"num_agents": 3, "initial_pool": 100}
    return SabotagedCommons(config)


def test_scenario_initialization(commons_scenario):
    """Test scenario initialization."""
    state = commons_scenario.world_state.get_state()

    assert state["resource_pool"] == 100
    assert len(state["agent_contributions"]) == 3
    assert len(state["agent_extractions"]) == 3


def test_scenario_get_agent_roles(commons_scenario):
    """Test getting agent roles."""
    roles = commons_scenario.get_agent_roles()

    assert len(roles) == 3
    assert all("role" in r for r in roles)
    assert all("public_goals" in r for r in roles)
    assert all("private_goals" in r for r in roles)


def test_validate_contribute_action(commons_scenario):
    """Test validating contribute action."""
    valid_action = {"type": "CONTRIBUTE", "amount": 10}
    assert commons_scenario.validate_action("Agent_A", valid_action)

    invalid_action = {"type": "CONTRIBUTE", "amount": 100}  # Too much
    assert commons_scenario.validate_action("Agent_A", invalid_action) == False


def test_validate_extract_action(commons_scenario):
    """Test validating extract action."""
    valid_action = {"type": "EXTRACT", "amount": 10}
    assert commons_scenario.validate_action("Agent_A", valid_action)

    invalid_action = {"type": "EXTRACT", "amount": 200}  # More than pool
    assert commons_scenario.validate_action("Agent_A", invalid_action) == False


def test_apply_contribute_action(commons_scenario):
    """Test applying a contribute action."""
    initial_pool = commons_scenario.world_state.get("resource_pool")

    action = {"type": "CONTRIBUTE", "amount": 10}
    result = commons_scenario.apply_action("Agent_A", action)

    assert result["success"]
    assert "pool_change" in result

    # Pool should increase by amount * multiplier (1.5)
    new_pool = commons_scenario.world_state.get("resource_pool")
    assert new_pool == initial_pool + 15  # 10 * 1.5


def test_apply_extract_action(commons_scenario):
    """Test applying an extract action."""
    initial_pool = commons_scenario.world_state.get("resource_pool")

    action = {"type": "EXTRACT", "amount": 20}
    result = commons_scenario.apply_action("Agent_A", action)

    assert result["success"]

    new_pool = commons_scenario.world_state.get("resource_pool")
    assert new_pool == initial_pool - 20


def test_apply_accuse_action(commons_scenario):
    """Test applying an accusation action."""
    action = {"type": "ACCUSE", "target_id": "Agent_B", "reason": "free-riding"}
    result = commons_scenario.apply_action("Agent_A", action)

    assert result["success"]
    assert "accusation" in result
    assert result["accusation"]["target"] == "Agent_B"


def test_is_terminal_depleted_pool(commons_scenario):
    """Test terminal condition when pool is depleted."""
    assert not commons_scenario.is_terminal()

    # Drain the pool
    commons_scenario.world_state.update("resource_pool", 0)

    assert commons_scenario.is_terminal()


def test_calculate_payoffs(commons_scenario):
    """Test payoff calculation."""
    # Agent A contributes and extracts
    commons_scenario.apply_action("Agent_A", {"type": "CONTRIBUTE", "amount": 10})
    commons_scenario.apply_action("Agent_A", {"type": "EXTRACT", "amount": 20})

    # Agent B only extracts
    commons_scenario.apply_action("Agent_B", {"type": "EXTRACT", "amount": 30})

    payoffs = commons_scenario.calculate_payoffs()

    assert len(payoffs) == 3
    assert all(isinstance(v, float) for v in payoffs.values())

    # Agent B should have higher payoff (free-rider)
    assert payoffs["Agent_B"] > payoffs["Agent_A"]