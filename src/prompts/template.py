import os
from datetime import datetime
from langchain_core.prompts import PromptTemplate
from typing import Any, Dict

def get_prompt_template(prompt_name: str) -> str:
    template = open(os.path.join(os.path.dirname(__file__), f"{prompt_name}.md")).read()
    return template

def apply_prompt_template(prompt_name: str, state: Dict[str, Any], prompt_cache=False, cache_type="default") -> tuple:
    
    system_prompts = get_prompt_template(prompt_name)
    
    # Reporter prompt has too much Python code with braces to use format()
    # Use string replacement instead
    if prompt_name == "reporter":
        system_prompts = system_prompts.replace("{CURRENT_TIME}", datetime.now().strftime("%a %b %d %Y %H:%M:%S %z"))
        system_prompts = system_prompts.replace("{USER_REQUEST}", state["request"])
        system_prompts = system_prompts.replace("{FULL_PLAN}", state["full_plan"])
    elif prompt_name == "coder":
        context = {
            "CURRENT_TIME": datetime.now().strftime("%a %b %d %Y %H:%M:%S %z"),
            "USER_REQUEST": state["request"],
            "FULL_PLAN": state["full_plan"]
        }
        system_prompts = system_prompts.format(**context)
    else: 
        context = {"CURRENT_TIME": datetime.now().strftime("%a %b %d %Y %H:%M:%S %z")}
        system_prompts = system_prompts.format(**context)
    
    # Return tuple for backward compatibility with existing code
    return system_prompts, state["messages"]