"""
Definition of Done (DoD) Checker for CherryAI
Ensures all analysis requirements are met before completion
Based on AWS manus patterns for quality assurance
"""
import os
import re
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

class CheckStatus(Enum):
    """Status of DoD checks"""
    PASSED = "passed"
    FAILED = "failed"
    WARNING = "warning"
    SKIPPED = "skipped"

@dataclass
class DODCheck:
    """Definition of Done check item"""
    name: str
    description: str
    status: CheckStatus
    details: str
    required: bool = True
    weight: float = 1.0

class DODChecker:
    """
    Comprehensive Definition of Done checker
    Validates analysis completeness and quality
    """
    
    def __init__(self):
        """Initialize DoD checker"""
        self.checks = []
        self.total_score = 0.0
        self.max_score = 0.0
        
    def run_all_checks(self, 
                      results_file: Optional[str] = None,
                      artifact_manager=None,
                      session_history: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """
        Run all Definition of Done checks
        
        Args:
            results_file: Path to all_results.txt file
            artifact_manager: Artifact manager instance
            session_history: Session execution history
            
        Returns:
            Comprehensive DoD check results
        """
        self.checks = []
        self.total_score = 0.0
        self.max_score = 0.0
        
        # Run individual checks
        self._check_analysis_completeness(results_file)
        self._check_artifact_generation(artifact_manager)
        self._check_agent_participation(session_history)
        self._check_result_quality(results_file)
        self._check_documentation_coverage(artifact_manager)
        self._check_data_integrity(results_file, artifact_manager)
        self._check_error_handling(session_history)
        
        # Calculate overall score
        total_weight = sum(check.weight for check in self.checks if check.required)
        passed_weight = sum(
            check.weight for check in self.checks 
            if check.required and check.status == CheckStatus.PASSED
        )
        
        overall_score = (passed_weight / total_weight * 100) if total_weight > 0 else 0
        
        # Determine overall status
        critical_failures = [
            check for check in self.checks 
            if check.required and check.status == CheckStatus.FAILED
        ]
        
        if critical_failures:
            overall_status = "FAILED"
        elif overall_score >= 90:
            overall_status = "EXCELLENT" 
        elif overall_score >= 80:
            overall_status = "GOOD"
        elif overall_score >= 70:
            overall_status = "ACCEPTABLE"
        else:
            overall_status = "NEEDS_IMPROVEMENT"
        
        return {
            'overall_status': overall_status,
            'overall_score': overall_score,
            'total_checks': len(self.checks),
            'passed_checks': len([c for c in self.checks if c.status == CheckStatus.PASSED]),
            'failed_checks': len([c for c in self.checks if c.status == CheckStatus.FAILED]),
            'warning_checks': len([c for c in self.checks if c.status == CheckStatus.WARNING]),
            'critical_failures': len(critical_failures),
            'checks': self.checks,
            'timestamp': datetime.now().isoformat(),
            'recommendations': self._generate_recommendations()
        }
    
    def _check_analysis_completeness(self, results_file: Optional[str]):
        """Check if analysis is complete with all required stages"""
        try:
            if not results_file or not os.path.exists(results_file):
                self.checks.append(DODCheck(
                    name="Analysis Results File",
                    description="Verify all_results.txt exists",
                    status=CheckStatus.FAILED,
                    details="Results file not found",
                    required=True,
                    weight=2.0
                ))
                return
            
            with open(results_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Check for required analysis stages
            required_stages = [
                "Data Analysis", 
                "Final Report", 
                "Visualization",
                "Summary"
            ]
            
            found_stages = []
            for stage in required_stages:
                if stage.lower() in content.lower():
                    found_stages.append(stage)
            
            missing_stages = set(required_stages) - set(found_stages)
            
            if not missing_stages:
                status = CheckStatus.PASSED
                details = f"All required stages present: {', '.join(found_stages)}"
            elif len(found_stages) >= len(required_stages) * 0.7:  # 70% threshold
                status = CheckStatus.WARNING
                details = f"Most stages present ({len(found_stages)}/{len(required_stages)}). Missing: {', '.join(missing_stages)}"
            else:
                status = CheckStatus.FAILED
                details = f"Insufficient stages completed. Missing: {', '.join(missing_stages)}"
            
            self.checks.append(DODCheck(
                name="Analysis Completeness",
                description="Verify all required analysis stages completed",
                status=status,
                details=details,
                required=True,
                weight=3.0
            ))
            
        except Exception as e:
            self.checks.append(DODCheck(
                name="Analysis Completeness",
                description="Verify analysis completeness",
                status=CheckStatus.FAILED,
                details=f"Error checking completeness: {e}",
                required=True,
                weight=3.0
            ))
    
    def _check_artifact_generation(self, artifact_manager):
        """Check if artifacts were properly generated"""
        try:
            if not artifact_manager:
                self.checks.append(DODCheck(
                    name="Artifact Generation",
                    description="Verify artifacts were generated",
                    status=CheckStatus.WARNING,
                    details="Artifact manager not available",
                    required=False,
                    weight=1.0
                ))
                return
            
            session_info = artifact_manager.get_session_info()
            artifacts_count = session_info.get('artifacts_count', 0)
            
            if artifacts_count >= 3:  # Expect at least 3 artifacts (results, report, summary)
                status = CheckStatus.PASSED
                details = f"Generated {artifacts_count} artifacts"
            elif artifacts_count >= 1:
                status = CheckStatus.WARNING
                details = f"Generated {artifacts_count} artifacts (expected ≥3)"
            else:
                status = CheckStatus.FAILED
                details = "No artifacts generated"
            
            self.checks.append(DODCheck(
                name="Artifact Generation",
                description="Verify sufficient artifacts generated",
                status=status,
                details=details,
                required=True,
                weight=2.0
            ))
            
        except Exception as e:
            self.checks.append(DODCheck(
                name="Artifact Generation",
                description="Verify artifact generation",
                status=CheckStatus.FAILED,
                details=f"Error checking artifacts: {e}",
                required=True,
                weight=2.0
            ))
    
    def _check_agent_participation(self, session_history: Optional[List[Dict[str, Any]]]):
        """Check if all required agents participated"""
        try:
            if not session_history:
                self.checks.append(DODCheck(
                    name="Agent Participation",
                    description="Verify all agents participated",
                    status=CheckStatus.WARNING,
                    details="Session history not available",
                    required=False,
                    weight=1.0
                ))
                return
            
            # Extract participating agents
            participating_agents = set()
            for history_item in session_history:
                agent = history_item.get('agent', '')
                if agent:
                    participating_agents.add(agent)
            
            # Required agents (from TEAM_MEMBERS)
            required_agents = {'researcher', 'coder', 'reporter'}
            optional_agents = {'browser'}
            
            missing_required = required_agents - participating_agents
            
            if not missing_required:
                status = CheckStatus.PASSED
                details = f"All required agents participated: {', '.join(participating_agents)}"
            elif len(participating_agents & required_agents) >= 2:  # At least 2 required agents
                status = CheckStatus.WARNING
                details = f"Most required agents participated. Missing: {', '.join(missing_required)}"
            else:
                status = CheckStatus.FAILED
                details = f"Insufficient agent participation. Missing: {', '.join(missing_required)}"
            
            self.checks.append(DODCheck(
                name="Agent Participation",
                description="Verify required agents participated",
                status=status,
                details=details,
                required=True,
                weight=2.0
            ))
            
        except Exception as e:
            self.checks.append(DODCheck(
                name="Agent Participation",
                description="Verify agent participation",
                status=CheckStatus.FAILED,
                details=f"Error checking participation: {e}",
                required=True,
                weight=2.0
            ))
    
    def _check_result_quality(self, results_file: Optional[str]):
        """Check quality of generated results"""
        try:
            if not results_file or not os.path.exists(results_file):
                self.checks.append(DODCheck(
                    name="Result Quality",
                    description="Verify result quality",
                    status=CheckStatus.FAILED,
                    details="Results file not available",
                    required=True,
                    weight=2.0
                ))
                return
            
            with open(results_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Quality indicators
            word_count = len(content.split())
            has_code = bool(re.search(r'```.*?```', content, re.DOTALL))
            has_analysis = any(keyword in content.lower() for keyword in [
                'analysis', 'result', 'finding', 'conclusion', 'insight'
            ])
            has_data = any(keyword in content.lower() for keyword in [
                'data', 'dataset', 'chart', 'graph', 'visualization'
            ])
            
            quality_score = 0
            quality_details = []
            
            if word_count >= 500:
                quality_score += 25
                quality_details.append(f"Comprehensive content ({word_count} words)")
            elif word_count >= 200:
                quality_score += 15
                quality_details.append(f"Adequate content ({word_count} words)")
            else:
                quality_details.append(f"Limited content ({word_count} words)")
            
            if has_code:
                quality_score += 25
                quality_details.append("Contains code examples")
            
            if has_analysis:
                quality_score += 25
                quality_details.append("Contains analysis insights")
            
            if has_data:
                quality_score += 25
                quality_details.append("Contains data references")
            
            if quality_score >= 75:
                status = CheckStatus.PASSED
            elif quality_score >= 50:
                status = CheckStatus.WARNING
            else:
                status = CheckStatus.FAILED
            
            self.checks.append(DODCheck(
                name="Result Quality",
                description="Verify quality of analysis results",
                status=status,
                details=f"Quality score: {quality_score}%. " + "; ".join(quality_details),
                required=True,
                weight=3.0
            ))
            
        except Exception as e:
            self.checks.append(DODCheck(
                name="Result Quality",
                description="Verify result quality",
                status=CheckStatus.FAILED,
                details=f"Error checking quality: {e}",
                required=True,
                weight=3.0
            ))
    
    def _check_documentation_coverage(self, artifact_manager):
        """Check if proper documentation was generated"""
        try:
            if not artifact_manager:
                self.checks.append(DODCheck(
                    name="Documentation Coverage",
                    description="Verify documentation generated",
                    status=CheckStatus.WARNING,
                    details="Artifact manager not available",
                    required=False,
                    weight=1.0
                ))
                return
            
            session_dir = artifact_manager.current_session_dir
            if not session_dir or not session_dir.exists():
                self.checks.append(DODCheck(
                    name="Documentation Coverage",
                    description="Verify documentation coverage",
                    status=CheckStatus.FAILED,
                    details="Session directory not found",
                    required=False,
                    weight=1.0
                ))
                return
            
            # Look for documentation files
            doc_files = []
            for file_path in session_dir.rglob('*'):
                if file_path.is_file() and file_path.suffix.lower() in ['.md', '.txt', '.pdf', '.html']:
                    doc_files.append(file_path.name)
            
            if len(doc_files) >= 3:
                status = CheckStatus.PASSED
                details = f"Good documentation coverage: {', '.join(doc_files[:5])}"
            elif len(doc_files) >= 1:
                status = CheckStatus.WARNING
                details = f"Basic documentation: {', '.join(doc_files)}"
            else:
                status = CheckStatus.FAILED
                details = "No documentation files found"
            
            self.checks.append(DODCheck(
                name="Documentation Coverage",
                description="Verify adequate documentation generated",
                status=status,
                details=details,
                required=False,
                weight=1.5
            ))
            
        except Exception as e:
            self.checks.append(DODCheck(
                name="Documentation Coverage",
                description="Verify documentation coverage",
                status=CheckStatus.FAILED,
                details=f"Error checking documentation: {e}",
                required=False,
                weight=1.5
            ))
    
    def _check_data_integrity(self, results_file: Optional[str], artifact_manager):
        """Check data integrity and consistency"""
        try:
            issues = []
            
            # Check results file integrity
            if results_file and os.path.exists(results_file):
                with open(results_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if len(content) < 100:
                    issues.append("Results file too small")
                
                # Check for encoding issues
                if '�' in content or content.count('\x00') > 0:
                    issues.append("Potential encoding issues")
            else:
                issues.append("Results file missing")
            
            # Check artifact consistency
            if artifact_manager:
                session_info = artifact_manager.get_session_info()
                if session_info.get('status') != 'active':
                    issues.append("Session not in active state")
            
            if not issues:
                status = CheckStatus.PASSED
                details = "Data integrity verified"
            elif len(issues) == 1 and "too small" in issues[0]:
                status = CheckStatus.WARNING
                details = f"Minor issues: {'; '.join(issues)}"
            else:
                status = CheckStatus.FAILED
                details = f"Data integrity issues: {'; '.join(issues)}"
            
            self.checks.append(DODCheck(
                name="Data Integrity",
                description="Verify data consistency and integrity",
                status=status,
                details=details,
                required=True,
                weight=2.0
            ))
            
        except Exception as e:
            self.checks.append(DODCheck(
                name="Data Integrity",
                description="Verify data integrity",
                status=CheckStatus.FAILED,
                details=f"Error checking integrity: {e}",
                required=True,
                weight=2.0
            ))
    
    def _check_error_handling(self, session_history: Optional[List[Dict[str, Any]]]):
        """Check if errors were properly handled"""
        try:
            if not session_history:
                self.checks.append(DODCheck(
                    name="Error Handling",
                    description="Verify error handling",
                    status=CheckStatus.WARNING,
                    details="Session history not available",
                    required=False,
                    weight=1.0
                ))
                return
            
            error_count = 0
            recovery_count = 0
            
            for history_item in session_history:
                message = str(history_item.get('message', '')).lower()
                
                if any(keyword in message for keyword in ['error', 'exception', 'failed', 'fault']):
                    error_count += 1
                
                if any(keyword in message for keyword in ['recovered', 'retry', 'fallback', 'alternative']):
                    recovery_count += 1
            
            if error_count == 0:
                status = CheckStatus.PASSED
                details = "No errors encountered"
            elif recovery_count >= error_count:
                status = CheckStatus.PASSED
                details = f"{error_count} errors encountered, all handled with recovery"
            elif recovery_count > 0:
                status = CheckStatus.WARNING
                details = f"{error_count} errors, {recovery_count} recoveries"
            else:
                status = CheckStatus.WARNING
                details = f"{error_count} errors encountered without clear recovery"
            
            self.checks.append(DODCheck(
                name="Error Handling",
                description="Verify proper error handling and recovery",
                status=status,
                details=details,
                required=False,
                weight=1.5
            ))
            
        except Exception as e:
            self.checks.append(DODCheck(
                name="Error Handling",
                description="Verify error handling",
                status=CheckStatus.FAILED,
                details=f"Error checking error handling: {e}",
                required=False,
                weight=1.5
            ))
    
    def _generate_recommendations(self) -> List[str]:
        """Generate recommendations based on failed checks"""
        recommendations = []
        
        failed_checks = [check for check in self.checks if check.status == CheckStatus.FAILED]
        warning_checks = [check for check in self.checks if check.status == CheckStatus.WARNING]
        
        for check in failed_checks:
            if "Analysis Completeness" in check.name:
                recommendations.append("📋 Ensure all analysis stages are completed before finishing")
            elif "Artifact Generation" in check.name:
                recommendations.append("📁 Generate comprehensive artifacts including reports and visualizations")
            elif "Agent Participation" in check.name:
                recommendations.append("🤖 Ensure all required agents participate in the analysis")
            elif "Result Quality" in check.name:
                recommendations.append("✨ Improve result quality with more detailed analysis and examples")
            elif "Data Integrity" in check.name:
                recommendations.append("🔍 Check data consistency and fix any integrity issues")
        
        for check in warning_checks:
            if "Documentation" in check.name:
                recommendations.append("📚 Consider adding more comprehensive documentation")
            elif "Error Handling" in check.name:
                recommendations.append("🛡️ Implement better error recovery mechanisms")
        
        if not recommendations:
            recommendations.append("🎉 All checks passed! Analysis meets quality standards")
        
        return recommendations

# Global DoD checker instance
_dod_checker = None

def get_dod_checker() -> DODChecker:
    """Get or create the global DoD checker"""
    global _dod_checker
    if _dod_checker is None:
        _dod_checker = DODChecker()
    return _dod_checker

def run_dod_checks(**kwargs) -> Dict[str, Any]:
    """Convenience function to run all DoD checks"""
    checker = get_dod_checker()
    return checker.run_all_checks(**kwargs)