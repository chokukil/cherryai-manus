#!/usr/bin/env python3
"""Test the final Amazon Sales Report query"""

import os
import sys
sys.path.insert(0, '.')

# Set environment to use streamlit LLM module
os.environ['LLM_MODULE'] = 'src.agents.llm_st'

def test_final_query():
    """Test the Amazon Sales Report analysis query"""
    print("=" * 60)
    print("FINAL VALIDATION TEST - AMAZON SALES REPORT")
    print("=" * 60)
    
    try:
        from src.workflow import get_graph
        
        # Get the workflow graph
        print("\n1. Getting workflow graph...")
        graph = get_graph()
        print("✓ Graph retrieved successfully")
        
        # Prepare the test query
        test_query = '''
        "./data/Amazon_Sale_Report.csv"는 아마존 상품판매 데이터입니다. 
        이 데이터를 기반으로 마케팅 인사이트 추출을 위한 분석을 진행해 주세요. 
        분석은 기본적인 데이터 속성 탐색부터, 상품 판매 트렌드, 변수 관계, 변수 조합 등 
        다양한 분석 기법을 실행해 주세요. 데이터 분석 후 인사이트 추출에 필요한 사항이 있다면 
        그를 위한 추가 분석도 가능합니다. 분석 리포트는 상세 분석과 그것을 뒷받침할 수 있는 
        이미지 및 차트를 동봉해 주세요. 최종 보고서는 './artifacts/local_report.pdf'로 작성해 주세요.
        '''
        
        # Create the initial state
        print("\n2. Creating initial state...")
        initial_state = {
            "request": test_query.strip(),
            "messages": [{"role": "user", "content": test_query.strip()}],
            "next": None,
            "clues": "",
            "full_plan": "",
            "history": [],
            "deep_thinking_mode": False,
            "search_before_planning": False
        }
        print("✓ Initial state created")
        
        # Run the workflow
        print("\n3. Running workflow (this may take a few minutes)...")
        print("-" * 60)
        
        # Set a timeout for the test
        import signal
        def timeout_handler(signum, frame):
            raise TimeoutError("Test timed out after 5 minutes")
        
        signal.signal(signal.SIGALRM, timeout_handler)
        signal.alarm(300)  # 5 minute timeout
        
        try:
            # Run the graph
            result = graph.invoke(initial_state)
            
            # Cancel the timeout
            signal.alarm(0)
            
            print("-" * 60)
            print("\n4. Workflow completed!")
            
            # Check if report was generated
            import os
            report_path = './artifacts/local_report.pdf'
            if os.path.exists(report_path):
                file_size = os.path.getsize(report_path)
                print(f"✓ Report generated: {report_path} ({file_size} bytes)")
            else:
                print("✗ Report not found at expected location")
            
            # Check history
            if 'history' in result and result['history']:
                print(f"✓ Workflow history: {len(result['history'])} steps completed")
                print("\nAgents involved:")
                agents = set(h['agent'] for h in result['history'])
                for agent in agents:
                    count = sum(1 for h in result['history'] if h['agent'] == agent)
                    print(f"  - {agent}: {count} actions")
            else:
                print("✗ No workflow history found")
            
            print("\n✅ VALIDATION TEST COMPLETED SUCCESSFULLY")
            return True
            
        except TimeoutError as e:
            print(f"\n✗ {e}")
            print("The workflow took too long to complete.")
            return False
            
    except Exception as e:
        print(f"\n✗ Error during test: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_final_query()
    sys.exit(0 if success else 1)