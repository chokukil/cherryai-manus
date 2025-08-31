import sys
import os

# Get the project root directory (parent of app directory)
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Add project root to the beginning of sys.path for proper imports
sys.path.insert(0, project_root)

# Also set PYTHONPATH environment variable
os.environ['PYTHONPATH'] = project_root
os.environ['LLM_MODULE'] = 'src.agents.llm_st'

# Import centralized paths configuration
from src.config.paths import ARTIFACTS_DIR, DATA_DIR

# Verify imports work correctly
try:
    from src.agents.agents_langgraph import research_agent, coder_agent, reporter_agent
    print("✅ All agents imported successfully")
except ImportError as e:
    print(f"❌ Import failed: {e}")
    print(f"Current working directory: {os.getcwd()}")
    print(f"Project root: {project_root}")
    print(f"sys.path: {sys.path}")
    sys.exit(1)

import streamlit as st
import asyncio
from main import execution, execution_stream  # Phase 4 Fix: Import both sync and async versions

##################### Title ########################
st.set_page_config(page_title="🍒CherryAI - AI Automation Framework", page_icon="🍒", layout="wide")
st.title("🍒CherryAI - AI Automation Framework")
st.markdown('''- This is multi-agent based AI Automation chatbot''')
st.markdown('''
            - You can find the source code in 
            [this Github](https://github.com/cherryai/cherryai)
            ''')

####################### Initialization ###############################
# Store the initial value of widgets in session state
if "messages" not in st.session_state: 
    st.session_state["messages"] = []
if "history_ask" not in st.session_state: 
    st.session_state["history_ask"] = []
if "history_answer" not in st.session_state: 
    st.session_state["history_answer"] = []

####################### Application ###############################

if user_input := st.chat_input("Your message"):  # User input
    st.chat_message("user").write(user_input)
    st.session_state["recent_ask"] = user_input
    
    # Define agent nodes and descriptions (AWS pattern)
    node_names = ["coordinator", "planner", "supervisor", "coder", "reporter"]
    tool_node_names = ["coder", "reporter"]
    node_descriptions = {
        "coordinator": "전체 프로세스 조정 및 최종 응답 생성",
        "planner": "분석 계획 수립 및 작업 분배", 
        "supervisor": "코드 및 결과물 검증",
        "coder": "데이터 처리 및 시각화 코드 작성",
        "reporter": "분석 결과 해석 및 보고서 작성"
    }
    
    # Response process starts
    with st.chat_message("assistant"):
        # Initial message
        main_response = st.empty()
        main_response.write("🔄 분석 작업을 시작합니다...")
        
        # Create expanders for each agent step (AWS pattern)
        if "process_containers" not in st.session_state:
            st.session_state["process_containers"] = {}
            st.session_state["tool_containers"] = {}
            st.session_state["reasoning_containers"] = {}
            
        # Create agent sections with AWS pattern
        for node_name in node_names:
            with st.expander(f"🔄 {node_name.upper()}: {node_descriptions[node_name]}", expanded=True):
                
                # Create two columns: left for Agent message, right for Reasoning and Tool
                left_col, right_col = st.columns([1, 1])
                
                # Left column - Agent message (AWS pattern)
                with left_col:
                    st.markdown(f"💬 Agent message:")
                    st.session_state["process_containers"][node_name] = st.empty()
                    st.session_state["process_containers"][node_name].info(f"⏳ Waiting...")
                
                # Right column - Reasoning and Tool (AWS pattern)
                with right_col:
                    # Reasoning section for reasoning agents
                    if node_name != "supervisor":  # All agents except supervisor use reasoning
                        st.markdown(f"🧠 Reasoning:")
                        st.session_state["reasoning_containers"][node_name] = st.empty()
                        st.session_state["reasoning_containers"][node_name].info(f"Reasoning not used yet")
                        st.markdown("---")
                    
                    # Tool section for agents that use tools
                    if node_name in tool_node_names:
                        st.markdown(f"🔧 Tool message:")
                        st.markdown(f"**Input:**")
                        st.session_state["tool_containers"][node_name] = {}
                        st.session_state["tool_containers"][node_name]["input"] = st.empty()
                        st.markdown(f"**Output:**")
                        st.session_state["tool_containers"][node_name]["output"] = st.empty()
                        st.session_state["tool_containers"][node_name]["input"].info(f"Tool not used yet")
                        st.session_state["tool_containers"][node_name]["output"].info(f"Tool not used yet")
                
                st.markdown("---")  # Divider between agent sections
        
        # Show artifacts directory status with enhanced sync
        with st.expander("📁 Artifacts directory", expanded=False):
            artifacts_status = st.empty()
            artifacts_status.info(f"📂 Path: {ARTIFACTS_DIR}")
            
        # Register UI containers for real-time sync
        from src.utils.event_queue import update_ui_containers
        
        ui_containers = {
            'process_containers': st.session_state.get("process_containers", {}),
            'tool_containers': st.session_state.get("tool_containers", {}),
            'reasoning_containers': st.session_state.get("reasoning_containers", {}),
            'artifacts_container': artifacts_status
        }
        
        # Register containers for real-time updates
        update_ui_containers(ui_containers)
        
        # Phase 4 Fix: Use streaming execution for real-time updates
        with st.spinner('🔄 분석 중...'):
            try:
                # Context optimization for Streamlit threading
                import warnings
                warnings.filterwarnings('ignore', category=UserWarning, module='streamlit')
                
                # Phase 4 Fix: Implement streaming execution with real-time event handling
                exe_results = None
                
                # Create event loop for streaming
                async def run_stream():
                    result = {'history': []}
                    async for event in execution_stream(user_input):
                        # Handle real-time events
                        if event.get('type') == 'agent_message':
                            agent = event.get('agent')
                            message = event.get('message')
                            if agent in st.session_state["process_containers"]:
                                st.session_state["process_containers"][agent].info(f"💬 {message}")
                            
                        elif event.get('type') == 'agent_complete':
                            agent = event.get('agent')
                            if agent in st.session_state["process_containers"]:
                                st.session_state["process_containers"][agent].success(f"✅ Completed")
                                
                        elif event.get('type') == 'tool_input':
                            agent = event.get('agent')
                            content = event.get('content')
                            if agent in tool_node_names and agent in st.session_state["tool_containers"]:
                                st.session_state["tool_containers"][agent]["input"].code(content, language="python")
                                
                        elif event.get('type') == 'tool_output':
                            agent = event.get('agent')
                            content = event.get('content')
                            if agent in tool_node_names and agent in st.session_state["tool_containers"]:
                                st.session_state["tool_containers"][agent]["output"].text(content)
                                
                        elif event.get('type') == 'workflow_complete':
                            result = event.get('result', result)
                            
                    return result
                
                # Run the async stream
                try:
                    # Check if event loop is already running
                    loop = asyncio.get_running_loop()
                    # If we're in an existing loop, use concurrent futures
                    import concurrent.futures
                    with concurrent.futures.ThreadPoolExecutor() as executor:
                        future = executor.submit(
                            lambda: asyncio.run(run_stream())
                        )
                        exe_results = future.result(timeout=300)  # 5 minute timeout
                except RuntimeError:
                    # No running loop, create new one
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    try:
                        exe_results = loop.run_until_complete(run_stream())
                    finally:
                        loop.close()
                        asyncio.set_event_loop(None)
                
                # Update UI with results from history (AWS pattern)
                if "history" in exe_results and exe_results["history"]:
                    last_message = ""
                    for history in exe_results["history"]:
                        agent_name = history["agent"]
                        message = history["message"]
                        
                        # Update agent message container
                        if agent_name in st.session_state["process_containers"]:
                            st.session_state["process_containers"][agent_name].success(f"✅ {message}")
                        
                        # Update tool containers if available
                        if agent_name in tool_node_names and "tool_input" in history:
                            if "input" in st.session_state["tool_containers"][agent_name]:
                                st.session_state["tool_containers"][agent_name]["input"].code(
                                    history["tool_input"], language="python"
                                )
                            if "output" in st.session_state["tool_containers"][agent_name] and "tool_output" in history:
                                st.session_state["tool_containers"][agent_name]["output"].text(
                                    history["tool_output"]
                                )
                        
                        last_message = message
                    
                    # Show final message
                    main_response.success(f"✅ {last_message}")
                else:
                    main_response.error("❌ 실행 중 오류가 발생했습니다.")
                    
                # Update artifacts directory status
                if os.path.exists(ARTIFACTS_DIR):
                    artifacts_files = os.listdir(ARTIFACTS_DIR)
                    if artifacts_files:
                        artifacts_status.success(f"✅ Generated files: {', '.join(artifacts_files[:5])}")
                    else:
                        artifacts_status.warning("⚠️ No files generated yet")
                else:
                    artifacts_status.info("📂 Directory will be created during execution")
                        
            except Exception as e:
                main_response.error(f"❌ 실행 중 오류 발생: {str(e)}")
                # Update all containers to show error state
                for node_name in node_names:
                    if node_name in st.session_state["process_containers"]:
                        st.session_state["process_containers"][node_name].error("❌ 실행 실패")