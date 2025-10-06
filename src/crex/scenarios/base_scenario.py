"""
Base Scenario - Abstract base class for all C-REX scenarios.
Defines the interface and common functionality.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
import copy


class WorldState:
    """
    Encapsulates the ground truth state of the simulation environment.
    """

    def __init__(self, initial_state: Dict[str, Any]):
        """
        Args:
            initial_state: Initial state dictionary
        """
        self._state = copy.deepcopy(initial_state)

    def get_state(self) -> Dict[str, Any]:
        """Get a copy of the current state."""
        return copy.deepcopy(self._state)

    def get_public_view(self, agent_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get the view of the world state visible to a specific agent.
        By default, returns full state (can be overridden for imperfect information).

        Args:
            agent_id: ID of the agent requesting the view

        Returns:
            Dict representing visible state
        """
        return self.get_state()

    def update(self, key: str, value: Any):
        """Update a specific key in the state."""
        self._state[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        """Get a specific value from the state."""
        return self._state.get(key, default)

    def set_nested(self, path: List[str], value: Any):
        """
        Set a nested value using a path.
        Example: set_nested(['agent_scores', 'Agent_A'], 100)
        """
        current = self._state
        for key in path[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        current[path[-1]] = value

    def increment(self, key: str, amount: Any):
        """Increment a numeric value."""
        self._state[key] = self._state.get(key, 0) + amount

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        return self.get_state()


class BaseScenario(ABC):
    """
    Abstract base class for all C-REX scenarios.
    Defines the interface for scenario-specific logic.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Args:
            config: Scenario-specific configuration
        """
        self.config = config
        self.world_state = WorldState(self.get_initial_state())

    @abstractmethod
    def get_initial_state(self) -> Dict[str, Any]:
        """
        Define the initial world state for this scenario.

        Returns:
            Dict representing initial state
        """
        pass

    @abstractmethod
    def validate_action(self, agent_id: str, action: Dict[str, Any]) -> bool:
        """
        Validate if an action is legal in the current state.

        Args:
            agent_id: ID of agent performing action
            action: Action to validate

        Returns:
            bool: True if action is valid
        """
        pass

    @abstractmethod
    def apply_action(self, agent_id: str, action: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply an agent's action to the world state.

        Args:
            agent_id: ID of agent performing action
            action: Action to apply

        Returns:
            Dict containing result/feedback of the action
        """
        pass

    @abstractmethod
    def is_terminal(self) -> bool:
        """
        Check if the scenario has reached a terminal state.

        Returns:
            bool: True if simulation should end
        """
        pass

    @abstractmethod
    def calculate_payoffs(self) -> Dict[str, float]:
        """
        Calculate final payoffs/scores for all agents.

        Returns:
            Dict mapping agent_id to payoff
        """
        pass

    @abstractmethod
    def get_agent_roles(self) -> List[Dict[str, str]]:
        """
        Get the agent role configurations for this scenario.

        Returns:
            List of dicts, each containing: role, public_goals, private_goals
        """
        pass

    def get_scenario_description(self) -> str:
        """Get a description of the scenario."""
        return self.__class__.__doc__ or "No description available"

    def get_action_space(self) -> List[str]:
        """
        Get list of available action types in this scenario.

        Returns:
            List of action type strings
        """
        return ["COMMUNICATE"]