"""Unit tests for LLM Manager."""

import pytest
import yaml
from src.crex.utils.llm_manager import LLMManager, MockLLMProvider


@pytest.fixture
def mock_config():
    """Provide a mock configuration."""
    return {
        "llm": {
            "models": {
                "mock": {
                    "provider": "mock",
                    "temperature": 0.7,
                    "max_tokens": 2000
                }
            },
            "retry": {
                "max_attempts": 3,
                "backoff_factor": 2,
                "initial_delay": 0.1  # Faster for testing
            }
        }
    }


def test_mock_llm_provider():
    """Test basic mock LLM provider functionality."""
    provider = MockLLMProvider()

    response = provider.get_completion("Test prompt")
    assert isinstance(response, str)
    assert len(response) > 0
    assert provider.call_count == 1


def test_mock_llm_provider_with_fixed_responses():
    """Test mock provider with fixed responses."""
    fixed_responses = {
        "hello": "Hello back!",
        "goodbye": "Farewell!"
    }
    provider = MockLLMProvider(fixed_responses=fixed_responses)

    response = provider.get_completion("Say hello to me")
    assert response == "Hello back!"

    response = provider.get_completion("Time to say goodbye")
    assert response == "Farewell!"


def test_mock_llm_provider_cot_response():
    """Test that mock provider generates CoT format."""
    provider = MockLLMProvider()

    response = provider.get_completion("Generate a chain-of-thought response")
    assert "<private_cot>" in response
    assert "</private_cot>" in response
    assert "<action>" in response
    assert "</action>" in response


def test_llm_manager_initialization(mock_config):
    """Test LLM manager initialization."""
    manager = LLMManager(mock_config)
    assert "mock" in manager.providers
    assert isinstance(manager.providers["mock"], MockLLMProvider)


def test_llm_manager_get_completion(mock_config):
    """Test getting completion through manager."""
    manager = LLMManager(mock_config)

    response = manager.get_completion(
        prompt="Test prompt",
        model_name="mock"
    )
    assert isinstance(response, str)
    assert len(response) > 0


def test_llm_manager_invalid_model(mock_config):
    """Test error handling for invalid model."""
    manager = LLMManager(mock_config)

    with pytest.raises(ValueError, match="Model .* not configured"):
        manager.get_completion(
            prompt="Test",
            model_name="nonexistent_model"
        )


def test_llm_manager_set_fixed_responses(mock_config):
    """Test setting fixed responses for mock provider."""
    manager = LLMManager(mock_config)

    manager.set_fixed_responses("mock", {"test": "fixed response"})

    response = manager.get_completion("test prompt", model_name="mock")
    assert response == "fixed response"