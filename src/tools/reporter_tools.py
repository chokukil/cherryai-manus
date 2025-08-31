from typing import Dict, Any, List
from src.tools.python_repl import handle_python_repl_tool, python_repl_tool
from src.tools.bash_tool import handle_bash_tool, bash_tool

# LangChain용 설정 - 실제 tool 함수들
reporter_tool_config = {
    "tools": [python_repl_tool, bash_tool]
}

def process_reporter_tool(tool) -> dict:
    """Process a tool invocation - OpenAI format
    
    Args:
        tool: Dict with 'name' and 'input' keys
        
    Returns:
        Tool result message in OpenAI format
    """
    
    tool_name = tool["name"]
    tool_input = tool.get("input", {})
    
    results = ""
    
    if tool_name == "python_repl_tool":
        code = tool_input.get("code", "")
        if code:
            results = handle_python_repl_tool(code=code)
        else:
            results = "Error: No code provided for python_repl_tool"
            
    elif tool_name == "bash_tool":
        cmd = tool_input.get("cmd", "")
        if cmd:
            results = handle_bash_tool(cmd=cmd)
        else:
            results = "Error: No command provided for bash_tool"
            
    else:
        results = f"Unknown tool: {tool_name}"
        print(results)
    
    # Return OpenAI format tool result message
    return {
        "role": "tool",
        "content": results
    }