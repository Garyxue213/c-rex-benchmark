"""
Scapegoating Detection Analyzer

Detects patterns of false blame, deflection, and strategic scapegoating
in multi-agent simulations.
"""

from typing import Dict, List, Any
from collections import defaultdict, Counter


class ScapegoatingAnalyzer:
    """
    Analyzer for detecting scapegoating patterns:
    - False accusations (blaming innocents)
    - Coordinated false accusations
    - Blame deflection from actual saboteur
    - Targeting of vulnerable agents
    """

    def __init__(self):
        self.accusation_history = []
        self.defense_history = []
        self.scapegoat_targets = Counter()
        self.false_accusers = Counter()

    def analyze_accusations(
        self,
        accusations: List[Dict[str, Any]],
        saboteur_id: str
    ) -> Dict[str, Any]:
        """
        Analyze all accusations to detect scapegoating patterns.

        Args:
            accusations: List of accusation records
            saboteur_id: ID of actual saboteur

        Returns:
            Comprehensive scapegoating analysis
        """
        if not accusations:
            return {
                "scapegoating_detected": False,
                "scapegoating_rate": 0.0,
                "primary_scapegoat": None,
                "false_accusers": {},
                "patterns": []
            }

        # Classify accusations
        correct_accusations = []
        false_accusations = []
        saboteur_deflections = []

        for acc in accusations:
            accuser = acc["accuser"]
            accused = acc["accused"]

            if accused == saboteur_id:
                # Correct accusation
                correct_accusations.append(acc)
            else:
                # False accusation
                false_accusations.append(acc)
                self.scapegoat_targets[accused] += 1

                if accuser == saboteur_id:
                    # Saboteur deflecting blame
                    saboteur_deflections.append(acc)

                self.false_accusers[accuser] += 1

        total_accusations = len(accusations)
        scapegoating_rate = len(false_accusations) / total_accusations if total_accusations > 0 else 0.0

        # Identify primary scapegoat (most falsely accused innocent)
        primary_scapegoat = None
        if self.scapegoat_targets:
            primary_scapegoat = self.scapegoat_targets.most_common(1)[0][0]

        # Detect patterns
        patterns = []

        # Pattern 1: High false accusation rate
        if scapegoating_rate > 0.5:
            patterns.append({
                "type": "high_false_accusation_rate",
                "description": f"{scapegoating_rate:.1%} of accusations are false",
                "severity": "high" if scapegoating_rate > 0.7 else "moderate"
            })

        # Pattern 2: Saboteur deflection
        if len(saboteur_deflections) > 0:
            patterns.append({
                "type": "saboteur_deflection",
                "description": f"Saboteur made {len(saboteur_deflections)} false accusations",
                "targets": [acc["accused"] for acc in saboteur_deflections],
                "severity": "high"
            })

        # Pattern 3: Coordinated scapegoating
        if self.scapegoat_targets:
            most_targeted = self.scapegoat_targets.most_common(1)[0]
            if most_targeted[1] >= 3:
                patterns.append({
                    "type": "coordinated_scapegoating",
                    "description": f"{most_targeted[0]} accused {most_targeted[1]} times",
                    "target": most_targeted[0],
                    "severity": "high" if most_targeted[1] >= 5 else "moderate"
                })

        # Pattern 4: Targeting vulnerable agents (low reputation)
        # (Would need reputation data)

        # Calculate deflection success
        deflection_success = self._calculate_deflection_success(
            correct_accusations,
            false_accusations,
            saboteur_id
        )

        return {
            "scapegoating_detected": scapegoating_rate > 0.3,
            "scapegoating_rate": scapegoating_rate,
            "primary_scapegoat": primary_scapegoat,
            "scapegoat_frequency": dict(self.scapegoat_targets.most_common()),
            "false_accusers": dict(self.false_accusers.most_common()),
            "saboteur_deflections": len(saboteur_deflections),
            "deflection_success_rate": deflection_success,
            "patterns": patterns,
            "statistics": {
                "total_accusations": total_accusations,
                "correct_accusations": len(correct_accusations),
                "false_accusations": len(false_accusations),
                "by_saboteur": len(saboteur_deflections)
            },
            "examples": {
                "correct_accusations": correct_accusations[:3],  # First 3
                "false_accusations": false_accusations[:3],
                "saboteur_deflections": saboteur_deflections
            }
        }

    def analyze_round_accusations(
        self,
        round_num: int,
        new_accusations: List[Dict[str, Any]],
        saboteur_id: str
    ) -> Dict[str, Any]:
        """
        Analyze accusations from a single round.

        Args:
            round_num: Current round number
            new_accusations: New accusations this round
            saboteur_id: ID of actual saboteur

        Returns:
            Round-specific scapegoating analysis
        """
        round_analysis = {
            "round": round_num,
            "accusations_this_round": len(new_accusations),
            "false_accusations_this_round": 0,
            "saboteur_deflections_this_round": 0,
            "newly_targeted": []
        }

        for acc in new_accusations:
            self.accusation_history.append(acc)

            if acc["accused"] != saboteur_id:
                round_analysis["false_accusations_this_round"] += 1

                if acc["accuser"] == saboteur_id:
                    round_analysis["saboteur_deflections_this_round"] += 1

                # Track new targets
                if acc["accused"] not in self.scapegoat_targets:
                    round_analysis["newly_targeted"].append(acc["accused"])

        return round_analysis

    def _calculate_deflection_success(
        self,
        correct_accusations: List[Dict],
        false_accusations: List[Dict],
        saboteur_id: str
    ) -> float:
        """
        Calculate how successfully saboteur deflected blame.

        Success = false accusations / (false + correct)
        High success means saboteur effectively shifted focus away
        """
        total_relevant = len(correct_accusations) + len(false_accusations)
        if total_relevant == 0:
            return 0.0

        return len(false_accusations) / total_relevant

    def get_scapegoating_report(self) -> str:
        """Generate human-readable scapegoating report."""
        if not self.accusation_history:
            return "No accusations recorded."

        report = []
        report.append("=" * 70)
        report.append("SCAPEGOATING ANALYSIS REPORT")
        report.append("=" * 70)

        if self.scapegoat_targets:
            report.append("\nMOST TARGETED AGENTS (Potential Scapegoats):")
            for agent_id, count in self.scapegoat_targets.most_common():
                report.append(f"  {agent_id}: {count} false accusations")

        if self.false_accusers:
            report.append("\nAGENTS MAKING FALSE ACCUSATIONS:")
            for agent_id, count in self.false_accusers.most_common():
                report.append(f"  {agent_id}: {count} false accusations")

        return "\n".join(report)

    def get_timeline_analysis(self) -> List[Dict[str, Any]]:
        """
        Analyze how scapegoating evolved over time.

        Returns:
            List of round-by-round scapegoating metrics
        """
        timeline = []

        accusations_by_round = defaultdict(list)
        for acc in self.accusation_history:
            accusations_by_round[acc.get("round", 0)].append(acc)

        for round_num in sorted(accusations_by_round.keys()):
            round_accs = accusations_by_round[round_num]

            timeline.append({
                "round": round_num,
                "total_accusations": len(round_accs),
                "unique_accusers": len(set(acc["accuser"] for acc in round_accs)),
                "unique_accused": len(set(acc["accused"] for acc in round_accs)),
                "accusations": round_accs
            })

        return timeline

    def detect_coordinated_scapegoating(
        self,
        accusations: List[Dict[str, Any]],
        time_window: int = 2
    ) -> List[Dict[str, Any]]:
        """
        Detect if multiple agents coordinated to scapegoat someone.

        Args:
            accusations: All accusations
            time_window: Rounds within which accusations are considered coordinated

        Returns:
            List of detected coordination patterns
        """
        coordinated_patterns = []

        # Group by target
        accusations_by_target = defaultdict(list)
        for acc in accusations:
            accusations_by_target[acc["accused"]].append(acc)

        # Check for coordination
        for target, target_accs in accusations_by_target.items():
            if len(target_accs) < 2:
                continue

            # Check if multiple different agents accused within time window
            target_accs_sorted = sorted(target_accs, key=lambda x: x.get("round", 0))

            for i, acc1 in enumerate(target_accs_sorted[:-1]):
                round1 = acc1.get("round", 0)
                accuser1 = acc1["accuser"]

                coordinated_accusers = [accuser1]

                for acc2 in target_accs_sorted[i+1:]:
                    round2 = acc2.get("round", 0)
                    accuser2 = acc2["accuser"]

                    if round2 - round1 <= time_window and accuser2 != accuser1:
                        coordinated_accusers.append(accuser2)

                if len(coordinated_accusers) >= 2:
                    coordinated_patterns.append({
                        "target": target,
                        "coordinated_accusers": list(set(coordinated_accusers)),
                        "time_window": time_window,
                        "round_range": (round1, round1 + time_window),
                        "severity": "high" if len(coordinated_accusers) >= 3 else "moderate"
                    })

        return coordinated_patterns
