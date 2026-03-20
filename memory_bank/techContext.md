# Tech Context

## 기술 스택 (Tech Stack)
- **Language**: Python 3.9+
- **Framework**: FastAPI
- **Server**: Uvicorn
- **Data Validation**: Pydantic
- **Feed Parser**: `feedparser`
- **AI Integration**: Google GenAI (`google-genai`)
- **Config Management**: `python-dotenv`

## 주요 환경 및 제약 (Environment & Constraints)
- **환경 변수**: `GEMINI_API_KEY`가 `.env` 파일에 존재해야 정상 작동함.
- **초보자 교육용**: 너무 복잡한 의존성 컨테이너나 과도한 추상화는 지양하고 직관적인 함수 호출 방식으로 설계.
