#!/usr/bin/env python3
"""
Simple analysis test - just load CSV and get basic info
"""

import sys
import os
from main import execution

# Simpler query - just basic analysis without PDF
test_query = """
Load the CSV file at "./data/Amazon_Sale_Report.csv" and perform basic analysis:
1. Show the shape of the data
2. Show column names
3. Calculate basic statistics
Just save the results as a text file in ./artifacts/analysis.txt
"""

try:
    print("Starting simple analysis test...")
    result = execution(user_query=test_query)
    
    if result and "history" in result:
        print("\nTest completed!")
        print(f"Number of agent actions: {len(result['history'])}")
        
        # Check if artifacts were created
        import os
        if os.path.exists('./artifacts/analysis.txt'):
            print("✓ Analysis text file created")
            with open('./artifacts/analysis.txt', 'r') as f:
                content = f.read()
                print(f"File size: {len(content)} bytes")
                print("First 500 chars:")
                print(content[:500])
        else:
            print("✗ Analysis text file not found")
            
        # Show agents used
        agents = [h.get('agent') for h in result['history']]
        print(f"\nAgents used: {set(agents)}")
        
        print("\nSUCCESS: Analysis completed!")
    else:
        print("FAILED: No result returned")
        
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()