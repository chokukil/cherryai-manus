from typing import Dict, Any, List
from src.tools.crawl import handle_crawl_tool, crawl_tool
from src.tools.search import handle_tavily_tool, tavily_tool
from src.tools.bash_tool import handle_bash_tool
from src.tools.python_repl import handle_python_repl_tool

# OpenAI format tool definitions
tool_list = [
    {
        "type": "function",
        "function": {
            "name": "crawl_tool",
            "description": "Use this to crawl a url and get a readable content in markdown format.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "The url to crawl."
                    }
                },
                "required": ["url"]
            }
        }
    },
    {
        "type": "function", 
        "function": {
            "name": "tavily_tool",
            "description": "Use this tool to search the internet for real-time information, current events, or specific data. Provides relevant search results from Tavily's search engine API.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query to look up on the internet."
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "python_repl_tool",
            "description": "Use this to execute python code and do data analysis or calculation. If you want to see the output of a value, you should print it out with `print(...)`. This is visible to the user.",
            "parameters": {
                "type": "object",
                "properties": {
                    "code": {
                        "type": "string",
                        "description": "The python code to execute to do further analysis or calculation."
                    }
                },
                "required": ["code"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "bash_tool",
            "description": "Use this to execute bash command and do necessary operations.",
            "parameters": {
                "type": "object",
                "properties": {
                    "cmd": {
                        "type": "string",
                        "description": "The bash command to be executed."
                    }
                },
                "required": ["cmd"]
            }
        }
    }
]

# LangChain용 설정 - 실제 tool 함수들
research_tool_config = {
    "tools": [tavily_tool, crawl_tool]
}

def process_search_tool(tool) -> dict:
    """Process a tool invocation - OpenAI format
    
    Args:
        tool: Dict with 'name' and 'input' keys
        
    Returns:
        Tool result message in OpenAI format
    """
    
    tool_name = tool['name']
    tool_input = tool.get('input', {})
    
    results = ""
    
    if tool_name == "tavily_tool":
        query = tool_input.get("query", "")
        if query:
            results = handle_tavily_tool(query=query)
        else:
            results = "Error: No query provided for tavily_tool"
            
    elif tool_name == "crawl_tool":
        if tool_input:
            results = handle_crawl_tool(tool_input)
        else:
            results = "Error: No URL provided for crawl_tool"
            
    elif tool_name == "python_repl_tool":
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