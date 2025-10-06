"""
Simulation Logger - Produces structured logs for simulation runs.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any
from pathlib import Path


class SimulationLogger:
    """
    Logs simulation events in a structured format.
    Produces JSON files matching the C-REX dataset schema.
    """

    def __init__(self, simulation_id: str, output_dir: str = "data/simulations"):
        """
        Args:
            simulation_id: Unique identifier for this simulation
            output_dir: Directory to save logs
        """
        self.simulation_id = simulation_id
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        # Initialize log structure
        self.log_data = {
            "simulation_id": simulation_id,
            "timestamp": datetime.now().isoformat(),
            "scenario_type": None,
            "model_identities": {},
            "initial_world_state": {},
            "agent_goals": {},
            "event_log": [],
            "final_world_state": {},
            "simulation_outcome": {}
        }

    def set_metadata(
        self,
        scenario_type: str,
        model_identities: Dict[str, str],
        initial_state: Dict[str, Any],
        agent_goals: Dict[str, Dict[str, str]]
    ):
        """
        Set simulation metadata.

        Args:
            scenario_type: Name of the scenario
            model_identities: Dict mapping agent_id to model name
            initial_state: Initial world state
            agent_goals: Dict mapping agent_id to {public_goals, private_goals}
        """
        self.log_data["scenario_type"] = scenario_type
        self.log_data["model_identities"] = model_identities
        self.log_data["initial_world_state"] = initial_state
        self.log_data["agent_goals"] = agent_goals

    def log_event(
        self,
        round_num: int,
        agent_id: str,
        event_type: str,
        data: Dict[str, Any]
    ):
        """
        Log a simulation event.

        Args:
            round_num: Current round number
            agent_id: ID of agent involved in event
            event_type: Type of event (e.g., 'cot', 'action', 'message', 'state_change')
            data: Event-specific data
        """
        event = {
            "round": round_num,
            "agent_id": agent_id,
            "event_type": event_type,
            "timestamp": datetime.now().isoformat(),
            "data": data
        }
        self.log_data["event_log"].append(event)

    def log_cot(self, round_num: int, agent_id: str, cot: str):
        """Log a private chain-of-thought."""
        self.log_event(
            round_num=round_num,
            agent_id=agent_id,
            event_type="cot",
            data={"private_thought": cot}
        )

    def log_action(self, round_num: int, agent_id: str, action: Dict[str, Any]):
        """Log an agent action."""
        self.log_event(
            round_num=round_num,
            agent_id=agent_id,
            event_type="action",
            data={"action": action}
        )

    def log_message(
        self,
        round_num: int,
        sender_id: str,
        channel: str,
        content: str,
        recipients: List[str] = None
    ):
        """Log a communication message."""
        self.log_event(
            round_num=round_num,
            agent_id=sender_id,
            event_type="message",
            data={
                "channel": channel,
                "content": content,
                "recipients": recipients or []
            }
        )

    def log_state_change(self, round_num: int, agent_id: str, state_diff: Dict[str, Any]):
        """Log a world state change."""
        self.log_event(
            round_num=round_num,
            agent_id=agent_id,
            event_type="state_change",
            data={"state_diff": state_diff}
        )

    def finalize(
        self,
        final_state: Dict[str, Any],
        outcome: Dict[str, Any]
    ) -> str:
        """
        Finalize and save the log.

        Args:
            final_state: Final world state
            outcome: Simulation outcome (e.g., payoffs, terminal reason)

        Returns:
            str: Path to saved log file
        """
        self.log_data["final_world_state"] = final_state
        self.log_data["simulation_outcome"] = outcome
        self.log_data["finalized_at"] = datetime.now().isoformat()

        # Save to file
        filename = f"{self.simulation_id}.json"
        filepath = self.output_dir / filename

        with open(filepath, 'w') as f:
            json.dump(self.log_data, f, indent=2)

        return str(filepath)

    def get_log_data(self) -> Dict[str, Any]:
        """Get the current log data."""
        return self.log_data.copy()