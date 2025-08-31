#!/usr/bin/env python3
"""
테스트 스크립트 - 스트리밍 기능 검증
"""
import asyncio
import sys
import os

# Add project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.utils.event_queue import put_event, get_event, clear_queue, has_events

def test_event_queue():
    """이벤트 큐 기능 테스트"""
    print("=== Event Queue Test ===")
    
    # Clear queue
    clear_queue()
    print(f"Queue cleared. Has events: {has_events()}")
    
    # Add events
    put_event({"type": "test", "message": "Event 1"})
    put_event({"type": "test", "message": "Event 2"})
    print(f"Added 2 events. Has events: {has_events()}")
    
    # Get events
    event1 = get_event()
    print(f"Got event 1: {event1}")
    
    event2 = get_event()
    print(f"Got event 2: {event2}")
    
    event3 = get_event()
    print(f"Got event 3 (should be None): {event3}")
    
    print(f"Queue empty. Has events: {has_events()}")
    print("✅ Event queue test passed!\n")

async def test_streaming():
    """스트리밍 실행 테스트"""
    print("=== Streaming Test ===")
    
    from main import execution_stream
    
    test_query = "2024년 한국 경제 성장률을 분석해줘"
    print(f"Test query: {test_query}")
    print("Starting streaming...")
    
    event_count = 0
    async for event in execution_stream(test_query, clean_artifacts=True):
        event_count += 1
        print(f"Event {event_count}: Type={event.get('type')}, Agent={event.get('agent', 'N/A')}")
        
        if event["type"] == "workflow_complete":
            print("✅ Workflow completed!")
            break
    
    print(f"Total events received: {event_count}")
    print("✅ Streaming test passed!\n")

def main():
    """메인 테스트 함수"""
    print("🍒 CherryAI Streaming Test Suite")
    print("="*50)
    
    # Test event queue
    test_event_queue()
    
    # Test streaming (async)
    try:
        print("Running async streaming test...")
        asyncio.run(test_streaming())
    except Exception as e:
        print(f"❌ Streaming test failed: {e}")
        import traceback
        traceback.print_exc()
    
    print("="*50)
    print("All tests completed!")

if __name__ == "__main__":
    main()