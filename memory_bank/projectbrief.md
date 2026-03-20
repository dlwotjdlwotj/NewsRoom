# Project Brief

## 프로젝트 목적 (Project Purpose)
- RSS 기반 IT 뉴스룸 백엔드를 FastAPI로 구축.
- 사용자가 입력한 RSS 주소에서 최신 뉴스를 가져오고, Gemini API를 통해 요약본을 생성하는 자동화 시스템 제공.
- 초보자 교육 목적으로 설계되어 간결하고 확장하기 쉬운 구조를 목표로 함.

## 성공 기준 (Success Criteria)
- 사용자가 제공한 RSS 피드 주소를 정상적으로 파싱.
- 생성된 뉴스 목록에 대한 적절한 한글 요약본을 생성 파이프라인(Gemini)을 통해 반환.
- REST API(`POST /api/news/summarize`)를 통한 안정적인 JSON 응답 제공.
