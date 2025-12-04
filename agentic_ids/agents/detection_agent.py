"""
Detection Agent - Analyzes network traffic in real-time
"""
import asyncio
import json
from datetime import datetime
from typing import Dict, Optional
from utils.logger import IDSLogger
from realtime.packet_capture import PacketCapture
from realtime.realtime_detection import RealtimeDetectionEngine

logger = IDSLogger("detection_agent")

class DetectionAgent:
    """Agent responsible for detecting threats in network traffic"""
    
    def __init__(self, dataset_type: str = "nsl_kdd", message_queue: asyncio.Queue = None):
        """
        Initialize Detection Agent
        
        Args:
            dataset_type: Dataset type for model ("nsl_kdd" or "cicids")
            message_queue: Queue for sending messages to Coordinator
        """
        self.dataset_type = dataset_type
        self.message_queue = message_queue or asyncio.Queue()
        self.packet_capture = PacketCapture()
        self.detection_engine = RealtimeDetectionEngine(dataset_type)
        self.running = False
        self.packets_analyzed = 0
        self.threats_detected = 0
    
    async def send_to_coordinator(self, event: Dict):
        """Send detection event to Coordinator Agent"""
        # Calculate severity from threat_score (0-10 scale)
        threat_score = event['threat_score']
        # Map threat_score to severity: 0-2=Low(1), 2-4=Low(2), 4-6=Medium(5), 6-8=High(7), 8-10=Critical(9)
        if threat_score >= 8:
            severity = 9  # Critical
        elif threat_score >= 6:
            severity = 7  # High
        elif threat_score >= 4:
            severity = 5  # Medium
        elif threat_score >= 2:
            severity = 2  # Low-Medium
        else:
            severity = 1  # Low
        
        message = {
            "source": "detection_agent",
            "event_type": "THREAT_DETECTED" if event['threat_detected'] else "NORMAL_TRAFFIC",
            "severity": severity,  # Use calculated severity from threat_score
            "ip": event.get('src_ip', 'unknown'),
            "dst_ip": event.get('dst_ip', 'unknown'),
            "features": event.get('features', {}),
            "timestamp": event.get('timestamp', datetime.now().isoformat()),
            "threat_score": threat_score,
            "anomaly_detected": event['anomaly_detected'],
            "signature_detected": event['signature_detected'],
            "anomaly_confidence": event.get('anomaly_confidence', 0),  # Include at top level
            "details": {
                "anomaly_confidence": event['anomaly_confidence'],
                "severity": severity,
                "prediction": event.get('prediction', 0)
            }
        }
        
        await self.message_queue.put(message)
        logger.info(f"Sent {message['event_type']} to coordinator (threat_score: {threat_score:.2f}, severity: {severity}, confidence: {message['anomaly_confidence']:.2%})")
    
    def analyze_packet(self, packet: Dict) -> Dict:
        """
        Analyze a single packet
        
        Args:
            packet: Packet data dictionary
        
        Returns:
            Detection result
        """
        result = self.detection_engine.analyze_packet(packet)
        self.packets_analyzed += 1
        
        if result['threat_detected']:
            self.threats_detected += 1
            logger.warning(
                f"Threat detected! IP: {result['src_ip']}, "
                f"Score: {result['threat_score']:.2f}"
            )
        
        return result
    
    async def process_packet(self, packet: Dict):
        """Process packet and send results to coordinator"""
        result = self.analyze_packet(packet)
        
        # Send all results to coordinator (or only threats, depending on configuration)
        if result['threat_detected'] or result['threat_score'] > 5.0:
            await self.send_to_coordinator(result)
    
    async def start_detection(self):
        """Start continuous detection loop"""
        self.running = True
        logger.info("Detection Agent started")
        
        # Create a queue for packets from the thread
        packet_queue = asyncio.Queue()
        
        # Get the current event loop to pass to the thread
        loop = asyncio.get_running_loop()
        
        def packet_callback(packet: Dict):
            """Callback for packet capture - puts packet in queue"""
            if self.running:
                try:
                    # Use call_soon_threadsafe to schedule coroutine from thread
                    loop.call_soon_threadsafe(packet_queue.put_nowait, packet)
                except Exception as e:
                    logger.error(f"Error queuing packet: {e}")
        
        # Start packet capture in background
        import threading
        capture_thread = threading.Thread(
            target=self.packet_capture.start_capture,
            args=(packet_callback,),
            daemon=True
        )
        capture_thread.start()
        
        # Process packets from queue
        while self.running:
            try:
                # Wait for packet with timeout
                packet = await asyncio.wait_for(packet_queue.get(), timeout=1.0)
                await self.process_packet(packet)
            except asyncio.TimeoutError:
                continue
            except Exception as e:
                logger.error(f"Error processing packet: {e}")
    
    async def stop_detection(self):
        """Stop detection"""
        self.running = False
        self.packet_capture.stop_capture()
        logger.info("Detection Agent stopped")
        logger.info(f"Total packets analyzed: {self.packets_analyzed}")
        logger.info(f"Total threats detected: {self.threats_detected}")
    
    def get_statistics(self) -> Dict:
        """Get agent statistics"""
        return {
            "packets_analyzed": self.packets_analyzed,
            "threats_detected": self.threats_detected,
            "threat_rate": self.threats_detected / max(self.packets_analyzed, 1)
        }

