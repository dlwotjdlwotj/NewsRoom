# System Patterns

## 아키텍처 패턴 (Architectural Patterns)
이 프로젝트는 **Router-Service 패턴**을 사용합니다.
1. **Routers (`app/routers/`)**: 
   - HTTP 요청을 수신하고, 검증(Pydantic)을 수행.
   - 비즈니스 로직을 Services 계층에 위임 후 응답 포맷팅 진행.
2. **Services (`app/services/`)**: 
   - 순수 비즈니스 로직 (RSS 읽기, AI 요약하기) 처리.
   - 라우터 외의 다른 모듈에서도 재사용 가능하도록 설계.
3. **Schemas (`app/schemas/`)**: 
   - 데이터 교환을 위한 단일 출처 (Request/Response DTO).

## 주요 컴포넌트
- `rss.py`: 외부 RSS XML 데이터를 파싱.
- `gemini.py`: 프롬프트 생성 및 언어모델 추론 로직 통합.
