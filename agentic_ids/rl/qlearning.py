"""
Q-Learning implementation for IDS response selection
"""
import numpy as np
import json
from pathlib import Path
from utils.config import (
    RL_LEARNING_RATE, RL_DISCOUNT_FACTOR, RL_EXPLORATION_RATE,
    RL_EXPLORATION_DECAY, RL_MIN_EXPLORATION, RESPONSE_ACTIONS
)
from rl.reward_policy import RewardPolicy

class QLearningAgent:
    """Q-Learning agent for selecting optimal response actions"""
    
    def __init__(self, state_size: int = 10):
        """
        Initialize Q-Learning agent
        
        Args:
            state_size: Number of state features (threat score, severity, etc.)
        """
        self.state_size = state_size
        self.action_size = len(RESPONSE_ACTIONS)
        self.actions = RESPONSE_ACTIONS
        
        # Q-table: state -> action -> Q-value
        # Using state discretization for manageable Q-table size
        self.q_table = {}
        
        # RL parameters
        self.learning_rate = RL_LEARNING_RATE
        self.discount_factor = RL_DISCOUNT_FACTOR
        self.exploration_rate = RL_EXPLORATION_RATE
        self.exploration_decay = RL_EXPLORATION_DECAY
        self.min_exploration = RL_MIN_EXPLORATION
        
        # Reward policy
        self.reward_policy = RewardPolicy()
        
        # Statistics
        self.total_rewards = []
        self.episode_rewards = []
    
    def _discretize_state(self, state: np.ndarray) -> str:
        """
        Discretize continuous state to string key for Q-table
        
        Args:
            state: Continuous state vector
        
        Returns:
            Discretized state string
        """
        # Simple discretization: round to 2 decimal places and concatenate
        if len(state) > self.state_size:
            state = state[:self.state_size]
        elif len(state) < self.state_size:
            state = np.pad(state, (0, self.state_size - len(state)), 'constant')
        
        # Discretize by binning
        discretized = []
        for val in state:
            # Bin into 5 levels
            bin_val = int(np.clip(val * 5, 0, 4))
            discretized.append(str(bin_val))
        
        return "_".join(discretized)
    
    def _get_q_value(self, state_key: str, action: str) -> float:
        """Get Q-value for state-action pair"""
        if state_key not in self.q_table:
            self.q_table[state_key] = {action: 0.0 for action in self.actions}
        if action not in self.q_table[state_key]:
            self.q_table[state_key][action] = 0.0
        return self.q_table[state_key][action]
    
    def _set_q_value(self, state_key: str, action: str, value: float):
        """Set Q-value for state-action pair"""
        if state_key not in self.q_table:
            self.q_table[state_key] = {action: 0.0 for action in self.actions}
        self.q_table[state_key][action] = value
    
    def select_action(self, state: np.ndarray, training: bool = True) -> str:
        """
        Select action using epsilon-greedy policy
        
        Args:
            state: Current state vector
            training: Whether in training mode (affects exploration)
        
        Returns:
            Selected action
        """
        state_key = self._discretize_state(state)
        
        # Exploration
        if training and np.random.random() < self.exploration_rate:
            return np.random.choice(self.actions)
        
        # Exploitation: select action with highest Q-value
        q_values = [self._get_q_value(state_key, action) for action in self.actions]
        best_action_idx = np.argmax(q_values)
        return self.actions[best_action_idx]
    
    def update_q_value(self, state: np.ndarray, action: str, reward: float, 
                      next_state: np.ndarray = None, done: bool = False):
        """
        Update Q-value using Q-learning formula
        
        Q(s,a) = Q(s,a) + α[r + γ * max(Q(s',a')) - Q(s,a)]
        """
        state_key = self._discretize_state(state)
        current_q = self._get_q_value(state_key, action)
        
        if done or next_state is None:
            # Terminal state or no next state
            target_q = reward
        else:
            next_state_key = self._discretize_state(next_state)
            # Max Q-value for next state
            next_q_values = [self._get_q_value(next_state_key, a) for a in self.actions]
            max_next_q = max(next_q_values) if next_q_values else 0.0
            target_q = reward + self.discount_factor * max_next_q
        
        # Update Q-value
        new_q = current_q + self.learning_rate * (target_q - current_q)
        self._set_q_value(state_key, action, new_q)
    
    def decay_exploration(self):
        """Decay exploration rate"""
        self.exploration_rate = max(
            self.min_exploration,
            self.exploration_rate * self.exploration_decay
        )
    
    def save_q_table(self, filepath: Path):
        """Save Q-table to file"""
        with open(filepath, 'w') as f:
            json.dump(self.q_table, f, indent=2)
        print(f"Q-table saved to {filepath}")
    
    def load_q_table(self, filepath: Path):
        """Load Q-table from file"""
        try:
            with open(filepath, 'r') as f:
                self.q_table = json.load(f)
            print(f"Q-table loaded from {filepath}")
        except FileNotFoundError:
            print(f"Q-table file not found, starting with empty Q-table")
    
    def get_statistics(self) -> dict:
        """Get learning statistics"""
        return {
            'exploration_rate': self.exploration_rate,
            'q_table_size': len(self.q_table),
            'total_episodes': len(self.episode_rewards),
            'avg_reward': np.mean(self.episode_rewards) if self.episode_rewards else 0.0
        }

