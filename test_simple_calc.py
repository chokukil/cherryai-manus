#!/usr/bin/env python3
"""
Simple test to verify tool execution with print statement
"""
import os
import sys
from src.workflow import run_agent_workflow

def test_simple_calculation():
    """Test basic calculation with explicit print"""
    print("=" * 50)
    print("TEST: Simple Calculation with Print")
    print("=" * 50)
    
    # Request with explicit print instruction
    result = run_agent_workflow(
        user_input="1+1을 계산하고 결과를 print()로 출력해줘",
        debug=True
    )
    
    print("\n=== Test Results ===")
    if result and "history" in result:
        for history in result["history"]:
            agent = history.get('agent', 'unknown')
            message = history.get('message', '')
            print(f"\nAgent: {agent}")
            if "2" in str(message):
                print("✅ SUCCESS: Found result '2' in output!")
            print(f"Message preview: {str(message)[:300]}...")
            print("-" * 30)
    
    return result

if __name__ == "__main__":
    # Remove artifacts folder if exists
    import shutil
    if os.path.exists("./artifacts/"):
        shutil.rmtree("./artifacts/")
    
    # Run test
    result = test_simple_calculation()
    
    # Check if we got the result
    found_result = False
    if result and "history" in result:
        for history in result["history"]:
            if "2" in str(history.get('message', '')):
                found_result = True
                break
    
    if found_result:
        print("\n✅ TEST PASSED: Tool execution working correctly!")
    else:
        print("\n❌ TEST FAILED: Result not found in output")