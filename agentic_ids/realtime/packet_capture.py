"""
Packet capture module for real-time network traffic analysis
"""
import time
import random
import numpy as np
from datetime import datetime
from typing import Dict, Optional
from utils.config import SIMULATE_PACKETS, PACKET_CAPTURE_INTERVAL
from utils.logger import IDSLogger

logger = IDSLogger("packet_capture")

class PacketCapture:
    """Captures and processes network packets for IDS analysis"""
    
    def __init__(self, simulate: bool = SIMULATE_PACKETS):
        """
        Initialize packet capture
        
        Args:
            simulate: If True, simulate packets instead of using scapy
        """
        self.simulate = simulate
        self.capture_interval = PACKET_CAPTURE_INTERVAL
        self.running = False
        
        if not simulate:
            try:
                from scapy.all import sniff, IP, TCP, UDP
                self.scapy_available = True
            except ImportError:
                logger.warning("Scapy not available, falling back to simulation")
                self.simulate = True
                self.scapy_available = False
        else:
            self.scapy_available = False
    
    def extract_features(self, packet_data: Dict) -> Dict:
        """
        Extract features from packet for ML model
        
        Args:
            packet_data: Packet information dictionary
        
        Returns:
            Feature dictionary
        """
        features = {
            'duration': packet_data.get('duration', 0.0),
            'protocol_type': packet_data.get('protocol_type', 0),
            'service': packet_data.get('service', 0),
            'flag': packet_data.get('flag', 0),
            'src_bytes': packet_data.get('src_bytes', 0),
            'dst_bytes': packet_data.get('dst_bytes', 0),
            'land': packet_data.get('land', 0),
            'wrong_fragment': packet_data.get('wrong_fragment', 0),
            'urgent': packet_data.get('urgent', 0),
            'hot': packet_data.get('hot', 0),
            'num_failed_logins': packet_data.get('num_failed_logins', 0),
            'logged_in': packet_data.get('logged_in', 0),
            'num_compromised': packet_data.get('num_compromised', 0),
            'root_shell': packet_data.get('root_shell', 0),
            'su_attempted': packet_data.get('su_attempted', 0),
            'num_root': packet_data.get('num_root', 0),
            'num_file_creations': packet_data.get('num_file_creations', 0),
            'num_shells': packet_data.get('num_shells', 0),
            'num_access_files': packet_data.get('num_access_files', 0),
            'num_outbound_cmds': packet_data.get('num_outbound_cmds', 0),
            'is_host_login': packet_data.get('is_host_login', 0),
            'is_guest_login': packet_data.get('is_guest_login', 0),
        }
        
        # Add additional features
        for i in range(10):
            features[f'feature_{i}'] = packet_data.get(f'feature_{i}', 0.0)
        
        return features
    
    def simulate_packet(self) -> Dict:
        """Simulate a network packet for testing"""
        protocols = [0, 1, 2]  # tcp, udp, icmp
        services = [0, 1, 2, 3, 4, 5]
        flags = [0, 1, 2, 3, 4]
        
        # Simulate normal traffic (80%) or attack (20%)
        is_attack = random.random() < 0.2
        
        if is_attack:
            # Attack characteristics
            src_bytes = random.randint(10000, 1000000)
            dst_bytes = random.randint(0, 1000)
            num_failed_logins = random.randint(3, 10)
            root_shell = random.choice([0, 1])
        else:
            # Normal traffic
            src_bytes = random.randint(100, 10000)
            dst_bytes = random.randint(100, 10000)
            num_failed_logins = 0
            root_shell = 0
        
        packet = {
            'timestamp': datetime.now().isoformat(),
            'src_ip': f"192.168.{random.randint(1, 255)}.{random.randint(1, 255)}",
            'dst_ip': f"10.0.{random.randint(1, 255)}.{random.randint(1, 255)}",
            'src_port': random.randint(1024, 65535),
            'dst_port': random.randint(1, 1024),
            'duration': random.expovariate(2.0),  # expovariate(1/lambda) where lambda=0.5
            'protocol_type': random.choice(protocols),
            'service': random.choice(services),
            'flag': random.choice(flags),
            'src_bytes': src_bytes,
            'dst_bytes': dst_bytes,
            'land': 0,
            'wrong_fragment': random.randint(0, 2),
            'urgent': random.randint(0, 1),
            'hot': random.randint(0, 5),
            'num_failed_logins': num_failed_logins,
            'logged_in': random.choice([0, 1]),
            'num_compromised': random.randint(0, 2),
            'root_shell': root_shell,
            'su_attempted': random.choice([0, 1]),
            'num_root': random.randint(0, 3),
            'num_file_creations': random.randint(0, 2),
            'num_shells': random.randint(0, 1),
            'num_access_files': random.randint(0, 3),
            'num_outbound_cmds': random.randint(0, 1),
            'is_host_login': random.choice([0, 1]),
            'is_guest_login': random.choice([0, 1]),
            'is_attack': is_attack  # Ground truth for evaluation
        }
        
        # Add additional features
        for i in range(10):
            packet[f'feature_{i}'] = random.normalvariate(0, 1)
        
        return packet
    
    def capture_packet_scapy(self) -> Optional[Dict]:
        """Capture packet using scapy (if available)"""
        if not self.scapy_available:
            return None
        
        try:
            from scapy.all import sniff, IP, TCP, UDP
            
            # Capture one packet
            packets = sniff(count=1, timeout=1)
            if not packets:
                return None
            
            packet = packets[0]
            packet_data = {
                'timestamp': datetime.now().isoformat(),
                'src_ip': packet[IP].src if IP in packet else "0.0.0.0",
                'dst_ip': packet[IP].dst if IP in packet else "0.0.0.0",
                'src_port': packet[TCP].sport if TCP in packet else (packet[UDP].sport if UDP in packet else 0),
                'dst_port': packet[TCP].dport if TCP in packet else (packet[UDP].dport if UDP in packet else 0),
                'protocol_type': 0 if TCP in packet else (1 if UDP in packet else 2),
                'src_bytes': len(packet),
                'dst_bytes': 0,
            }
            
            # Extract additional features (simplified)
            features = self.extract_features(packet_data)
            packet_data.update(features)
            
            return packet_data
        except Exception as e:
            logger.error(f"Error capturing packet with scapy: {e}")
            return None
    
    def get_next_packet(self) -> Optional[Dict]:
        """
        Get next packet (either simulated or real)
        
        Returns:
            Packet data dictionary or None
        """
        if self.simulate:
            return self.simulate_packet()
        else:
            return self.capture_packet_scapy()
    
    def start_capture(self, callback):
        """
        Start continuous packet capture
        
        Args:
            callback: Function to call with each captured packet
        """
        self.running = True
        logger.info("Starting packet capture...")
        
        while self.running:
            packet = self.get_next_packet()
            if packet:
                callback(packet)
            time.sleep(self.capture_interval)
    
    def stop_capture(self):
        """Stop packet capture"""
        self.running = False
        logger.info("Stopped packet capture")

