# Progress

## 완료 이력 (Completed History)
- [2026-03] FastAPI 구조(`app/`) 기본 설계 완료.
- [2026-03] Pydantic `[NewsSummarizeRequest, NewsSummarizeResponse]` 작성 완료.
- [2026-03] `feedparser` 활용 RSS 파서(`services/rss.py`) 구현.
- [2026-03] `google-genai` 통신 기반 요약 서비스(`services/gemini.py`) 통합.
- [x] AGENTS.md + Cursor 규칙 기반 memory_bank 초기화 완료.
- [x] `.env` 설정 완료 (Gemini API Key 등록).
- [x] `app/services/summary_service.py` 구조적 프롬프트 기반 Gemini 요약 로직 추가 완료.
- [x] `app/schemas.py` Pydantic 검증 모델(NewsroomRequest, NewsItem, NewsroomResponse) 작성 완료.
- [x] `app/routers/news.py` 헬스체크 추가 및 신규 스키마/요약 서비스와 데이터 파이프라인 통합 완료.
- [x] `app/main.py` 애플리케이션 진입점 생성 (news 라우터 연결 완료).
- [x] `uvicorn` 실행으로 로컬 개발 테스트 서버 구동 (API 문서 `/docs` 개방).
- [x] FastAPI 뉴스룸 백엔드 MVP 완성 (기반 설계 및 파이프라인 연동).
- [x] 기존 FastAPI 백엔드를 **Streamlit 단일 UI 애플리케이션 구조로 리팩토링** (캐싱, 사이드바 등 피드백 적용).
- [x] `app/` 폴더 정리 및 `services/` 루트 디렉토리 분리로 경로 상대화 및 PYTHONPATH 문제 차단.
- [x] Streamlit 환경에 맞춘 서비스 비동기(async) 의존성 제거 및 전체 동기식(sync) 전환.
- [x] `requirements.txt` 간소화 (FastAPI 관련 구형 패키지 제외).
