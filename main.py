"""
Entry point script for the LangGraph Demo.
"""
import os
import sys
import shutil
import asyncio
import streamlit as st
from src.workflow import run_agent_workflow, run_agent_workflow_stream
from src.config.paths import ARTIFACTS_DIR
from src.utils.event_queue import put_event, get_event, clear_queue, has_events

def remove_artifact_folder(folder_path=None):
    """
    artifacts 폴더가 존재하면 삭제하는 함수
    
    Args:
        folder_path (str): 삭제할 폴더 경로 (None이면 기본 ARTIFACTS_DIR 사용)
    """
    if folder_path is None:
        folder_path = ARTIFACTS_DIR
        
    if os.path.exists(folder_path):
        print(f"'{folder_path}' 폴더를 삭제합니다...")
        try:
            # 폴더와 그 내용을 모두 삭제
            shutil.rmtree(folder_path)
            print(f"'{folder_path}' 폴더가 성공적으로 삭제되었습니다.")
        except Exception as e:
            print(f"오류 발생: {e}")
    else:
        print(f"'{folder_path}' 폴더가 존재하지 않습니다.")

def execution(user_query, clean_artifacts=True):
    """
    Execute the agent workflow
    
    Args:
        user_query: User input query
        clean_artifacts: Whether to clean artifacts folder before execution (default: True)
    """
    if clean_artifacts:
        remove_artifact_folder()
    result = run_agent_workflow(
        user_input=user_query,
        debug=False
    )

    # Print the conversation history
    print("\n=== Conversation History ===")
    print ("result", result)
    for history in result["history"]:

        print ("===")
        print (f'agent: {history["agent"]}')
        print (f'message: {history["message"]}')

    return result


async def execution_stream(user_query, clean_artifacts=True):
    """
    CherryAI 스트리밍 실행 함수
    실시간 이벤트를 통해 UI 업데이트 지원
    
    Args:
        user_query: User input query
        clean_artifacts: Whether to clean artifacts folder before execution (default: True)
    
    Yields:
        Events for real-time UI updates
    """
    if clean_artifacts:
        remove_artifact_folder()
    
    # 이벤트 큐 초기화
    clear_queue()
    
    # 백그라운드에서 워크플로우 실행
    async def run_workflow():
        try:
            # 기존 동기 함수를 비동기로 실행
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None, 
                run_agent_workflow,
                user_query,
                False  # debug=False
            )
            # 완료 이벤트 발생
            put_event({
                "type": "workflow_complete",
                "result": result
            })
        except Exception as e:
            put_event({
                "type": "error",
                "message": str(e)
            })
    
    # 워크플로우 시작
    workflow_task = asyncio.create_task(run_workflow())
    
    # 이벤트 모니터링 및 yield
    while not workflow_task.done():
        if has_events():
            event = get_event()
            if event:
                yield event
        await asyncio.sleep(0.01)
    
    # 남은 이벤트 처리
    while has_events():
        event = get_event()
        if event:
            yield event
    
    # 워크플로우 완료 대기
    try:
        await workflow_task
    except Exception as e:
        print(f"Workflow error: {e}")
    

if __name__ == "__main__":
    import streamlit as st
    
    st.title("🍒 CherryAI - Multi-Agent Assistant")
    st.markdown("Powered by local LLM and free search APIs")
    
    # Initialize session state
    if 'history' not in st.session_state:
        st.session_state.history = []
    
    # User input
    user_query = st.text_input("Enter your query:", placeholder="예: 2024년 미국 대선 결과를 분석해줘")
    
    # Toggle for streaming mode
    use_streaming = st.checkbox("Enable real-time updates (streaming)", value=True)
    
    # Process button
    if st.button("Process Query") and user_query:
        remove_artifact_folder()
        
        if use_streaming:
            # Create containers for real-time updates  
            status_container = st.empty()
            progress_container = st.container()
            
            # Streamlit context optimization
            @st.cache_data(ttl=1)
            def get_streamlit_context_safe():
                """Safely get streamlit context without warnings"""
                try:
                    import streamlit.runtime.scriptrunner.script_run_context as ctx
                    return ctx.get_script_run_ctx() is not None
                except ImportError:
                    return False
                except Exception:
                    return False
            
            # Run async streaming version with optimized context
            try:
                # Create status display
                with status_container.container():
                    st.subheader("🔄 Agent Status")
                    st.text("COORDINATOR: Waiting...")
                    st.text("PLANNER: Waiting...")
                    st.text("SUPERVISOR: Waiting...")
                    st.text("CODER: Waiting...")
                    st.text("REPORTER: Waiting...")
                
                # Run the streaming workflow with improved context handling
                result = None
                try:
                    # Check if event loop is already running
                    asyncio.get_running_loop()
                    # If we reach here, loop is running - use non-blocking approach
                    import concurrent.futures
                    with concurrent.futures.ThreadPoolExecutor() as executor:
                        future = executor.submit(
                            lambda: asyncio.run(execution_stream(user_query))
                        )
                        result = future.result(timeout=300)  # 5 minute timeout
                except RuntimeError:
                    # No running loop, safe to create new one
                    loop = asyncio.new_event_loop() 
                    asyncio.set_event_loop(loop)
                    try:
                        result = loop.run_until_complete(execution_stream(user_query))
                    finally:
                        loop.close()
                        asyncio.set_event_loop(None)
                
                # Store in session state
                st.session_state.history.append({
                    'query': user_query,
                    'result': result
                })
                
                # Display results
                st.success("✅ Processing complete!")
                
                # Show conversation history
                if result and "history" in result:
                    st.subheader("📝 Conversation History")
                    for history in result["history"]:
                        with st.expander(f"Agent: {history['agent']}"):
                            st.markdown(history["message"])
                            
            except Exception as e:
                st.error(f"Error: {str(e)}")
        else:
            # Original non-streaming version
            with st.spinner("Processing your request..."):
                try:
                    result = run_agent_workflow(user_input=user_query, debug=False)
                    
                    # Store in session state
                    st.session_state.history.append({
                        'query': user_query,
                        'result': result
                    })
                    
                    # Display results
                    st.success("Processing complete!")
                    
                    # Show conversation history
                    if result and "history" in result:
                        st.subheader("Conversation History")
                        for history in result["history"]:
                            with st.expander(f"Agent: {history['agent']}"):
                                st.markdown(history["message"])
                                
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    # Display previous queries
    if st.session_state.history:
        st.sidebar.header("Previous Queries")
        for i, item in enumerate(st.session_state.history):
            st.sidebar.text(f"{i+1}. {item['query'][:50]}...")