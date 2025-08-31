"""
Enhanced CherryAI Event Queue with UI Synchronization
Real-time streaming events for UI updates with AWS manus patterns
"""

import threading
from collections import deque
from datetime import datetime
from typing import Dict, Any, Optional

# Import the new UI sync system
from src.utils.ui_sync import get_ui_sync

# Legacy 글로벌 이벤트 큐 (backward compatibility)
_global_event_queue = deque()
_queue_lock = threading.Lock()

def put_event(event: Dict[str, Any]) -> None:
    """
    Enhanced event emission with UI sync integration
    
    Args:
        event: 큐에 추가할 이벤트 딕셔너리
    """
    # Add timestamp if not present
    if 'timestamp' not in event:
        event['timestamp'] = datetime.now().isoformat()
    
    # Legacy queue (for backward compatibility)
    with _queue_lock:
        _global_event_queue.append(event)
    
    # New UI sync system - emit to real-time UI updates
    try:
        ui_sync = get_ui_sync()
        ui_sync.emit_event(event)
    except Exception as e:
        print(f"⚠️  UI sync event emission error: {e}")

def get_event() -> Optional[Dict[str, Any]]:
    """큐에서 이벤트 가져오기 (non-blocking)
    
    Returns:
        이벤트 딕셔너리 또는 None
    """
    with _queue_lock:
        if _global_event_queue:
            return _global_event_queue.popleft()
        return None

def has_events() -> bool:
    """큐에 이벤트가 있는지 확인
    
    Returns:
        이벤트 존재 여부
    """
    with _queue_lock:
        return len(_global_event_queue) > 0

def clear_queue() -> None:
    """Enhanced queue clearing with UI sync reset"""
    with _queue_lock:
        _global_event_queue.clear()
    
    # Clear UI sync state
    try:
        from src.utils.ui_sync import clear_ui_state
        clear_ui_state()
    except Exception as e:
        print(f"⚠️  UI sync state clear error: {e}")

def get_queue_size() -> int:
    """현재 큐 크기 반환
    
    Returns:
        큐에 있는 이벤트 수
    """
    with _queue_lock:
        return len(_global_event_queue)

def get_all_events() -> list:
    """Get all events and clear the queue"""
    events = []
    with _queue_lock:
        while _global_event_queue:
            events.append(_global_event_queue.popleft())
    return events

def update_ui_containers(containers: Dict[str, Any]):
    """Update UI containers for real-time sync"""
    try:
        ui_sync = get_ui_sync()
        ui_sync.register_containers(containers)
        ui_sync.start_monitoring()
    except Exception as e:
        print(f"⚠️  UI container registration error: {e}")

def process_ui_events(timeout: float = 0.1) -> int:
    """Process UI events and return count of processed events"""
    try:
        ui_sync = get_ui_sync()
        return ui_sync.update_ui(timeout)
    except Exception as e:
        print(f"⚠️  UI event processing error: {e}")
        return 0

def get_ui_status() -> Dict[str, Any]:
    """Get current UI synchronization status"""
    try:
        ui_sync = get_ui_sync()
        return ui_sync.get_status_summary()
    except Exception as e:
        print(f"⚠️  UI status retrieval error: {e}")
        return {}