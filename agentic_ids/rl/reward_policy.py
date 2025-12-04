"""
Reward policy for Reinforcement Learning in IDS
"""
from utils.config import REWARDS

class RewardPolicy:
    """Defines reward structure for RL agent"""
    
    def __init__(self):
        self.rewards = REWARDS
    
    def calculate_reward(self, action: str, outcome: str) -> float:
        """
        Calculate reward based on action and outcome
        
        Args:
            action: Action taken (BLOCK_IP, ALLOW, etc.)
            outcome: Outcome type (attack_mitigated, false_positive, attack_not_mitigated, correct_allow)
        
        Returns:
            Reward value
        """
        if outcome == "attack_mitigated":
            return self.rewards["attack_mitigated"]
        elif outcome == "false_positive":
            return self.rewards["false_positive"]
        elif outcome == "attack_not_mitigated":
            return self.rewards["attack_not_mitigated"]
        elif outcome == "correct_allow":
            return self.rewards["correct_allow"]
        else:
            return 0.0
    
    def determine_outcome(self, action: str, is_attack: bool, threat_detected: bool) -> str:
        """
        Determine outcome based on action and ground truth
        
        Args:
            action: Action taken
            is_attack: Whether it was actually an attack
            threat_detected: Whether threat was detected
        
        Returns:
            Outcome string
        """
        if action == "ALLOW":
            if is_attack:
                return "attack_not_mitigated"
            else:
                return "correct_allow"
        else:  # BLOCK_IP, ISOLATE_NODE, etc.
            if is_attack:
                return "attack_mitigated"
            else:
                return "false_positive"

