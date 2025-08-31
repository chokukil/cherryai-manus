# CherryAI Manus

멀티 에이전트 기반 데이터 분석 자동화 프레임워크

## 🏗️ 아키텍처

CherryAI는 계층적 멀티 에이전트 시스템으로 구성됩니다:

```
Coordinator → Planner → Supervisor → [Researcher, Coder, Reporter]
```

- **Coordinator**: 초기 요청 분석 및 라우팅
- **Planner**: 작업 계획 수립
- **Supervisor**: 에이전트 간 작업 조율
- **Researcher**: 정보 수집 및 검색
- **Coder**: 데이터 분석 코드 실행
- **Reporter**: 최종 보고서 생성

## ✨ 주요 기능

- 🤖 **LLM 통합**: OpenAI API 호환 로컬 모델 지원
- 🐍 **Python 실행**: 내장 Python REPL로 데이터 분석 자동화
- 📊 **실시간 UI**: Streamlit 기반 실시간 진행상황 표시
- 📁 **자동 저장**: 모든 결과물을 `./artifacts/`에 자동 저장
- 📝 **PDF 보고서**: 분석 결과를 PDF 형태로 자동 생성

## 🚀 Quick Start

### 1. 설치
```bash
git clone https://github.com/chokukil/cherryai-manus.git
cd cherryai-manus
pip install -r requirements.txt
```

### 2. 실행
```bash
# 웹 UI로 실행 (권장)
streamlit run app/app.py

# 또는 터미널에서 직접 실행
python main.py
```

### 3. 사용 예시
- 웹 브라우저에서 http://localhost:8501 접속
- 분석하고 싶은 데이터 파일을 `./data/` 폴더에 저장
- 분석 요청 입력 (예: "CSV 파일을 분석해서 마케팅 인사이트 도출해줘")
- 실시간으로 진행상황 확인
- 완료 후 `./artifacts/`에서 결과 파일 확인

## 📁 디렉토리 구조

```
CherryAI_manus/
├── app/                 # Streamlit UI
├── src/
│   ├── agents/          # 멀티 에이전트 구현
│   ├── tools/           # Python/Bash 실행 도구
│   ├── prompts/         # 에이전트별 프롬프트
│   └── graph/           # 워크플로우 그래프
├── data/                # 입력 데이터 (사용자가 추가)
└── artifacts/           # 출력 결과 (자동 생성)
```

## ⚙️ 설정

`src/config/` 디렉토리에서 설정 변경 가능:
- OpenAI API 설정
- 에이전트별 프롬프트 수정
- 모델 선택 및 파라미터 조정

## 📄 License

MIT License