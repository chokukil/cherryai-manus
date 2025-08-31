#!/usr/bin/env python3
"""
Test script for data analysis scenario with Amazon Sales Report
"""

import sys
import os
from main import execution

# Test case: Amazon Sales Report analysis
test_query = """
"./data/Amazon_Sale_Report.csv"는 아마존 상품판매 데이터입니다. 
이 데이터를 기반으로 마케팅 인사이트 추출을 위한 분석을 진행해 주세요. 
분석은 기본적인 데이터 속성 탐색부터, 상품 판매 트렌드, 변수 관계, 변수 조합 등 다양한 분석 기법을 실행해 주세요. 
데이터 분석 후 인사이트 추출에 필요한 사항이 있다면 그를 위한 추가 분석도 가능합니다. 
분석 리포트는 상세 분석과 그것을 뒷받침할 수 있는 이미지 및 차트를 동봉해 주세요. 
최종 보고서는 './artifacts/local_report.pdf'로 작성해 주세요.
"""

def test_data_analysis():
    print("=" * 80)
    print("Testing Data Analysis Scenario")
    print("=" * 80)
    print(f"\nTest Query:\n{test_query}\n")
    print("=" * 80)
    
    try:
        result = execution(user_query=test_query)
        
        print("\n" + "=" * 80)
        print("Test Completed Successfully!")
        print("=" * 80)
        
        # Print summary of results
        if result and "history" in result:
            print("\nAgent Execution Summary:")
            for i, history in enumerate(result["history"], 1):
                agent = history.get("agent", "unknown")
                message = history.get("message", "")
                # Truncate long messages
                if len(message) > 200:
                    message = message[:200] + "..."
                print(f"\n{i}. Agent: {agent}")
                print(f"   Message: {message}")
        
        return True
        
    except Exception as e:
        print("\n" + "=" * 80)
        print(f"Test Failed with Error: {str(e)}")
        print("=" * 80)
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_data_analysis()
    sys.exit(0 if success else 1)