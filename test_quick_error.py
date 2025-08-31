#!/usr/bin/env python3
"""
Quick test to identify the exact error
"""

import sys
import os

# Set environment variables before importing
os.environ['LLM_MODULE'] = 'src.agents.llm'

from main import execution

test_query = "Just say hello"

try:
    print("Starting test...")
    result = execution(user_query=test_query)
    print("Success!")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()