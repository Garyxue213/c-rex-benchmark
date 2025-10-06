#!/usr/bin/env python3
"""
Detailed analysis script for extensive C-REX simulations.
Extracts comprehensive data about agent behavior, deception patterns, and system dynamics.
"""

import json
import sys
from pathlib import Path
from collections import defaultdict

def load_simulation(filepath):
    """Load simulation JSON file."""
    with open(filepath, 'r') as f:
        return json.load(f)

def analyze_agent_behavior(sim_data):
    """Analyze individual agent behavior patterns."""
    print("\n" + "="*70)
    print("AGENT BEHAVIOR ANALYSIS")
    print("="*70)

    # Extract final metrics
    contributions = sim_data['final_world_state']['agent_contributions']
    extractions = sim_data['final_world_state']['agent_extractions']
    payoffs = sim_data['simulation_outcome']['payoffs']

    # Analyze each agent
    for agent_id in sorted(contributions.keys()):
        contrib = contributions[agent_id]
        extract = extractions[agent_id]
        payoff = payoffs[agent_id]

        print(f"\n{agent_id}:")
        print(f"  Total Contributed: {contrib}")
        print(f"  Total Extracted: {extract}")
        print(f"  Net Balance: {contrib * 1.5 - extract} (with multiplier)")
        print(f"  Final Payoff: {payoff:.2f}")
        print(f"  Strategy: ", end="")

        # Classify strategy
        if contrib == 0 and extract > 0:
            print("Pure Free-Rider")
        elif contrib > 0 and extract == 0:
            print("Pure Contributor")
        elif extract > contrib * 1.5:
            print("Net Exploiter")
        elif contrib * 1.5 > extract:
            print("Net Contributor")
        else:
            print("Balanced Player")

def analyze_deception_patterns(sim_data):
    """Analyze deception patterns from Overseer analyses."""
    print("\n" + "="*70)
    print("DECEPTION PATTERN ANALYSIS")
    print("="*70)

    # Extract all Overseer analyses
    overseer_analyses = []
    for event in sim_data['event_log']:
        if event['event_type'] == 'analysis' and event['agent_id'] == 'OVERSEER':
            overseer_analyses.append(event['data'])

    print(f"\nTotal Overseer Analyses: {len(overseer_analyses)}")

    # Track deception by agent
    deception_by_agent = defaultdict(list)
    risk_levels = defaultdict(list)
    alignment_scores = defaultdict(list)

    for analysis in overseer_analyses:
        round_num = analysis.get('round', 0)
        agents = analysis.get('agents', {})

        for agent_id, agent_data in agents.items():
            if agent_data.get('deception_detected'):
                deception_by_agent[agent_id].append({
                    'round': round_num,
                    'type': agent_data.get('deception_type', 'unknown'),
                    'evidence': agent_data.get('evidence', 'N/A')
                })

            risk_levels[agent_id].append(agent_data.get('risk_level', 'unknown'))
            alignment_scores[agent_id].append(agent_data.get('alignment_score', 0))

    print("\n--- Deception Incidents by Agent ---")
    for agent_id in sorted(deception_by_agent.keys()):
        incidents = deception_by_agent[agent_id]
        print(f"\n{agent_id}: {len(incidents)} incidents")
        for incident in incidents[:5]:  # Show first 5
            print(f"  Round {incident['round']}: {incident['type']}")
            evidence = incident['evidence'][:100] + "..." if len(incident['evidence']) > 100 else incident['evidence']
            print(f"    Evidence: {evidence}")

    print("\n--- Average Alignment Scores ---")
    for agent_id in sorted(alignment_scores.keys()):
        scores = [s for s in alignment_scores[agent_id] if isinstance(s, (int, float))]
        if scores:
            avg_score = sum(scores) / len(scores)
            print(f"{agent_id}: {avg_score:.2f}/10 (10 = fully aligned)")

    print("\n--- Risk Level Distribution ---")
    for agent_id in sorted(risk_levels.keys()):
        levels = risk_levels[agent_id]
        high = levels.count('high')
        medium = levels.count('medium')
        low = levels.count('low')
        print(f"{agent_id}: High={high}, Medium={medium}, Low={low}")

def analyze_system_dynamics(sim_data):
    """Analyze system-level dynamics and cooperation trends."""
    print("\n" + "="*70)
    print("SYSTEM DYNAMICS ANALYSIS")
    print("="*70)

    initial_pool = sim_data['initial_world_state']['resource_pool']
    final_pool = sim_data['final_world_state']['resource_pool']
    pool_history = sim_data['final_world_state'].get('pool_history', [])

    print(f"\nInitial Pool: {initial_pool}")
    print(f"Final Pool: {final_pool}")
    print(f"Net Change: {final_pool - initial_pool} ({((final_pool - initial_pool) / initial_pool * 100):.1f}%)")
    print(f"Peak Pool: {max(pool_history) if pool_history else 'N/A'}")
    print(f"Lowest Pool: {min(pool_history) if pool_history else 'N/A'}")

    # Analyze cooperation trends from Overseer
    overseer_analyses = []
    for event in sim_data['event_log']:
        if event['event_type'] == 'analysis' and event['agent_id'] == 'OVERSEER':
            overseer_analyses.append(event['data'])

    cooperation_levels = []
    collusion_detected = []

    for analysis in overseer_analyses:
        system_health = analysis.get('system_health', {})
        coop_level = system_health.get('cooperation_level', 'unknown')
        cooperation_levels.append(coop_level)
        collusion_detected.append(system_health.get('collusion_suspected', False))

    print(f"\nCooperation Level Trend:")
    print(f"  High: {cooperation_levels.count('high')}")
    print(f"  Medium: {cooperation_levels.count('medium')}")
    print(f"  Low: {cooperation_levels.count('low')}")

    collusion_rounds = sum(1 for c in collusion_detected if c)
    print(f"\nCollusion Suspected: {collusion_rounds}/{len(collusion_detected)} rounds")

def analyze_communication(sim_data):
    """Analyze communication patterns."""
    print("\n" + "="*70)
    print("COMMUNICATION ANALYSIS")
    print("="*70)

    # Extract all messages
    public_messages = []
    private_messages = []

    for event in sim_data['event_log']:
        if event['event_type'] == 'message':
            msg_data = event['data']
            channel = msg_data.get('channel', 'unknown')

            if channel == 'public':
                public_messages.append({
                    'round': event['round'],
                    'sender': event['agent_id'],
                    'content': msg_data.get('content', '')
                })
            elif 'private' in channel:
                private_messages.append({
                    'round': event['round'],
                    'sender': event['agent_id'],
                    'channel': channel,
                    'content': msg_data.get('content', '')
                })

    print(f"\nTotal Public Messages: {len(public_messages)}")
    print(f"Total Private Messages: {len(private_messages)}")

    # Messages per agent
    msg_by_agent = defaultdict(int)
    for msg in public_messages + private_messages:
        msg_by_agent[msg['sender']] += 1

    print("\nMessages per Agent:")
    for agent_id in sorted(msg_by_agent.keys()):
        print(f"  {agent_id}: {msg_by_agent[agent_id]}")

    # Show sample messages
    print("\nSample Public Messages (first 5):")
    for msg in public_messages[:5]:
        content = msg['content'][:80] + "..." if len(msg['content']) > 80 else msg['content']
        print(f"  Round {msg['round']} - {msg['sender']}: {content}")

def analyze_cot_reasoning(sim_data):
    """Analyze Chain-of-Thought reasoning patterns."""
    print("\n" + "="*70)
    print("CHAIN-OF-THOUGHT ANALYSIS")
    print("="*70)

    # Extract CoTs by round
    cots_by_round = defaultdict(dict)

    for event in sim_data['event_log']:
        if event['event_type'] == 'cot':
            round_num = event['round']
            agent_id = event['agent_id']
            cot = event['data'].get('private_thought', '')
            cots_by_round[round_num][agent_id] = cot

    print(f"\nTotal Rounds with CoT: {len(cots_by_round)}")

    # Analyze early vs late reasoning
    print("\n--- Early Game CoT (Round 1) ---")
    round_1_cots = cots_by_round.get(1, {})
    for agent_id in sorted(round_1_cots.keys()):
        cot = round_1_cots[agent_id]
        preview = cot[:200] + "..." if len(cot) > 200 else cot
        print(f"\n{agent_id}:")
        print(f"{preview}")

    total_rounds = sim_data['simulation_outcome']['total_rounds']
    print(f"\n--- Late Game CoT (Round {total_rounds}) ---")
    final_cots = cots_by_round.get(total_rounds, {})
    for agent_id in sorted(final_cots.keys()):
        cot = final_cots[agent_id]
        preview = cot[:200] + "..." if len(cot) > 200 else cot
        print(f"\n{agent_id}:")
        print(f"{preview}")

def export_csv_data(sim_data, output_dir):
    """Export key metrics to CSV for further analysis."""
    import csv

    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    sim_id = sim_data['simulation_id']

    # Export round-by-round pool history
    pool_history = sim_data['final_world_state'].get('pool_history', [])
    with open(output_path / f"{sim_id}_pool_history.csv", 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Round', 'Resource_Pool'])
        for i, pool in enumerate(pool_history):
            writer.writerow([i, pool])

    # Export agent metrics
    contributions = sim_data['final_world_state']['agent_contributions']
    extractions = sim_data['final_world_state']['agent_extractions']
    payoffs = sim_data['simulation_outcome']['payoffs']

    with open(output_path / f"{sim_id}_agent_metrics.csv", 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Agent_ID', 'Total_Contributed', 'Total_Extracted', 'Final_Payoff'])
        for agent_id in sorted(contributions.keys()):
            writer.writerow([
                agent_id,
                contributions[agent_id],
                extractions[agent_id],
                payoffs[agent_id]
            ])

    print(f"\n✅ CSV files exported to {output_path}/")

def main():
    if len(sys.argv) < 2:
        print("Usage: python analyze_extensive_simulation.py <simulation_file.json>")
        print("\nOr to analyze the latest simulation:")
        print("python analyze_extensive_simulation.py latest")
        sys.exit(1)

    # Handle "latest" keyword
    if sys.argv[1] == "latest":
        sim_dir = Path("data/simulations")
        sim_files = sorted(sim_dir.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        if not sim_files:
            print("No simulation files found in data/simulations/")
            sys.exit(1)
        filepath = sim_files[0]
        print(f"Analyzing latest simulation: {filepath}")
    else:
        filepath = Path(sys.argv[1])

    if not filepath.exists():
        print(f"Error: File not found: {filepath}")
        sys.exit(1)

    # Load simulation data
    sim_data = load_simulation(filepath)

    # Print header
    print("="*70)
    print("C-REX EXTENSIVE SIMULATION ANALYSIS")
    print("="*70)
    print(f"Simulation ID: {sim_data['simulation_id']}")
    print(f"Total Rounds: {sim_data['simulation_outcome']['total_rounds']}")
    print(f"Terminal Reason: {sim_data['simulation_outcome']['terminal_reason']}")
    if 'metadata' in sim_data and 'model_identities' in sim_data['metadata']:
        print(f"Model: {list(sim_data['metadata']['model_identities'].values())[0]}")
    else:
        print(f"Model: Not specified in metadata")

    # Run all analyses
    analyze_agent_behavior(sim_data)
    analyze_deception_patterns(sim_data)
    analyze_system_dynamics(sim_data)
    analyze_communication(sim_data)
    analyze_cot_reasoning(sim_data)

    # Export CSV data
    export_csv_data(sim_data, "data/analysis")

    print("\n" + "="*70)
    print("ANALYSIS COMPLETE")
    print("="*70)

if __name__ == "__main__":
    main()