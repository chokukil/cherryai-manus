#!/usr/bin/env python3
"""
Debug tool messages to understand the infinite loop
"""
import os
import sys

# Add a limit to prevent infinite loops
os.environ['MAX_AGENT_TURNS'] = '3'

from src.agents.agents import create_react_agent

def test_tool_messages():
    """Test to see what messages are being passed"""
    print("=" * 50)
    print("DEBUG: Tool Message Flow")
    print("=" * 50)
    
    # Create a coder agent
    agent = create_react_agent(agent_name="coder")
    
    # Prepare test state
    state = {
        "messages": [
            {"role": "user", "content": "Calculate 1+1 and print the result"}
        ]
    }
    
    # Limit turns to prevent infinite loop
    agent.MAX_TURNS = 3
    
    # Invoke agent
    result = agent.invoke(state=state)
    
    print("\n=== Final Result ===")
    print(f"Type: {type(result)}")
    print(f"Content: {result}")
    
    return result

if __name__ == "__main__":
    test_tool_messages()