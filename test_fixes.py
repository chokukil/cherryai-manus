#!/usr/bin/env python3
"""
Test the fixes for CherryAI system
"""

import sys
import os
from main import execution

# Simple test query
test_query = """
Load the CSV file at "./data/Amazon_Sale_Report.csv" and perform a basic analysis.
Show the shape of the data and basic statistics.
Create one simple visualization.
Save the final report as './artifacts/local_report.pdf'.
"""

try:
    print("=" * 80)
    print("TESTING FIXES FOR CHERRYAI SYSTEM")
    print("=" * 80)
    print(f"\nQuery: {test_query}\n")
    print("=" * 80)
    
    # Clean up artifacts folder
    import shutil
    if os.path.exists('./artifacts'):
        shutil.rmtree('./artifacts')
    os.makedirs('./artifacts', exist_ok=True)
    
    # Run analysis
    print("\n[TEST] Starting analysis...")
    result = execution(user_query=test_query)
    
    # Check results
    if result:
        print("\n[TEST] ✅ Execution completed")
        
        # Check if artifacts were created
        if os.path.exists('./artifacts'):
            files = os.listdir('./artifacts')
            if files:
                print(f"[TEST] ✅ Found {len(files)} files in artifacts:")
                for file in files:
                    size = os.path.getsize(f'./artifacts/{file}')
                    print(f"       - {file} ({size} bytes)")
                    
                # Check specifically for PDF
                if 'local_report.pdf' in files:
                    pdf_size = os.path.getsize('./artifacts/local_report.pdf')
                    print(f"[TEST] ✅ PDF report created ({pdf_size} bytes)")
                else:
                    print("[TEST] ❌ PDF report not found")
            else:
                print("[TEST] ⚠️ Artifacts folder is empty")
        
        # Check history
        if "history" in result:
            agents_used = set([h.get("agent") for h in result["history"]])
            print(f"[TEST] Agents used: {agents_used}")
            
            # Check if coder and reporter were used
            if "coder" in agents_used:
                print("[TEST] ✅ Coder agent was used")
            else:
                print("[TEST] ❌ Coder agent was not used")
                
            if "reporter" in agents_used:
                print("[TEST] ✅ Reporter agent was used")
            else:
                print("[TEST] ❌ Reporter agent was not used")
    else:
        print("[TEST] ❌ Execution failed")
        
except Exception as e:
    print(f"[TEST] ❌ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
print("TEST COMPLETE")
print("=" * 80)