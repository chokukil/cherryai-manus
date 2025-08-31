#!/usr/bin/env python3
"""
Simple data analysis test
"""

import sys
import os
from main import execution

# Simple data analysis query
test_query = """
Load the CSV file at "./data/Amazon_Sale_Report.csv" and tell me:
1. How many rows and columns it has
2. The column names
That's all - just provide these basic statistics.
"""

def test_data():
    print("=" * 80)
    print("Testing Simple Data Analysis")
    print("=" * 80)
    print(f"\nTest Query:\n{test_query}\n")
    print("=" * 80)
    
    try:
        result = execution(user_query=test_query)
        
        print("\n" + "=" * 80)
        print("Test Completed Successfully!")
        print("=" * 80)
        
        # Print summary
        if result and "history" in result:
            print("\nAgent Execution Summary:")
            for i, history in enumerate(result["history"], 1):
                agent = history.get("agent", "unknown")
                message = history.get("message", "")
                # Truncate long messages
                if len(message) > 300:
                    message = message[:300] + "..."
                print(f"\n{i}. Agent: {agent}")
                print(f"   Message Preview: {message}")
        
        return True
        
    except Exception as e:
        print("\n" + "=" * 80)
        print(f"Test Failed with Error: {str(e)}")
        print("=" * 80)
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_data()
    sys.exit(0 if success else 1)