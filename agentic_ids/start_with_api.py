"""
Start IDS system with API server
This runs both the IDS system and API server together
"""
import asyncio
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from main import IDSSystem
from api_server import app, initialize_ids_system, on_threat_detected, ids_system
import uvicorn

async def run_system():
    """Run IDS system"""
    system = IDSSystem(dataset_type="nsl_kdd")
    
    # Set API callback
    system.coordinator_agent.api_callback = on_threat_detected
    
    try:
        await system.start_system()
    except KeyboardInterrupt:
        print("\nStopping IDS system...")
        await system.stop_system()

if __name__ == "__main__":
    # Initialize API server's IDS system
    initialize_ids_system()
    
    # Set callback
    if ids_system:
        ids_system.coordinator_agent.api_callback = on_threat_detected
    
    # Start API server
    print("Starting API server on http://localhost:8000")
    print("Starting IDS system...")
    
    # Run both in parallel
    import threading
    
    def run_uvicorn():
        uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
    
    # Start API server in thread
    api_thread = threading.Thread(target=run_uvicorn, daemon=True)
    api_thread.start()
    
    # Run IDS system in main thread
    try:
        if ids_system:
            asyncio.run(ids_system.start_system())
        else:
            asyncio.run(run_system())
    except KeyboardInterrupt:
        print("\nShutting down...")

