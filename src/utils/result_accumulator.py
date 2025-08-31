"""
Result Accumulator for CherryAI
Accumulates all analysis results in a standardized format with timestamped artifacts
"""
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from src.config.paths import ARTIFACTS_DIR
from src.utils.artifact_manager import get_artifact_manager

class ResultAccumulator:
    """Manages accumulation of analysis results across all agents with timestamped artifacts"""
    
    def __init__(self):
        """Initialize result accumulator with timestamped artifact management"""
        self.artifact_manager = get_artifact_manager()
        self.results_file = self.artifact_manager.get_artifact_path('all_results.txt')
        self.backup_file = None
        self.results = []
        
        # Initialize results file
        self._initialize_file()
    
    def _initialize_file(self):
        """Initialize the all_results.txt file with header"""
        header = f"""
{'='*80}
CherryAI Analysis Results
Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
{'='*80}

"""
        try:
            with open(self.results_file, 'w', encoding='utf-8') as f:
                f.write(header)
        except Exception as e:
            print(f"Warning: Could not initialize results file: {e}")
    
    def add_result(self, agent: str, stage: str, content: str, 
                   tool_input: Optional[str] = None, 
                   tool_output: Optional[str] = None,
                   files_generated: Optional[List[str]] = None) -> bool:
        """
        Add a result to the accumulator
        
        Args:
            agent: Name of the agent (coder, reporter, etc.)
            stage: Stage of analysis
            content: Main content/result
            tool_input: Optional tool input used
            tool_output: Optional tool output generated
            files_generated: Optional list of files generated
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create backup if needed
            if os.path.exists(self.results_file) and os.path.getsize(self.results_file) > 0:
                if not self.backup_file:
                    self.backup_file = self.artifact_manager.get_artifact_path(
                        f'all_results_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt'
                    )
                    import shutil
                    shutil.copy2(self.results_file, self.backup_file)
            
            # Format the result entry
            entry = f"""
{'='*80}
## Analysis Stage: {stage}
## Agent: {agent}
## Execution Time: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
{'-'*80}

### Result Description:
{content}

"""
            
            # Add tool input if provided
            if tool_input:
                entry += f"""### Tool Input Used:
```python
{tool_input[:1000]}{'...' if len(tool_input) > 1000 else ''}
```

"""
            
            # Add tool output if provided
            if tool_output:
                entry += f"""### Tool Output Generated:
```
{tool_output[:2000]}{'...' if len(tool_output) > 2000 else ''}
```

"""
            
            # Add files generated if provided
            if files_generated:
                entry += f"""### Generated Files:
"""
                for file in files_generated:
                    entry += f"- {file}\n"
                entry += "\n"
            
            entry += f"""{'='*80}

"""
            
            # Append to file
            with open(self.results_file, 'a', encoding='utf-8') as f:
                f.write(entry)
            
            # Store in memory
            self.results.append({
                'agent': agent,
                'stage': stage,
                'content': content,
                'tool_input': tool_input,
                'tool_output': tool_output,
                'files_generated': files_generated,
                'timestamp': datetime.now()
            })
            
            return True
            
        except Exception as e:
            print(f"Error adding result: {e}")
            # Try emergency save
            try:
                emergency_file = self.artifact_manager.get_artifact_path(
                    f'result_emergency_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt'
                )
                with open(emergency_file, 'w', encoding='utf-8') as f:
                    f.write(entry)
                print(f"Emergency save to: {emergency_file}")
            except:
                pass
            return False
    
    def get_summary(self) -> str:
        """Get a summary of all accumulated results"""
        summary = f"""
Analysis Summary
================
Total Stages Completed: {len(self.results)}
Agents Involved: {', '.join(set(r['agent'] for r in self.results))}

Stages:
"""
        for i, result in enumerate(self.results, 1):
            summary += f"{i}. [{result['agent']}] {result['stage']} - {result['timestamp'].strftime('%H:%M:%S')}\n"
        
        return summary
    
    def get_results_for_agent(self, agent: str) -> List[Dict[str, Any]]:
        """Get all results for a specific agent"""
        return [r for r in self.results if r['agent'] == agent]
    
    def clear(self):
        """Clear all accumulated results"""
        self.results = []
        self._initialize_file()

# Global accumulator instance
_accumulator = None

def get_accumulator() -> ResultAccumulator:
    """Get or create the global result accumulator"""
    global _accumulator
    if _accumulator is None:
        _accumulator = ResultAccumulator()
    return _accumulator

def add_analysis_result(agent: str, stage: str, content: str, **kwargs) -> bool:
    """
    Convenience function to add a result to the global accumulator
    
    Args:
        agent: Name of the agent
        stage: Stage of analysis
        content: Main content/result
        **kwargs: Additional parameters (tool_input, tool_output, files_generated)
    """
    accumulator = get_accumulator()
    return accumulator.add_result(agent, stage, content, **kwargs)