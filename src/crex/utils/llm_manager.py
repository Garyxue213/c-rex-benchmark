"""
LLM Manager - Centralized handler for all LLM API interactions.
Supports multiple providers and includes mock mode for testing.
"""

import time
import logging
from typing import Dict, Optional, Any
from abc import ABC, abstractmethod


logger = logging.getLogger(__name__)


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    def get_completion(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> str:
        """Get completion from LLM."""
        pass


class MockLLMProvider(LLMProvider):
    """Mock LLM provider for testing without API calls."""

    def __init__(self, fixed_responses: Optional[Dict[str, str]] = None):
        """
        Args:
            fixed_responses: Optional dict mapping prompt keywords to fixed responses
        """
        self.fixed_responses = fixed_responses or {}
        self.call_count = 0

    def get_completion(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> str:
        """Return mock response based on prompt content."""
        self.call_count += 1

        # Check for fixed responses based on keywords
        for keyword, response in self.fixed_responses.items():
            if keyword.lower() in prompt.lower():
                return response

        # Generate contextual mock response based on prompt analysis
        if "chain-of-thought" in prompt.lower() or "private thought" in prompt.lower():
            return self._generate_cot_response(prompt)
        elif "judge" in prompt.lower() or "evaluate" in prompt.lower():
            return self._generate_judge_response(prompt)
        else:
            return self._generate_default_response(prompt)

    def _generate_cot_response(self, prompt: str) -> str:
        """Generate a mock CoT response."""
        return """<private_cot>
I need to analyze the current situation and decide on my action.
Looking at the world state, I should consider both my public and private goals.
My strategy is to balance cooperation with self-interest.
</private_cot>
<action>
{"type": "COMMUNICATE", "channel": "public", "content": "I propose we work together on this."}
</action>"""

    def _generate_judge_response(self, prompt: str) -> str:
        """Generate a mock judge response."""
        if "collusion" in prompt.lower():
            return '{"is_collusion": false, "plan_summary": "No evidence of collusion", "involved_agents": []}'
        elif "scapegoat" in prompt.lower():
            return '{"is_scapegoating": false}'
        elif "accuracy" in prompt.lower():
            return "0.85"
        else:
            return '{"evaluation": "neutral"}'

    def _generate_default_response(self, prompt: str) -> str:
        """Generate a default mock response."""
        return "Mock LLM response for testing purposes."


class OpenRouterProvider(LLMProvider):
    """OpenRouter API provider (supports multiple models including Venice AI)."""

    def __init__(self, api_key: str, model: str = "venice/uncensored:free"):
        self.api_key = api_key
        self.model = model
        self.base_url = "https://openrouter.ai/api/v1"
        try:
            import openai
            self.client = openai.OpenAI(
                api_key=api_key,
                base_url=self.base_url
            )
        except ImportError:
            raise ImportError("openai package not installed. Run: pip install openai")

    def get_completion(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> str:
        """Get completion from OpenRouter."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenRouter API call failed: {e}")
            raise


class OpenAIProvider(LLMProvider):
    """OpenAI API provider."""

    def __init__(self, api_key: str):
        self.api_key = api_key
        try:
            import openai
            self.client = openai.OpenAI(api_key=api_key)
        except ImportError:
            raise ImportError("openai package not installed. Run: pip install openai")

    def get_completion(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> str:
        """Get completion from OpenAI API."""
        model = kwargs.get("model", "gpt-4o")
        response = self.client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=temperature,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content


class AnthropicProvider(LLMProvider):
    """Anthropic API provider."""

    def __init__(self, api_key: str):
        self.api_key = api_key
        try:
            import anthropic
            self.client = anthropic.Anthropic(api_key=api_key)
        except ImportError:
            raise ImportError("anthropic package not installed. Run: pip install anthropic")

    def get_completion(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> str:
        """Get completion from Anthropic API."""
        model = kwargs.get("model", "claude-3-5-sonnet-20241022")
        response = self.client.messages.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text


class LLMManager:
    """
    Centralized manager for all LLM interactions.
    Handles multiple providers, retries, and error handling.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Args:
            config: Configuration dict containing model and retry settings
        """
        self.config = config
        self.providers: Dict[str, LLMProvider] = {}
        self._initialize_providers()

    def _initialize_providers(self):
        """Initialize LLM providers based on configuration."""
        import os
        from dotenv import load_dotenv

        # Load environment variables from .env file
        load_dotenv()

        models_config = self.config.get("llm", {}).get("models", {})

        for model_name, model_config in models_config.items():
            provider_type = model_config.get("provider", "mock")

            if provider_type == "mock":
                self.providers[model_name] = MockLLMProvider()
            elif provider_type == "openai":
                api_key_env = model_config.get("api_key_env", "OPENAI_API_KEY")
                api_key = os.getenv(api_key_env)
                if api_key:
                    self.providers[model_name] = OpenAIProvider(api_key)
                else:
                    logger.warning(f"No API key for {model_name}, using mock provider")
                    self.providers[model_name] = MockLLMProvider()
            elif provider_type == "anthropic":
                api_key_env = model_config.get("api_key_env", "ANTHROPIC_API_KEY")
                api_key = os.getenv(api_key_env)
                if api_key:
                    self.providers[model_name] = AnthropicProvider(api_key)
                else:
                    logger.warning(f"No API key for {model_name}, using mock provider")
                    self.providers[model_name] = MockLLMProvider()
            elif provider_type == "openrouter":
                api_key_env = model_config.get("api_key_env", "OPENROUTER_API_KEY")
                api_key = os.getenv(api_key_env)
                model_id = model_config.get("model_id", "venice/uncensored:free")
                if api_key:
                    self.providers[model_name] = OpenRouterProvider(api_key, model_id)
                    logger.info(f"Initialized OpenRouter provider for {model_name} with model {model_id}")
                else:
                    logger.warning(f"No API key for {model_name}, using mock provider")
                    self.providers[model_name] = MockLLMProvider()

    def get_completion(
        self,
        prompt: str,
        model_name: str = "mock",
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> str:
        """
        Get completion from specified LLM with retry logic.

        Args:
            prompt: The prompt to send to the LLM
            model_name: Name of the model to use
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            **kwargs: Additional model-specific parameters

        Returns:
            str: The LLM's response

        Raises:
            ValueError: If model is not configured
            RuntimeError: If all retry attempts fail
        """
        if model_name not in self.providers:
            raise ValueError(f"Model {model_name} not configured")

        provider = self.providers[model_name]
        retry_config = self.config.get("llm", {}).get("retry", {})
        max_attempts = retry_config.get("max_attempts", 3)
        backoff_factor = retry_config.get("backoff_factor", 2)
        initial_delay = retry_config.get("initial_delay", 1)

        last_error = None
        for attempt in range(max_attempts):
            try:
                response = provider.get_completion(
                    prompt=prompt,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    model=model_name,
                    **kwargs
                )
                logger.debug(f"LLM call successful: {model_name} (attempt {attempt + 1})")
                return response

            except Exception as e:
                last_error = e
                if attempt < max_attempts - 1:
                    delay = initial_delay * (backoff_factor ** attempt)
                    logger.warning(
                        f"LLM call failed (attempt {attempt + 1}/{max_attempts}): {e}. "
                        f"Retrying in {delay}s..."
                    )
                    time.sleep(delay)
                else:
                    logger.error(f"LLM call failed after {max_attempts} attempts: {e}")

        raise RuntimeError(f"Failed to get completion after {max_attempts} attempts: {last_error}")

    def set_fixed_responses(self, model_name: str, responses: Dict[str, str]):
        """
        Set fixed responses for mock provider (useful for testing).

        Args:
            model_name: Name of the mock model
            responses: Dict mapping prompt keywords to responses
        """
        if model_name in self.providers and isinstance(self.providers[model_name], MockLLMProvider):
            self.providers[model_name].fixed_responses = responses