# 🍒 CherryAI 실시간 스트리밍 구현

## 개요
CherryAI 프로젝트에 실시간 스트리밍 기능을 구현하여 각 에이전트의 작업 상태를 UI에서 실시간으로 확인할 수 있도록 했습니다.

## 구현 내용

### 1. 이벤트 큐 시스템 (`src/utils/event_queue.py`)
- 글로벌 이벤트 큐를 사용한 thread-safe 구현
- 에이전트와 UI 간 실시간 통신 지원
- 주요 함수:
  - `put_event()`: 이벤트 추가
  - `get_event()`: 이벤트 가져오기 (non-blocking)
  - `has_events()`: 이벤트 존재 확인
  - `clear_queue()`: 큐 초기화

### 2. 비동기 실행 함수 (`main.py`)
- `execution_stream()`: 비동기 스트리밍 실행 함수
- 백그라운드에서 워크플로우 실행하면서 이벤트 yield
- asyncio를 사용한 non-blocking 실행

### 3. 에이전트 이벤트 발생 (`src/graph/nodes.py`)
각 에이전트 노드에서 실시간 이벤트 발생:
- **coordinator_node**: 작업 조정 상태 알림
- **planner_node**: 계획 수립 상태 알림  
- **supervisor_node**: 다음 작업 결정 알림
- **code_node**: 데이터 분석/시각화 상태 알림
- **reporter_node**: 보고서 작성 상태 알림

### 4. UI 통합 (`app/app.py`)
- asyncio 이벤트 루프를 사용한 비동기 실행
- 실시간 이벤트 처리 및 UI 업데이트
- 각 에이전트별 상태 표시 컨테이너

## 이벤트 타입

### agent_start
```python
{
    "type": "agent_start",
    "agent": "에이전트명",
    "message": "시작 메시지"
}
```

### agent_message  
```python
{
    "type": "agent_message",
    "agent": "에이전트명",
    "message": "상태 메시지"
}
```

### agent_complete
```python
{
    "type": "agent_complete",
    "agent": "에이전트명",
    "goto": "다음 에이전트" (optional)
}
```

### workflow_complete
```python
{
    "type": "workflow_complete",
    "result": {워크플로우 결과}
}
```

## 테스트

테스트 스크립트 실행:
```bash
python3 test_streaming.py
```

Streamlit 앱 실행:
```bash
cd app
streamlit run app.py
```

## 주요 특징

1. **실시간 업데이트**: 각 에이전트의 작업 상태가 실시간으로 UI에 반영
2. **비동기 실행**: UI가 블로킹되지 않고 반응성 유지
3. **Thread-safe**: 멀티스레드 환경에서 안전한 이벤트 큐
4. **확장 가능**: 새로운 에이전트나 이벤트 타입 추가 용이

## 구현 원칙

- **No Hard-coding**: 패턴 매칭이나 룰 기반 분기 없음
- **LLM 지능형 결정**: LLM이 모든 결정을 내림
- **CherryAI 브랜딩**: 모든 출력물에 CherryAI 이름 사용
- **Generic 구현**: AWS/Bedrock 등 특정 플랫폼 참조 제거