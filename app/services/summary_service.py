import os
import json
from google import genai
from google.genai import types

def summarize_news_items(news_items: list[dict]) -> list[dict]:
    """
    뉴스 기사 목록을 받아 Gemini API를 이용해 각 기사별로
    - ai_summary (AI 요약)
    - why_it_matters (이 뉴스가 왜 중요한가)
    - keywords (핵심 키워드 리스트)
    를 추가하여 반환합니다.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    
    # 1. API 키가 없거나 기본값인 경우의 폴백(Fallback) 처리
    if not api_key or api_key == "your_gemini_api_key_here":
        for item in news_items:
            item["ai_summary"] = "API 키가 설정되지 않아 요약을 생성할 수 없습니다."
            item["why_it_matters"] = "정보 없음"
            item["keywords"] = []
        return news_items

    # 2. Gemini 클라이언트 초기화
    client = genai.Client(api_key=api_key)
    
    # 3. 초보자가 이해하기 쉬운 명확한 JSON 구조 반환 요구 프롬프트 작성
    system_instruction = """
    당신은 전문 IT 뉴스 큐레이터이자 요약 AI입니다.
    주어진 기사 제목과 내용을 바탕으로 다음 JSON 양식에 맞추어 한국어로 답변해주세요.
    반드시 순수한 JSON 데이터만 반환해야 합니다.

    {
        "ai_summary": "기사의 핵심 내용을 2~3문장으로 명확하게 요약하세요.",
        "why_it_matters": "이 뉴스가 IT 업계나 독자에게 왜 중요한지 1문장으로 핵심만 설명하세요.",
        "keywords": ["키워드1", "키워드2", "키워드3"]
    }
    """
    
    # 4. 각 뉴스 기사마다 순회하며 요약 수행
    for item in news_items:
        title = item.get("title", "제목 없음")
        content = item.get("summary", "내용 없음")
        
        prompt = f"기사 제목: {title}\n기사 내용: {content}"
        
        try:
            # 유료 티어 모델 gemini-2.0-flash 사용 (빠르고 안정적)
            response = client.models.generate_content(
                model='gemini-2.0-flash',
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.3, # 안정적인 JSON 출력을 위해 창의성(온도)을 낮춤
                    response_mime_type="application/json", # JSON 포맷 강제 (명세서 요구사항 충족)
                )
            )
            
            # JSON 파싱 시도
            result_json = json.loads(response.text)
            
            # 파싱 성공 시 원본 딕셔너리에 새로운 필드 할당
            item["ai_summary"] = result_json.get("ai_summary", "요약 필드가 누락되었습니다.")
            item["why_it_matters"] = result_json.get("why_it_matters", "중요도 필드가 누락되었습니다.")
            item["keywords"] = result_json.get("keywords", [])
            
        except json.JSONDecodeError:
            # 프롬프트 무시하고 Gemini가 이상한 텍스트를 반환하여 JSON 형식을 어겼을 때의 폴백
            item["ai_summary"] = "AI가 올바른 결과를 반환하지 못했습니다. (JSON 형식 오류)"
            item["why_it_matters"] = "분석 실패"
            item["keywords"] = []
            
        except Exception as e:
            # 기타 네트워크 오류 등 API 호출 실패 시의 폴백
            item["ai_summary"] = f"요약 중 통신 오류가 발생했습니다: {str(e)}"
            item["why_it_matters"] = "오류 발생"
            item["keywords"] = []
            
    # 5. 모든 처리가 완료된 리스트를 반환
    return news_items
