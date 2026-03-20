from pydantic import BaseModel
from typing import Optional

class NewsroomRequest(BaseModel):
    feed_url: str
    limit: int = 5

class NewsItem(BaseModel):
    title: str
    link: str
    published: Optional[str] = None
    summary: Optional[str] = None
    ai_summary: Optional[str] = None
    why_it_matters: Optional[str] = None
    keywords: Optional[list[str]] = None

class NewsroomResponse(BaseModel):
    items: list[NewsItem]
