"""
Response Agent - Takes automated response actions
"""
import asyncio
import json
import numpy as np
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from utils.logger import IDSLogger
from utils.config import RESPONSE_ACTIONS, LOGS_DIR
from rl.qlearning import QLearningAgent

logger = IDSLogger("response_agent")

class ResponseAgent:
    """Agent responsible for taking response actions"""
    
    def __init__(self, message_queue: asyncio.Queue = None, rl_agent: QLearningAgent = None):
        """
        Initialize Response Agent
        
        Args:
            message_queue: Queue for receiving commands from Coordinator
            rl_agent: Q-Learning agent for action selection
        """
        self.message_queue = message_queue or asyncio.Queue()
        self.rl_agent = rl_agent
        self.running = False
        self.actions_taken = []
        self.blocked_ips = set()
        self.isolated_nodes = set()
        self.action_log_file = LOGS_DIR / "response_actions.json"
    
    def block_ip(self, ip: str) -> bool:
        """
        Block an IP address
        
        Args:
            ip: IP address to block
        
        Returns:
            Success status
        """
        if ip not in self.blocked_ips:
            self.blocked_ips.add(ip)
            logger.warning(f"BLOCKED IP: {ip}")
            self._log_action("BLOCK_IP", {"ip": ip})
            return True
        return False
    
    def unblock_ip(self, ip: str) -> bool:
        """Unblock an IP address"""
        if ip in self.blocked_ips:
            self.blocked_ips.remove(ip)
            logger.info(f"UNBLOCKED IP: {ip}")
            self._log_action("UNBLOCK_IP", {"ip": ip})
            return True
        return False
    
    def isolate_node(self, ip: str) -> bool:
        """
        Isolate a network node
        
        Args:
            ip: IP address to isolate
        
        Returns:
            Success status
        """
        if ip not in self.isolated_nodes:
            self.isolated_nodes.add(ip)
            logger.warning(f"ISOLATED NODE: {ip}")
            self._log_action("ISOLATE_NODE", {"ip": ip})
            return True
        return False
    
    def terminate_session(self, ip: str, session_id: Optional[str] = None) -> bool:
        """
        Terminate a session
        
        Args:
            ip: IP address
            session_id: Optional session identifier
        
        Returns:
            Success status
        """
        logger.warning(f"TERMINATED SESSION: {ip} (session: {session_id})")
        self._log_action("TERMINATE_SESSION", {"ip": ip, "session_id": session_id})
        return True
    
    def send_alert(self, alert_data: Dict) -> bool:
        """
        Send alert notification
        
        Args:
            alert_data: Alert information
        
        Returns:
            Success status
        """
        logger.warning(f"ALERT: {json.dumps(alert_data)}")
        self._log_action("SEND_ALERT", alert_data)
        return True
    
    def flag_suspicious(self, ip: str, reason: str) -> bool:
        """
        Flag an IP as suspicious
        
        Args:
            ip: IP address
            reason: Reason for flagging
        
        Returns:
            Success status
        """
        logger.warning(f"FLAGGED SUSPICIOUS: {ip} - {reason}")
        self._log_action("FLAG_SUSPICIOUS", {"ip": ip, "reason": reason})
        return True
    
    def allow(self, ip: str) -> bool:
        """
        Allow traffic from IP (no action)
        
        Args:
            ip: IP address
        
        Returns:
            Success status
        """
        logger.debug(f"ALLOWED: {ip}")
        self._log_action("ALLOW", {"ip": ip})
        return True
    
    def _log_action(self, action: str, details: Dict):
        """Log action to file"""
        action_entry = {
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "details": details
        }
        self.actions_taken.append(action_entry)
        
        # Write to JSON log file
        try:
            with open(self.action_log_file, "a") as f:
                f.write(json.dumps(action_entry) + "\n")
        except Exception as e:
            logger.error(f"Failed to write action log: {e}")
    
    def select_action_rl(self, state: Dict) -> str:
        """
        Select action using RL agent
        
        Args:
            state: State vector (threat score, severity, etc.)
        
        Returns:
            Selected action
        """
        if self.rl_agent is None:
            # Fallback to rule-based selection
            threat_score = state.get('threat_score', 0)
            if threat_score >= 8.0:
                return "BLOCK_IP"
            elif threat_score >= 6.0:
                return "ISOLATE_NODE"
            elif threat_score >= 4.0:
                return "FLAG_SUSPICIOUS"
            elif threat_score >= 2.0:
                return "SEND_ALERT"
            else:
                return "ALLOW"
        
        # Convert state to numpy array for RL agent
        state_vector = [
            state.get('threat_score', 0) / 10.0,  # Normalize to 0-1
            state.get('severity', 0),
            state.get('anomaly_confidence', 0),
            state.get('signature_detected', 0),
            state.get('packet_count', 0) / 100.0,  # Normalize
        ]
        
        # Pad or truncate to match state size
        state_array = np.array(state_vector[:10] + [0] * (10 - len(state_vector)))
        
        action = self.rl_agent.select_action(state_array, training=True)
        return action
    
    async def execute_action(self, action: str, context: Dict) -> Dict:
        """
        Execute a response action
        
        Args:
            action: Action to execute
            context: Context information (IP, threat details, etc.)
        
        Returns:
            Action result
        """
        ip = context.get('ip', 'unknown')
        result = {"action": action, "ip": ip, "success": False, "timestamp": datetime.now().isoformat()}
        
        try:
            if action == "BLOCK_IP":
                result["success"] = self.block_ip(ip)
            elif action == "ALLOW":
                result["success"] = self.allow(ip)
            elif action == "ISOLATE_NODE":
                result["success"] = self.isolate_node(ip)
            elif action == "FLAG_SUSPICIOUS":
                reason = context.get('reason', 'Threat detected')
                result["success"] = self.flag_suspicious(ip, reason)
            elif action == "SEND_ALERT":
                result["success"] = self.send_alert(context)
            elif action == "TERMINATE_SESSION":
                session_id = context.get('session_id')
                result["success"] = self.terminate_session(ip, session_id)
            else:
                logger.error(f"Unknown action: {action}")
                result["success"] = False
            
            logger.info(f"Executed action: {action} for IP: {ip} - Success: {result['success']}")
            
        except Exception as e:
            logger.error(f"Error executing action {action}: {e}")
            result["error"] = str(e)
        
        return result
    
    async def process_command(self, command: Dict):
        """
        Process command from Coordinator Agent
        
        Args:
            command: Command dictionary with action and context
        """
        action = command.get('action')
        context = command.get('context', {})
        
        # If action not specified, use RL to select
        if action is None and self.rl_agent is not None:
            action = self.select_action_rl(context)
            logger.info(f"RL selected action: {action}")
        
        result = await self.execute_action(action, context)
        return result
    
    async def start_response_agent(self):
        """Start response agent loop"""
        self.running = True
        logger.info("Response Agent started")
        
        while self.running:
            try:
                # Wait for command from coordinator
                command = await asyncio.wait_for(self.message_queue.get(), timeout=1.0)
                await self.process_command(command)
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"Error in response agent loop: {e}")
    
    async def stop_response_agent(self):
        """Stop response agent"""
        self.running = False
        logger.info("Response Agent stopped")
        logger.info(f"Total actions taken: {len(self.actions_taken)}")
        logger.info(f"Blocked IPs: {len(self.blocked_ips)}")
        logger.info(f"Isolated nodes: {len(self.isolated_nodes)}")
    
    def get_statistics(self) -> Dict:
        """Get agent statistics"""
        return {
            "actions_taken": len(self.actions_taken),
            "blocked_ips": len(self.blocked_ips),
            "isolated_nodes": len(self.isolated_nodes),
            "recent_actions": self.actions_taken[-10:] if self.actions_taken else []
        }

