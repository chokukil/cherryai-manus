#!/usr/bin/env python3
"""
Test script to verify tool binding is working correctly
"""
import os
import sys
from src.workflow import run_agent_workflow

def test_simple_calculation():
    """Test basic calculation to verify tool binding"""
    print("=" * 50)
    print("TEST: Simple Calculation (1+1)")
    print("=" * 50)
    
    result = run_agent_workflow(
        user_input="1+1을 계산해줘",
        debug=True
    )
    
    print("\n=== Test Results ===")
    if result and "history" in result:
        for history in result["history"]:
            print(f"Agent: {history.get('agent', 'unknown')}")
            print(f"Message: {history.get('message', '')[:200]}...")
            print("-" * 30)
    
    return result

if __name__ == "__main__":
    # Remove artifacts folder if exists
    import shutil
    if os.path.exists("./artifacts/"):
        shutil.rmtree("./artifacts/")
    
    # Run test
    test_simple_calculation()