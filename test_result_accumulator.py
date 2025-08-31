#!/usr/bin/env python3
"""Test script for Result Accumulator functionality"""

import os
import sys
import time
from datetime import datetime

# Add project path to sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.utils.result_accumulator import get_accumulator, add_analysis_result
from src.config.paths import ARTIFACTS_DIR, get_artifact_path

def test_result_accumulator():
    """Test the result accumulator functionality"""
    print("Testing Result Accumulator...")
    
    # Get accumulator instance
    accumulator = get_accumulator()
    
    # Clear any existing results
    accumulator.clear()
    
    # Test 1: Add planner result
    print("\n1. Adding planner result...")
    success = add_analysis_result(
        agent="planner",
        stage="Execution Plan Generation",
        content="Generated comprehensive execution plan with 5 steps",
        tool_input="Create execution plan for ion implantation analysis",
        tool_output="Step 1: Research\nStep 2: Data Analysis\nStep 3: Visualization\nStep 4: Report Generation\nStep 5: Review"
    )
    print(f"Planner result added: {success}")
    
    # Test 2: Add researcher result
    print("\n2. Adding researcher result...")
    success = add_analysis_result(
        agent="researcher",
        stage="Research and Information Gathering",
        content="Found relevant research papers and technical documentation",
        tool_input="Search for ion implantation parameters",
        tool_output="Found 10 relevant papers and 5 technical documents"
    )
    print(f"Researcher result added: {success}")
    
    # Test 3: Add coder result with files
    print("\n3. Adding coder result with generated files...")
    success = add_analysis_result(
        agent="coder",
        stage="Data Analysis and Visualization",
        content="Completed data analysis and generated visualizations",
        tool_input="import pandas as pd\nimport matplotlib.pyplot as plt\n# Analysis code here...",
        tool_output="DataFrame shape: (1000, 6)\nCorrelation matrix computed\n3 plots generated",
        files_generated=["ion_implantation_data.csv", "correlation_matrix.png", "distribution_plot.png"]
    )
    print(f"Coder result added: {success}")
    
    # Test 4: Add supervisor decisions
    print("\n4. Adding supervisor decision...")
    success = add_analysis_result(
        agent="supervisor",
        stage="Task Delegation",
        content='Supervisor decision: {"next": "reporter", "reasoning": "All analysis complete"}',
        tool_input="Review team progress and delegate next task",
        tool_output="Next agent: reporter"
    )
    print(f"Supervisor result added: {success}")
    
    # Test 5: Add reporter result
    print("\n5. Adding reporter result...")
    success = add_analysis_result(
        agent="reporter",
        stage="Final Report Generation",
        content="Generated comprehensive final report with all findings",
        tool_input="Generate comprehensive final report",
        tool_output="Report generated successfully",
        files_generated=["final_report.pdf"]
    )
    print(f"Reporter result added: {success}")
    
    # Get summary
    print("\n" + "="*60)
    summary = accumulator.get_summary()
    print(summary)
    
    # Check if file was created
    results_file = get_artifact_path('all_results.txt')
    if os.path.exists(results_file):
        print(f"\n✅ Results file created: {results_file}")
        print(f"File size: {os.path.getsize(results_file)} bytes")
        
        # Read and display first 1000 chars
        with open(results_file, 'r', encoding='utf-8') as f:
            content = f.read()
            print(f"\nFirst 1000 characters of all_results.txt:")
            print("-"*60)
            print(content[:1000])
            print("-"*60)
            
            # Check for key content
            checks = {
                "Header present": "CherryAI Analysis Results" in content,
                "Planner results": "planner" in content.lower(),
                "Researcher results": "researcher" in content.lower(),
                "Coder results": "coder" in content.lower(),
                "Supervisor results": "supervisor" in content.lower(),
                "Reporter results": "reporter" in content.lower(),
                "Tool inputs captured": "Tool Input Used:" in content,
                "Tool outputs captured": "Tool Output Generated:" in content,
                "Files tracked": "Generated Files:" in content
            }
            
            print("\nContent validation:")
            for check, result in checks.items():
                status = "✅" if result else "❌"
                print(f"  {status} {check}")
            
            # Overall success
            all_passed = all(checks.values())
            if all_passed:
                print("\n✅ All content validation checks passed!")
            else:
                print("\n❌ Some content validation checks failed")
            
            return all_passed
    else:
        print(f"\n❌ Results file not created: {results_file}")
        return False

if __name__ == "__main__":
    success = test_result_accumulator()
    exit(0 if success else 1)