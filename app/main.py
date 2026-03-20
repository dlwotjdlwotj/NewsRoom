# app/main.py

from fastapi import FastAPI
from dotenv import load_dotenv

# 라우터들을 모아둔 폴더(app/routers)에서 news 라우터를 가져옵니다.
from app.routers import news

# 1. 환경변수 불러오기
# `.env` 파일에 저장된 변수들(예: GEMINI_API_KEY)을 읽어와서 프로그램이 쓸 수 있게 메모리에 적재합니다.
# Gemini AI 요약 기능이 환경변수에서 키를 찾기 때문에 이 작업이 가장 먼저 실행되어야 합니다.
load_dotenv()

# 2. FastAPI 애플리케이션 인스턴스 생성
# `title` 속성을 지정하면, 브라우저에서 'http://127.0.0.1:8000/docs'로 접속했을 때 
# 표시되는 자동 생성 API 문서(Swagger UI)의 제목이 설정됩니다.
app = FastAPI(title="My Newsroom API")

# 3. 라우터(Router) 등록
# 기능별로 파일 단위로 분리해 설계한 news 라우터를 메인 애플리케이션에 연결(include)합니다.
# 이렇게 모듈을 분리해 두면(Router-Service 패턴) 나중에 유지보수하기가 매우 쉬워집니다.
app.include_router(news.router)
