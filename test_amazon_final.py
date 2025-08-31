#!/usr/bin/env python3
"""
Final test with Amazon sales data
"""
import os
import sys
import shutil
from src.workflow import run_agent_workflow

def test_amazon_analysis():
    """Test Amazon data analysis with full query"""
    print("=" * 50)
    print("TEST: Amazon Sales Data Analysis")
    print("=" * 50)
    
    # Full query as requested
    query = """./data/Amazon_Sale_Report.csv는 아마존 상품판매 데이터입니다. 
    이 데이터를 기반으로 마케팅 인사이트 추출을 위한 분석을 진행해 주세요. 
    분석은 기본적인 데이터 속성 탐색부터, 상품 판매 트렌드, 변수 관계, 변수 조합 등 다양한 분석 기법을 실행해 주세요. 
    데이터 분석 후 인사이트 추출에 필요한 사항이 있다면 그를 위한 추가 분석도 가능합니다. 
    분석 리포트는 상세 분석과 그것을 뒷받침할 수 있는 이미지 및 차트를 동봉해 주세요. 
    최종 보고서는 './artifacts/local_report.pdf'로 작성해 주세요."""
    
    # Clean artifacts folder
    if os.path.exists("./artifacts/"):
        shutil.rmtree("./artifacts/")
    
    # Run workflow
    result = run_agent_workflow(
        user_input=query,
        debug=True
    )
    
    print("\n=== Workflow Completed ===")
    
    # Check results
    checks = {
        "CSV Loaded": False,
        "Analysis Performed": False,
        "Charts Created": False,
        "PDF Generated": False
    }
    
    # Check history for evidence
    if result and "history" in result:
        for history in result["history"]:
            message = str(history.get('message', ''))
            agent = history.get('agent', '')
            
            if 'read_csv' in message or 'Amazon_Sale_Report.csv' in message:
                checks["CSV Loaded"] = True
            if 'describe()' in message or 'groupby' in message or 'correlation' in message:
                checks["Analysis Performed"] = True
            if 'matplotlib' in message or 'seaborn' in message or 'plt.' in message:
                checks["Charts Created"] = True
            if 'WeasyPrint' in message or 'write_pdf' in message:
                checks["PDF Generated"] = True
    
    # Check if PDF file exists
    pdf_exists = os.path.exists("./artifacts/local_report.pdf")
    
    print("\n=== Test Results ===")
    for check, passed in checks.items():
        status = "✅" if passed else "❌"
        print(f"{status} {check}")
    
    print(f"\n{'✅' if pdf_exists else '❌'} PDF File Exists: ./artifacts/local_report.pdf")
    
    if pdf_exists:
        file_size = os.path.getsize("./artifacts/local_report.pdf")
        print(f"   PDF Size: {file_size:,} bytes")
    
    # Overall result
    all_passed = all(checks.values()) and pdf_exists
    print(f"\n{'✅ TEST PASSED!' if all_passed else '❌ TEST FAILED!'}")
    
    return result

if __name__ == "__main__":
    # Ensure data file exists
    if not os.path.exists("./data/Amazon_Sale_Report.csv"):
        print("ERROR: Data file not found at ./data/Amazon_Sale_Report.csv")
        sys.exit(1)
    
    test_amazon_analysis()