#!/usr/bin/env python3
"""Quick test for Amazon Sales Report analysis with timeout"""

import os
import sys
import time
import signal
sys.path.insert(0, '.')

# Set environment to use streamlit LLM module
os.environ['LLM_MODULE'] = 'src.agents.llm_st'

def timeout_handler(signum, frame):
    raise TimeoutError("Test timed out after 60 seconds")

def test_amazon_quick():
    """Quick test with timeout"""
    print("=" * 80)
    print("QUICK AMAZON SALES REPORT TEST (60s timeout)")
    print("=" * 80)
    
    # Set timeout
    signal.signal(signal.SIGALRM, timeout_handler)
    signal.alarm(60)  # 60 second timeout
    
    try:
        from src.workflow import get_graph
        
        # Simple test query focused on essentials
        test_query = """
Analyze ./data/Amazon_Sale_Report.csv:
1. Load the data and show basic statistics
2. Save results to ./artifacts/all_results.txt
3. Generate a simple PDF report at ./artifacts/local_report.pdf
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
        
        print("2. Running workflow (60s timeout)...")
        print("-" * 80)
        
        step_count = 0
        for event in graph.stream(initial_state, {"recursion_limit": 20}):
            step_count += 1
            for node_name, node_output in event.items():
                print(f"[Step {step_count}] {node_name}")
                
                if isinstance(node_output, dict) and 'next' in node_output:
                    next_step = node_output['next']
                    print(f"  Next: {next_step}")
                    if next_step == "__end__":
                        print("\nWORKFLOW COMPLETED")
                        signal.alarm(0)  # Cancel timeout
                        break
                
                if step_count > 30:
                    print("\nExceeded 30 steps, stopping...")
                    signal.alarm(0)
                    break
        
        print("-" * 80)
        
    except TimeoutError as e:
        print(f"\n{e}")
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
    finally:
        signal.alarm(0)  # Cancel any remaining timeout
    
    # Check results
    print("\n3. Checking results...")
    
    # Check all_results.txt
    results_file = "./artifacts/all_results.txt"
    if os.path.exists(results_file):
        file_size = os.path.getsize(results_file)
        print(f"✓ Results file: {results_file} ({file_size:,} bytes)")
    else:
        print(f"✗ Results file not found: {results_file}")
    
    # Check PDF
    pdf_file = "./artifacts/local_report.pdf"
    if os.path.exists(pdf_file):
        file_size = os.path.getsize(pdf_file)
        print(f"✓ PDF report: {pdf_file} ({file_size:,} bytes)")
    else:
        print(f"✗ PDF not found: {pdf_file}")
    
    # List files created
    if os.path.exists("./artifacts"):
        files = os.listdir("./artifacts")
        print(f"\nFiles created: {len(files)}")
        for f in sorted(files)[:10]:
            print(f"  - {f}")

if __name__ == "__main__":
    test_amazon_quick()