"""
Start API server with IDS system
"""
import asyncio
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from api_server import app, initialize_ids_system, ids_system
import uvicorn

async def main():
    """Main function to start API server"""
    # Initialize IDS system
    initialize_ids_system()
    
    # Start IDS system in background
    if ids_system:
        logger = __import__('utils.logger', fromlist=['IDSLogger']).IDSLogger("start_api")
        logger.info("Starting IDS system in background...")
        asyncio.create_task(ids_system.start_system())
    
    # Start API server
    config = uvicorn.Config(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
    server = uvicorn.Server(config)
    await server.serve()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nShutting down API server...")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

