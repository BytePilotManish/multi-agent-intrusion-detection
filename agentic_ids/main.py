"""
Main entry point for Intelligent Multi-Agent Intrusion Detection System
"""
import asyncio
import signal
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from agents.detection_agent import DetectionAgent
from agents.response_agent import ResponseAgent
from agents.coordinator_agent import CoordinatorAgent
from agents.learning_agent import LearningAgent
from rl.qlearning import QLearningAgent
from utils.logger import IDSLogger
from utils.config import MODELS_DIR

logger = IDSLogger("main")

class IDSSystem:
    """Main IDS system orchestrating all agents"""
    
    def __init__(self, dataset_type: str = "nsl_kdd"):
        """
        Initialize IDS system
        
        Args:
            dataset_type: Dataset type for models ("nsl_kdd" or "cicids")
        """
        self.dataset_type = dataset_type
        self.running = False
        
        # Create message queues for agent communication
        self.detection_to_coordinator = asyncio.Queue()
        self.coordinator_to_response = asyncio.Queue()
        self.threat_data_queue = asyncio.Queue()
        
        # Initialize RL agent
        self.rl_agent = QLearningAgent(state_size=10)
        
        # Try to load existing Q-table
        q_table_path = MODELS_DIR / "q_table.json"
        if q_table_path.exists():
            self.rl_agent.load_q_table(q_table_path)
        
        # Initialize agents
        self.detection_agent = DetectionAgent(
            dataset_type=dataset_type,
            message_queue=self.detection_to_coordinator
        )
        
        self.response_agent = ResponseAgent(
            message_queue=self.coordinator_to_response,
            rl_agent=self.rl_agent
        )
        
        self.coordinator_agent = CoordinatorAgent(
            detection_queue=self.detection_to_coordinator,
            response_queue=self.coordinator_to_response,
            rl_agent=self.rl_agent
        )
        
        # Set API callback if API server is available
        self.api_callback = None
        
        self.learning_agent = LearningAgent(
            dataset_type=dataset_type,
            threat_data_queue=self.threat_data_queue
        )
        
        logger.info("IDS System initialized")
    
    async def start_system(self):
        """Start all agents"""
        self.running = True
        logger.info("="*60)
        logger.info("Starting Intelligent Multi-Agent IDS System")
        logger.info("="*60)
        
        # Start all agents concurrently
        tasks = [
            asyncio.create_task(self.detection_agent.start_detection()),
            asyncio.create_task(self.response_agent.start_response_agent()),
            asyncio.create_task(self.coordinator_agent.start_coordinator()),
            asyncio.create_task(self.learning_agent.start_learning_agent()),
        ]
        
        logger.info("All agents started")
        logger.info("System is running... Press Ctrl+C to stop")
        
        try:
            # Wait for all tasks
            await asyncio.gather(*tasks)
        except asyncio.CancelledError:
            logger.info("System shutdown initiated")
    
    async def stop_system(self):
        """Stop all agents gracefully"""
        logger.info("Stopping IDS System...")
        self.running = False
        
        # Stop all agents
        await self.detection_agent.stop_detection()
        await self.response_agent.stop_response_agent()
        await self.coordinator_agent.stop_coordinator()
        await self.learning_agent.stop_learning_agent()
        
        # Save Q-table
        q_table_path = MODELS_DIR / "q_table.json"
        self.rl_agent.save_q_table(q_table_path)
        
        # Print statistics
        self.print_statistics()
        
        logger.info("System stopped")
    
    def print_statistics(self):
        """Print system statistics"""
        logger.info("\n" + "="*60)
        logger.info("System Statistics")
        logger.info("="*60)
        
        detection_stats = self.detection_agent.get_statistics()
        response_stats = self.response_agent.get_statistics()
        coordinator_stats = self.coordinator_agent.get_statistics()
        learning_stats = self.learning_agent.get_statistics()
        
        logger.info(f"\nDetection Agent:")
        logger.info(f"  Packets analyzed: {detection_stats['packets_analyzed']}")
        logger.info(f"  Threats detected: {detection_stats['threats_detected']}")
        logger.info(f"  Threat rate: {detection_stats['threat_rate']:.2%}")
        
        logger.info(f"\nResponse Agent:")
        logger.info(f"  Actions taken: {response_stats['actions_taken']}")
        logger.info(f"  Blocked IPs: {response_stats['blocked_ips']}")
        logger.info(f"  Isolated nodes: {response_stats['isolated_nodes']}")
        
        logger.info(f"\nCoordinator Agent:")
        logger.info(f"  Threats processed: {coordinator_stats['threats_processed']}")
        logger.info(f"  Unique IPs: {coordinator_stats['unique_ips']}")
        logger.info(f"  Dynamic threshold: {coordinator_stats['dynamic_threshold']:.2f}")
        
        logger.info(f"\nLearning Agent:")
        logger.info(f"  Samples collected: {learning_stats['samples_collected']}")
        logger.info(f"  Ready for retrain: {learning_stats['ready_for_retrain']}")
        
        logger.info("\n" + "="*60)

def signal_handler(sig, frame):
    """Handle shutdown signals"""
    print("\nReceived shutdown signal")
    sys.exit(0)

async def main():
    """Main function"""
    # Parse command line arguments
    dataset_type = "nsl_kdd"
    if len(sys.argv) > 1:
        dataset_type = sys.argv[1]
        if dataset_type not in ["nsl_kdd", "cicids"]:
            print(f"Invalid dataset type: {dataset_type}. Using 'nsl_kdd'")
            dataset_type = "nsl_kdd"
    
    # Setup signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Create and start system
    ids_system = IDSSystem(dataset_type=dataset_type)
    
    try:
        await ids_system.start_system()
    except KeyboardInterrupt:
        logger.info("\nKeyboard interrupt received")
    finally:
        await ids_system.stop_system()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nShutting down...")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)

