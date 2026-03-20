import feedparser

def fetch_rss_items(feed_url: str, limit: int = 5) -> list[dict]:
    """
    RSS 피드 주소로부터 최신 기사 목록을 가져옵니다.
    """
    feed = feedparser.parse(feed_url)
    
    # 파싱 실패 시 feed.entries가 빈 리스트가 됨
    if not feed.entries:
        raise ValueError("RSS 피드를 파싱할 수 없거나 기사가 존재하지 않습니다.")
        
    articles = []
    for entry in feed.entries[:limit]:
        article = {
            "title": entry.get("title", "No Title"),
            "link": entry.get("link", feed_url),
            "published": entry.get("published", None),
            "summary": entry.get("summary", "") # 원본 summary
        }
        articles.append(article)
        
    return articles
