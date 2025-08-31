"""
Streamlit-optimized LLM module for UI integration.
Based on llm.py but with Streamlit-specific callbacks and session state management.
"""

import os
import streamlit as st
from typing import Optional, Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain.callbacks.base import BaseCallbackHandler
from langchain.callbacks.streaming_stdout import StreamingStdOutCallbackHandler
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

from src.config import (
    OPENAI_MODEL,
    OPENAI_BASE_URL,
    OPENAI_API_KEY,
)
from src.config.agents import LLMType

class StreamlitCallbackHandler(BaseCallbackHandler):
    """Custom callback handler for Streamlit UI updates"""
    
    def __init__(self, agent_name: str = None):
        self.agent_name = agent_name
        self.tokens = []
        
    def on_llm_start(self, serialized: Dict[str, Any], prompts: List[str], **kwargs) -> None:
        """Called when LLM starts"""
        if self.agent_name and "process_containers" in st.session_state:
            container = st.session_state["process_containers"].get(self.agent_name)
            if container:
                container.info(f"🤔 Thinking...")
    
    def on_llm_new_token(self, token: str, **kwargs) -> None:
        """Called when a new token is generated"""
        self.tokens.append(token)
        if self.agent_name and "process_containers" in st.session_state:
            container = st.session_state["process_containers"].get(self.agent_name)
            if container:
                container.write("".join(self.tokens))
    
    def on_llm_end(self, response, **kwargs) -> None:
        """Called when LLM ends"""
        if self.agent_name and "process_containers" in st.session_state:
            container = st.session_state["process_containers"].get(self.agent_name)
            if container and self.tokens:
                container.success("✅ Response generated")

class llm_call():
    """
    Wrapper class for LLM calls using OpenAI-compatible API with Streamlit integration
    """
    
    def __init__(self, **kwargs):
        self.llm = kwargs["llm"]
        self.verbose = kwargs.get("verbose", False)
        self.agent_name = kwargs.get("agent_name", None)
        
    def invoke(self, **kwargs):
        """
        Invoke the LLM with the given messages and configuration
        """
        agent_name = kwargs.get("agent_name", self.agent_name)
        system_prompts = kwargs.get("system_prompts", None)
        messages = kwargs["messages"]
        tool_config = kwargs.get("tool_config", None)
        enable_reasoning = kwargs.get("enable_reasoning", False)
        
        # Update Streamlit UI if agent is active
        if agent_name and "current_agent" in st.session_state:
            st.session_state["current_agent"] = agent_name
            
            # Update agent status in UI
            if "process_containers" in st.session_state:
                container = st.session_state["process_containers"].get(agent_name)
                if container:
                    container.info(f"🔄 Processing...")
        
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
        
        # Handle reasoning display for Streamlit
        if enable_reasoning and agent_name and "reasoning_containers" in st.session_state:
            reasoning_container = st.session_state["reasoning_containers"].get(agent_name)
            if reasoning_container:
                reasoning_container.info("🧠 Extended reasoning enabled...")
        
        # Invoke the LLM
        if tool_config:
            # If tools are configured, bind them to the LLM
            if "tools" in tool_config:
                self.llm = self.llm.bind_tools(tool_config["tools"])
                
                # Update tool usage in UI
                if agent_name and "tool_containers" in st.session_state:
                    tool_container = st.session_state["tool_containers"].get(agent_name)
                    if tool_container:
                        tool_container["input"].info("🔧 Tools available")
        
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
                
                # Update tool usage in UI
                if agent_name and "tool_containers" in st.session_state:
                    tool_container = st.session_state["tool_containers"].get(agent_name)
                    if tool_container:
                        tool_container["output"].success(f"🔧 Used {len(response.tool_calls)} tools")
            
            # Update final status in UI
            if agent_name and "process_containers" in st.session_state:
                container = st.session_state["process_containers"].get(agent_name)
                if container:
                    container.write(ai_message["content"])
            
            # Store result in session state for history
            if agent_name and "ai_results" in st.session_state:
                st.session_state["ai_results"][agent_name] = ai_message
            
            return response, ai_message
            
        except Exception as e:
            error_msg = f"Error invoking LLM: {e}"
            print(error_msg)
            
            # Update error in UI
            if agent_name and "process_containers" in st.session_state:
                container = st.session_state["process_containers"].get(agent_name)
                if container:
                    container.error(f"❌ {error_msg}")
            
            raise

def get_llm_by_type(llm_type: LLMType, agent_name: str = None):
    """
    Get LLM instance by type with Streamlit callbacks.
    All types use the same local model now.
    """
    
    # Create custom callbacks for Streamlit
    callbacks = [
        StreamingStdOutCallbackHandler() if os.getenv("DEBUG") else None,
        StreamlitCallbackHandler(agent_name) if agent_name else None
    ]
    callbacks = [cb for cb in callbacks if cb is not None]
    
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
            callbacks=callbacks,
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
            callbacks=callbacks,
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
            callbacks=callbacks,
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
            callbacks=callbacks,
        )
        
    else:
        raise ValueError(f"Unknown LLM type: {llm_type}")
        
    return llm


# Initialize LLMs for different purposes - now these will be cached
reasoning_llm = get_llm_by_type("reasoning", "reasoning")
basic_llm = get_llm_by_type("basic", "basic")
browser_llm = get_llm_by_type("browser", "browser")

# For backward compatibility
vision_llm = get_llm_by_type("vision", "vision")

if __name__ == "__main__":
    # Test the local LLM with Streamlit callbacks
    print("Testing Streamlit-optimized LLM...")
    response = basic_llm.invoke("Hello, how are you?")
    print(f"Response: {response.content}")