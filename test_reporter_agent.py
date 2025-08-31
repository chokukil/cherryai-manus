#!/usr/bin/env python3
"""Test script for Reporter Agent functionality"""

import os
import sys
import time
from datetime import datetime

# Add project path to sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.agents.agents import create_react_agent
from src.config.paths import ARTIFACTS_DIR, get_artifact_path
from src.utils.result_accumulator import get_accumulator, add_analysis_result

def prepare_test_data():
    """Prepare test data for reporter agent"""
    print("Preparing test data...")
    
    # Get accumulator and clear existing results
    accumulator = get_accumulator()
    accumulator.clear()
    
    # Add test results
    add_analysis_result(
        agent="planner",
        stage="Execution Plan Generation",
        content="Generated comprehensive execution plan with 5 steps for ion implantation analysis",
        tool_input="Create execution plan",
        tool_output="Step 1: Research\nStep 2: Data Generation\nStep 3: Analysis\nStep 4: Visualization\nStep 5: Report"
    )
    
    add_analysis_result(
        agent="researcher",
        stage="Research and Information Gathering",
        content="Found comprehensive information about ion implantation technology",
        tool_input="Search for ion implantation parameters",
        tool_output="Ion implantation is a key process in semiconductor manufacturing..."
    )
    
    add_analysis_result(
        agent="coder",
        stage="Data Analysis and Visualization",
        content="Generated synthetic ion implantation data and created visualizations",
        tool_input="import pandas as pd\nimport matplotlib.pyplot as plt\n# Generate data...",
        tool_output="DataFrame shape: (1000, 6)\nCorrelation matrix computed\n3 plots generated",
        files_generated=["ion_implantation_data.csv", "correlation_matrix.png", "distribution_plot.png"]
    )
    
    # Create some dummy visualization files
    os.makedirs(ARTIFACTS_DIR, exist_ok=True)
    
    # Create a simple CSV file
    csv_path = get_artifact_path('ion_implantation_data.csv')
    with open(csv_path, 'w') as f:
        f.write("Energy,Dose,Depth,Concentration\n")
        f.write("50,1e15,100,1e20\n")
        f.write("100,5e15,200,5e20\n")
    
    print(f"✅ Test data prepared in {ARTIFACTS_DIR}")
    print(f"✅ all_results.txt created with {len(accumulator.results)} entries")

def test_reporter_agent():
    """Test the reporter agent functionality"""
    print("\n" + "="*60)
    print("Testing Reporter Agent")
    print("="*60)
    
    # Prepare test data
    prepare_test_data()
    
    # Create reporter agent
    print("\n1. Creating reporter agent...")
    reporter = create_react_agent(agent_name="reporter")
    print(f"✅ Reporter agent created: {reporter}")
    
    # Prepare state for reporter
    state = {
        "request": "Generate a comprehensive analysis report for ion implantation data",
        "messages": [],
        "full_plan": "1. Research ion implantation\n2. Generate data\n3. Analyze data\n4. Create visualizations\n5. Generate report",
        "history": [
            {"agent": "planner", "message": "Created execution plan"},
            {"agent": "researcher", "message": "Gathered research information"},
            {"agent": "coder", "message": "Analyzed data and created visualizations"}
        ]
    }
    
    print("\n2. Invoking reporter agent...")
    print("Request: Generate comprehensive analysis report")
    
    try:
        # Invoke reporter agent
        result = reporter.invoke(state=state)
        
        # Check result
        if result:
            print(f"\n✅ Reporter agent completed successfully!")
            
            # Extract content from result
            if isinstance(result, dict) and "content" in result:
                content = result["content"]
                if isinstance(content, list) and len(content) > 0:
                    # Bedrock format
                    if isinstance(content[-1], dict) and "text" in content[-1]:
                        report_content = content[-1]["text"]
                    else:
                        report_content = str(content[-1])
                elif isinstance(content, str):
                    # OpenAI format
                    report_content = content
                else:
                    report_content = str(content)
                
                print(f"Report length: {len(report_content)} characters")
                print(f"First 500 characters:\n{report_content[:500]}...")
            else:
                print(f"Result structure: {type(result)}")
                print(f"Result keys: {result.keys() if isinstance(result, dict) else 'N/A'}")
        else:
            print("❌ Reporter agent returned None")
            
    except Exception as e:
        print(f"❌ Error during reporter execution: {e}")
        import traceback
        traceback.print_exc()
    
    # Check for generated files
    print("\n3. Checking generated files...")
    expected_files = ['report.html', 'final_report.pdf', 'local_report.pdf']
    found_files = []
    
    for file in expected_files:
        file_path = get_artifact_path(file)
        if os.path.exists(file_path):
            size = os.path.getsize(file_path)
            found_files.append(file)
            print(f"✅ {file}: {size} bytes")
        else:
            print(f"❌ {file}: Not found")
    
    # Check all_results.txt update
    results_file = get_artifact_path('all_results.txt')
    if os.path.exists(results_file):
        with open(results_file, 'r', encoding='utf-8') as f:
            content = f.read()
        if "reporter" in content.lower():
            print(f"✅ Reporter results added to all_results.txt")
        else:
            print(f"❌ Reporter results not found in all_results.txt")
    
    # Summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    success = len(found_files) > 0
    if success:
        print(f"✅ Reporter agent test PASSED")
        print(f"   Generated files: {', '.join(found_files)}")
    else:
        print(f"❌ Reporter agent test FAILED")
        print(f"   No report files were generated")
    
    return success

if __name__ == "__main__":
    success = test_reporter_agent()
    exit(0 if success else 1)