"""
Enhanced UI Synchronization System for CherryAI
Real-time event handling for Streamlit interface with AWS manus patterns
"""
import time
import threading
from datetime import datetime
from typing import Dict, Any, List, Optional, Callable
from queue import Queue, Empty
import streamlit as st

class UIEventManager:
    """
    Manages real-time UI events and synchronization with Streamlit
    Based on AWS manus patterns for enterprise UI coordination
    """
    
    def __init__(self):
        """Initialize UI event manager"""
        self.event_queue = Queue()
        self.ui_handlers = {}
        self.agent_status = {}
        self.tool_data = {}
        self.is_active = False
        self._lock = threading.Lock()
        
    def register_handler(self, event_type: str, handler: Callable[[Dict[str, Any]], None]):
        """Register event handler for specific event type"""
        if event_type not in self.ui_handlers:
            self.ui_handlers[event_type] = []
        self.ui_handlers[event_type].append(handler)
    
    def emit_event(self, event: Dict[str, Any]):
        """Emit UI event to the queue"""
        event['timestamp'] = datetime.now().isoformat()
        event['thread_id'] = threading.current_thread().ident
        
        with self._lock:
            self.event_queue.put(event)
    
    def process_events(self, timeout: float = 0.1) -> List[Dict[str, Any]]:
        """Process all pending events from queue"""
        events = []
        start_time = time.time()
        
        while True:
            try:
                if time.time() - start_time > timeout:
                    break
                    
                event = self.event_queue.get_nowait()
                events.append(event)
                
                # Update internal state
                self._update_state(event)
                
                # Call registered handlers
                event_type = event.get('type', 'unknown')
                if event_type in self.ui_handlers:
                    for handler in self.ui_handlers[event_type]:
                        try:
                            handler(event)
                        except Exception as e:
                            print(f"⚠️  UI handler error for {event_type}: {e}")
                
            except Empty:
                break
        
        return events
    
    def _update_state(self, event: Dict[str, Any]):
        """Update internal state based on event"""
        event_type = event.get('type')
        agent = event.get('agent')
        
        if not agent:
            return
            
        # Update agent status
        if event_type == 'agent_start':
            self.agent_status[agent] = 'running'
        elif event_type == 'agent_complete':
            self.agent_status[agent] = 'completed'
        elif event_type == 'agent_error':
            self.agent_status[agent] = 'error'
        
        # Update tool data
        if event_type == 'tool_input':
            if agent not in self.tool_data:
                self.tool_data[agent] = {}
            self.tool_data[agent]['input'] = event.get('content', '')
        elif event_type == 'tool_output':
            if agent not in self.tool_data:
                self.tool_data[agent] = {}
            self.tool_data[agent]['output'] = event.get('content', '')
    
    def get_agent_status(self, agent: str) -> str:
        """Get current status of an agent"""
        return self.agent_status.get(agent, 'pending')
    
    def get_tool_data(self, agent: str) -> Dict[str, str]:
        """Get tool input/output data for an agent"""
        return self.tool_data.get(agent, {'input': '', 'output': ''})
    
    def clear_state(self):
        """Clear all UI state"""
        with self._lock:
            self.agent_status.clear()
            self.tool_data.clear()
            # Clear queue
            while not self.event_queue.empty():
                try:
                    self.event_queue.get_nowait()
                except Empty:
                    break

class StreamlitUISync:
    """
    Streamlit-specific UI synchronization manager
    Handles real-time updates to Streamlit containers
    """
    
    def __init__(self):
        """Initialize Streamlit UI sync manager"""
        self.event_manager = UIEventManager()
        self.containers = {}
        self.is_monitoring = False
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Setup default event handlers"""
        self.event_manager.register_handler('agent_start', self._handle_agent_start)
        self.event_manager.register_handler('agent_message', self._handle_agent_message)
        self.event_manager.register_handler('agent_complete', self._handle_agent_complete)
        self.event_manager.register_handler('tool_input', self._handle_tool_input)
        self.event_manager.register_handler('tool_output', self._handle_tool_output)
        self.event_manager.register_handler('files_generated', self._handle_files_generated)
    
    def register_containers(self, containers: Dict[str, Any]):
        """Register Streamlit containers for updates"""
        self.containers.update(containers)
    
    def start_monitoring(self):
        """Start monitoring events and updating UI"""
        self.is_monitoring = True
        
    def stop_monitoring(self):
        """Stop monitoring events"""
        self.is_monitoring = False
    
    def update_ui(self, timeout: float = 0.1):
        """Process events and update UI containers"""
        if not self.is_monitoring:
            return
        
        events = self.event_manager.process_events(timeout)
        return len(events)
    
    def _handle_agent_start(self, event: Dict[str, Any]):
        """Handle agent start event"""
        agent = event.get('agent')
        message = event.get('message', f'{agent} 시작됨')
        
        if agent in self.containers.get('process_containers', {}):
            try:
                container = self.containers['process_containers'][agent]
                container.info(f"🔄 {message}")
            except Exception as e:
                print(f"⚠️  UI update error for {agent}: {e}")
    
    def _handle_agent_message(self, event: Dict[str, Any]):
        """Handle agent message event"""
        agent = event.get('agent')
        message = event.get('message', '')
        
        if agent in self.containers.get('process_containers', {}):
            try:
                container = self.containers['process_containers'][agent]
                # Truncate long messages for UI
                display_message = message[:500] + "..." if len(message) > 500 else message
                container.success(f"✅ {display_message}")
            except Exception as e:
                print(f"⚠️  UI update error for {agent}: {e}")
    
    def _handle_agent_complete(self, event: Dict[str, Any]):
        """Handle agent completion event"""
        agent = event.get('agent')
        
        if agent in self.containers.get('process_containers', {}):
            try:
                container = self.containers['process_containers'][agent]
                container.success(f"✅ {agent} 작업 완료")
            except Exception as e:
                print(f"⚠️  UI update error for {agent}: {e}")
    
    def _handle_tool_input(self, event: Dict[str, Any]):
        """Handle tool input event"""
        agent = event.get('agent')
        content = event.get('content', '')
        
        tool_containers = self.containers.get('tool_containers', {})
        if agent in tool_containers and 'input' in tool_containers[agent]:
            try:
                container = tool_containers[agent]['input']
                # Show truncated input for readability
                display_input = content[:200] + "..." if len(content) > 200 else content
                container.code(display_input, language='python')
            except Exception as e:
                print(f"⚠️  Tool input UI update error for {agent}: {e}")
    
    def _handle_tool_output(self, event: Dict[str, Any]):
        """Handle tool output event"""
        agent = event.get('agent')
        content = event.get('content', '')
        
        tool_containers = self.containers.get('tool_containers', {})
        if agent in tool_containers and 'output' in tool_containers[agent]:
            try:
                container = tool_containers[agent]['output']
                # Show truncated output for readability
                display_output = content[:500] + "..." if len(content) > 500 else content
                container.text(display_output)
            except Exception as e:
                print(f"⚠️  Tool output UI update error for {agent}: {e}")
    
    def _handle_files_generated(self, event: Dict[str, Any]):
        """Handle files generated event"""
        agent = event.get('agent')
        files = event.get('files', [])
        
        # Update artifacts display if available
        artifacts_container = self.containers.get('artifacts_container')
        if artifacts_container and files:
            try:
                file_list = "\n".join(f"📄 {file}" for file in files[:10])  # Show max 10 files
                if len(files) > 10:
                    file_list += f"\n... and {len(files) - 10} more files"
                artifacts_container.success(f"생성된 파일들:\n{file_list}")
            except Exception as e:
                print(f"⚠️  Files UI update error: {e}")
    
    def emit_event(self, event: Dict[str, Any]):
        """Emit event to the UI system"""
        self.event_manager.emit_event(event)
    
    def get_status_summary(self) -> Dict[str, Any]:
        """Get current UI status summary"""
        return {
            'agent_statuses': self.event_manager.agent_status.copy(),
            'tool_data': self.event_manager.tool_data.copy(),
            'queue_size': self.event_manager.event_queue.qsize(),
            'is_monitoring': self.is_monitoring
        }

# Global UI sync instance
_ui_sync = None

def get_ui_sync() -> StreamlitUISync:
    """Get or create the global UI sync instance"""
    global _ui_sync
    if _ui_sync is None:
        _ui_sync = StreamlitUISync()
    return _ui_sync

def emit_ui_event(event: Dict[str, Any]):
    """Convenience function to emit UI event"""
    ui_sync = get_ui_sync()
    ui_sync.emit_event(event)

def update_ui(timeout: float = 0.1) -> int:
    """Convenience function to update UI"""
    ui_sync = get_ui_sync()
    return ui_sync.update_ui(timeout)

def register_ui_containers(containers: Dict[str, Any]):
    """Convenience function to register UI containers"""
    ui_sync = get_ui_sync()
    ui_sync.register_containers(containers)

def start_ui_monitoring():
    """Start UI monitoring"""
    ui_sync = get_ui_sync()
    ui_sync.start_monitoring()

def stop_ui_monitoring():
    """Stop UI monitoring"""
    ui_sync = get_ui_sync()
    ui_sync.stop_monitoring()

def clear_ui_state():
    """Clear all UI state"""
    ui_sync = get_ui_sync()
    ui_sync.event_manager.clear_state()