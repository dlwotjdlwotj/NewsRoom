import os
import json
import time
from google import genai
from google.genai import types

def summarize_news_items(news_items: list[dict]) -> list[dict]:
    """
    기존 동기(sync) 방식 유지 (Streamlit에 최적화)
    뉴스 기사 목록을 한 번에 묶어서(Batch) Gemini API에 처리 요청하여 
    API 호출(Quota)을 1회만 소모하도록 개선된 구조입니다.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key or api_key == "your_gemini_api_key_here":
        for item in news_items:
            item["ai_summary"] = "API 키가 설정되지 않아 요약을 생성할 수 없습니다."
            item["why_it_matters"] = "정보 없음"
            item["keywords"] = []
        return news_items

    if not news_items:
        return []

    client = genai.Client(api_key=api_key)
    
    system_instruction = """
    당신은 전문 IT 뉴스 큐레이터이자 요약 AI입니다.
    다음 제공되는 JSON 형식의 기사 목록(여러 개)을 분석하여, 각 기사별로 아래의 JSON 객체를 생성하고,
    반드시 이 객체들을 포함하는 '순수한 JSON 배열(Array)' 데이터만 반환하세요.
    
    각 객체의 요구사항:
    {
        "ai_summary": "기사의 핵심 내용을 2~3문장으로 명확하게 요약하세요.",
        "why_it_matters": "이 뉴스가 IT 업계나 독자에게 왜 중요한지 1문장으로 핵심만 설명하세요.",
        "keywords": ["키워드1", "키워드2", "키워드3"]
    }
    
    출력 예시 형태 (반드시 리스트 기호 대괄호 사용):
    [
        {"ai_summary": "...", "why_it_matters": "...", "keywords": [...]},
        {"ai_summary": "...", "why_it_matters": "...", "keywords": [...]}
    ]
    기사의 순서를 반드시 원본과 동일하게 맞춰주세요.
    """
    
    # 1. 여러 기사를 하나의 데이터로 병합 (Prompt 구성)
    articles_data = []
    for idx, item in enumerate(news_items, 1):
        articles_data.append({
            "index": idx,
            "title": item.get("title", "제목 없음"),
            "content": item.get("summary", "내용 없음")
        })
        
    prompt = f"다음 {len(news_items)}개의 기사 목록을 순서대로 분석하여 JSON 배열로 응답해주세요:\n{json.dumps(articles_data, ensure_ascii=False)}"
    
    max_retries = 2
    for attempt in range(max_retries):
        try:
            # 새로운 할당량을 사용하기 위해 gemini-2.5-flash-lite 모델 사용
            response = client.models.generate_content(
                model='gemini-2.5-flash-lite',
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.3,
                    response_mime_type="application/json",
                )
            )
            
            # 2. JSON 파싱 시도 (리스트 형태)
            results_array = json.loads(response.text)
            
            if not isinstance(results_array, list):
                raise ValueError("배열 형태의 JSON이 반환되지 않았습니다.")
                
            # 3. 반환받은 요소들을 원본 데이터에 삽입
            for i, result in enumerate(results_array):
                if i < len(news_items):
                    news_items[i]["ai_summary"] = result.get("ai_summary", "요약 필드가 누락되었습니다.")
                    news_items[i]["why_it_matters"] = result.get("why_it_matters", "중요도 필드가 누락되었습니다.")
                    news_items[i]["keywords"] = result.get("keywords", [])
            
            # 처리하지 못한 뒷부분 기사들에 대한 폴백 방어
            for i in range(len(results_array), len(news_items)):
                news_items[i]["ai_summary"] = "AI 응답 배열 개수 부족으로 요약을 생성하지 못했습니다."
                news_items[i]["why_it_matters"] = "정보 없음"
                news_items[i]["keywords"] = []
                
            break
            
        except json.JSONDecodeError:
            for item in news_items:
                if "ai_summary" not in item: # 이미 성공적으로 병합된 경우를 제외
                    item["ai_summary"] = "AI가 올바른 배열 구조를 반환하지 못했습니다. (JSON 형식 오류)"
                    item["why_it_matters"] = "분석 실패"
                    item["keywords"] = []
            break
            
        except Exception as e:
            error_msg = str(e)
            if attempt < max_retries - 1 and ("429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg):
                print(f"Rate Limit(429) 도달. 10초 대기 후 재시도합니다... (일괄 처리 중)")
                time.sleep(10)
                continue
            else:
                for item in news_items:
                    if "ai_summary" not in item:
                        item["ai_summary"] = f"일괄 요약 중 통신 오류가 발생했습니다: {error_msg}"
                        item["why_it_matters"] = "오류 발생"
                        item["keywords"] = []
                break

    return news_items
