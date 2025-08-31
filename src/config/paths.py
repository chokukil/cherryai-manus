"""
Centralized path configuration for the CherryAI project.
All paths are absolute to ensure consistency across different execution contexts.
Enhanced with timestamped artifact management.
"""
import os
from pathlib import Path

# Get the project root directory (CherryAI_manus)
# This file is in src/config/, so we go up two levels
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Define absolute paths for key directories
ARTIFACTS_DIR = os.path.join(PROJECT_ROOT, 'artifacts')
DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
APP_DIR = os.path.join(PROJECT_ROOT, 'app')
SRC_DIR = os.path.join(PROJECT_ROOT, 'src')

# Ensure directories exist
os.makedirs(ARTIFACTS_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

def get_artifact_path(filename):
    """
    Get absolute path for an artifact file.
    Note: This is legacy function. Use artifact_manager for timestamped paths.
    """
    return os.path.join(ARTIFACTS_DIR, filename)

def get_data_path(filename):
    """Get absolute path for a data file."""
    return os.path.join(DATA_DIR, filename)

def get_timestamped_artifact_path(filename, subdirectory=None):
    """
    Get timestamped artifact path using the artifact manager.
    This ensures proper session-based artifact organization.
    """
    try:
        from src.utils.artifact_manager import get_artifact_path as get_timestamped_path
        return str(get_timestamped_path(filename, subdirectory))
    except ImportError:
        # Fallback to legacy behavior
        return get_artifact_path(filename)

# Export paths for easy access
__all__ = [
    'PROJECT_ROOT',
    'ARTIFACTS_DIR',
    'DATA_DIR',
    'APP_DIR',
    'SRC_DIR',
    'get_artifact_path',
    'get_data_path',
    'get_timestamped_artifact_path'
]