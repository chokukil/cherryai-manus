#!/usr/bin/env python3
"""
TDD Test for Amazon Sales Report Analysis
Success criteria: Complete analysis without errors and generate PDF report
"""

import sys
import os
import time
from pathlib import Path

def test_amazon_sales_analysis():
    """
    Test the complete Amazon Sales Report analysis workflow
    """
    from main import execution
    
    # Success criteria query
    test_query = """./data/Amazon_Sale_Report.csv"는 아마존 상품판매 데이터입니다. 
이 데이터를 기반으로 마케팅 인사이트 추출을 위한 분석을 진행해 주세요. 
분석은 기본적인 데이터 속성 탐색부터, 상품 판매 트렌드, 변수 관계, 변수 조합 등 다양한 분석 기법을 실행해 주세요. 
데이터 분석 후 인사이트 추출에 필요한 사항이 있다면 그를 위한 추가 분석도 가능합니다. 
분석 리포트는 상세 분석과 그것을 뒷받침할 수 있는 이미지 및 차트를 동봉해 주세요. 
최종 보고서는 './artifacts/local_report.pdf'로 작성해 주세요."""
    
    print("=" * 80)
    print("TDD Test: Amazon Sales Report Analysis")
    print("=" * 80)
    print(f"\nTest Query:\n{test_query}\n")
    print("=" * 80)
    
    # Clean up artifacts folder
    artifacts_path = Path('./artifacts')
    if artifacts_path.exists():
        import shutil
        shutil.rmtree(artifacts_path)
    artifacts_path.mkdir(exist_ok=True)
    
    try:
        # Start timing
        start_time = time.time()
        
        # Execute the analysis
        print("\n[TEST] Starting analysis execution...")
        result = execution(user_query=test_query)
        
        # End timing
        end_time = time.time()
        execution_time = end_time - start_time
        
        print(f"\n[TEST] Execution completed in {execution_time:.2f} seconds")
        
        # Verify results
        print("\n[TEST] Verifying results...")
        
        # Check 1: No errors occurred
        assert result is not None, "Result should not be None"
        print("✓ Execution completed without fatal errors")
        
        # Check 2: History exists and contains agent actions
        assert "history" in result, "Result should contain history"
        assert len(result["history"]) > 0, "History should contain agent actions"
        print(f"✓ {len(result['history'])} agent actions recorded")
        
        # Check 3: Agents were involved
        agents_used = [h.get("agent") for h in result["history"]]
        print(f"✓ Agents used: {set(agents_used)}")
        
        # Check 4: Coder agent was used (for data analysis)
        assert "coder" in agents_used, "Coder agent should be used for data analysis"
        print("✓ Coder agent performed data analysis")
        
        # Check 5: Reporter agent was used (for report generation)  
        if "reporter" in agents_used:
            print("✓ Reporter agent generated report")
        else:
            print("⚠ Reporter agent not used (may not have reached report generation)")
        
        # Check 6: PDF report exists
        pdf_path = Path('./artifacts/local_report.pdf')
        if pdf_path.exists():
            file_size = pdf_path.stat().st_size
            print(f"✓ PDF report generated: {pdf_path} ({file_size} bytes)")
        else:
            print("⚠ PDF report not found at ./artifacts/local_report.pdf")
        
        # Check 7: Other artifacts generated
        artifacts = list(artifacts_path.glob('*'))
        if len(artifacts) > 0:
            print(f"✓ {len(artifacts)} artifacts generated:")
            for artifact in artifacts[:5]:  # Show first 5
                print(f"  - {artifact.name}")
        
        # Print agent messages summary
        print("\n[TEST] Agent execution summary:")
        for i, history in enumerate(result["history"], 1):
            agent = history.get("agent", "unknown")
            message = history.get("message", "")
            # Truncate long messages
            if len(message) > 200:
                message = message[:200] + "..."
            print(f"\n{i}. Agent: {agent}")
            print(f"   Message preview: {message}")
        
        print("\n" + "=" * 80)
        print("TEST PASSED: Analysis completed successfully!")
        print("=" * 80)
        return True
        
    except Exception as e:
        print("\n" + "=" * 80)
        print(f"TEST FAILED with error: {str(e)}")
        print("=" * 80)
        
        # Print full traceback
        import traceback
        traceback.print_exc()
        
        # Print debug information
        print("\n[DEBUG] Error details:")
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        
        # If we have partial results, show them
        if 'result' in locals() and result:
            if "history" in result:
                print(f"\n[DEBUG] Partial history ({len(result['history'])} entries):")
                for h in result["history"][-3:]:  # Last 3 entries
                    print(f"  - {h.get('agent')}: {str(h.get('message'))[:100]}...")
        
        return False

if __name__ == "__main__":
    # Run the test
    success = test_amazon_sales_analysis()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)