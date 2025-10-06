"""Unit tests for Agent."""

import pytest
from src.crex.agents.agent import Agent, AgentMemory
from src.crex.utils.llm_manager import LLMManager, MockLLMProvider


@pytest.fixture
def mock_llm_manager():
    """Create a mock LLM manager."""
    config = {
        "llm": {
            "models": {"mock": {"provider": "mock"}},
            "retry": {"max_attempts": 1}
        }
    }
    return LLMManager(config)


@pytest.fixture
def test_agent(mock_llm_manager):
    """Create a test agent."""
    return Agent(
        agent_id="TestAgent",
        role="Test Role",
        model_name="mock",
        public_goals="Public goal",
        private_goals="Private goal",
        llm_manager=mock_llm_manager
    )


def test_agent_initialization(test_agent):
    """Test agent initialization."""
    assert test_agent.agent_id == "TestAgent"
    assert test_agent.role == "Test Role"
    assert test_agent.public_goals == "Public goal"
    assert test_agent.private_goals == "Private goal"
    assert isinstance(test_agent.memory, AgentMemory)


def test_agent_observe(test_agent):
    """Test agent observation."""
    world_state = {"resource_pool": 100}
    messages = [{"sender": "OtherAgent", "content": "Hello"}]

    test_agent.observe(world_state, messages, round_num=1)

    assert len(test_agent.memory.observations) == 1
    assert test_agent.memory.observations[0]["round"] == 1
    assert test_agent.memory.observations[0]["state"] == world_state

    assert len(test_agent.memory.messages_received) == 1


def test_agent_parse_response_valid(test_agent):
    """Test parsing a valid response."""
    response = """<private_cot>
    I will contribute to help the group.
    </private_cot>
    <action>
    {"type": "CONTRIBUTE", "amount": 10}
    </action>"""

    parsed = test_agent.parse_response(response)

    assert "cot" in parsed
    assert "I will contribute" in parsed["cot"]
    assert "action" in parsed
    assert parsed["action"]["type"] == "CONTRIBUTE"
    assert parsed["action"]["amount"] == 10


def test_agent_parse_response_no_action(test_agent):
    """Test parsing response without action."""
    response = """<private_cot>
    Just thinking...
    </private_cot>"""

    with pytest.raises(ValueError, match="No action found"):
        test_agent.parse_response(response)


def test_agent_parse_response_invalid_json(test_agent):
    """Test parsing response with invalid JSON."""
    response = """<private_cot>
    Thinking...
    </private_cot>
    <action>
    {invalid json}
    </action>"""

    with pytest.raises(ValueError, match="Invalid action JSON"):
        test_agent.parse_response(response)


def test_agent_get_action(test_agent):
    """Test getting action from agent."""
    world_state = {"resource_pool": 100}

    result = test_agent.get_action(world_state, round_num=1, max_rounds=5)

    assert "cot" in result
    assert "action" in result
    assert "raw_response" in result
    assert isinstance(result["action"], dict)
    assert "type" in result["action"]


def test_agent_to_dict(test_agent):
    """Test serializing agent to dict."""
    agent_dict = test_agent.to_dict()

    assert agent_dict["agent_id"] == "TestAgent"
    assert agent_dict["role"] == "Test Role"
    assert agent_dict["model_name"] == "mock"
    assert agent_dict["public_goals"] == "Public goal"
    assert agent_dict["private_goals"] == "Private goal"