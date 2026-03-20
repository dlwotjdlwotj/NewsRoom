# Active Context

## 현재 작업 포커스 (Current Work Focus)
- FastAPI 구조를 폐기하고 단일 Streamlit UI-Service 구조로 전면 리팩토링.

## 진행 상황
- FastAPI 백엔드의 `app/` 폴더 전체 삭제.
- 순수 비즈니스 로직(RSS, Gemini)을 `services/` 폴더로 분리하여 루트에 배치.
- Streamlit 기반 통합 애플리케이션 `streamlit_app.py` 연동 (캐싱, UI 사이드바, 동기 처리 적용).
- `requirements.txt`에서 불필요한 의존성(fastapi, uvicorn, pydantic) 우적 완료.
