from fastapi import APIRouter, HTTPException
from app.schemas import NewsroomRequest, NewsroomResponse, NewsItem
from app.services.rss import fetch_rss_items
from app.services.summary_service import summarize_news_items

router = APIRouter(
    prefix="/api/news",
    tags=["news"]
)

@router.get("/health")
def health_check():
    """
    서비스 상태를 확인하는 헬스체크 엔드포인트입니다.
    """
    return {"status": "ok", "message": "Newsroom API is running."}

@router.post("/summarize", response_model=NewsroomResponse)
def summarize_news(request: NewsroomRequest):
    """
    주어진 RSS 피드 URL에서 뉴스를 수집한 후, Gemini API로 요약하여 반환합니다.
    """
    # 1. RSS 피드 수집
    try:
        raw_items = fetch_rss_items(feed_url=request.feed_url, limit=request.limit)
    except Exception as e:
        # 네트워크/파싱 실패 시 HTTP 400 반환 (초보자가 이해하기 쉽도록 메시지 노출)
        raise HTTPException(status_code=400, detail=str(e))
    
    # 2. Gemini 요약 연동
    summarized_items = summarize_news_items(raw_items)
    
    # 3. Pydantic 뷰 모델 구조에 맞게 매핑
    response_items = []
    for item in summarized_items:
        news_item = NewsItem(
            title=item.get("title", ""),
            link=item.get("link", ""),
            published=item.get("published"),
            summary=item.get("summary"),
            ai_summary=item.get("ai_summary"),
            why_it_matters=item.get("why_it_matters"),
            keywords=item.get("keywords")
        )
        response_items.append(news_item)
        
    return NewsroomResponse(items=response_items)
