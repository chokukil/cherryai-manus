import os
import json
import logging
import streamlit as st
from src.prompts.template import apply_prompt_template
from src.config.agents import AGENT_LLM_MAP, AGENT_PROMPT_CACHE_MAP
from src.tools.research_tools import research_tool_config, process_search_tool
from src.tools.coder_tools import coder_tool_config, process_coder_tool
#from src.tools.browser_tools import browser_tool_config, process_browser_tool
from src.tools.reporter_tools import reporter_tool_config, process_reporter_tool

llm_module = os.environ.get('LLM_MODULE', 'src.agents.llm')
if llm_module == 'src.agents.llm_st': from src.agents.llm_st import get_llm_by_type, llm_call
else: from src.agents.llm import get_llm_by_type, llm_call

# 새 핸들러와 포맷터 설정
logger = logging.getLogger(__name__)
logger.propagate = False  # 상위 로거로 메시지 전파 중지
for handler in logger.handlers[:]:
    logger.removeHandler(handler)
handler = logging.StreamHandler()
formatter = logging.Formatter('\n%(levelname)s [%(name)s] %(message)s')  # 로그 레벨이 동적으로 표시되도록 변경
handler.setFormatter(formatter)
logger.addHandler(handler)
# DEBUG와 INFO 중 원하는 레벨로 설정
logger.setLevel(logging.INFO)  # 기본 레벨은 INFO로 설정

class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'

class create_react_agent():

    def __init__(self, **kwargs):

        self.agent_name = kwargs["agent_name"]
        self.llm = get_llm_by_type(AGENT_LLM_MAP[self.agent_name])
        # Removed self.llm.stream = True - streaming is already configured in llm.py
        self.llm_caller = llm_call(llm=self.llm, verbose=False, tracking=False)
        
        if AGENT_LLM_MAP[self.agent_name] in ["reasoning"]: self.enable_reasoning = True
        else: self.enable_reasoning = False
        
        if self.agent_name == "researcher": self.tool_config = research_tool_config
        elif self.agent_name == "coder": self.tool_config = coder_tool_config
        # elif self.agent_name == "browser": self.tool_config = browser_tool_config  # Browser not available
        elif self.agent_name == "reporter": self.tool_config = reporter_tool_config
        else: self.tool_config = None
        
        # Log tool configuration
        if self.tool_config and "tools" in self.tool_config:
            logger.info(f"{Colors.GREEN}✅ Configured {len(self.tool_config['tools'])} tools for {self.agent_name}{Colors.END}")
            logger.info(f"{Colors.GREEN}Tools: {[t.name for t in self.tool_config['tools']]}{Colors.END}")
            
        # 반복 대화 처리를 위한 설정
        if self.agent_name == "reporter":
            self.MAX_TURNS = 5  # Reporter should complete quickly
        else:
            self.MAX_TURNS = 15  # Other agents get more turns
        self.MAX_SAME_ERROR = 3  # Max times to retry same error
        self.turn = 0
        self.final_response = False
        self.error_history = []  # Track error patterns
        
    def invoke(self, **kwargs):

        state = kwargs.get("state", None)
        prompt_cache, cache_type = AGENT_PROMPT_CACHE_MAP[self.agent_name]
        system_prompts, messages = apply_prompt_template(self.agent_name, state, prompt_cache=prompt_cache, cache_type=cache_type)    
        
        # AWS Manus pattern: Simpler loop with clear termination
        while not self.final_response and self.turn < self.MAX_TURNS:
            self.turn += 1
            print(f"--- 대화 턴 {self.turn} ---")
            
            response, ai_message = self.llm_caller.invoke(
                agent_name=self.agent_name,
                messages=messages,
                system_prompts=system_prompts,
                tool_config=self.tool_config,
                enable_reasoning=self.enable_reasoning,
                reasoning_budget_tokens=8192
            )
            messages.append(ai_message)
            
            # Check for tool calls in OpenAI format
            if hasattr(response, 'tool_calls') and response.tool_calls:
                tool_requests_found = True
                
                # Process tool calls
                for tool_call in response.tool_calls:
                    tool_name = tool_call['name']
                    tool_input = tool_call['args']
                    
                    logger.info(f"{Colors.BOLD}\nToolUse - Tool Name: {tool_name}, Input: {tool_input}{Colors.END}")
                    
                    # Update UI with tool input immediately
                    if "tool_containers" in st.session_state and self.agent_name in st.session_state["tool_containers"]:
                        import json
                        tool_input_str = json.dumps(tool_input, indent=2) if isinstance(tool_input, dict) else str(tool_input)
                        st.session_state["tool_containers"][self.agent_name]["input"].code(
                            tool_input_str, language="python" if tool_name == "python_repl_tool" else "bash"
                        )
                    
                    # Create tool dict for processing
                    tool = {"name": tool_name, "input": tool_input}
                    
                    if self.agent_name == "researcher": 
                        tool_result_message = process_search_tool(tool)
                    elif self.agent_name == "coder": 
                        tool_result_message = process_coder_tool(tool)
                    elif self.agent_name == "reporter": 
                        tool_result_message = process_reporter_tool(tool)
                    else:
                        tool_result_message = {"role": "tool", "content": "Tool not available"}
                    
                    # Update UI with tool output
                    if "tool_containers" in st.session_state and self.agent_name in st.session_state["tool_containers"]:
                        st.session_state["tool_containers"][self.agent_name]["output"].text(
                            tool_result_message.get("content", "")
                        )
                    
                    messages.append(tool_result_message)
                    logger.info(f"{Colors.BOLD}ToolUse - 도구 실행 결과를 대화에 추가했습니다.{Colors.END}")
                
            else:
                # No tool use - final response
                self.final_response = True
                logger.info(f"{Colors.UNDERLINE}ToolUse - 최종 응답을 받았습니다.{Colors.END}")
                print("최종 응답을 받았습니다.")

        print("\n=== 대화 완료 ===")
        print("최종 응답:\n", response)
        print("메시지:\n", ai_message)
        
        return ai_message

research_agent = None
coder_agent = None
browser_agent = None
