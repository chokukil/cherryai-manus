#!/usr/bin/env python3
"""Test script for Python session manager"""

from src.tools.python_session_manager import get_session_manager

def test_session_persistence():
    """Test that variables persist across executions"""
    print("Testing Python Session Manager...")
    
    # Get session manager
    manager = get_session_manager()
    
    # Test 1: Define a variable
    print("\n1. Defining variable 'x = 42'")
    result1 = manager.execute("x = 42\nprint(f'x = {x}')")
    print(f"Success: {result1['success']}")
    print(f"Output: {result1['stdout']}")
    
    # Test 2: Use the variable in next execution
    print("\n2. Using variable from previous execution")
    result2 = manager.execute("y = x * 2\nprint(f'x = {x}, y = {y}')")
    print(f"Success: {result2['success']}")
    print(f"Output: {result2['stdout']}")
    
    # Test 3: Import pandas and create DataFrame
    print("\n3. Creating pandas DataFrame")
    result3 = manager.execute("""
import pandas as pd
df = pd.DataFrame({'A': [1, 2, 3], 'B': [4, 5, 6]})
print(df)
print(f"DataFrame shape: {df.shape}")
""")
    print(f"Success: {result3['success']}")
    print(f"Output: {result3['stdout']}")
    
    # Test 4: Use DataFrame from previous execution
    print("\n4. Using DataFrame from previous execution")
    result4 = manager.execute("""
print(f"DataFrame columns: {df.columns.tolist()}")
print(f"DataFrame mean:\\n{df.mean()}")
""")
    print(f"Success: {result4['success']}")
    print(f"Output: {result4['stdout']}")
    
    # Get session info
    info = manager.get_session_info()
    print(f"\nSession Info:")
    print(f"  Execution count: {info['execution_count']}")
    print(f"  Variables: {info['variables']}")
    
    # Clean up
    manager.clear_session()
    print("\nSession cleared")
    
    return all([result1['success'], result2['success'], result3['success'], result4['success']])

if __name__ == "__main__":
    success = test_session_persistence()
    if success:
        print("\n✅ All tests passed!")
    else:
        print("\n❌ Some tests failed")
    exit(0 if success else 1)