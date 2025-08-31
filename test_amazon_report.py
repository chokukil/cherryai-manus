#!/usr/bin/env python3
"""Integration test for Amazon Sales Report analysis"""

import os
import sys
import time
sys.path.insert(0, '.')

# Set environment to use streamlit LLM module
os.environ['LLM_MODULE'] = 'src.agents.llm_st'

def test_amazon_sales_report():
    """Test the complete workflow with Amazon Sales Report query"""
    print("=" * 80)
    print("AMAZON SALES REPORT INTEGRATION TEST")
    print("=" * 80)
    
    try:
        from src.workflow import get_graph
        
        # Get the workflow graph
        print("\n1. Getting workflow graph...")
        graph = get_graph()
        print("✓ Graph retrieved successfully")
        
        # The exact query from requirements
        test_query = """
"./data/Amazon_Sale_Report.csv"는 아마존 상품판매 데이터입니다. 
이 데이터를 기반으로 마케팅 인사이트 추출을 위한 분석을 진행해 주세요. 
분석은 기본적인 데이터 속성 탐색부터, 상품 판매 트렌드, 변수 관계, 변수 조합 등 
다양한 분석 기법을 실행해 주세요. 데이터 분석 후 인사이트 추출에 필요한 사항이 있다면 
그를 위한 추가 분석도 가능합니다. 분석 리포트는 상세 분석과 그것을 뒷받침할 수 있는 
이미지 및 차트를 동봉해 주세요. 최종 보고서는 './artifacts/local_report.pdf'로 작성해 주세요.
        """.strip()
        
        # Create the initial state
        print("\n2. Creating initial state...")
        initial_state = {
            "request": test_query,
            "messages": [{"role": "user", "content": test_query}],
            "next": None,
            "clues": "",
            "full_plan": "",
            "history": [],
            "deep_thinking_mode": False,
            "search_before_planning": False
        }
        print("✓ Initial state created")
        
        # Check if data file exists
        data_file = "./data/Amazon_Sale_Report.csv"
        if os.path.exists(data_file):
            file_size = os.path.getsize(data_file)
            print(f"✓ Data file exists: {data_file} ({file_size:,} bytes)")
        else:
            print(f"✗ Data file not found: {data_file}")
            return False
        
        # Clean up old artifacts
        artifacts_dir = "./artifacts"
        if os.path.exists(artifacts_dir):
            print(f"\n3. Cleaning up old artifacts in {artifacts_dir}...")
            for file in os.listdir(artifacts_dir):
                if file.startswith("all_results") or file == "local_report.pdf":
                    file_path = os.path.join(artifacts_dir, file)
                    try:
                        os.remove(file_path)
                        print(f"  - Removed: {file}")
                    except:
                        pass
        
        # Run the workflow with streaming
        print("\n4. Running workflow (this may take a few minutes)...")
        print("-" * 80)
        
        start_time = time.time()
        step_count = 0
        
        try:
            # Use stream for better visibility
            for event in graph.stream(initial_state, {"recursion_limit": 50}):
                step_count += 1
                for node_name, node_output in event.items():
                    print(f"\n[Step {step_count}] {node_name}")
                    
                    if isinstance(node_output, dict):
                        # Show history updates
                        if 'history' in node_output and node_output['history']:
                            last_history = node_output['history'][-1]
                            agent = last_history.get('agent', 'unknown')
                            print(f"  Agent: {agent}")
                            
                            # Show brief message preview
                            message = str(last_history.get('message', ''))
                            if len(message) > 200:
                                print(f"  Action: {message[:200]}...")
                            else:
                                print(f"  Action: {message}")
                        
                        # Show next step
                        if 'next' in node_output:
                            next_step = node_output['next']
                            print(f"  Next: {next_step}")
                            if next_step == "__end__":
                                print("\n" + "=" * 80)
                                print("WORKFLOW COMPLETED")
                                break
                    
                    # Prevent infinite loops
                    if step_count > 100:
                        print("\n⚠️ Workflow exceeded 100 steps, stopping...")
                        break
            
            elapsed_time = time.time() - start_time
            print(f"\nWorkflow completed in {elapsed_time:.1f} seconds with {step_count} steps")
            
        except Exception as e:
            print(f"\n✗ Error during workflow: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        print("-" * 80)
        
        # Verify results
        print("\n5. Verifying results...")
        
        # Check all_results.txt
        results_file = "./artifacts/all_results.txt"
        if os.path.exists(results_file):
            file_size = os.path.getsize(results_file)
            print(f"✓ Results file created: {results_file} ({file_size:,} bytes)")
            
            # Show first few lines
            with open(results_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                print(f"  Contains {len(lines)} lines")
                if lines:
                    print("  First few lines:")
                    for line in lines[:5]:
                        print(f"    {line.rstrip()}")
        else:
            print(f"✗ Results file not found: {results_file}")
        
        # Check PDF report
        pdf_file = "./artifacts/local_report.pdf"
        if os.path.exists(pdf_file):
            file_size = os.path.getsize(pdf_file)
            print(f"✓ PDF report created: {pdf_file} ({file_size:,} bytes)")
        else:
            print(f"✗ PDF report not found: {pdf_file}")
            
            # Check for HTML fallback
            html_file = "./artifacts/local_report.html"
            if os.path.exists(html_file):
                file_size = os.path.getsize(html_file)
                print(f"  HTML fallback found: {html_file} ({file_size:,} bytes)")
        
        # Check for generated images
        image_files = [f for f in os.listdir(artifacts_dir) if f.endswith(('.png', '.jpg', '.jpeg'))]
        if image_files:
            print(f"✓ Generated {len(image_files)} image files:")
            for img in image_files[:5]:  # Show first 5
                file_path = os.path.join(artifacts_dir, img)
                file_size = os.path.getsize(file_path)
                print(f"  - {img} ({file_size:,} bytes)")
        else:
            print("✗ No image files generated")
        
        # Final assessment
        print("\n" + "=" * 80)
        print("TEST RESULTS SUMMARY")
        print("=" * 80)
        
        success_criteria = {
            "Workflow completed": step_count > 0 and step_count < 100,
            "Results file created": os.path.exists(results_file),
            "PDF report created": os.path.exists(pdf_file),
            "Images generated": len(image_files) > 0
        }
        
        passed = 0
        for criterion, result in success_criteria.items():
            status = "✓" if result else "✗"
            print(f"{status} {criterion}")
            if result:
                passed += 1
        
        print(f"\nPassed: {passed}/{len(success_criteria)} criteria")
        
        if passed == len(success_criteria):
            print("\n🎉 ALL TESTS PASSED! The system is working correctly.")
            return True
        elif passed >= 2:
            print("\n⚠️ PARTIAL SUCCESS: Some components are working but not all.")
            return False
        else:
            print("\n❌ TEST FAILED: Major issues detected.")
            return False
            
    except Exception as e:
        print(f"\n✗ Error during test: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_amazon_sales_report()
    sys.exit(0 if success else 1)