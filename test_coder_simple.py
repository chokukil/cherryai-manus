#!/usr/bin/env python3
"""Test coder agent directly with cumulative storage requirements"""

import os
import sys
sys.path.insert(0, '.')

# Set environment to use streamlit LLM module
os.environ['LLM_MODULE'] = 'src.agents.llm_st'

def test_coder_directly():
    """Test the coder agent directly"""
    print("=" * 80)
    print("DIRECT CODER AGENT TEST")
    print("=" * 80)
    
    from src.agents.agents_langgraph import coder_agent
    from src.prompts.template import apply_prompt_template
    
    # Create a simple state with explicit instructions
    state = {
        "request": "Analyze ./data/Amazon_Sale_Report.csv and save results to ./artifacts/all_results.txt",
        "full_plan": """
[x] Load the Amazon_Sale_Report.csv file
[ ] Perform basic data analysis 
[ ] Save ALL results to ./artifacts/all_results.txt using the cumulative storage template
""",
        "messages": [{
            "role": "user",
            "content": """Analyze the Amazon sales data at ./data/Amazon_Sale_Report.csv. 
            
CRITICAL: You MUST save ALL analysis results to ./artifacts/all_results.txt using the cumulative_result_storage_requirements template from your instructions.
DO NOT create other report files like sales_analysis_report.txt."""
        }]
    }
    
    # Apply the prompt template
    system_prompts, messages = apply_prompt_template("coder", state)
    
    print("\n1. System prompt length:", len(system_prompts))
    print("   Contains 'cumulative_result_storage':", "cumulative_result_storage" in system_prompts)
    print("   Contains 'all_results.txt':", "all_results.txt" in system_prompts)
    
    # Create input for the agent
    input_data = {
        "messages": [
            {"role": "system", "content": system_prompts},
            *messages
        ]
    }
    
    print("\n2. Invoking coder agent...")
    print("-" * 80)
    
    try:
        result = coder_agent.invoke(input_data)
        print("\n3. Agent completed")
        
        # Check if all_results.txt was created
        results_file = "./artifacts/all_results.txt"
        if os.path.exists(results_file):
            file_size = os.path.getsize(results_file)
            print(f"✓ Results file created: {results_file} ({file_size:,} bytes)")
            with open(results_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                print(f"  Contains {len(lines)} lines")
                if lines:
                    print("  First few lines:")
                    for line in lines[:5]:
                        print(f"    {line.rstrip()}")
        else:
            print(f"✗ Results file not found: {results_file}")
            
            # Check what files were created instead
            if os.path.exists("./artifacts"):
                files = os.listdir("./artifacts")
                print(f"\n  Files in artifacts directory: {files[:5]}")
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_coder_directly()