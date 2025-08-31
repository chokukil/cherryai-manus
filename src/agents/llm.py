import os
from typing import Optional, Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain.callbacks.streaming_stdout import StreamingStdOutCallbackHandler
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

from src.config import (
    OPENAI_MODEL,
    OPENAI_BASE_URL,
    OPENAI_API_KEY,
)
from src.config.agents import LLMType

class llm_call():
    """
    Wrapper class for LLM calls using OpenAI-compatible API
    """
    
    def __init__(self, **kwargs):
        self.llm = kwargs["llm"]
        self.verbose = kwargs.get("verbose", False)
        
    def invoke(self, **kwargs):
        """
        Invoke the LLM with the given messages and configuration
        """
        agent_name = kwargs.get("agent_name", None)
        system_prompts = kwargs.get("system_prompts", None)
        messages = kwargs["messages"]
        tool_config = kwargs.get("tool_config", None)
        
        # Convert messages to LangChain format
        langchain_messages = []
        
        # Add system message if provided
        if system_prompts:
            if isinstance(system_prompts, list):
                system_text = "\n".join(system_prompts)
            else:
                system_text = system_prompts
            langchain_messages.append(SystemMessage(content=system_text))
        
        # Convert messages to appropriate format
        for msg in messages:
            if isinstance(msg, dict):
                role = msg.get("role", "user")
                content = msg.get("content", "")
                
                if role == "user":
                    langchain_messages.append(HumanMessage(content=content))
                elif role == "assistant":
                    langchain_messages.append(AIMessage(content=content))
                elif role == "system":
                    langchain_messages.append(SystemMessage(content=content))
            elif isinstance(msg, (HumanMessage, AIMessage, SystemMessage)):
                langchain_messages.append(msg)
            else:
                # Default to human message for string inputs
                langchain_messages.append(HumanMessage(content=str(msg)))
        
        # Invoke the LLM
        if tool_config:
            # If tools are configured, bind them to the LLM
            if "tools" in tool_config:
                print(f"[LLM] Binding {len(tool_config['tools'])} tools: {[t.name for t in tool_config['tools']]}")
                self.llm = self.llm.bind_tools(tool_config["tools"])
                print(f"[LLM] Tools bound successfully")
        
        try:
            response = self.llm.invoke(langchain_messages)
            
            # Format response to match expected structure
            if hasattr(response, 'content'):
                ai_message = {
                    "role": "assistant",
                    "content": response.content
                }
            else:
                ai_message = {
                    "role": "assistant",
                    "content": str(response)
                }
            
            # Extract tool calls if present
            if hasattr(response, 'tool_calls') and response.tool_calls:
                ai_message["tool_calls"] = response.tool_calls
            
            # Extract reasoning if present (for models that support it)
            if hasattr(response, 'reasoning') and response.reasoning:
                ai_message["reasoning"] = response.reasoning
            elif hasattr(response, 'additional_kwargs'):
                # Some models put reasoning in additional_kwargs
                if 'reasoning' in response.additional_kwargs:
                    ai_message["reasoning"] = response.additional_kwargs['reasoning']
            
            return response, ai_message
            
        except Exception as e:
            print(f"Error invoking LLM: {e}")
            raise

def get_llm_by_type(llm_type: LLMType):
    """
    Get LLM instance by type. All types use the same local model now.
    """
    
    # All LLM types now use the same local OpenAI-compatible model
    # Different configurations can be applied based on the type if needed
    
    if llm_type == "reasoning":
        # For complex reasoning tasks - use higher token limit
        llm = ChatOpenAI(
            model=OPENAI_MODEL,
            base_url=OPENAI_BASE_URL,
            api_key=OPENAI_API_KEY,
            max_tokens=8192,
            temperature=0.01,
            streaming=True,
            request_timeout=900,  # 15 minutes timeout
            callbacks=[StreamingStdOutCallbackHandler()],
        )
        
    elif llm_type == "basic":
        # For straightforward tasks - standard configuration
        llm = ChatOpenAI(
            model=OPENAI_MODEL,
            base_url=OPENAI_BASE_URL,
            api_key=OPENAI_API_KEY,
            max_tokens=4096,
            temperature=0.01,
            streaming=True,
            request_timeout=900,  # 15 minutes timeout
            callbacks=[StreamingStdOutCallbackHandler()],
        )
        
    elif llm_type == "vision":
        # For vision tasks - same model (local model should support vision if needed)
        llm = ChatOpenAI(
            model=OPENAI_MODEL,
            base_url=OPENAI_BASE_URL,
            api_key=OPENAI_API_KEY,
            max_tokens=4096,
            temperature=0.01,
            streaming=True,
            request_timeout=900,  # 15 minutes timeout
            callbacks=[StreamingStdOutCallbackHandler()],
        )
        
    elif llm_type == "browser":
        # For browser automation tasks
        llm = ChatOpenAI(
            model=OPENAI_MODEL,
            base_url=OPENAI_BASE_URL,
            api_key=OPENAI_API_KEY,
            max_tokens=4096,
            temperature=0.01,
            streaming=False,  # Browser tool may not need streaming
            request_timeout=900,  # 15 minutes timeout
            callbacks=[StreamingStdOutCallbackHandler()],
        )
        
    else:
        raise ValueError(f"Unknown LLM type: {llm_type}")
        
    return llm


# Initialize LLMs for different purposes - now these will be cached
reasoning_llm = get_llm_by_type("reasoning")
basic_llm = get_llm_by_type("basic")
browser_llm = get_llm_by_type("browser")

# For backward compatibility
vision_llm = get_llm_by_type("vision")

if __name__ == "__main__":
    # Test the local LLM
    print("Testing local LLM...")
    response = basic_llm.invoke("Hello, how are you?")
    print(f"Response: {response.content}")