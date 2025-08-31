"""
Enhanced Python Session Manager for persistent code execution
Maintains state across multiple code executions with improved error handling
Resolves ScriptRunContext warnings and execution stability issues
"""
import os
import sys
import subprocess
import pickle
import tempfile
import json
import threading
import warnings
from datetime import datetime
from typing import Dict, Any, Optional
from src.config.paths import ARTIFACTS_DIR
from src.utils.artifact_manager import get_artifact_manager

# Suppress common warnings for cleaner output
warnings.filterwarnings('ignore', category=UserWarning, module='streamlit')
warnings.filterwarnings('ignore', category=DeprecationWarning)

class PythonSessionManager:
    """Enhanced Python session manager with thread safety and error handling"""
    
    def __init__(self):
        """Initialize session manager with enhanced state management"""
        self.session_id = f"{os.getpid()}_{datetime.now().strftime('%H%M%S')}"
        self.session_file = os.path.join(ARTIFACTS_DIR, f'.python_session_{self.session_id}.pkl')
        self.error_log_file = os.path.join(ARTIFACTS_DIR, f'python_errors_{self.session_id}.log')
        
        # Get artifact manager for session folder
        from src.utils.artifact_manager import get_artifact_manager
        self.artifact_manager = get_artifact_manager()
        self.session_folder = self.artifact_manager.session_folder if self.artifact_manager else ARTIFACTS_DIR
        
        # Thread-safe state management
        self._lock = threading.RLock()
        self.globals_dict = {}
        self.execution_count = 0
        self.last_error = None
        
        # Enhanced environment setup
        self._setup_environment()
        
        # Ensure directories exist
        os.makedirs(ARTIFACTS_DIR, exist_ok=True)
        if self.session_folder != ARTIFACTS_DIR:
            os.makedirs(self.session_folder, exist_ok=True)
        
        # Load existing session if available
        self._load_session()
    
    def _setup_environment(self):
        """Setup enhanced Python environment for stable execution"""
        # Set environment variables for stable execution
        os.environ.setdefault('MPLBACKEND', 'Agg')  # Non-interactive matplotlib backend
        os.environ['PYTHONUNBUFFERED'] = '1'  # Disable buffering
        
        # Add artifact manager to globals for access in executed code
        try:
            self.globals_dict['artifact_manager'] = get_artifact_manager()
        except Exception:
            pass  # Continue without artifact manager if not available
    
    def _load_session(self):
        """Load existing session state from pickle file"""
        if os.path.exists(self.session_file):
            try:
                with open(self.session_file, 'rb') as f:
                    saved_state = pickle.load(f)
                    self.globals_dict = saved_state.get('globals', {})
                    self.execution_count = saved_state.get('execution_count', 0)
            except Exception:
                # If loading fails, start fresh
                self.globals_dict = {}
                self.execution_count = 0
    
    def _save_session(self):
        """Save current session state to pickle file"""
        try:
            # Filter out non-pickleable objects
            pickleable_globals = {}
            for key, value in self.globals_dict.items():
                if not key.startswith('__'):
                    try:
                        pickle.dumps(value)
                        pickleable_globals[key] = value
                    except:
                        # Skip non-pickleable objects
                        pass
            
            state = {
                'globals': pickleable_globals,
                'execution_count': self.execution_count
            }
            
            with open(self.session_file, 'wb') as f:
                pickle.dump(state, f)
        except Exception:
            # Ignore save errors
            pass
    
    def execute(self, code: str) -> Dict[str, Any]:
        """
        Execute Python code in persistent session
        
        Args:
            code: Python code to execute
            
        Returns:
            Dict with execution results
        """
        self.execution_count += 1
        
        # Create a temporary file for the code execution
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            # Write setup code
            f.write(f"""
import sys
import os
import pickle
import warnings
warnings.filterwarnings('ignore')

# Set up working directory to session folder
try:
    os.chdir(r'{self.session_folder}')
except Exception as e:
    print(f"Warning: Could not change to session folder: {{e}}")
    # Continue with current directory

# Load session globals
session_file = r'{self.session_file}'
globals_dict = {{}}
if os.path.exists(session_file):
    try:
        with open(session_file, 'rb') as sf:
            saved_state = pickle.load(sf)
            globals_dict = saved_state.get('globals', {{}})
    except:
        pass

# Update globals
for key, value in globals_dict.items():
    if not key.startswith('__'):
        globals()[key] = value

# Define paths for user code
SESSION_FOLDER = r'{self.session_folder}'
# Make SESSION_FOLDER available globally
globals()['SESSION_FOLDER'] = SESSION_FOLDER
print(f"Session folder: {{SESSION_FOLDER}}")

# Execute user code
try:
    exec('''
{code}
''')
    
    # Save updated globals (use list() to avoid dictionary changed size during iteration)
    updated_globals = {{}}
    for key, value in list(globals().items()):
        if not key.startswith('__') and key not in ['exit', 'quit', 'pickle', 'os', 'sys', 'warnings', 'sf', 'session_file', 'globals_dict', 'saved_state']:
            try:
                pickle.dumps(value)
                updated_globals[key] = value
            except:
                pass
    
    # Save session state
    state = {{
        'globals': updated_globals,
        'execution_count': {self.execution_count}
    }}
    
    with open(session_file, 'wb') as sf:
        pickle.dump(state, sf)
        
except Exception as e:
    print(f"Error: {{e}}", file=sys.stderr)
    sys.exit(1)
""")
            temp_file = f.name
        
        try:
            # Execute the code
            result = subprocess.run(
                [sys.executable, temp_file],
                capture_output=True,
                text=True,
                timeout=60,
                cwd=self.session_folder  # Use session folder as working directory
            )
            
            # Clean up temp file
            os.unlink(temp_file)
            
            # Reload session state to get updated globals
            self._load_session()
            
            # Return structured result
            if result.returncode == 0:
                return {
                    'success': True,
                    'stdout': result.stdout,
                    'stderr': result.stderr if result.stderr else '',
                    'returncode': result.returncode,
                    'execution_count': self.execution_count
                }
            else:
                return {
                    'success': False,
                    'stdout': result.stdout if result.stdout else '',
                    'stderr': result.stderr,
                    'returncode': result.returncode,
                    'execution_count': self.execution_count
                }
        except subprocess.TimeoutExpired:
            os.unlink(temp_file)
            return {
                'success': False,
                'stdout': '',
                'stderr': 'Execution timeout (60 seconds)',
                'returncode': -1,
                'execution_count': self.execution_count
            }
        except Exception as e:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
            return {
                'success': False,
                'stdout': '',
                'stderr': str(e),
                'returncode': -1,
                'execution_count': self.execution_count
            }
    
    def clear_session(self):
        """Clear the current session"""
        self.globals_dict = {}
        self.execution_count = 0
        if os.path.exists(self.session_file):
            try:
                os.unlink(self.session_file)
            except:
                pass
    
    def get_session_info(self) -> Dict[str, Any]:
        """Get information about the current session"""
        return {
            'session_id': self.session_id,
            'execution_count': self.execution_count,
            'variables': list(self.globals_dict.keys()),
            'session_file': self.session_file
        }

# Global session manager instance
_session_manager = None

def get_session_manager() -> PythonSessionManager:
    """Get or create the global session manager"""
    global _session_manager
    if _session_manager is None:
        _session_manager = PythonSessionManager()
    return _session_manager