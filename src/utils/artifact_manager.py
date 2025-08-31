"""
Timestamped Artifact Manager for CherryAI
AWS manus pattern-based precise artifact management with millisecond precision
"""
import os
import time
import shutil
from datetime import datetime
from typing import Dict, Any, List, Optional, Union
from pathlib import Path

class TimestampedArtifactManager:
    """
    Manages artifacts with millisecond-precision timestamps to avoid conflicts.
    Based on AWS manus patterns for enterprise-grade artifact management.
    """
    
    def __init__(self, base_artifacts_dir: Optional[str] = None):
        """
        Initialize artifact manager with millisecond precision
        
        Args:
            base_artifacts_dir: Base directory for artifacts (defaults to project artifacts/)
        """
        if base_artifacts_dir is None:
            from src.config.paths import ARTIFACTS_DIR
            base_artifacts_dir = ARTIFACTS_DIR
            
        self.base_dir = Path(base_artifacts_dir)
        self.current_session_dir = None
        self.session_id = None
        
        # Create base artifacts directory
        self.base_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize session with millisecond timestamp
        self._create_session()
    
    def _create_session(self) -> str:
        """
        Create new session directory with millisecond precision timestamp
        Format: YYYYMMDD_HHMMSS_mmm
        
        Returns:
            Session ID (timestamp string)
        """
        # Get current time with millisecond precision
        now = datetime.now()
        timestamp = now.strftime("%Y%m%d_%H%M%S")
        milliseconds = f"{now.microsecond // 1000:03d}"
        
        session_id = f"{timestamp}_{milliseconds}"
        
        # Handle potential conflicts (though extremely rare with millisecond precision)
        counter = 0
        original_session_id = session_id
        while (self.base_dir / session_id).exists():
            counter += 1
            session_id = f"{original_session_id}_{counter:02d}"
        
        self.session_id = session_id
        self.current_session_dir = self.base_dir / session_id
        self.current_session_dir.mkdir(parents=True, exist_ok=True)
        
        # Create session metadata
        self._create_session_metadata()
        
        print(f"🗂️  Created session artifacts directory: {self.current_session_dir}")
        return session_id
    
    @property
    def session_folder(self) -> Path:
        """Alias for current_session_dir for compatibility"""
        return self.current_session_dir
    
    def _create_session_metadata(self):
        """Create session metadata file"""
        metadata = {
            'session_id': self.session_id,
            'created_at': datetime.now().isoformat(),
            'artifacts_created': 0,
            'status': 'active'
        }
        
        metadata_file = self.current_session_dir / 'session_metadata.json'
        import json
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    def get_artifact_path(self, filename: str, subdirectory: Optional[str] = None) -> Path:
        """
        Get absolute path for an artifact file in the current session
        
        Args:
            filename: Name of the artifact file
            subdirectory: Optional subdirectory within session folder
            
        Returns:
            Path object for the artifact
        """
        if subdirectory:
            target_dir = self.current_session_dir / subdirectory
            target_dir.mkdir(parents=True, exist_ok=True)
            return target_dir / filename
        
        return self.current_session_dir / filename
    
    def save_artifact(self, 
                     content: Union[str, bytes], 
                     filename: str,
                     subdirectory: Optional[str] = None,
                     encoding: str = 'utf-8') -> Path:
        """
        Save content as an artifact file
        
        Args:
            content: Content to save (string or bytes)
            filename: Target filename
            subdirectory: Optional subdirectory
            encoding: Text encoding for string content
            
        Returns:
            Path to the saved artifact
        """
        artifact_path = self.get_artifact_path(filename, subdirectory)
        
        try:
            if isinstance(content, str):
                with open(artifact_path, 'w', encoding=encoding) as f:
                    f.write(content)
            else:
                with open(artifact_path, 'wb') as f:
                    f.write(content)
            
            print(f"💾 Saved artifact: {artifact_path.name}")
            self._update_metadata('artifacts_created')
            return artifact_path
            
        except Exception as e:
            print(f"❌ Error saving artifact {filename}: {e}")
            raise
    
    def copy_artifact(self, source_path: Union[str, Path], 
                     target_filename: Optional[str] = None,
                     subdirectory: Optional[str] = None) -> Path:
        """
        Copy existing file to artifacts directory
        
        Args:
            source_path: Path to source file
            target_filename: Target filename (defaults to source filename)
            subdirectory: Optional subdirectory
            
        Returns:
            Path to copied artifact
        """
        source = Path(source_path)
        if not source.exists():
            raise FileNotFoundError(f"Source file not found: {source}")
        
        filename = target_filename or source.name
        artifact_path = self.get_artifact_path(filename, subdirectory)
        
        try:
            shutil.copy2(source, artifact_path)
            print(f"📁 Copied artifact: {source.name} → {artifact_path.name}")
            self._update_metadata('artifacts_created')
            return artifact_path
            
        except Exception as e:
            print(f"❌ Error copying artifact {source}: {e}")
            raise
    
    def list_artifacts(self, subdirectory: Optional[str] = None) -> List[Path]:
        """
        List all artifacts in the current session
        
        Args:
            subdirectory: Optional subdirectory to list
            
        Returns:
            List of artifact paths
        """
        target_dir = self.current_session_dir
        if subdirectory:
            target_dir = target_dir / subdirectory
            
        if not target_dir.exists():
            return []
        
        # Return all files (not directories) in the target directory
        return [p for p in target_dir.iterdir() if p.is_file() and p.name != 'session_metadata.json']
    
    def get_session_info(self) -> Dict[str, Any]:
        """Get current session information"""
        return {
            'session_id': self.session_id,
            'session_dir': str(self.current_session_dir),
            'artifacts_count': len(self.list_artifacts()),
            'created_at': self.current_session_dir.stat().st_ctime,
            'status': 'active'
        }
    
    def _update_metadata(self, field: str, increment: int = 1):
        """Update session metadata"""
        try:
            metadata_file = self.current_session_dir / 'session_metadata.json'
            if metadata_file.exists():
                import json
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                
                if field in metadata:
                    metadata[field] += increment
                else:
                    metadata[field] = increment
                
                metadata['updated_at'] = datetime.now().isoformat()
                
                with open(metadata_file, 'w', encoding='utf-8') as f:
                    json.dump(metadata, f, indent=2, ensure_ascii=False)
        except Exception:
            pass  # Metadata update is not critical
    
    def finalize_session(self):
        """Mark session as completed"""
        try:
            metadata_file = self.current_session_dir / 'session_metadata.json'
            if metadata_file.exists():
                import json
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    metadata = json.load(f)
                
                metadata['status'] = 'completed'
                metadata['completed_at'] = datetime.now().isoformat()
                metadata['total_artifacts'] = len(self.list_artifacts())
                
                with open(metadata_file, 'w', encoding='utf-8') as f:
                    json.dump(metadata, f, indent=2, ensure_ascii=False)
                
                print(f"✅ Session finalized: {self.session_id}")
        except Exception as e:
            print(f"⚠️  Warning: Could not finalize session metadata: {e}")

# Global artifact manager instance
_artifact_manager = None

def get_artifact_manager() -> TimestampedArtifactManager:
    """Get or create the global artifact manager"""
    global _artifact_manager
    if _artifact_manager is None:
        _artifact_manager = TimestampedArtifactManager()
    return _artifact_manager

def get_artifact_path(filename: str, subdirectory: Optional[str] = None) -> Path:
    """Convenience function to get artifact path"""
    return get_artifact_manager().get_artifact_path(filename, subdirectory)

def save_artifact(content: Union[str, bytes], filename: str, **kwargs) -> Path:
    """Convenience function to save artifact"""
    return get_artifact_manager().save_artifact(content, filename, **kwargs)

def copy_artifact(source_path: Union[str, Path], **kwargs) -> Path:
    """Convenience function to copy artifact"""
    return get_artifact_manager().copy_artifact(source_path, **kwargs)

def finalize_artifacts():
    """Finalize current artifact session"""
    global _artifact_manager
    if _artifact_manager:
        _artifact_manager.finalize_session()