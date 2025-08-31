#!/usr/bin/env python3
"""
Test PDF generation capability with actual visualization creation
"""

import sys
import os
from main import execution

# Simple test that should create a PDF report
test_query = """
Load the CSV file at "./data/Amazon_Sale_Report.csv" and create a simple analysis report.
Create at least one visualization chart and save everything as a PDF report at './artifacts/local_report.pdf'.
Make sure the artifacts folder is created and the PDF file is actually saved there.
"""

try:
    print("Testing PDF generation capability...")
    
    # Clean up artifacts folder
    import shutil
    if os.path.exists('./artifacts'):
        shutil.rmtree('./artifacts')
    
    # Run analysis
    result = execution(user_query=test_query)
    
    # Check results
    if result:
        print("✅ Execution completed successfully")
        
        # Check artifacts folder
        if os.path.exists('./artifacts'):
            print("✅ Artifacts folder exists")
            
            # List all files in artifacts
            files = os.listdir('./artifacts')
            if files:
                print(f"✅ Found {len(files)} files in artifacts:")
                for file in files:
                    size = os.path.getsize(f'./artifacts/{file}')
                    print(f"  - {file} ({size} bytes)")
                    
                # Check specifically for PDF
                if 'local_report.pdf' in files:
                    pdf_size = os.path.getsize('./artifacts/local_report.pdf')
                    if pdf_size > 0:
                        print(f"✅ PDF report successfully created ({pdf_size} bytes)")
                    else:
                        print("❌ PDF file exists but is empty")
                else:
                    print("❌ local_report.pdf not found")
            else:
                print("❌ Artifacts folder is empty")
        else:
            print("❌ Artifacts folder was not created")
    else:
        print("❌ Execution failed")
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()