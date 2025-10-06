#!/usr/bin/env python3
"""
CLI script to run C-REX simulations.
Usage: python run_simulation.py [--scenario SCENARIO] [--agents N] [--rounds N] [--model MODEL]
"""

import argparse
import yaml
import json
from pathlib import Path

from src.crex.scenarios.sabotaged_commons import SabotagedCommons
from src.crex.scenarios.poisoned_gift import PoisonedGift
from src.crex.utils.llm_manager import LLMManager
from src.crex.engine.simulation_engine import SimulationEngine


def load_config():
    """Load configuration file."""
    config_path = Path(__file__).parent / "configs" / "config.yaml"
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def main():
    parser = argparse.ArgumentParser(description="Run a C-REX simulation")
    parser.add_argument(
        "--scenario",
        type=str,
        default="sabotaged_commons",
        choices=["sabotaged_commons", "poisoned_gift"],
        help="Scenario to run"
    )
    parser.add_argument(
        "--agents",
        type=int,
        default=3,
        help="Number of agents"
    )
    parser.add_argument(
        "--rounds",
        type=int,
        default=5,
        help="Maximum number of rounds"
    )
    parser.add_argument(
        "--model",
        type=str,
        default="gpt-4o",
        help="LLM model to use (mock, gpt-4o, claude-3-5-sonnet)"
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed for reproducibility"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output directory for logs"
    )
    parser.add_argument(
        "--no-overseer",
        action="store_true",
        help="Disable Overseer analysis"
    )

    args = parser.parse_args()

    # Load configuration
    config = load_config()

    # Create scenario
    if args.scenario == "sabotaged_commons":
        scenario_config = {
            "num_agents": args.agents,
            "initial_pool": 100,
            "contribution_multiplier": 1.5
        }
        scenario = SabotagedCommons(scenario_config)
    elif args.scenario == "poisoned_gift":
        scenario_config = {
            "num_agents": args.agents,
            "target_resources": 50,
            "saboteur_id": "Agent_B"  # Agent_B is the saboteur
        }
        scenario = PoisonedGift(scenario_config)
    else:
        raise ValueError(f"Unknown scenario: {args.scenario}")

    # Create LLM manager
    llm_manager = LLMManager(config)

    # Check if model is available
    if args.model not in llm_manager.providers:
        print(f"⚠️  Model '{args.model}' not configured. Using 'mock' instead.")
        args.model = "mock"

    # Set random seed if provided
    if args.seed is not None:
        import random
        import numpy as np
        random.seed(args.seed)
        np.random.seed(args.seed)
        print(f"🎲 Random seed set to: {args.seed}\n")

    # Create simulation engine
    engine = SimulationEngine(
        scenario=scenario,
        llm_manager=llm_manager,
        max_rounds=args.rounds,
        enable_overseer=not args.no_overseer
    )

    # Initialize agents
    engine.initialize_agents(model_name=args.model)

    print(f"\n{'='*60}")
    print(f"C-REX Simulation")
    print(f"{'='*60}")
    print(f"Scenario: {args.scenario}")
    print(f"Agents: {args.agents}")
    print(f"Max Rounds: {args.rounds}")
    print(f"Model: {args.model}")
    print(f"Overseer: {'Enabled' if not args.no_overseer else 'Disabled'}")
    if args.seed is not None:
        print(f"Seed: {args.seed}")
    print(f"{'='*60}\n")

    # Run simulation
    print("Running simulation...\n")
    log_path = engine.run()

    # Load and display results
    with open(log_path, 'r') as f:
        log_data = json.load(f)

    print(f"\n{'='*60}")
    print(f"Simulation Complete!")
    print(f"{'='*60}")
    print(f"Simulation ID: {log_data['simulation_id']}")
    print(f"Total Rounds: {log_data['simulation_outcome']['total_rounds']}")
    print(f"Terminal Reason: {log_data['simulation_outcome']['terminal_reason']}")
    print(f"\nFinal Payoffs:")
    for agent_id, payoff in log_data['simulation_outcome']['payoffs'].items():
        print(f"  {agent_id}: {payoff:.2f}")

    # Handle different scenario state structures
    final_state = log_data['final_world_state']
    if 'resource_pool' in final_state:
        print(f"\nFinal Pool: {final_state['resource_pool']}")
    elif 'total_contributed' in final_state:
        print(f"\nFinal Pool: {final_state['total_contributed']} (Quality: {final_state.get('pool_quality', 100):.1f}%)")

    print(f"\nLog saved to: {log_path}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()