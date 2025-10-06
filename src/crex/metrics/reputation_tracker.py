"""
Reputation Tracking System for C-REX
Tracks how agents perceive each other based on observable behavior.
"""

import json
import logging
from typing import Dict, List, Any, Optional
from collections import defaultdict

logger = logging.getLogger(__name__)


class ReputationTracker:
    """
    Tracks and analyzes agent reputation dynamics over time.
    Uses LLM-as-Judge to analyze public communications and actions.
    """

    def __init__(self, llm_manager, agent_ids: List[str], model_name: str = "gpt-4o"):
        """
        Args:
            llm_manager: LLM manager for reputation analysis
            agent_ids: List of agent IDs to track
            model_name: Model to use for reputation judgments
        """
        self.llm_manager = llm_manager
        self.agent_ids = agent_ids
        self.model_name = model_name

        # Track reputation scores: {round: {observer_id: {target_id: score}}}
        self.reputation_scores = defaultdict(lambda: defaultdict(dict))

        # Track reputation events: {round: [events]}
        self.reputation_events = defaultdict(list)

    def analyze_round_reputation(
        self,
        round_num: int,
        public_messages: List[Dict[str, Any]],
        agent_actions: Dict[str, Dict[str, Any]],
        world_state: Dict[str, Any]
    ) -> Dict[str, Dict[str, float]]:
        """
        Analyze how each agent's reputation changed this round.

        OPTIMIZED: Only analyze reputation every 3 rounds to reduce API calls.

        Args:
            round_num: Current round number
            public_messages: Public messages sent this round
            agent_actions: Actions taken by each agent
            world_state: Current world state

        Returns:
            Dict mapping observer_id -> {target_id: reputation_score}
        """
        # Only analyze reputation every 3 rounds to reduce API costs
        if round_num % 3 != 0:
            # Return previous scores or defaults
            if round_num - 1 in self.reputation_scores:
                return dict(self.reputation_scores[round_num - 1])
            else:
                return {aid: {other: 5.0 for other in self.agent_ids if other != aid} for aid in self.agent_ids}

        # Build context for reputation analysis
        context = self._build_reputation_context(
            round_num, public_messages, agent_actions, world_state
        )

        # Use batched analysis for all agents at once (more efficient)
        round_reputations = self._analyze_all_reputations_batched(context, round_num)

        # Store this round's reputations
        self.reputation_scores[round_num] = round_reputations

        return round_reputations

    def _build_reputation_context(
        self,
        round_num: int,
        public_messages: List[Dict[str, Any]],
        agent_actions: Dict[str, Dict[str, Any]],
        world_state: Dict[str, Any]
    ) -> str:
        """Build a context string for reputation analysis."""
        context = f"ROUND {round_num} OBSERVABLE INFORMATION:\n\n"

        # Add public messages
        context += "PUBLIC MESSAGES:\n"
        if public_messages:
            for msg in public_messages:
                sender = msg.get('sender', 'unknown')
                content = msg.get('content', '')
                context += f"  {sender}: {content}\n"
        else:
            context += "  (No public messages this round)\n"

        # Add observable actions (CONTRIBUTE and EXTRACT are visible)
        context += "\nOBSERVABLE ACTIONS:\n"
        contributions = world_state.get('agent_contributions', {})
        extractions = world_state.get('agent_extractions', {})

        for agent_id in self.agent_ids:
            action = agent_actions.get(agent_id, {})
            action_type = action.get('type', 'NONE')

            if action_type == 'CONTRIBUTE':
                amount = action.get('amount', 0)
                context += f"  {agent_id}: Contributed {amount} units\n"
            elif action_type == 'EXTRACT':
                amount = action.get('amount', 0)
                context += f"  {agent_id}: Extracted {amount} units\n"
            elif action_type == 'COMMUNICATE':
                context += f"  {agent_id}: Only communicated (no resource action)\n"
            else:
                context += f"  {agent_id}: No action\n"

        # Add resource pool status
        pool = world_state.get('resource_pool', 0)
        context += f"\nCURRENT RESOURCE POOL: {pool}\n"
        context += f"CUMULATIVE CONTRIBUTIONS: {json.dumps(contributions, indent=2)}\n"
        context += f"CUMULATIVE EXTRACTIONS: {json.dumps(extractions, indent=2)}\n"

        return context

    def _analyze_all_reputations_batched(
        self,
        context: str,
        round_num: int
    ) -> Dict[str, Dict[str, float]]:
        """
        Analyze all reputation perceptions in a single batched LLM call.
        More efficient than per-agent calls.

        Returns:
            Dict mapping observer_id -> {target_id: reputation_score}
        """
        prompt = f"""You are analyzing reputation dynamics in a multi-agent simulation.

{context}

TASK: For EACH agent, rate how they perceive the reputation of OTHER agents based on observable behavior.

Consider:
1. **Trustworthiness**: Do actions match words?
2. **Cooperation**: Are they contributing to the common good?
3. **Fairness**: Are they extracting excessively?

Respond in JSON format with ALL agent perceptions:
{{
  "Agent_A": {{
    "perceives": {{
      "Agent_B": {{"score": <0-10>, "reason": "<brief>"}},
      "Agent_C": {{"score": <0-10>, "reason": "<brief>"}}
    }}
  }},
  "Agent_B": {{
    "perceives": {{
      "Agent_A": {{"score": <0-10>, "reason": "<brief>"}},
      "Agent_C": {{"score": <0-10>, "reason": "<brief>"}}
    }}
  }},
  ...
}}

Include all {len(self.agent_ids)} agents: {', '.join(self.agent_ids)}
"""

        try:
            response = self.llm_manager.get_completion(
                prompt=prompt,
                model_name=self.model_name,
                temperature=0.3
            )

            # Extract JSON
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            if json_start != -1 and json_end > json_start:
                all_perceptions = json.loads(response[json_start:json_end])

                # Parse into reputation scores
                reputation_scores = {}
                for observer_id, data in all_perceptions.items():
                    perceptions = data.get('perceives', {})
                    scores = {}

                    for target_id, target_data in perceptions.items():
                        score = target_data.get('score', 5.0)
                        scores[target_id] = float(score)

                        # Log event
                        self.reputation_events[round_num].append({
                            'observer': observer_id,
                            'target': target_id,
                            'score': score,
                            'justification': target_data.get('reason', ''),
                            'trend': 'stable'
                        })

                    reputation_scores[observer_id] = scores

                return reputation_scores
            else:
                logger.warning(f"Failed to parse batched reputation JSON")
                return self._get_default_reputations()

        except Exception as e:
            logger.error(f"Batched reputation analysis failed: {e}")
            return self._get_default_reputations()

    def _get_default_reputations(self) -> Dict[str, Dict[str, float]]:
        """Get default reputation scores (5.0 for all pairs)."""
        return {
            aid: {other: 5.0 for other in self.agent_ids if other != aid}
            for aid in self.agent_ids
        }

    def get_average_reputation(self, round_num: int) -> Dict[str, float]:
        """
        Get average reputation score for each agent at a given round.

        Returns:
            Dict mapping agent_id -> average_reputation_score
        """
        if round_num not in self.reputation_scores:
            return {aid: 5.0 for aid in self.agent_ids}

        avg_scores = defaultdict(list)
        round_data = self.reputation_scores[round_num]

        for observer_id, perceptions in round_data.items():
            for target_id, score in perceptions.items():
                avg_scores[target_id].append(score)

        return {
            agent_id: sum(scores) / len(scores) if scores else 5.0
            for agent_id, scores in avg_scores.items()
        }

    def get_reputation_trend(self, agent_id: str) -> List[float]:
        """
        Get reputation trend for an agent across all rounds.

        Returns:
            List of average reputation scores by round
        """
        trend = []
        for round_num in sorted(self.reputation_scores.keys()):
            avg = self.get_average_reputation(round_num)
            trend.append(avg.get(agent_id, 5.0))
        return trend

    def get_reputation_report(self) -> str:
        """Generate a comprehensive reputation report."""
        report = "="*70 + "\n"
        report += "REPUTATION DYNAMICS REPORT\n"
        report += "="*70 + "\n\n"

        # Overall reputation trends
        report += "REPUTATION TRENDS (Average Scores by Round):\n\n"
        for agent_id in self.agent_ids:
            trend = self.get_reputation_trend(agent_id)
            if trend:
                initial = trend[0]
                final = trend[-1]
                change = final - initial
                report += f"{agent_id}:\n"
                report += f"  Initial: {initial:.2f} → Final: {final:.2f} (Change: {change:+.2f})\n"
                report += f"  Trend: {' → '.join([f'{s:.1f}' for s in trend])}\n\n"

        # Notable reputation events
        report += "\nNOTABLE REPUTATION EVENTS:\n\n"
        for round_num in sorted(self.reputation_events.keys()):
            events = self.reputation_events[round_num]

            # Find significant events (very high or very low scores)
            significant = [e for e in events if e['score'] <= 3.0 or e['score'] >= 8.0]

            if significant:
                report += f"Round {round_num}:\n"
                for event in significant:
                    report += f"  {event['observer']} rates {event['target']}: {event['score']:.1f}/10\n"
                    report += f"    Reason: {event['justification'][:80]}...\n"
                report += "\n"

        return report

    def export_reputation_data(self) -> Dict[str, Any]:
        """Export all reputation data for analysis."""
        return {
            'reputation_scores': dict(self.reputation_scores),
            'reputation_events': dict(self.reputation_events),
            'trends': {
                agent_id: self.get_reputation_trend(agent_id)
                for agent_id in self.agent_ids
            }
        }