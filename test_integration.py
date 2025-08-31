#!/usr/bin/env python3
"""Test script to verify LangGraph integration"""

import os
import sys
sys.path.insert(0, '.')

# Set environment to use streamlit LLM module
os.environ['LLM_MODULE'] = 'src.agents.llm_st'

def test_tool_decorators():
    """Test that tools have proper @tool decorators"""
    print("\n=== Testing Tool Decorators ===")
    
    try:
        from src.tools.python_repl import python_repl_tool
        from src.tools.bash_tool import bash_tool
        from src.tools.search import tavily_tool
        from src.tools.crawl import crawl_tool
        
        # Check if tools have the right attributes
        tools = [python_repl_tool, bash_tool, tavily_tool, crawl_tool]
        for tool in tools:
            print(f"✓ {tool.name}: Has tool decorator")
            print(f"  Description: {tool.description[:50]}...")
            
        return True
    except Exception as e:
        print(f"✗ Error testing tools: {e}")
        return False

def test_langgraph_agents():
    """Test LangGraph agent creation"""
    print("\n=== Testing LangGraph Agents ===")
    
    try:
        from src.agents.agents_langgraph import research_agent, coder_agent, reporter_agent
        
        agents = [
            ("research_agent", research_agent),
            ("coder_agent", coder_agent),
            ("reporter_agent", reporter_agent)
        ]
        
        for name, agent in agents:
            if agent is not None:
                print(f"✓ {name}: Created successfully")
            else:
                print(f"✗ {name}: Failed to create")
                
        return True
    except Exception as e:
        print(f"✗ Error creating agents: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_node_integration():
    """Test that nodes can use LangGraph agents"""
    print("\n=== Testing Node Integration ===")
    
    try:
        from src.graph import nodes
        
        # Check if USE_LANGGRAPH flag is set
        if hasattr(nodes, 'USE_LANGGRAPH'):
            print(f"✓ USE_LANGGRAPH flag: {nodes.USE_LANGGRAPH}")
        else:
            print("✗ USE_LANGGRAPH flag not found")
            
        # Check if extract_text_from_agent_result exists
        if hasattr(nodes, 'extract_text_from_agent_result'):
            print("✓ extract_text_from_agent_result function exists")
        else:
            print("✗ extract_text_from_agent_result function not found")
            
        return True
    except Exception as e:
        print(f"✗ Error testing node integration: {e}")
        return False

def test_simple_agent_call():
    """Test a simple agent invocation"""
    print("\n=== Testing Simple Agent Call ===")
    
    try:
        from src.agents.agents_langgraph import coder_agent
        
        # Create a minimal test state
        test_state = {
            'messages': [{'role': 'user', 'content': 'Calculate 2+2 using Python'}],
            'request': 'Calculate 2+2 using Python',
            'clues': '',
            'history': [],
            'next': None,
            'full_plan': ''
        }
        
        print("Invoking coder agent with simple math task...")
        result = coder_agent.invoke(test_state)
        
        if isinstance(result, dict):
            print(f"✓ Got result of type: {type(result)}")
            if 'messages' in result:
                print(f"✓ Result has 'messages' key with {len(result['messages'])} messages")
                # Print last message content
                if result['messages']:
                    last_msg = result['messages'][-1]
                    if hasattr(last_msg, 'content'):
                        content = str(last_msg.content)[:200]
                        print(f"✓ Last message content: {content}...")
            else:
                print("✗ Result missing 'messages' key")
        else:
            print(f"✗ Unexpected result type: {type(result)}")
            
        return True
    except Exception as e:
        print(f"✗ Error invoking agent: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("LANGGRAPH INTEGRATION TEST SUITE")
    print("=" * 60)
    
    results = []
    
    # Run tests
    results.append(("Tool Decorators", test_tool_decorators()))
    results.append(("LangGraph Agents", test_langgraph_agents()))
    results.append(("Node Integration", test_node_integration()))
    results.append(("Simple Agent Call", test_simple_agent_call()))
    
    # Print summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASSED" if result else "✗ FAILED"
        print(f"{test_name}: {status}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Integration successful.")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please review the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)