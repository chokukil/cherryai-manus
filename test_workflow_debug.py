#!/usr/bin/env python3
"""Debug workflow to see what's happening"""

import os
import sys
sys.path.insert(0, '.')

# Set environment to use streamlit LLM module
os.environ['LLM_MODULE'] = 'src.agents.llm_st'

def test_workflow_debug():
    """Test with detailed logging"""
    print("=" * 80)
    print("WORKFLOW DEBUG TEST")
    print("=" * 80)
    
    from src.workflow import get_graph
    
    # Very simple test query
    test_query = """
Analyze ./data/Amazon_Sale_Report.csv and save results to ./artifacts/all_results.txt. 
Then generate PDF report at ./artifacts/local_report.pdf
    """.strip()
    
    print("\n1. Getting workflow graph...")
    graph = get_graph()
    
    # Create initial state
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
    
    print("2. Running workflow...")
    print("-" * 80)
    
    step_count = 0
    MAX_STEPS = 15
    
    try:
        for event in graph.stream(initial_state, {"recursion_limit": 20}):
            step_count += 1
            for node_name, node_output in event.items():
                print(f"\n[Step {step_count}] {node_name}")
                
                # Show more details for supervisor
                if node_name == "supervisor" and isinstance(node_output, dict):
                    if 'next' in node_output:
                        print(f"  Next: {node_output['next']}")
                
                # Show plan status
                if node_name == "planner" and isinstance(node_output, dict):
                    if 'full_plan' in node_output:
                        plan = node_output['full_plan']
                        # Count completed tasks
                        completed = plan.count('[x]')
                        total = plan.count('[ ]') + completed
                        print(f"  Plan progress: {completed}/{total} tasks completed")
                
                # Check for end
                if isinstance(node_output, dict) and node_output.get('next') == "__end__":
                    print("\n" + "=" * 80)
                    print("WORKFLOW COMPLETED")
                    break
                
                if step_count >= MAX_STEPS:
                    print(f"\nReached max steps ({MAX_STEPS}), stopping...")
                    break
                    
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
    
    print("-" * 80)
    
    # Check results
    print("\n3. Checking results...")
    
    # Check all_results.txt
    results_file = "./artifacts/all_results.txt"
    if os.path.exists(results_file):
        file_size = os.path.getsize(results_file)
        print(f"✓ Results file: {results_file} ({file_size:,} bytes)")
        # Check if it follows template format
        with open(results_file, 'r') as f:
            content = f.read()
            if "Analysis Stage:" in content:
                print("  ✓ Follows template format")
            else:
                print("  ✗ Does not follow template format")
    else:
        print(f"✗ Results file not found: {results_file}")
    
    # Check PDF
    pdf_file = "./artifacts/local_report.pdf"
    if os.path.exists(pdf_file):
        file_size = os.path.getsize(pdf_file)
        print(f"✓ PDF report: {pdf_file} ({file_size:,} bytes)")
    else:
        print(f"✗ PDF not found: {pdf_file}")

if __name__ == "__main__":
    test_workflow_debug()