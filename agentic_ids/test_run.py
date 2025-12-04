"""
Test script to run IDS system for a few seconds to verify it works
"""
import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from main import IDSSystem

async def test_run():
    """Run IDS system for 10 seconds"""
    print("="*60)
    print("Starting IDS System Test Run")
    print("="*60)
    
    ids_system = IDSSystem(dataset_type="nsl_kdd")
    
    try:
        # Start system
        start_task = asyncio.create_task(ids_system.start_system())
        
        # Wait for 10 seconds
        await asyncio.sleep(10)
        
        print("\n" + "="*60)
        print("Test completed - stopping system...")
        print("="*60)
        
        # Stop system
        await ids_system.stop_system()
        
        # Cancel the start task
        start_task.cancel()
        try:
            await start_task
        except asyncio.CancelledError:
            pass
            
        print("\n[SUCCESS] System test completed successfully!")
        
    except Exception as e:
        print(f"\n[ERROR] Error during test: {e}")
        import traceback
        traceback.print_exc()
        await ids_system.stop_system()

if __name__ == "__main__":
    try:
        asyncio.run(test_run())
    except KeyboardInterrupt:
        print("\nTest interrupted by user")
    except Exception as e:
        print(f"\nFatal error: {e}")
        import traceback
        traceback.print_exc()

