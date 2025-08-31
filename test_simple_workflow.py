#!/usr/bin/env python3
"""Test a simple workflow to verify basic functionality"""

import os
import sys
sys.path.insert(0, '.')

# Set environment to use streamlit LLM module
os.environ['LLM_MODULE'] = 'src.agents.llm_st'

def test_simple_workflow():
    """Test a simple workflow"""
    print("=" * 60)
    print("SIMPLE WORKFLOW TEST")
    print("=" * 60)
    
    try:
        from src.workflow import get_graph
        
        # Get the workflow graph
        print("\n1. Getting workflow graph...")
        graph = get_graph()
        print("✓ Graph retrieved successfully")
        
        # Simple test query
        test_query = "Calculate 2+2 and show the result"
        
        # Create the initial state
        print("\n2. Creating initial state...")
        initial_state = {
            "request": test_query,
            "messages": [{"role": "user", "content": test_query}],
            "next": None,
            "clues": "",
            "full_plan": "",
            "history": [],
            "deep_thinking_mode": False,
            "search_before_planning": False
        }
        print("✓ Initial state created")
        
        # Run the workflow
        print("\n3. Running simple workflow...")
        print("-" * 60)
        
        try:
            # Use stream for better visibility
            for event in graph.stream(initial_state, {"recursion_limit": 10}):
                for node_name, node_output in event.items():
                    print(f"\n[{node_name}]")
                    if isinstance(node_output, dict):
                        if 'history' in node_output and node_output['history']:
                            last_history = node_output['history'][-1]
                            print(f"  Agent: {last_history.get('agent', 'unknown')}")
                            message = str(last_history.get('message', ''))[:200]
                            print(f"  Message: {message}...")
                        if 'next' in node_output:
                            print(f"  Next: {node_output['next']}")
                            
            print("-" * 60)
            print("\n✅ SIMPLE WORKFLOW TEST COMPLETED")
            return True
            
        except Exception as e:
            print(f"\n✗ Error during workflow: {e}")
            import traceback
            traceback.print_exc()
            return False
            
    except Exception as e:
        print(f"\n✗ Error during test: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_simple_workflow()
    sys.exit(0 if success else 1)