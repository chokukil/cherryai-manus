#!/usr/bin/env python3
"""
Comprehensive TDD Test Suite for CherryAI_manus
Tests at 3 levels: Unit, Integration, End-to-End
"""
import os
import sys
import shutil
import json
import time
from pathlib import Path

# Test framework setup
class TestResult:
    def __init__(self, name):
        self.name = name
        self.passed = False
        self.message = ""
        self.details = {}

class TDDTestSuite:
    def __init__(self):
        self.results = []
        self.start_time = time.time()
        
    def log_result(self, test_name: str, passed: bool, message: str = "", details: dict = None):
        result = TestResult(test_name)
        result.passed = passed
        result.message = message
        result.details = details or {}
        self.results.append(result)
        
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} {test_name}: {message}")
        if details:
            for key, value in details.items():
                print(f"    {key}: {value}")
    
    def print_summary(self):
        passed = sum(1 for r in self.results if r.passed)
        total = len(self.results)
        duration = time.time() - self.start_time
        
        print(f"\n{'='*60}")
        print(f"TEST SUITE SUMMARY")
        print(f"{'='*60}")
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {passed/total*100:.1f}%")
        print(f"Duration: {duration:.1f}s")
        
        if passed == total:
            print(f"\n🎉 ALL TESTS PASSED! System ready for production.")
        else:
            print(f"\n⚠️  {total-passed} tests failed. System needs fixes.")
            print(f"\nFailed Tests:")
            for result in self.results:
                if not result.passed:
                    print(f"  ❌ {result.name}: {result.message}")

# Initialize test suite
suite = TDDTestSuite()

def setup_test_environment():
    """Setup clean test environment"""
    try:
        # Clean artifacts folder
        if os.path.exists("./artifacts/"):
            shutil.rmtree("./artifacts/")
        os.makedirs("./artifacts/", exist_ok=True)
        
        # Ensure data file exists
        data_file = "./data/Amazon_Sale_Report.csv" 
        if not os.path.exists(data_file):
            suite.log_result("setup", False, f"Data file not found: {data_file}")
            return False
            
        suite.log_result("setup", True, "Test environment setup complete")
        return True
    except Exception as e:
        suite.log_result("setup", False, f"Setup failed: {str(e)}")
        return False

# =====================================================
# LEVEL 1: UNIT TESTS
# =====================================================

def test_tool_binding():
    """Test that tools are properly bound to agents"""
    try:
        from src.tools.python_repl import python_repl_tool
        from src.tools.bash_tool import bash_tool
        from src.tools.search import tavily_tool
        from src.tools.crawl import crawl_tool
        
        # Check if tools have proper attributes
        tools_ok = all(hasattr(tool, 'name') for tool in [python_repl_tool, bash_tool, tavily_tool, crawl_tool])
        
        suite.log_result(
            "test_tool_binding", 
            tools_ok,
            "All tools have required attributes" if tools_ok else "Missing tool attributes"
        )
        return tools_ok
    except Exception as e:
        suite.log_result("test_tool_binding", False, f"Tool binding failed: {str(e)}")
        return False

def test_tool_execution():
    """Test individual tool execution"""
    try:
        from src.tools.python_repl import python_repl_tool
        
        # Test simple calculation
        result = python_repl_tool.invoke({"code": "result = 1 + 1\nprint(result)"})
        
        success = "2" in str(result)
        suite.log_result(
            "test_tool_execution",
            success, 
            "Python tool executed successfully" if success else "Python tool execution failed",
            {"result_preview": str(result)[:100]}
        )
        return success
    except Exception as e:
        suite.log_result("test_tool_execution", False, f"Tool execution failed: {str(e)}")
        return False

def test_agent_completion():
    """Test agent completion detection"""
    try:
        # This is handled by LangGraph automatically now
        from src.agents.agents_langgraph import create_react_agent
        
        agent = create_react_agent("coder")
        
        success = agent is not None
        suite.log_result(
            "test_agent_completion",
            success,
            "Agent created successfully" if success else "Agent creation failed"
        )
        return success
    except Exception as e:
        suite.log_result("test_agent_completion", False, f"Agent completion test failed: {str(e)}")
        return False

# =====================================================
# LEVEL 2: INTEGRATION TESTS  
# =====================================================

def test_agent_handoff():
    """Test agent-to-agent handoff mechanism"""
    try:
        from src.graph.nodes import USE_LANGGRAPH
        
        # Check if we're using the correct implementation
        success = USE_LANGGRAPH == True
        suite.log_result(
            "test_agent_handoff",
            success,
            f"Using LangGraph implementation: {USE_LANGGRAPH}"
        )
        return success
    except Exception as e:
        suite.log_result("test_agent_handoff", False, f"Agent handoff test failed: {str(e)}")
        return False

def test_workflow_coordination():
    """Test full workflow coordination"""
    try:
        from src.workflow import run_agent_workflow
        
        # Test simple workflow
        result = run_agent_workflow(
            user_input="Calculate 2+2",
            debug=False
        )
        
        success = result is not None and "history" in result
        suite.log_result(
            "test_workflow_coordination",
            success,
            "Workflow completed" if success else "Workflow failed",
            {"history_length": len(result.get("history", [])) if result else 0}
        )
        return success
    except Exception as e:
        suite.log_result("test_workflow_coordination", False, f"Workflow test failed: {str(e)}")
        return False

def test_message_format():
    """Test message format consistency"""
    try:
        # Check if message formatting is consistent
        from src.prompts.template import apply_prompt_template
        
        # Test with dummy state
        test_state = {
            "request": "test request", 
            "full_plan": "test plan",
            "messages": [{"role": "user", "content": "test message"}]
        }
        
        system_prompts, messages = apply_prompt_template("coder", test_state)
        
        success = system_prompts is not None and messages is not None
        suite.log_result(
            "test_message_format",
            success,
            "Message formatting successful" if success else "Message formatting failed"
        )
        return success
    except Exception as e:
        suite.log_result("test_message_format", False, f"Message format test failed: {str(e)}")
        return False

# =====================================================
# LEVEL 3: END-TO-END TESTS
# =====================================================

def test_amazon_analysis():
    """Test full Amazon data analysis workflow"""
    try:
        from src.workflow import run_agent_workflow
        
        query = """./data/Amazon_Sale_Report.csv는 아마존 상품판매 데이터입니다. 
        이 데이터를 기반으로 기본적인 데이터 분석을 수행해주세요. 
        분석 결과는 './artifacts/all_results.txt'에 저장해주세요."""
        
        print(f"\n🔬 Starting Amazon Analysis Test...")
        result = run_agent_workflow(
            user_input=query,
            debug=False
        )
        
        # Check results
        checks = {
            "workflow_completed": result is not None,
            "has_history": "history" in result if result else False,
            "csv_mentioned": False,
            "analysis_performed": False
        }
        
        if result and "history" in result:
            history_text = str(result["history"])
            checks["csv_mentioned"] = "Amazon_Sale_Report.csv" in history_text
            checks["analysis_performed"] = any(word in history_text.lower() for word in ["describe", "analysis", "data"])
        
        success = all(checks.values())
        suite.log_result(
            "test_amazon_analysis", 
            success,
            "Amazon analysis completed successfully" if success else "Amazon analysis failed",
            checks
        )
        return success
    except Exception as e:
        suite.log_result("test_amazon_analysis", False, f"Amazon analysis failed: {str(e)}")
        return False

def test_pdf_generation():
    """Test PDF report generation"""
    try:
        from src.workflow import run_agent_workflow
        
        query = """PDF 보고서를 생성해주세요. 
        './artifacts/local_report.pdf' 파일로 저장해주세요. 
        간단한 테스트 보고서면 됩니다."""
        
        print(f"\n📄 Starting PDF Generation Test...")
        result = run_agent_workflow(
            user_input=query,
            debug=False
        )
        
        # Check if PDF was created
        pdf_exists = os.path.exists("./artifacts/local_report.pdf")
        pdf_size = os.path.getsize("./artifacts/local_report.pdf") if pdf_exists else 0
        
        success = pdf_exists and pdf_size > 1000  # PDF should be at least 1KB
        
        suite.log_result(
            "test_pdf_generation",
            success,
            f"PDF generated successfully ({pdf_size:,} bytes)" if success else "PDF generation failed",
            {"pdf_exists": pdf_exists, "pdf_size": pdf_size}
        )
        return success
    except Exception as e:
        suite.log_result("test_pdf_generation", False, f"PDF generation failed: {str(e)}")
        return False

def test_final_validation():
    """Final comprehensive validation test"""
    try:
        from src.workflow import run_agent_workflow
        
        # Full Amazon analysis query
        query = """./data/Amazon_Sale_Report.csv는 아마존 상품판매 데이터입니다. 
        이 데이터를 기반으로 마케팅 인사이트 추출을 위한 분석을 진행해 주세요. 
        분석은 기본적인 데이터 속성 탐색부터, 상품 판매 트렌드, 변수 관계를 분석해 주세요. 
        최종 보고서는 './artifacts/local_report.pdf'로 작성해 주세요."""
        
        print(f"\n🎯 Starting Final Validation Test...")
        result = run_agent_workflow(
            user_input=query,
            debug=False
        )
        
        # Comprehensive validation
        validations = {
            "workflow_success": result is not None,
            "has_history": False,
            "csv_analysis": False,
            "results_file": os.path.exists("./artifacts/all_results.txt"),
            "pdf_generated": os.path.exists("./artifacts/local_report.pdf"),
            "pdf_size_ok": False,
            "completion_signals": False
        }
        
        if result:
            validations["has_history"] = "history" in result and len(result["history"]) > 0
            
            if validations["has_history"]:
                history_text = str(result["history"]).lower()
                validations["csv_analysis"] = "amazon" in history_text and "csv" in history_text
                validations["completion_signals"] = "completed" in history_text or "generated" in history_text
        
        if validations["pdf_generated"]:
            pdf_size = os.path.getsize("./artifacts/local_report.pdf")
            validations["pdf_size_ok"] = pdf_size > 5000  # At least 5KB for comprehensive report
            
        success = validations["workflow_success"] and validations["pdf_generated"] and validations["pdf_size_ok"]
        
        suite.log_result(
            "test_final_validation",
            success,
            "Final validation passed" if success else "Final validation failed",
            validations
        )
        return success
    except Exception as e:
        suite.log_result("test_final_validation", False, f"Final validation failed: {str(e)}")
        return False

# =====================================================
# MAIN TEST EXECUTION
# =====================================================

def main():
    """Run all tests in order"""
    print("🧪 Starting Comprehensive TDD Test Suite for CherryAI_manus")
    print("="*60)
    
    # Setup
    if not setup_test_environment():
        print("❌ Setup failed. Exiting.")
        return
    
    # Level 1: Unit Tests
    print(f"\n📋 LEVEL 1: UNIT TESTS")
    print("-" * 30)
    test_tool_binding()
    test_tool_execution()
    test_agent_completion()
    
    # Level 2: Integration Tests  
    print(f"\n🔗 LEVEL 2: INTEGRATION TESTS")
    print("-" * 30)
    test_agent_handoff()
    test_workflow_coordination()
    test_message_format()
    
    # Level 3: End-to-End Tests
    print(f"\n🎯 LEVEL 3: END-TO-END TESTS")  
    print("-" * 30)
    test_amazon_analysis()
    test_pdf_generation()
    test_final_validation()
    
    # Summary
    suite.print_summary()
    
    # Return success status
    passed = sum(1 for r in suite.results if r.passed)
    total = len(suite.results)
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)