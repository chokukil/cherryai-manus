import os
import json
import pprint
import logging
from datetime import datetime
from copy import deepcopy
from typing import Literal
from langchain_core.messages import HumanMessage
from langgraph.types import Command
from langgraph.graph import END
from src.utils.event_queue import put_event
from src.utils.result_accumulator import add_analysis_result

# Use LangGraph standard implementation - no fallback
# Direct imports - fail fast if there's an issue
from src.agents.agents_langgraph import research_agent, coder_agent, reporter_agent
    
#from src.agents.llm import get_llm_by_type, llm_call
from src.config import TEAM_MEMBERS
from src.config.paths import ARTIFACTS_DIR, DATA_DIR, get_artifact_path, get_data_path
from src.config.agents import AGENT_LLM_MAP, AGENT_PROMPT_CACHE_MAP
from src.prompts.template import apply_prompt_template
from src.tools.search import handle_ddgs_search
from .types import State, Router

from textwrap import dedent
from src.utils.common_utils import get_message_from_string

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
#logger.setLevel(logging.INFO)  # 기본 레벨은 INFO로 설정

# Verify agents are properly imported
logger.info("Using LangGraph implementation for agents")
logger.info(f"Agents loaded: research={research_agent}, coder={coder_agent}, reporter={reporter_agent}")

RESPONSE_FORMAT = "Response from {}:\n\n<response>\n{}\n</response>\n\n*Please execute the next step.*"
FULL_PLAN_FORMAT = "Here is full plan :\n\n<full_plan>\n{}\n</full_plan>\n\n*Please consider this to select the next step.*"
CLUES_FORMAT = "Here is clues form {}:\n\n<clues>\n{}\n</clues>\n\n"

def extract_text_from_agent_result(result):
    """Extract text content from agent result - OpenAI format (content is a string)."""
    if isinstance(result, dict) and "content" in result:
        # In OpenAI format, content is directly a string
        return str(result["content"])
    else:
        return str(result)

class Colors:
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'

def research_node(state: State) -> Command[Literal["supervisor"]]:
    """Node for the researcher agent that performs research tasks."""
    logger.info(f"{Colors.GREEN}===== Research agent starting task ====={Colors.END}")
    
    # Use pre-initialized LangGraph agent directly
    result = research_agent.invoke(state)
    # Extract content from LangGraph response
    if isinstance(result, dict) and "messages" in result:
        last_message = result["messages"][-1]
        if hasattr(last_message, 'content'):
            result = {"content": last_message.content}
        else:
            result = {"content": str(last_message)}
    
    clues = state.get("clues", "")
    full_response = extract_text_from_agent_result(result)
    clues = '\n\n'.join([clues, CLUES_FORMAT.format("researcher", full_response)])
    
    # Add result to accumulator
    add_analysis_result(
        agent="researcher",
        stage="Research and Information Gathering",
        content=full_response,
        tool_input=state.get("request", "Research task"),
        tool_output=full_response
    )

    logger.info("Research agent completed task")
    logger.debug(f"Research agent response: {full_response}")

    history = state.get("history", [])
    history.append({"agent":"researcher", "message": full_response})
    return Command(
        update={
            "messages": [get_message_from_string(role="user", string=RESPONSE_FORMAT.format("researcher", full_response), imgs=[])],
            "messages_name": "researcher",
            "clues": clues,
            "history": history
        },
        goto="supervisor",
    )

def code_node(state: State) -> Command[Literal["supervisor"]]:
    """Node for the coder agent that executes Python code."""
    logger.info(f"{Colors.GREEN}===== Code agent starting task ====={Colors.END}")
    
    # 실시간 이벤트 발생
    put_event({
        "type": "agent_start",
        "agent": "coder",
        "message": "Coder 에이전트가 데이터 분석 및 시각화를 시작합니다..."
    })
    
    # Ensure artifacts directory exists using absolute path
    os.makedirs(ARTIFACTS_DIR, exist_ok=True)
    logger.debug(f"Artifacts directory ensured at: {ARTIFACTS_DIR}")
    
    # Use pre-initialized LangGraph agent directly
    result = coder_agent.invoke(state)
    
    # Extract tool usage information for enhanced UI display
    tool_input = ""
    tool_output = ""
    
    # Extract content from LangGraph response and parse tool information
    if isinstance(result, dict) and "messages" in result:
        last_message = result["messages"][-1]
        
        # Enhanced tool extraction logic based on AWS pattern
        for i, msg in enumerate(result["messages"]):
            # Check for AIMessage with tool calls
            if hasattr(msg, 'tool_calls') and msg.tool_calls:
                for tool_call in msg.tool_calls:
                    # Extract tool input
                    if hasattr(tool_call, 'args'):
                        if 'code' in tool_call.args:
                            tool_input = tool_call.args['code']
                            logger.info(f"{Colors.YELLOW}Tool Input (Python): {tool_input[:200]}...{Colors.END}")
                        elif 'cmd' in tool_call.args:
                            tool_input = tool_call.args['cmd']
                            logger.info(f"{Colors.YELLOW}Tool Input (Bash): {tool_input}{Colors.END}")
            
            # Check for ToolMessage (tool response)
            if hasattr(msg, '__class__') and msg.__class__.__name__ == 'ToolMessage':
                tool_output = str(msg.content)
                logger.info(f"{Colors.GREEN}Tool Output captured: {tool_output[:200]}...{Colors.END}")
            # Also check for tool results in content
            elif hasattr(msg, 'content') and msg.content:
                content_str = str(msg.content)
                # More precise pattern matching
                if 'Successfully executed:' in content_str or 'Stdout:' in content_str:
                    # Extract the actual output part
                    if 'Stdout:' in content_str:
                        tool_output = content_str.split('Stdout:')[1].strip()
                    else:
                        tool_output = content_str
                    logger.info(f"{Colors.GREEN}Tool Output found in content{Colors.END}")
        
        if hasattr(last_message, 'content'):
            result = {"content": last_message.content}
        else:
            result = {"content": str(last_message)}
    
    clues = state.get("clues", "")
    full_response = extract_text_from_agent_result(result)
    clues = '\n\n'.join([clues, CLUES_FORMAT.format("coder", full_response)])

    logger.debug(f"\n{Colors.RED}Coder - current state messages:\n{pprint.pformat(state['messages'], indent=2, width=100)}{Colors.END}")
    logger.debug(f"\n{Colors.RED}Coder response:\n{pprint.pformat(full_response, indent=2, width=100)}{Colors.END}")

    # Create enhanced history entry with tool usage information (AWS pattern)
    history = state.get("history", [])
    history_entry = {
        "agent": "coder", 
        "message": full_response,
        "tool_input": tool_input if tool_input else "No tool input captured",
        "tool_output": tool_output if tool_output else "No tool output captured"
    }
    
    # Emit real-time events for UI update
    if tool_input:
        put_event({
            "type": "tool_input",
            "agent": "coder",
            "content": tool_input
        })
    if tool_output:
        put_event({
            "type": "tool_output",
            "agent": "coder",
            "content": tool_output
        })
    
    history.append(history_entry)

    # Save analysis results using ResultAccumulator
    # Track generated files
    generated_files = []
    artifacts_dir = ARTIFACTS_DIR
    if os.path.exists(artifacts_dir):
        for file in os.listdir(artifacts_dir):
            if file.endswith(('.csv', '.png', '.jpg', '.jpeg', '.pdf', '.html')):
                generated_files.append(file)
    
    # Add result to accumulator with rich information
    add_analysis_result(
        agent="coder",
        stage="Data Analysis and Visualization",
        content=full_response,
        tool_input=tool_input if tool_input else None,
        tool_output=tool_output if tool_output else None,
        files_generated=generated_files if generated_files else None
    )

    logger.info(f"{Colors.GREEN}===== Coder completed task ====={Colors.END}")
    
    # 실시간 이벤트 발생 - 작업 완료
    put_event({
        "type": "agent_message",
        "agent": "coder",
        "message": "데이터 분석 및 시각화가 완료되었습니다."
    })
    
    put_event({
        "type": "agent_complete",
        "agent": "coder"
    })
    
    return Command(
        update={
            "messages": [get_message_from_string(role="user", string=RESPONSE_FORMAT.format("coder", full_response), imgs=[])],
            "messages_name": "coder",
            "clues": clues,
            "history": history
        },
        goto="supervisor",
    )

def browser_node(state: State) -> Command[Literal["supervisor"]]:
    """Node for the browser agent that performs web browsing tasks."""
    logger.info("Browser agent starting task")
    
    # Browser agent might not be available
    try:
        from src.agents.agents_langgraph import browser_agent
        result = browser_agent.invoke(state)
        # Extract content from LangGraph response
        if isinstance(result, dict) and "messages" in result:
            last_message = result["messages"][-1]
            if hasattr(last_message, 'content'):
                result = {"content": last_message.content}
            else:
                result = {"content": str(last_message)}
    except (ImportError, AttributeError):
        logger.warning("Browser agent not available")
        result = {"content": "Browser agent not available"}
    
    clues = state.get("clues", "")
    full_response = extract_text_from_agent_result(result)
    clues = '\n\n'.join([clues, CLUES_FORMAT.format("browser", full_response)])
    logger.info("Browser agent completed task")
    logger.debug(f"Browser agent response: {full_response}")

    history = state.get("history", [])
    history.append({"agent":"browser", "message": full_response})
    return Command(
        update={
            "messages": [get_message_from_string(role="user", string=RESPONSE_FORMAT.format("browser", full_response), imgs=[])],
            "messages_name": "browser",
            "clues": clues,
            "history": history
        },
        goto="supervisor"
    )

def supervisor_node(state: State) -> Command[Literal["researcher", "coder", "browser", "reporter", "__end__"]]:
    """Supervisor node that decides which agent should act next."""
    logger.info(f"{Colors.GREEN}===== Supervisor evaluating next action ====={Colors.END}")
    
    # 실시간 이벤트 발생
    put_event({
        "type": "agent_start",
        "agent": "supervisor",
        "message": "Supervisor 에이전트가 다음 작업을 검토합니다..."
    })
    
    prompt_cache, cache_type = AGENT_PROMPT_CACHE_MAP["supervisor"]
    if prompt_cache: logger.debug(f"{Colors.GREEN}Supervisor - Prompt Cache Enabled{Colors.END}")
    else: logger.debug(f"{Colors.GREEN}Supervisor - Prompt Cache Disabled{Colors.END}")
    system_prompts, messages = apply_prompt_template("supervisor", state, prompt_cache=prompt_cache, cache_type=cache_type)    
    llm = get_llm_by_type(AGENT_LLM_MAP["supervisor"])
    # Streaming is now configured in the LLM initialization, not as an attribute
    llm_caller = llm_call(llm=llm, verbose=False, tracking=False)
    
    clues, full_plan = state.get("clues", ""), state.get("full_plan", "")       
    # OpenAI format: content is a string, not a list
    if isinstance(messages[-1]["content"], str):
        messages[-1]["content"] = '\n\n'.join([messages[-1]["content"], FULL_PLAN_FORMAT.format(full_plan), clues])
    else:
        # Fallback for any remaining Bedrock format messages
        messages[-1]["content"][-1]["text"] = '\n\n'.join([messages[-1]["content"][-1]["text"], FULL_PLAN_FORMAT.format(full_plan), clues])
    
    response, ai_message = llm_caller.invoke(
        agent_name="supervisor",
        messages=messages,
        system_prompts=system_prompts,
        enable_reasoning=False,
        reasoning_budget_tokens=8192
    )
    # Handle response properly - it's an AIMessage object, not a dict
    full_response = response.content if hasattr(response, 'content') else str(response)

    if full_response.startswith("```json"): full_response = full_response.removeprefix("```json")
    if full_response.endswith("```"): full_response = full_response.removesuffix("```")
    
    full_response = json.loads(full_response)   
    goto = full_response["next"]

    logger.debug(f"\n{Colors.RED}Supervisor - current state messages:\n{pprint.pformat(state['messages'], indent=2, width=100)}{Colors.END}")
    logger.debug(f"\n{Colors.RED}Supervisor response:{full_response}{Colors.END}")
    
    # Log the plan status for better tracking
    if full_plan:
        logger.info(f"{Colors.YELLOW}Current plan status:{Colors.END}")
        logger.info(f"{Colors.YELLOW}{full_plan[:500]}...{Colors.END}" if len(full_plan) > 500 else f"{Colors.YELLOW}{full_plan}{Colors.END}")

    if goto == "FINISH":
        goto = "__end__"
        #logger.info("Workflow completed")
        logger.info(f"\n{Colors.GREEN}===== Workflow completed ====={Colors.END}")
    else:
        #logger.info(f"Supervisor delegating to: {goto}")
        logger.info(f"{Colors.GREEN}Supervisor delegating to: {goto}{Colors.END}")

    history = state.get("history", [])
    history.append({"agent":"supervisor", "message": full_response})
    
    # Add supervisor decision to accumulator
    add_analysis_result(
        agent="supervisor",
        stage="Task Delegation",
        content=f"Supervisor decision: {json.dumps(full_response, ensure_ascii=False)}",
        tool_input="Review team progress and delegate next task",
        tool_output=f"Next agent: {goto}"
    )
    
    logger.info(f"{Colors.GREEN}===== Supervisor completed task ====={Colors.END}")
    
    # 실시간 이벤트 발생 - 작업 완료
    decision_msg = f"다음 작업: {goto}" if goto != "__end__" else "모든 작업이 완료되었습니다."
    put_event({
        "type": "agent_message",
        "agent": "supervisor",
        "message": decision_msg
    })
    
    put_event({
        "type": "agent_complete",
        "agent": "supervisor",
        "goto": goto
    })
    
    return Command(
        goto=goto,
        update={
            "next": goto,
            "history": history
        }
    )

def planner_node(state: State) -> Command[Literal["supervisor", "__end__"]]:
    """Planner node that generate the full plan."""
    logger.info(f"{Colors.GREEN}===== Planner generating full plan ====={Colors.END}")
    
    # 시작 이벤트 발생
    put_event({
        "type": "agent_start",
        "agent": "planner",
        "message": "Planner 에이전트 시작..."
    })
    
    logger.info(f"{Colors.BLUE}===== Planner - Deep thinking mode: {state.get('deep_thinking_mode')} ====={Colors.END}")
    logger.info(f"{Colors.BLUE}===== Planner - Search before planning: {state.get('search_before_planning')} ====={Colors.END}")
    logger.debug(f"\n{Colors.RED}Planner - current state messages:\n{pprint.pformat(state['messages'], indent=2, width=100)}{Colors.END}")
    prompt_cache, cache_type = AGENT_PROMPT_CACHE_MAP["planner"]
    if prompt_cache: logger.debug(f"{Colors.GREEN}Planner - Prompt Cache Enabled{Colors.END}")
    else: logger.debug(f"{Colors.GREEN}Planner - Prompt Cache Disabled{Colors.END}")
    system_prompts, messages = apply_prompt_template("planner", state, prompt_cache=prompt_cache, cache_type=cache_type)
    # whether to enable deep thinking mode
       
    # Phase 2 Fix: Check if a plan already exists to avoid regeneration
    full_plan = state.get("full_plan", "")
    if full_plan:
        # Plan already exists, just return it without regenerating
        logger.info(f"{Colors.YELLOW}===== Planner: Using existing plan, skipping regeneration ====={Colors.END}")
        
        history = state.get("history", [])
        # Don't append duplicate history entry
        
        # 메시지 이벤트 발생
        put_event({
            "type": "agent_message",
            "agent": "planner",
            "message": f"Using existing plan:\n{full_plan}"
        })
        
        # 완료 이벤트 발생
        put_event({
            "type": "agent_complete",
            "agent": "planner",
            "message": "Planner 에이전트 완료 (기존 계획 사용)"
        })
        
        return Command(
            update={
                "messages": [get_message_from_string(role="user", string=full_plan, imgs=[])],
                "messages_name": "planner",
                "history": history
            },
            goto="supervisor",
        )
    
    # No existing plan, generate a new one
    # Don't include empty full_plan in the prompt to avoid confusion
    
    llm = get_llm_by_type(AGENT_LLM_MAP["planner"])    
    # Streaming is now configured in the LLM initialization, not as an attribute
    llm_caller = llm_call(llm=llm, verbose=False, tracking=False)
        
    if state.get("deep_thinking_mode"): llm = get_llm_by_type("reasoning")
    if state.get("search_before_planning"):
        searched_content = handle_ddgs_search(state["request"])
        messages = deepcopy(messages)
        # OpenAI format: content is a string, not a list
        search_results = f"\n\n# Relative Search Results\n\n{json.dumps([{'title': elem['title'], 'content': elem['content']} for elem in searched_content], ensure_ascii=False)}"
        if isinstance(messages[-1]["content"], str):
            messages[-1]["content"] += search_results
        else:
            # Fallback for any remaining Bedrock format messages
            messages[-1]["content"][-1]["text"] += search_results
    if AGENT_LLM_MAP["planner"] in ["reasoning"]: enable_reasoning = True
    else: enable_reasoning = False

    response, ai_message = llm_caller.invoke(
        agent_name="planner",
        messages=messages,
        system_prompts=system_prompts,
        enable_reasoning=enable_reasoning,
        reasoning_budget_tokens=8192
    )
    # Handle response properly - it's an AIMessage object, not a dict
    full_response = response.content if hasattr(response, 'content') else str(response)
    logger.debug(f"\n{Colors.RED}Planner response:\n{pprint.pformat(full_response, indent=2, width=100)}{Colors.END}")

    goto = "supervisor"
        
    history = state.get("history", [])
    history.append({"agent":"planner", "message": full_response})
    
    # Add planner result to accumulator
    add_analysis_result(
        agent="planner",
        stage="Execution Plan Generation",
        content=full_response,
        tool_input=state.get("request", "Create execution plan"),
        tool_output=full_response
    )
    
    # 메시지 이벤트 발생
    put_event({
        "type": "agent_message",
        "agent": "planner",
        "message": full_response
    })
    
    # 완료 이벤트 발생
    put_event({
        "type": "agent_complete",
        "agent": "planner",
        "message": "Planner 에이전트 완료"
    })
    
    logger.info(f"{Colors.GREEN}===== Planner completed task ====={Colors.END}")
    return Command(
        update={
            "messages": [get_message_from_string(role="user", string=full_response, imgs=[])],
            "messages_name": "planner",
            "full_plan": full_response,
            "history": history
        },
        goto=goto,
    )

def coordinator_node(state: State) -> Command[Literal["planner", "__end__"]]:
    """Coordinator node that communicate with customers."""
    logger.info(f"{Colors.GREEN}===== Coordinator talking...... ====={Colors.END}")
    
    # 시작 이벤트 발생
    put_event({
        "type": "agent_start",
        "agent": "coordinator",
        "message": "Coordinator 에이전트 시작..."
    })
    
    # Extract report filename from user request if specified
    request = state.get("request", "")
    report_filename = state.get("report_filename", "")
    
    if not report_filename:
        # Try to extract filename from request
        import re
        # Look for patterns like "CherryAI_Report.pdf" or "generate XXX.pdf" or "create XXX report"
        filename_patterns = [
            r'([A-Za-z0-9_\-]+\.pdf)',  # Direct PDF filename
            r'generate\s+([A-Za-z0-9_\-]+)(?:\.pdf)?',  # "generate XXX" or "generate XXX.pdf"
            r'create\s+([A-Za-z0-9_\-]+)\s+report',  # "create XXX report"
            r'만들어.*?([A-Za-z0-9_\-]+\.pdf)',  # Korean pattern with PDF
            r'생성.*?([A-Za-z0-9_\-]+\.pdf)',  # Korean "generate" pattern
        ]
        
        for pattern in filename_patterns:
            match = re.search(pattern, request, re.IGNORECASE)
            if match:
                report_filename = match.group(1)
                if not report_filename.endswith('.pdf'):
                    report_filename += '.pdf'
                break
        
        # Default filename if none specified
        if not report_filename:
            report_filename = "analysis_report.pdf"
    
    logger.info(f"{Colors.YELLOW}Report filename set to: {report_filename}{Colors.END}")
    
    prompt_cache, cache_type = AGENT_PROMPT_CACHE_MAP["coordinator"]
    if prompt_cache: logger.debug(f"{Colors.GREEN}Coordinator - Prompt Cache Enabled{Colors.END}")
    else: logger.debug(f"{Colors.GREEN}Coordinator - Prompt Cache Disabled{Colors.END}")
    system_prompts, messages = apply_prompt_template("coordinator", state, prompt_cache=prompt_cache, cache_type=cache_type)
    llm = get_llm_by_type(AGENT_LLM_MAP["coordinator"])    
    # Streaming is now configured in the LLM initialization, not as an attribute
    llm_caller = llm_call(llm=llm, verbose=False, tracking=False)
    if AGENT_LLM_MAP["coordinator"] in ["reasoning"]: enable_reasoning = True
    
    response, ai_message = llm_caller.invoke(
        agent_name="coordinator",
        messages=messages,
        system_prompts=system_prompts,
        enable_reasoning=False,
        reasoning_budget_tokens=8192
    )
    
    logger.debug(f"\n{Colors.RED}Current state messages:\n{pprint.pformat(state['messages'], indent=2, width=100)}{Colors.END}")
    logger.debug(f"\n{Colors.RED}Coordinator response:\n{pprint.pformat(response, indent=2, width=100)}{Colors.END}")

    goto = "__end__"
    # Handle response properly - it's an AIMessage object, not a dict
    response_text = response.content if hasattr(response, 'content') else str(response)
    if "handoff_to_planner" in response_text: goto = "planner"

    history = state.get("history", [])
    history.append({"agent":"coordinator", "message": response_text})
    
    # 메시지 이벤트 발생
    put_event({
        "type": "agent_message",
        "agent": "coordinator",
        "message": response_text
    })
    
    # 완료 이벤트 발생
    put_event({
        "type": "agent_complete",
        "agent": "coordinator",
        "message": "Coordinator 에이전트 완료"
    })

    logger.info(f"{Colors.GREEN}===== Coordinator completed task ====={Colors.END}")
    return Command(
        update={
            "history": history,
            "report_filename": report_filename  # Pass the extracted/default filename
        },
        goto=goto,
    )

def reporter_node(state: State) -> Command[Literal["supervisor"]]:
    """Reporter node that write a final report."""
    logger.info(f"{Colors.GREEN}===== Reporter write final report ====={Colors.END}")
    logger.debug(f"\n{Colors.RED}Reporter11 - current state messages:\n{pprint.pformat(state['messages'], indent=2, width=100)}{Colors.END}")
    
    # 실시간 이벤트 발생
    put_event({
        "type": "agent_start",
        "agent": "reporter",
        "message": "Reporter 에이전트가 최종 보고서를 작성합니다..."
    })

    # Ensure artifacts directory exists using absolute path
    os.makedirs(ARTIFACTS_DIR, exist_ok=True)
    logger.debug(f"Reporter: Artifacts directory ensured at: {ARTIFACTS_DIR}")

    # Use standard create_react_agent pattern from AWS
    from src.agents.agents import create_react_agent
    reporter_agent = create_react_agent(agent_name="reporter")
    result = reporter_agent.invoke(state=state)
    
    # Extract response based on the structure returned by create_react_agent
    # The agent returns an ai_message dict with 'content' field
    if isinstance(result, dict) and "content" in result:
        # Handle different content structures
        if isinstance(result["content"], list) and len(result["content"]) > 0:
            # Bedrock format: content is a list of dicts with 'text' field
            if isinstance(result["content"][-1], dict) and "text" in result["content"][-1]:
                full_response = result["content"][-1]["text"]
            else:
                full_response = str(result["content"][-1])
        elif isinstance(result["content"], str):
            # OpenAI format: content is directly a string
            full_response = result["content"]
        else:
            full_response = str(result["content"])
    else:
        # Fallback: convert the entire result to string
        full_response = str(result)
    
    # Extract tool usage information for UI display
    tool_input = ""
    tool_output = ""
    # Tool extraction will be handled by the standard tool processing logic

    clues = state.get("clues", "")
    clues = '\n\n'.join([clues, CLUES_FORMAT.format("reporter", full_response)])

    logger.debug(f"\n{Colors.RED}Reporter - current state messages:\n{pprint.pformat(state['messages'], indent=2, width=100)}{Colors.END}")
    logger.debug(f"\n{Colors.RED}Reporter response:\n{pprint.pformat(full_response, indent=2, width=100)}{Colors.END}")

    # Create enhanced history entry with tool usage information
    history = state.get("history", [])
    history_entry = {
        "agent": "reporter", 
        "message": full_response
    }
    
    # Add tool usage information if available
    if tool_input:
        history_entry["tool_input"] = tool_input
    if tool_output:
        history_entry["tool_output"] = tool_output
    
    history.append(history_entry)
    
    # Generate PDF report from accumulated results
    try:
        from src.utils.pdf_generator import generate_final_report
        from src.utils.artifact_manager import get_artifact_manager
        from src.utils.result_accumulator import get_accumulator
        
        # Get artifact manager and accumulator
        artifact_manager = get_artifact_manager()
        accumulator = get_accumulator()
        
        # Add current result to accumulator first
        add_analysis_result(
            agent="reporter",
            stage="Final Report Generation",
            content=full_response,
            tool_input="Generate comprehensive final report based on all analysis results",
            tool_output=full_response,
            files_generated=None
        )
        
        # Generate PDF report from all_results.txt
        results_file = accumulator.results_file
        if os.path.exists(results_file):
            # Use dynamic filename from state, fallback to default
            report_filename = state.get("report_filename", "analysis_report.pdf")
            logger.info(f"{Colors.YELLOW}Generating report with filename: {report_filename}{Colors.END}")
            
            pdf_path = generate_final_report(
                results_file_path=str(results_file),
                output_filename=report_filename,
                artifact_manager=artifact_manager
            )
            
            # Run DoD (Definition of Done) checks
            from src.utils.dod_checker import run_dod_checks
            
            dod_results = run_dod_checks(
                results_file=str(results_file),
                artifact_manager=artifact_manager,
                session_history=history
            )
            
            # Generate comprehensive summary report with DoD results
            dod_summary = f"""
## 품질 검증 결과 (Definition of Done)
- **전체 상태**: {dod_results['overall_status']} ({dod_results['overall_score']:.1f}%)
- **검증 항목**: {dod_results['total_checks']}개 중 {dod_results['passed_checks']}개 통과
- **실패 항목**: {dod_results['failed_checks']}개
- **경고 항목**: {dod_results['warning_checks']}개

### 검증 세부사항:
"""
            for check in dod_results['checks']:
                status_emoji = {
                    'passed': '✅', 'failed': '❌', 'warning': '⚠️', 'skipped': '⏭️'
                }
                emoji = status_emoji.get(check.status.value, '❓')
                dod_summary += f"- {emoji} **{check.name}**: {check.details}\n"
            
            if dod_results['recommendations']:
                dod_summary += f"\n### 개선 권장사항:\n"
                for rec in dod_results['recommendations']:
                    dod_summary += f"- {rec}\n"
            
            # Generate enhanced summary report
            summary_content = f"""
# CherryAI 분석 요약 보고서

## 최종 분석 결과
{full_response}

{dod_summary}

## 전체 분석 내역
{accumulator.get_summary()}

## 세션 정보
- 생성 시각: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
- 세션 ID: {artifact_manager.get_session_info().get('session_id', 'N/A')}
- 품질 점수: {dod_results['overall_score']:.1f}%
- 전체 상태: {dod_results['overall_status']}
"""
            
            # Save enhanced summary
            artifact_manager.save_artifact(
                content=summary_content,
                filename="analysis_summary.md",
                subdirectory="reports"
            )
            
            # Save DoD check results as JSON
            import json
            dod_json = json.dumps({
                'dod_results': {
                    **dod_results,
                    'checks': [
                        {
                            'name': check.name,
                            'description': check.description,
                            'status': check.status.value,
                            'details': check.details,
                            'required': check.required,
                            'weight': check.weight
                        }
                        for check in dod_results['checks']
                    ]
                }
            }, indent=2, ensure_ascii=False)
            
            artifact_manager.save_artifact(
                content=dod_json,
                filename="dod_check_results.json",
                subdirectory="reports"
            )
            
            if pdf_path:
                logger.info(f"{Colors.GREEN}📄 PDF 보고서 생성 완료: {pdf_path.name}{Colors.END}")
            else:
                logger.warning(f"{Colors.YELLOW}⚠️  PDF 생성 실패, HTML 리포트로 대체됨{Colors.END}")
        
        # Track final report files
        generated_files = []
        session_dir = artifact_manager.current_session_dir
        if session_dir and session_dir.exists():
            for file_path in session_dir.rglob('*'):
                if file_path.is_file() and file_path.suffix in ['.pdf', '.html', '.md']:
                    generated_files.append(str(file_path.relative_to(session_dir)))
        
    except Exception as e:
        logger.error(f"{Colors.RED}❌ PDF 생성 중 오류 발생: {e}{Colors.END}")
        generated_files = []
        
        # Fallback: still add result to accumulator
        add_analysis_result(
            agent="reporter",
            stage="Final Report Generation (Error Recovery)",
            content=full_response,
            tool_input="Generate comprehensive final report",
            tool_output=f"Report generation error: {e}",
            files_generated=None
        )
    
    logger.info(f"{Colors.GREEN}===== Reporter completed task ====={Colors.END}")
    
    # 실시간 이벤트 발생 - 작업 완료
    put_event({
        "type": "agent_message", 
        "agent": "reporter",
        "message": f"최종 보고서가 작성되었습니다. 생성된 파일: {len(generated_files)}개"
    })
    
    put_event({
        "type": "files_generated",
        "agent": "reporter",
        "files": generated_files
    })
    
    put_event({
        "type": "agent_complete",
        "agent": "reporter"
    })
    
    return Command(
        update={
            #"messages": [get_message_from_string(role="user", string=full_response, imgs=[])],
            "messages": [get_message_from_string(role="user", string=RESPONSE_FORMAT.format("reporter", full_response), imgs=[])],
            "messages_name": "reporter",
            "history": history,
            "clues": clues
        },
        goto="supervisor"
    )