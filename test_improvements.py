#!/usr/bin/env python3
"""
Test script to verify critical CherryAI improvements
Validates AWS manus pattern implementation and error recovery
"""
import os
import sys
import tempfile
import shutil
from datetime import datetime
from pathlib import Path

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_artifact_manager():
    """Test millisecond timestamp artifact manager"""
    print("🧪 Testing Artifact Manager...")
    
    try:
        from src.utils.artifact_manager import TimestampedArtifactManager
        
        # Create temporary base directory for testing
        temp_base = Path(tempfile.mkdtemp(prefix='test_artifacts_'))
        
        # Initialize artifact manager
        manager = TimestampedArtifactManager(str(temp_base))
        
        # Test session creation
        assert manager.session_id is not None, "Session ID should be created"
        assert manager.current_session_dir.exists(), "Session directory should exist"
        
        # Test artifact saving
        test_content = "Test artifact content"
        artifact_path = manager.save_artifact(test_content, "test.txt")
        assert artifact_path.exists(), "Artifact file should exist"
        
        with open(artifact_path, 'r') as f:
            saved_content = f.read()
        assert saved_content == test_content, "Content should match"
        
        # Test subdirectory creation
        subdir_path = manager.save_artifact("Sub content", "sub_test.txt", "reports")
        assert subdir_path.exists(), "Subdirectory artifact should exist"
        assert "reports" in str(subdir_path), "Should be in reports subdirectory"
        
        # Test session info
        session_info = manager.get_session_info()
        assert session_info['artifacts_count'] >= 2, "Should have at least 2 artifacts"
        
        # Cleanup
        shutil.rmtree(temp_base)
        
        print("  ✅ Artifact Manager tests passed")
        return True
        
    except Exception as e:
        print(f"  ❌ Artifact Manager test failed: {e}")
        return False

def test_result_accumulator():
    """Test result accumulation system"""
    print("🧪 Testing Result Accumulator...")
    
    try:
        from src.utils.result_accumulator import ResultAccumulator
        
        # Create accumulator
        accumulator = ResultAccumulator()
        
        # Test adding results
        success = accumulator.add_result(
            agent="test_agent",
            stage="Test Stage",
            content="Test analysis content",
            tool_input="print('test')",
            tool_output="test",
            files_generated=["test.csv", "report.pdf"]
        )
        
        assert success, "Should successfully add result"
        assert len(accumulator.results) == 1, "Should have 1 result"
        
        # Test summary generation
        summary = accumulator.get_summary()
        assert "test_agent" in summary, "Summary should contain agent name"
        assert "Test Stage" in summary, "Summary should contain stage name"
        
        # Test results file exists
        assert os.path.exists(accumulator.results_file), "Results file should exist"
        
        with open(accumulator.results_file, 'r', encoding='utf-8') as f:
            content = f.read()
        assert "Test Stage" in content, "Results file should contain stage info"
        assert "test_agent" in content, "Results file should contain agent info"
        
        print("  ✅ Result Accumulator tests passed")
        return True
        
    except Exception as e:
        print(f"  ❌ Result Accumulator test failed: {e}")
        return False

def test_pdf_generator():
    """Test PDF generation system"""
    print("🧪 Testing PDF Generator...")
    
    try:
        from src.utils.pdf_generator import PDFReportGenerator
        from src.utils.artifact_manager import TimestampedArtifactManager
        
        # Create test results file
        temp_dir = Path(tempfile.mkdtemp(prefix='test_pdf_'))
        results_file = temp_dir / "test_results.txt"
        
        test_results_content = """
================================================================================
## Analysis Stage: Test Analysis
## Agent: test_agent
## Execution Time: 2024-01-01 12:00:00
--------------------------------------------------------------------------------

### Result Description:
This is a test analysis result with comprehensive information.

### Tool Input Used:
```python
print("Hello, World!")
```

### Tool Output Generated:
```
Hello, World!
```

### Generated Files:
- test.csv
- report.html

================================================================================
"""
        
        with open(results_file, 'w', encoding='utf-8') as f:
            f.write(test_results_content)
        
        # Create artifact manager for PDF generation
        artifact_manager = TimestampedArtifactManager(str(temp_dir))
        
        # Test PDF generation
        generator = PDFReportGenerator()
        
        # Test parsing
        parsed_results = generator.parse_results_file(str(results_file))
        assert len(parsed_results) >= 1, "Should parse at least 1 result"
        
        result = parsed_results[0]
        assert result.get('agent') == 'test_agent', "Should parse agent correctly"
        assert result.get('stage') == 'Test Analysis', "Should parse stage correctly"
        
        # Test HTML generation
        html_content = generator.generate_html_report(parsed_results)
        assert 'test_agent' in html_content, "HTML should contain agent name"
        assert 'Test Analysis' in html_content, "HTML should contain stage name"
        
        # Test PDF/HTML generation (fallback to HTML if WeasyPrint not available)
        output_path = generator.generate_pdf_report(
            results_file_path=str(results_file),
            output_filename="test_report.pdf",
            artifact_manager=artifact_manager
        )
        
        assert output_path is not None, "Should generate some output file"
        assert output_path.exists(), "Output file should exist"
        
        # Cleanup
        shutil.rmtree(temp_dir)
        
        print("  ✅ PDF Generator tests passed")
        return True
        
    except Exception as e:
        print(f"  ❌ PDF Generator test failed: {e}")
        return False

def test_ui_sync():
    """Test UI synchronization system"""
    print("🧪 Testing UI Sync System...")
    
    try:
        from src.utils.ui_sync import StreamlitUISync
        
        # Create UI sync manager
        ui_sync = StreamlitUISync()
        
        # Test event emission
        test_event = {
            'type': 'agent_start',
            'agent': 'test_agent',
            'message': 'Test message'
        }
        
        ui_sync.emit_event(test_event)
        
        # Test event processing (without actual containers)
        processed_count = ui_sync.update_ui(timeout=0.1)
        # Note: Without actual containers, events may not be processed
        
        # Test status summary
        status = ui_sync.get_status_summary()
        assert 'agent_statuses' in status, "Status should contain agent statuses"
        assert 'tool_data' in status, "Status should contain tool data"
        
        print("  ✅ UI Sync System tests passed")
        return True
        
    except Exception as e:
        print(f"  ❌ UI Sync System test failed: {e}")
        return False

def test_dod_checker():
    """Test Definition of Done checker"""
    print("🧪 Testing DoD Checker...")
    
    try:
        from src.utils.dod_checker import DODChecker
        from src.utils.artifact_manager import TimestampedArtifactManager
        
        # Create test environment
        temp_dir = Path(tempfile.mkdtemp(prefix='test_dod_'))
        
        # Create test results file
        results_file = temp_dir / "all_results.txt"
        test_content = """
================================================================================
CherryAI Analysis Results
Generated: 2024-01-01 12:00:00
================================================================================

================================================================================
## Analysis Stage: Data Analysis
## Agent: coder
## Execution Time: 2024-01-01 12:01:00
--------------------------------------------------------------------------------

### Result Description:
Comprehensive data analysis completed with visualizations and insights.

### Tool Input Used:
```python
import pandas as pd
df = pd.read_csv('data.csv')
print(df.describe())
```

### Tool Output Generated:
```
       count     mean       std
col1      100   50.5    28.87
```

================================================================================

================================================================================
## Analysis Stage: Final Report Generation
## Agent: reporter
## Execution Time: 2024-01-01 12:05:00
--------------------------------------------------------------------------------

### Result Description:
Final comprehensive report generated with all analysis findings.

================================================================================
"""
        
        with open(results_file, 'w', encoding='utf-8') as f:
            f.write(test_content)
        
        # Create artifact manager
        artifact_manager = TimestampedArtifactManager(str(temp_dir))
        artifact_manager.save_artifact("Test report", "report.pdf")
        artifact_manager.save_artifact("Test summary", "summary.md")
        
        # Create test session history
        session_history = [
            {'agent': 'coder', 'message': 'Data analysis completed'},
            {'agent': 'reporter', 'message': 'Final report generated'}
        ]
        
        # Run DoD checks
        checker = DODChecker()
        results = checker.run_all_checks(
            results_file=str(results_file),
            artifact_manager=artifact_manager,
            session_history=session_history
        )
        
        # Validate results
        assert 'overall_status' in results, "Should have overall status"
        assert 'overall_score' in results, "Should have overall score"
        assert 'checks' in results, "Should have individual checks"
        assert len(results['checks']) > 0, "Should have at least some checks"
        
        # Check for specific check types
        check_names = [check.name for check in results['checks']]
        expected_checks = ['Analysis Completeness', 'Artifact Generation', 'Agent Participation']
        
        for expected_check in expected_checks:
            assert any(expected_check in name for name in check_names), f"Should have {expected_check} check"
        
        print(f"  📊 DoD Results: {results['overall_status']} ({results['overall_score']:.1f}%)")
        
        # Cleanup
        shutil.rmtree(temp_dir)
        
        print("  ✅ DoD Checker tests passed")
        return True
        
    except Exception as e:
        print(f"  ❌ DoD Checker test failed: {e}")
        return False

def test_integration():
    """Test integration of all components"""
    print("🧪 Testing System Integration...")
    
    try:
        from src.utils.artifact_manager import get_artifact_manager
        from src.utils.result_accumulator import add_analysis_result, get_accumulator
        from src.utils.pdf_generator import generate_final_report
        from src.utils.dod_checker import run_dod_checks
        
        # Test integration workflow
        # 1. Add some analysis results
        add_analysis_result(
            agent="integration_test",
            stage="Integration Testing",
            content="Testing system integration with all components",
            tool_input="# Integration test code",
            tool_output="Integration test successful"
        )
        
        # 2. Get artifact manager
        artifact_manager = get_artifact_manager()
        session_info = artifact_manager.get_session_info()
        assert session_info is not None, "Should get session info"
        
        # 3. Get accumulator
        accumulator = get_accumulator()
        results_file = accumulator.results_file
        assert os.path.exists(results_file), "Results file should exist"
        
        # 4. Generate PDF report
        pdf_path = generate_final_report(
            str(results_file),
            output_filename="integration_test_report.pdf",
            artifact_manager=artifact_manager
        )
        
        # PDF generation may fallback to HTML
        assert pdf_path is not None, "Should generate some report file"
        
        # 5. Run DoD checks
        dod_results = run_dod_checks(
            results_file=str(results_file),
            artifact_manager=artifact_manager,
            session_history=[{'agent': 'integration_test', 'message': 'Integration test completed'}]
        )
        
        assert dod_results is not None, "Should get DoD results"
        assert 'overall_status' in dod_results, "Should have overall status"
        
        print(f"  🎯 Integration Status: {dod_results.get('overall_status', 'Unknown')} "
              f"({dod_results.get('overall_score', 0):.1f}%)")
        
        print("  ✅ System Integration tests passed")
        return True
        
    except Exception as e:
        print(f"  ❌ System Integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_datetime_imports():
    """Test datetime imports in nodes.py"""
    print("🧪 Testing Datetime Imports...")
    
    try:
        from src.graph import nodes
        # This should not raise ImportError if datetime is properly imported
        print("  ✅ Datetime imports working in nodes.py")
        return True
    except ImportError as e:
        print(f"  ❌ Datetime import failed: {e}")
        return False

def test_agent_retry_limits():
    """Test agent retry limits and error detection"""
    print("🧪 Testing Agent Retry Limits...")
    
    try:
        from src.agents.agents import create_react_agent
        
        # Create test agent
        agent = create_react_agent(agent_name="coder")
        
        # Check retry settings
        assert hasattr(agent, 'MAX_TURNS'), "Agent should have MAX_TURNS"
        assert hasattr(agent, 'MAX_SAME_ERROR'), "Agent should have MAX_SAME_ERROR"
        assert hasattr(agent, 'error_history'), "Agent should have error_history"
        
        assert agent.MAX_TURNS == 15, f"MAX_TURNS should be 15, got {agent.MAX_TURNS}"
        assert agent.MAX_SAME_ERROR == 3, f"MAX_SAME_ERROR should be 3, got {agent.MAX_SAME_ERROR}"
        
        print(f"  ✅ Agent retry limits configured: MAX_TURNS={agent.MAX_TURNS}, MAX_SAME_ERROR={agent.MAX_SAME_ERROR}")
        return True
        
    except Exception as e:
        print(f"  ❌ Agent retry test failed: {e}")
        return False

def test_session_folder_paths():
    """Test that prompts use SESSION_FOLDER instead of hardcoded paths"""
    print("🧪 Testing Session Folder Paths...")
    
    try:
        # Check coder prompt
        coder_prompt = Path("src/prompts/coder.md")
        content = coder_prompt.read_text()
        
        # Check for improvements
        has_session = "SESSION_FOLDER" in content
        has_hardcoded = "./artifacts/" in content
        
        if has_hardcoded:
            print(f"  ⚠️  Still has hardcoded ./artifacts/ references")
            return False
        
        if not has_session:
            print(f"  ⚠️  Missing SESSION_FOLDER references")
            return False
            
        print("  ✅ Prompts properly use SESSION_FOLDER")
        return True
        
    except Exception as e:
        print(f"  ❌ Session folder test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 CherryAI Critical Improvements Test")
    print(f"📅 Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    tests = [
        test_datetime_imports,
        test_artifact_manager,
        test_agent_retry_limits,
        test_session_folder_paths,
        test_result_accumulator, 
        test_pdf_generator,
        test_ui_sync,
        test_dod_checker,
        test_integration
    ]
    
    passed = 0
    failed = 0
    
    for test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"  💥 {test_func.__name__} crashed: {e}")
            failed += 1
        print()
    
    print("=" * 60)
    print(f"📊 테스트 결과:")
    print(f"  ✅ 통과: {passed}")
    print(f"  ❌ 실패: {failed}")
    print(f"  📈 성공률: {(passed / (passed + failed) * 100):.1f}%" if (passed + failed) > 0 else "0.0%")
    
    if failed == 0:
        print("🎉 모든 테스트가 성공적으로 통과했습니다!")
        print("🍒 CherryAI 개선사항이 올바르게 작동합니다.")
        return True
    else:
        print(f"⚠️  {failed}개의 테스트가 실패했습니다. 로그를 확인해주세요.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)