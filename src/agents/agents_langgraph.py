"""
Agent definitions using LangGraph's create_react_agent
"""
import os
import logging
from langgraph.prebuilt import create_react_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from src.prompts.template import apply_prompt_template, get_prompt_template
from src.config.agents import AGENT_LLM_MAP, AGENT_PROMPT_CACHE_MAP

# Import tools with proper @tool decorators
from src.tools.python_repl import python_repl_tool
from src.tools.bash_tool import bash_tool
from src.tools.search import tavily_tool
from src.tools.crawl import crawl_tool

# Get LLM module
llm_module = os.environ.get('LLM_MODULE', 'src.agents.llm')
if llm_module == 'src.agents.llm_st': 
    from src.agents.llm_st import get_llm_by_type
else: 
    from src.agents.llm import get_llm_by_type

logger = logging.getLogger(__name__)

# Create agents using LangGraph's built-in create_react_agent
research_agent = create_react_agent(
    get_llm_by_type(AGENT_LLM_MAP.get("researcher", "basic")),
    tools=[tavily_tool, crawl_tool]
)

coder_agent = create_react_agent(
    get_llm_by_type(AGENT_LLM_MAP.get("coder", "basic")),
    tools=[python_repl_tool, bash_tool]
)

# Reporter agent with custom CherryAI prompt for enhanced PDF generation
def create_reporter_agent_with_context(state):
    """Create reporter agent with contextualized CherryAI prompt template"""
    try:
        from datetime import datetime
        
        # Get context from state
        user_request = state.get("request", "No specific request provided")
        full_plan = state.get("full_plan", "No plan available")
        current_time = datetime.now().strftime("%a %b %d %Y %H:%M:%S %z")
        
        # Get the enhanced CherryAI reporter prompt and format it
        reporter_prompt_template = get_prompt_template("reporter")
        formatted_prompt = reporter_prompt_template.format(
            CURRENT_TIME=current_time,
            USER_REQUEST=user_request,
            FULL_PLAN=full_plan
        )
        
        # Create a prompt template with the formatted system prompt
        prompt = ChatPromptTemplate.from_messages([
            ("system", formatted_prompt),
            MessagesPlaceholder(variable_name="messages"),
        ])
        
        # Create the agent with custom prompt
        llm = get_llm_by_type(AGENT_LLM_MAP.get("reporter", "basic"))
        agent = create_react_agent(
            llm,
            tools=[python_repl_tool, bash_tool],
            prompt=prompt
        )
        return agent
    except Exception as e:
        logger.warning(f"Failed to create reporter agent with custom prompt: {e}")
        # Fallback to basic agent
        return create_react_agent(
            get_llm_by_type(AGENT_LLM_MAP.get("reporter", "basic")),
            tools=[python_repl_tool, bash_tool]
        )

# Basic reporter agent for fallback
reporter_agent = create_react_agent(
    get_llm_by_type(AGENT_LLM_MAP.get("reporter", "basic")),
    tools=[python_repl_tool, bash_tool]
)

# Browser agent (if needed)
try:
    from src.tools.browser import browser_tool
    browser_agent = create_react_agent(
        get_llm_by_type(AGENT_LLM_MAP.get("browser", "basic")),
        tools=[browser_tool]
    )
except ImportError:
    logger.warning("Browser tool not available")
    browser_agent = None

# Log successful agent creation
logger.info(f"Research agent created: {research_agent}")
logger.info(f"Coder agent created: {coder_agent}")
logger.info(f"Reporter agent created: {reporter_agent}")
if browser_agent:
    logger.info(f"Browser agent created: {browser_agent}")