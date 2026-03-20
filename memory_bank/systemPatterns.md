# System Patterns

## 아키텍처 패턴 (Architectural Patterns)
이 프로젝트는 **단일 UI-Service 패턴**으로 간소화되었습니다.
1. **Presentation (`streamlit_app.py`)**: 
   - Streamlit을 활용하여 사용자 입/출력을 처리.
   - 캐싱(`@st.cache_data`)을 통한 비용 최소화 및 성능 고도화.
2. **Services (`services/`)**: 
   - 순수 비즈니스 로직 (RSS 읽기, AI 요약하기) 처리.
   - 외부 라이브러리(Feedparser, Gemini SDK)와 결합하여 데이터 변환 수행.

## 주요 컴포넌트
- `rss_service.py`: 외부 RSS XML 데이터를 동기(sync)적으로 파싱.
- `summary_service.py`: 프롬프트 생성 및 언어모델 추론 로직을 동기(sync)적으로 호출.
