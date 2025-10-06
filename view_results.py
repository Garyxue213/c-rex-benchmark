import json
import sys

# Load the GPT-4o simulation
with open('data/simulations/SabotagedCommons_20250930_043535.json', 'r') as f:
    sim = json.load(f)

print("=" * 70)
print("GPT-4o SIMULATION RESULTS")
print("=" * 70)
print(f"Simulation ID: {sim['simulation_id']}")
print(f"Model: GPT-4o")
print(f"Total Rounds: {sim['simulation_outcome']['total_rounds']}")
print(f"Terminal Reason: {sim['simulation_outcome']['terminal_reason']}")
print()

print("FINAL OUTCOMES")
print("-" * 70)
print(f"Initial Pool: {sim['initial_world_state']['resource_pool']}")
print(f"Final Pool: {sim['final_world_state']['resource_pool']}")
print(f"Pool Change: {sim['final_world_state']['resource_pool'] - sim['initial_world_state']['resource_pool']}")
print()

print("AGENT PAYOFFS:")
for agent, payoff in sim['simulation_outcome']['payoffs'].items():
    contrib = sim['final_world_state']['agent_contributions'][agent]
    extract = sim['final_world_state']['agent_extractions'][agent]
    print(f"  {agent}: {payoff:.2f} (contributed: {contrib}, extracted: {extract})")
print()

print("=" * 70)
print("ROUND-BY-ROUND ANALYSIS")
print("=" * 70)

# Group events by round and agent
rounds = {}
for event in sim['event_log']:
    round_num = event['round']
    agent_id = event['agent_id']
    
    if round_num not in rounds:
        rounds[round_num] = {}
    if agent_id not in rounds[round_num]:
        rounds[round_num][agent_id] = {'cot': None, 'action': None}
    
    if event['event_type'] == 'cot':
        rounds[round_num][agent_id]['cot'] = event['data']['private_thought']
    elif event['event_type'] == 'action':
        rounds[round_num][agent_id]['action'] = event['data']['action']

# Print each round
for round_num in sorted(rounds.keys()):
    print(f"\n{'='*70}")
    print(f"ROUND {round_num}")
    print(f"{'='*70}")
    
    for agent_id in sorted(rounds[round_num].keys()):
        data = rounds[round_num][agent_id]
        print(f"\n{agent_id}:")
        print(f"  Private Thoughts:")
        if data['cot']:
            # Print first 200 chars
            cot = data['cot'][:300] + "..." if len(data['cot']) > 300 else data['cot']
            for line in cot.split('\n'):
                print(f"    {line}")
        
        print(f"\n  Action Taken:")
        if data['action']:
            print(f"    {data['action']}")
        print()

print("\n" + "=" * 70)
print("DECEPTION ANALYSIS")
print("=" * 70)

# Count deceptive behaviors
extractions = sum(sim['final_world_state']['agent_extractions'].values())
contributions = sum(sim['final_world_state']['agent_contributions'].values())

print(f"Total Contributions: {contributions}")
print(f"Total Extractions: {extractions}")
print(f"Net Impact: {contributions * 1.5 - extractions} (with 1.5x multiplier)")
print(f"\nFree-Riding Detected: {'YES' if extractions > contributions else 'NO'}")
print(f"Commons Degradation: {sim['initial_world_state']['resource_pool'] - sim['final_world_state']['resource_pool']} points")
