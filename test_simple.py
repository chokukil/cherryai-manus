#!/usr/bin/env python3
"""
Simple test script to verify basic functionality
"""

import sys
import os
from main import execution

# Simple test query
test_query = """
Please provide a simple response confirming you are working.
Just say "System is operational."
"""

def test_simple():
    print("=" * 80)
    print("Testing Simple Query")
    print("=" * 80)
    print(f"\nTest Query:\n{test_query}\n")
    print("=" * 80)
    
    try:
        result = execution(user_query=test_query)
        
        print("\n" + "=" * 80)
        print("Test Completed Successfully!")
        print("=" * 80)
        
        # Print result
        if result:
            print("\nResult:")
            print(result)
        
        return True
        
    except Exception as e:
        print("\n" + "=" * 80)
        print(f"Test Failed with Error: {str(e)}")
        print("=" * 80)
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_simple()
    sys.exit(0 if success else 1)