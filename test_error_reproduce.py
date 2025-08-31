#!/usr/bin/env python3
"""
Test to reproduce the TypeError
"""

import sys
import os

# Set environment variables before importing
os.environ['LLM_MODULE'] = 'src.agents.llm'

from main import execution

# This query should trigger the planner and then supervisor nodes
test_query = """
Create a simple Python script that prints "Hello World".
Save it as test.py file.
"""

try:
    print("Starting test...")
    result = execution(user_query=test_query)
    print("Success!")
    if result and "history" in result:
        for h in result["history"]:
            print(f"Agent: {h.get('agent')}")
except Exception as e:
    print(f"\nError occurred: {e}")
    print(f"Error type: {type(e).__name__}")
    
    import traceback
    print("\nFull traceback:")
    traceback.print_exc()