"""
Coordinator Agent - Orchestrates detection and response
"""
import asyncio
import json
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional
from collections import deque
from utils.logger import IDSLogger
from utils.config import DETECTION_THRESHOLD
from rl.qlearning import QLearningAgent
from rl.reward_policy import RewardPolicy

logger = IDSLogger("coordinator_agent")

class CoordinatorAgent:
    """Agent that coordinates detection and response actions"""
    
    def __init__(self, detection_queue: asyncio.Queue = None, 
                 response_queue: asyncio.Queue = None,
                 rl_agent: QLearningAgent = None):
        """
        Initialize Coordinator Agent
        
        Args:
            detection_queue: Queue for receiving events from Detection Agent
            response_queue: Queue for sending commands to Response Agent
            rl_agent: Q-Learning agent for action selection
        """
        self.detection_queue = detection_queue or asyncio.Queue()
        self.response_queue = response_queue or asyncio.Queue()
        self.rl_agent = rl_agent
        self.running = False
        
        # Global analysis state
        self.threat_history = deque(maxlen=1000)  # Last 1000 threats
        self.ip_threat_counts = {}  # Track threat frequency per IP
        self.dynamic_threshold = DETECTION_THRESHOLD
        self.prioritized_threats = []
        
        # RL and reward tracking
        self.reward_policy = RewardPolicy()
        self.action_outcomes = []  # Track outcomes for RL learning
    
    def analyze_global_threats(self, event: Dict) -> Dict:
        """
        Perform global analysis on threat event
        
        Args:
            event: Threat event from Detection Agent
        
        Returns:
            Enhanced event with global analysis
        """
        ip = event.get('ip', 'unknown')
        threat_score = event.get('threat_score', 0)
        
        # Update IP threat count
        if ip not in self.ip_threat_counts:
            self.ip_threat_counts[ip] = 0
        self.ip_threat_counts[ip] += 1
        
        # Add to threat history
        self.threat_history.append({
            'ip': ip,
            'threat_score': threat_score,
            'timestamp': event.get('timestamp', datetime.now().isoformat()),
            'severity': event.get('severity', 0)
        })
        
        # Calculate priority
        threat_frequency = self.ip_threat_counts[ip]
        priority = threat_score + (threat_frequency * 0.5)  # Boost priority for repeat offenders
        
        enhanced_event = event.copy()
        enhanced_event['priority'] = priority
        enhanced_event['threat_frequency'] = threat_frequency
        
        # Ensure severity is properly set from threat_score if not already set
        if 'severity' not in enhanced_event or enhanced_event.get('severity', 0) == 0:
            # Map threat_score to severity: 0-2=Low(1), 2-4=Low(2), 4-6=Medium(5), 6-8=High(7), 8-10=Critical(9)
            if threat_score >= 8:
                enhanced_event['severity'] = 9  # Critical
            elif threat_score >= 6:
                enhanced_event['severity'] = 7  # High
            elif threat_score >= 4:
                enhanced_event['severity'] = 5  # Medium
            elif threat_score >= 2:
                enhanced_event['severity'] = 2  # Low-Medium
            else:
                enhanced_event['severity'] = 1  # Low
        
        # Extract anomaly_confidence from details if it exists
        if 'details' in enhanced_event and isinstance(enhanced_event['details'], dict):
            if 'anomaly_confidence' in enhanced_event['details']:
                enhanced_event['anomaly_confidence'] = enhanced_event['details']['anomaly_confidence']
            # Don't override severity from details if we just calculated it
        
        # Ensure anomaly_confidence exists (default to 0 if not found)
        if 'anomaly_confidence' not in enhanced_event:
            enhanced_event['anomaly_confidence'] = event.get('anomaly_confidence', 0)
        
        enhanced_event['global_analysis'] = {
            'recent_threats': len([t for t in self.threat_history if t['ip'] == ip]),
            'avg_threat_score': self._calculate_avg_threat_score(ip)
        }
        
        return enhanced_event
    
    def _calculate_avg_threat_score(self, ip: str) -> float:
        """Calculate average threat score for an IP"""
        ip_threats = [t for t in self.threat_history if t['ip'] == ip]
        if not ip_threats:
            return 0.0
        return sum(t['threat_score'] for t in ip_threats) / len(ip_threats)
    
    def adjust_detection_threshold(self):
        """
        Dynamically adjust detection threshold based on recent activity
        """
        if len(self.threat_history) < 10:
            return
        
        recent_threats = list(self.threat_history)[-100:]
        avg_threat_score = sum(t['threat_score'] for t in recent_threats) / len(recent_threats)
        
        # Adjust threshold: if too many low-threat events, raise threshold
        # If many high-threat events, lower threshold slightly
        if avg_threat_score < 3.0:
            self.dynamic_threshold = min(0.9, self.dynamic_threshold + 0.01)
        elif avg_threat_score > 7.0:
            self.dynamic_threshold = max(0.5, self.dynamic_threshold - 0.01)
        
        logger.debug(f"Adjusted detection threshold to {self.dynamic_threshold:.2f}")
    
    def select_best_action(self, event: Dict) -> str:
        """
        Select best response action using RL or rule-based logic
        
        Args:
            event: Threat event
        
        Returns:
            Selected action
        """
        threat_score = event.get('threat_score', 0)
        severity = event.get('severity', 0)
        threat_frequency = event.get('threat_frequency', 0)
        priority = event.get('priority', threat_score)
        
        # Improved rule-based action selection
        # Use threat_score as primary factor, frequency as secondary
        if threat_score >= 8.5 or (threat_score >= 7.0 and threat_frequency >= 3):
            return "BLOCK_IP"
        elif threat_score >= 7.0 or (threat_score >= 5.0 and threat_frequency >= 3):
            return "ISOLATE_NODE"
        elif threat_score >= 5.0 or (threat_score >= 3.0 and threat_frequency >= 2):
            return "FLAG_SUSPICIOUS"
        elif threat_score >= 3.0:
            return "SEND_ALERT"
        elif threat_score >= 1.0:
            return "MONITOR"
        else:
            return "ALLOW"
        
        # Note: RL agent disabled for now to use improved rule-based logic
        # If RL agent is needed, uncomment below:
        # if self.rl_agent is not None:
        #     state_vector = [
        #         event.get('threat_score', 0) / 10.0,
        #         event.get('severity', 0) / 10.0,
        #         event.get('priority', 0) / 10.0,
        #         min(event.get('threat_frequency', 0) / 10.0, 1.0),
        #         event.get('anomaly_confidence', 0),
        #         event.get('signature_detected', 0),
        #     ]
        #     state_array = np.array(state_vector[:10] + [0] * (10 - len(state_vector)))
        #     action = self.rl_agent.select_action(state_array, training=True)
        #     return action
    
    def update_rl_policy(self, action: str, event: Dict, outcome: str):
        """
        Update RL policy based on action outcome
        
        Args:
            action: Action taken
            event: Original threat event
            outcome: Outcome (attack_mitigated, false_positive, etc.)
        """
        if self.rl_agent is None:
            return
        
        # Calculate reward
        reward = self.reward_policy.calculate_reward(action, outcome)
        
        # Get state
        state_vector = [
            event.get('threat_score', 0) / 10.0,
            event.get('severity', 0),
            event.get('priority', 0) / 10.0,
            event.get('threat_frequency', 0) / 10.0,
            event.get('anomaly_confidence', 0),
            event.get('signature_detected', 0),
        ]
        
        state_array = np.array(state_vector[:10] + [0] * (10 - len(state_vector)))
        
        # Update Q-value (simplified - no next state for now)
        self.rl_agent.update_q_value(state_array, action, reward, done=True)
        
        # Decay exploration
        self.rl_agent.decay_exploration()
        
        logger.debug(f"Updated RL policy: action={action}, outcome={outcome}, reward={reward}")
    
    async def process_threat_event(self, event: Dict):
        """
        Process threat event from Detection Agent
        
        Args:
            event: Threat event
        """
        # Global analysis
        enhanced_event = self.analyze_global_threats(event)
        
        # Adjust thresholds
        self.adjust_detection_threshold()
        
        # Select action
        action = self.select_best_action(enhanced_event)
        
        logger.info(
            f"Coordinator: Threat from {enhanced_event.get('ip')} - "
            f"Score: {enhanced_event.get('threat_score'):.2f}, "
            f"Priority: {enhanced_event.get('priority', 0):.2f}, "
            f"Action: {action}"
        )
        
        # Send command to Response Agent
        command = {
            "action": action,
            "context": enhanced_event,
            "timestamp": datetime.now().isoformat()
        }
        
        await self.response_queue.put(command)
        
        # Store for outcome tracking
        self.action_outcomes.append({
            "event": enhanced_event,
            "action": action,
            "timestamp": datetime.now().isoformat()
        })
        
        # Notify API server if callback is set
        if hasattr(self, 'api_callback') and self.api_callback:
            try:
                self.api_callback({
                    **enhanced_event,
                    "action": action,
                    "event_type": "THREAT_DETECTED"
                })
            except Exception as e:
                logger.error(f"Error calling API callback: {e}")
    
    async def receive_feedback(self, feedback: Dict):
        """
        Receive feedback on action outcomes
        
        Args:
            feedback: Feedback with action, outcome, etc.
        """
        action = feedback.get('action')
        outcome = feedback.get('outcome')
        event = feedback.get('event')
        
        if event and action:
            self.update_rl_policy(action, event, outcome)
            logger.info(f"Received feedback: action={action}, outcome={outcome}")
    
    async def start_coordinator(self):
        """Start coordinator agent loop"""
        self.running = True
        logger.info("Coordinator Agent started")
        
        while self.running:
            try:
                # Wait for event from Detection Agent
                event = await asyncio.wait_for(self.detection_queue.get(), timeout=1.0)
                
                if event.get('event_type') == 'THREAT_DETECTED':
                    await self.process_threat_event(event)
                elif event.get('event_type') == 'FEEDBACK':
                    await self.receive_feedback(event)
                    
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"Error in coordinator loop: {e}")
    
    async def stop_coordinator(self):
        """Stop coordinator agent"""
        self.running = False
        logger.info("Coordinator Agent stopped")
        logger.info(f"Total threats processed: {len(self.threat_history)}")
        logger.info(f"Unique IPs tracked: {len(self.ip_threat_counts)}")
    
    def get_statistics(self) -> Dict:
        """Get agent statistics"""
        return {
            "threats_processed": len(self.threat_history),
            "unique_ips": len(self.ip_threat_counts),
            "dynamic_threshold": self.dynamic_threshold,
            "actions_commanded": len(self.action_outcomes)
        }

