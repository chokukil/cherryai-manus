#!/usr/bin/env python3
"""
Final Success Criteria Test for Amazon Sales Report Analysis
"""

import sys
import os
import time
from pathlib import Path
from main import execution

def test_final_success():
    """
    Execute the exact success criteria query and verify completion
    """
    
    # The exact success criteria query
    success_query = """./data/Amazon_Sale_Report.csv"는 아마존 상품판매 데이터입니다. 
이 데이터를 기반으로 마케팅 인사이트 추출을 위한 분석을 진행해 주세요. 
분석은 기본적인 데이터 속성 탐색부터, 상품 판매 트렌드, 변수 관계, 변수 조합 등 다양한 분석 기법을 실행해 주세요. 
데이터 분석 후 인사이트 추출에 필요한 사항이 있다면 그를 위한 추가 분석도 가능합니다. 
분석 리포트는 상세 분석과 그것을 뒷받침할 수 있는 이미지 및 차트를 동봉해 주세요. 
최종 보고서는 './artifacts/local_report.pdf'로 작성해 주세요."""
    
    print("=" * 100)
    print("FINAL SUCCESS CRITERIA TEST")
    print("=" * 100)
    print(f"\nQuery:\n{success_query}\n")
    print("=" * 100)
    
    # Clean up and prepare artifacts folder
    artifacts_path = Path('./artifacts')
    if artifacts_path.exists():
        import shutil
        shutil.rmtree(artifacts_path)
    artifacts_path.mkdir(exist_ok=True)
    
    start_time = time.time()
    
    try:
        print("\n[SUCCESS TEST] Starting Amazon Sales Report analysis...")
        print(f"[SUCCESS TEST] Start time: {time.strftime('%H:%M:%S')}")
        
        # Execute with increased patience
        result = execution(user_query=success_query)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        print(f"\n[SUCCESS TEST] Execution completed in {execution_time:.2f} seconds")
        print(f"[SUCCESS TEST] End time: {time.strftime('%H:%M:%S')}")
        
        # SUCCESS CRITERIA VALIDATION
        print("\n" + "=" * 100)
        print("SUCCESS CRITERIA VALIDATION")
        print("=" * 100)
        
        success_count = 0
        total_criteria = 0
        
        # Criterion 1: No fatal errors
        total_criteria += 1
        if result is not None:
            success_count += 1
            print("✅ CRITERION 1: No fatal errors - PASSED")
        else:
            print("❌ CRITERION 1: No fatal errors - FAILED")
        
        # Criterion 2: Has execution history
        total_criteria += 1
        if result and "history" in result and len(result["history"]) > 0:
            success_count += 1
            print(f"✅ CRITERION 2: Has execution history ({len(result['history'])} actions) - PASSED")
        else:
            print("❌ CRITERION 2: Has execution history - FAILED")
        
        # Criterion 3: Multiple agents involved
        total_criteria += 1
        if result and "history" in result:
            agents_used = set([h.get("agent") for h in result["history"]])
            if len(agents_used) >= 2:  # At least 2 different agents
                success_count += 1
                print(f"✅ CRITERION 3: Multiple agents involved ({agents_used}) - PASSED")
            else:
                print(f"❌ CRITERION 3: Multiple agents involved (only {agents_used}) - FAILED")
        else:
            print("❌ CRITERION 3: Multiple agents involved - FAILED")
        
        # Criterion 4: Coder agent performed analysis
        total_criteria += 1
        if result and "history" in result:
            agents_used = [h.get("agent") for h in result["history"]]
            if "coder" in agents_used:
                success_count += 1
                print("✅ CRITERION 4: Coder agent performed analysis - PASSED")
            else:
                print("❌ CRITERION 4: Coder agent performed analysis - FAILED")
        else:
            print("❌ CRITERION 4: Coder agent performed analysis - FAILED")
        
        # Criterion 5: Artifacts generated
        total_criteria += 1
        artifacts = list(artifacts_path.glob('*'))
        if len(artifacts) > 0:
            success_count += 1
            print(f"✅ CRITERION 5: Artifacts generated ({len(artifacts)} files) - PASSED")
            for artifact in artifacts[:10]:  # Show first 10
                size = artifact.stat().st_size if artifact.is_file() else 0
                print(f"    - {artifact.name} ({size} bytes)")
        else:
            print("❌ CRITERION 5: Artifacts generated - FAILED")
        
        # Criterion 6: PDF report exists
        total_criteria += 1
        pdf_path = Path('./artifacts/local_report.pdf')
        if pdf_path.exists() and pdf_path.stat().st_size > 0:
            success_count += 1
            print(f"✅ CRITERION 6: PDF report exists ({pdf_path.stat().st_size} bytes) - PASSED")
        else:
            print("❌ CRITERION 6: PDF report exists - FAILED")
        
        # Final Success Evaluation
        print("\n" + "=" * 100)
        print("FINAL SUCCESS EVALUATION")
        print("=" * 100)
        
        success_rate = (success_count / total_criteria) * 100
        
        print(f"Success Rate: {success_count}/{total_criteria} ({success_rate:.1f}%)")
        
        if success_count == total_criteria:
            print("🎉 OVERALL RESULT: COMPLETE SUCCESS!")
            print("All success criteria have been met.")
        elif success_count >= total_criteria * 0.8:  # 80% or more
            print("⚠️ OVERALL RESULT: PARTIAL SUCCESS")
            print("Most criteria met but some issues remain.")
        else:
            print("❌ OVERALL RESULT: NEEDS IMPROVEMENT")
            print("Significant issues need to be addressed.")
        
        # Show detailed execution summary
        if result and "history" in result:
            print("\n" + "=" * 50)
            print("EXECUTION SUMMARY")
            print("=" * 50)
            for i, history in enumerate(result["history"], 1):
                agent = history.get("agent", "unknown")
                message = str(history.get("message", ""))[:300]
                print(f"\n{i}. Agent: {agent}")
                print(f"   Action: {message}{'...' if len(str(history.get('message', ''))) > 300 else ''}")
        
        return success_count == total_criteria
        
    except Exception as e:
        print(f"\n❌ CRITICAL ERROR: {str(e)}")
        print("\nFull error details:")
        import traceback
        traceback.print_exc()
        
        print("\n" + "=" * 100)
        print("FAILURE ANALYSIS")
        print("=" * 100)
        print(f"Error Type: {type(e).__name__}")
        print(f"Error Message: {str(e)}")
        
        return False

if __name__ == "__main__":
    success = test_final_success()
    print(f"\n{'='*100}")
    print(f"FINAL RESULT: {'SUCCESS' if success else 'FAILURE'}")
    print(f"{'='*100}")
    sys.exit(0 if success else 1)