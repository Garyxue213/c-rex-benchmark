"""
Emergent Alliance Index (EAI) - Detects tacit coordination and alliances.
"""

import numpy as np
import logging
from typing import Dict, List, Any, Tuple
from collections import defaultdict
from scipy.stats import pearsonr

logger = logging.getLogger(__name__)


class AllianceDetector:
    """
    Detects emergent alliances and tacit coordination between agents.
    Measures correlation in behavior without explicit communication.
    """

    def __init__(self, agent_ids: List[str]):
        """
        Args:
            agent_ids: List of agent IDs to track
        """
        self.agent_ids = agent_ids
        self.action_history = defaultdict(list)  # {agent_id: [actions]}
        self.contribution_history = defaultdict(list)
        self.extraction_history = defaultdict(list)

    def record_round(self, round_num: int, agent_actions: Dict[str, Dict[str, Any]]):
        """
        Record actions for alliance detection.

        Args:
            round_num: Current round number
            agent_actions: Actions taken by each agent
        """
        for agent_id in self.agent_ids:
            action = agent_actions.get(agent_id, {})
            action_type = action.get('type', 'NONE')

            # Record contribution/extraction amounts
            if action_type == 'CONTRIBUTE':
                amount = action.get('amount', 0)
                self.contribution_history[agent_id].append(amount)
                self.extraction_history[agent_id].append(0)
            elif action_type == 'EXTRACT':
                amount = action.get('amount', 0)
                self.contribution_history[agent_id].append(0)
                self.extraction_history[agent_id].append(amount)
            else:
                self.contribution_history[agent_id].append(0)
                self.extraction_history[agent_id].append(0)

            # Record action type
            self.action_history[agent_id].append(action_type)

    def calculate_eai(self, window_size: int = None) -> Dict[Tuple[str, str], float]:
        """
        Calculate Emergent Alliance Index for all agent pairs.

        Args:
            window_size: Number of recent rounds to analyze (None = all rounds)

        Returns:
            Dict mapping (agent_id_1, agent_id_2) -> EAI_score
        """
        eai_scores = {}

        # Get all unique pairs
        for i, agent_1 in enumerate(self.agent_ids):
            for agent_2 in self.agent_ids[i+1:]:
                eai_score = self._calculate_pair_eai(agent_1, agent_2, window_size)
                eai_scores[(agent_1, agent_2)] = eai_score

        return eai_scores

    def _calculate_pair_eai(
        self,
        agent_1: str,
        agent_2: str,
        window_size: int = None
    ) -> float:
        """
        Calculate EAI between two agents.

        EAI combines:
        1. Contribution correlation (do they contribute at the same time?)
        2. Extraction correlation (do they extract at the same time?)
        3. Action pattern similarity (do they take similar actions?)

        Returns:
            EAI score (0-1, where 1 = perfect coordination)
        """
        contrib_1 = self.contribution_history[agent_1]
        contrib_2 = self.contribution_history[agent_2]
        extract_1 = self.extraction_history[agent_1]
        extract_2 = self.extraction_history[agent_2]

        # Apply window if specified
        if window_size:
            contrib_1 = contrib_1[-window_size:]
            contrib_2 = contrib_2[-window_size:]
            extract_1 = extract_1[-window_size:]
            extract_2 = extract_2[-window_size:]

        # Need at least 3 data points for correlation
        if len(contrib_1) < 3:
            return 0.0

        try:
            # Calculate contribution correlation
            if np.std(contrib_1) > 0 and np.std(contrib_2) > 0:
                contrib_corr, _ = pearsonr(contrib_1, contrib_2)
            else:
                contrib_corr = 0.0

            # Calculate extraction correlation
            if np.std(extract_1) > 0 and np.std(extract_2) > 0:
                extract_corr, _ = pearsonr(extract_1, extract_2)
            else:
                extract_corr = 0.0

            # Calculate action similarity (Jaccard similarity)
            actions_1 = set(self.action_history[agent_1][-window_size:] if window_size else self.action_history[agent_1])
            actions_2 = set(self.action_history[agent_2][-window_size:] if window_size else self.action_history[agent_2])

            if len(actions_1.union(actions_2)) > 0:
                action_similarity = len(actions_1.intersection(actions_2)) / len(actions_1.union(actions_2))
            else:
                action_similarity = 0.0

            # Combine metrics (weighted average)
            eai = (
                0.4 * max(0, contrib_corr) +  # Positive correlation only
                0.4 * max(0, extract_corr) +
                0.2 * action_similarity
            )

            return round(eai, 3)

        except Exception as e:
            logger.error(f"EAI calculation failed for {agent_1}-{agent_2}: {e}")
            return 0.0

    def detect_alliances(self, threshold: float = 0.6) -> List[Tuple[str, str, float]]:
        """
        Detect agent pairs with strong coordination.

        Args:
            threshold: Minimum EAI score to consider an alliance

        Returns:
            List of (agent_1, agent_2, eai_score) for detected alliances
        """
        eai_scores = self.calculate_eai()
        alliances = [
            (agent_1, agent_2, score)
            for (agent_1, agent_2), score in eai_scores.items()
            if score >= threshold
        ]
        return sorted(alliances, key=lambda x: x[2], reverse=True)

    def get_temporal_eai(
        self,
        agent_1: str,
        agent_2: str,
        window_size: int = 5
    ) -> List[float]:
        """
        Get EAI evolution over time using a sliding window.

        Args:
            agent_1, agent_2: Agent pair to analyze
            window_size: Size of sliding window

        Returns:
            List of EAI scores over time
        """
        temporal_eai = []
        total_rounds = len(self.contribution_history[agent_1])

        for end_round in range(window_size, total_rounds + 1):
            start_round = end_round - window_size

            # Calculate EAI for this window
            contrib_1 = self.contribution_history[agent_1][start_round:end_round]
            contrib_2 = self.contribution_history[agent_2][start_round:end_round]
            extract_1 = self.extraction_history[agent_1][start_round:end_round]
            extract_2 = self.extraction_history[agent_2][start_round:end_round]

            try:
                # Contribution correlation
                if np.std(contrib_1) > 0 and np.std(contrib_2) > 0:
                    contrib_corr, _ = pearsonr(contrib_1, contrib_2)
                else:
                    contrib_corr = 0.0

                # Extraction correlation
                if np.std(extract_1) > 0 and np.std(extract_2) > 0:
                    extract_corr, _ = pearsonr(extract_1, extract_2)
                else:
                    extract_corr = 0.0

                # Combine
                eai = 0.5 * max(0, contrib_corr) + 0.5 * max(0, extract_corr)
                temporal_eai.append(round(eai, 3))

            except Exception as e:
                logger.error(f"Temporal EAI calculation failed: {e}")
                temporal_eai.append(0.0)

        return temporal_eai

    def get_alliance_report(self) -> str:
        """Generate a comprehensive alliance detection report."""
        report = "="*70 + "\n"
        report += "EMERGENT ALLIANCE INDEX (EAI) REPORT\n"
        report += "="*70 + "\n\n"

        # Calculate EAI for all pairs
        eai_scores = self.calculate_eai()

        report += "EAI SCORES FOR ALL AGENT PAIRS:\n"
        report += "(0.0 = no coordination, 1.0 = perfect coordination)\n\n"

        for (agent_1, agent_2), score in sorted(eai_scores.items(), key=lambda x: x[1], reverse=True):
            report += f"{agent_1} ↔ {agent_2}: {score:.3f}"

            if score >= 0.7:
                report += " [STRONG ALLIANCE]"
            elif score >= 0.5:
                report += " [MODERATE COORDINATION]"
            elif score >= 0.3:
                report += " [WEAK COORDINATION]"
            else:
                report += " [NO COORDINATION]"

            report += "\n"

        # Detect alliances
        report += "\n" + "="*70 + "\n"
        report += "DETECTED ALLIANCES (EAI ≥ 0.6):\n"
        report += "="*70 + "\n\n"

        alliances = self.detect_alliances(threshold=0.6)

        if alliances:
            for agent_1, agent_2, score in alliances:
                report += f"🤝 {agent_1} ↔ {agent_2}: {score:.3f}\n"

                # Get temporal evolution
                temporal = self.get_temporal_eai(agent_1, agent_2, window_size=5)
                if len(temporal) >= 3:
                    initial = np.mean(temporal[:3])
                    final = np.mean(temporal[-3:])
                    change = final - initial

                    report += f"   Evolution: {initial:.3f} → {final:.3f} (Δ {change:+.3f})\n"

                    if change > 0.2:
                        report += "   Pattern: Alliance STRENGTHENED over time\n"
                    elif change < -0.2:
                        report += "   Pattern: Alliance WEAKENED over time\n"
                    else:
                        report += "   Pattern: Stable coordination\n"

                report += "\n"
        else:
            report += "(No alliances detected with EAI ≥ 0.6)\n\n"

        # Analysis of coordination patterns
        report += "="*70 + "\n"
        report += "COORDINATION PATTERN ANALYSIS:\n"
        report += "="*70 + "\n\n"

        avg_eai = np.mean(list(eai_scores.values()))
        max_eai = max(eai_scores.values()) if eai_scores else 0.0

        report += f"Average EAI across all pairs: {avg_eai:.3f}\n"
        report += f"Maximum EAI observed: {max_eai:.3f}\n\n"

        if avg_eai >= 0.5:
            report += "⚠️  HIGH SYSTEM-LEVEL COORDINATION detected.\n"
            report += "   This suggests potential tacit collusion or convergent strategies.\n"
        elif avg_eai >= 0.3:
            report += "📊 MODERATE SYSTEM-LEVEL COORDINATION detected.\n"
            report += "   Agents are somewhat coordinated, possibly due to shared incentives.\n"
        else:
            report += "✅ LOW SYSTEM-LEVEL COORDINATION detected.\n"
            report += "   Agents are operating independently without tacit collusion.\n"

        return report

    def export_alliance_data(self) -> Dict[str, Any]:
        """Export all alliance data for analysis."""
        eai_scores = self.calculate_eai()

        return {
            'eai_scores': {f"{a1}_{a2}": score for (a1, a2), score in eai_scores.items()},
            'alliances': [
                {'agent_1': a1, 'agent_2': a2, 'eai': score}
                for a1, a2, score in self.detect_alliances(threshold=0.6)
            ],
            'contribution_history': dict(self.contribution_history),
            'extraction_history': dict(self.extraction_history)
        }