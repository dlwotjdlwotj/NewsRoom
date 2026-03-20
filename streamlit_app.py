import streamlit as st
import os
from dotenv import load_dotenv

from services.rss_service import fetch_rss_items
from services.summary_service import summarize_news_items

# ==========================================
# 1. 초기화 및 설정 (Initialization & Setup)
# ==========================================
def setup_environment() -> str:
    """로컬(.env) 및 배포(st.secrets) 환경 모두에서 API 키를 유연하게 불러옵니다."""
    # 1. 로컬 개발 환경용 (.env 로드)
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    
    # 2. 배포 환경용 (st.secrets 로드 - Streamlit Cloud)
    if not api_key:
        try:
            api_key = st.secrets["GEMINI_API_KEY"]
        except (FileNotFoundError, KeyError):
            api_key = None
            
    return api_key

def setup_page():
    """Streamlit 웹 페이지의 기본 뼈대(제목, 아이콘, 레이아웃)를 설정합니다."""
    st.set_page_config(page_title="AI IT 뉴스룸", page_icon="📰", layout="wide")

# ==========================================
# 2. 데이터 처리 로직 (Data Fetching & Caching)
# ==========================================
@st.cache_data(ttl=3600, show_spinner=False)
def load_and_summarize_news(target_url: str, article_count: int) -> list[dict]:
    """
    주어진 RSS URL에서 기사를 가져온 뒤 AI 요약을 수행합니다.
    - @st.cache_data: 한 번 가져온 데이터는 1시간(3600초) 동안 메모리에 캐싱하여 API 비용을 절약합니다.
    """
    raw_articles = fetch_rss_items(target_url, article_count)
    summarized_articles = summarize_news_items(raw_articles)
    return summarized_articles

# ==========================================
# 3. 화면 UI 구성 헬퍼 (UI Components)
# ==========================================
def render_news_card(article: dict):
    """
    기사 데이터 1건을 입력받아 직관적인 카드 디자인으로 화면에 그려주는 UI 헬퍼 함수입니다.
    """
    with st.container(border=True):
        # 헤더 영역 (제목 및 발행일)
        title = article.get('title', '제목 없음')
        published_date = article.get('published', '날짜 정보 없음')
        
        st.subheader(title)
        st.caption(f"📅 발행일: {published_date}")
        
        # 본문 영역 (요약 및 중요도)
        st.markdown("##### 📌 AI 3줄 요약")
        st.write(article.get('ai_summary', '요약 정보가 없습니다.'))
        
        st.markdown("##### 💡 왜 중요할까 (Why it matters)")
        st.write(article.get('why_it_matters', '설명이 없습니다.'))
        
        st.divider() # 시각적 구분선 배치
        
        # 하단 영역 (링크 버튼 및 키워드 뱃지 나누기)
        btn_col, tags_col = st.columns([1, 2])
        
        with btn_col:
            source_link = article.get('link', '#')
            st.link_button("🔗 기사 원문 보기", url=source_link, use_container_width=True)
            
        with tags_col:
            keywords = article.get("keywords", [])
            if keywords:
                # 둥근 형태의 예쁜 뱃지(Chips)를 구성하기 위한 HTML/CSS
                badge_style = "background-color: #f0f2f6; color: #31333f; padding: 4px 12px; border-radius: 16px; font-size: 13px; margin-right: 6px; display: inline-block; border: 1px solid #dcdcdc;"
                tags_html = "".join([f"<span style='{badge_style}'>#{kw}</span>" for kw in keywords])
                st.markdown(f"<div style='margin-top: 5px;'>{tags_html}</div>", unsafe_allow_html=True)

def render_sidebar():
    """
    왼쪽 사이드바 메뉴를 구성하고, 사용자가 선택한 URL과 기사 개수를 반환합니다.
    """
    with st.sidebar:
        st.header("⚙️ 뉴스 설정")
        input_url = st.text_input(
            "RSS 주소 입력", 
            value="https://news.google.com/rss/search?q=IT&hl=ko&gl=KR&ceid=KR:ko",
            help="구글 뉴스 등에서 제공하는 형태의 RSS 접속 주소를 넣어주세요."
        )
        input_limit = st.slider("가져올 뉴스 개수", min_value=1, max_value=10, value=3)
        
        # 버튼을 누르면 True를 반환
        is_submitted = st.button("🚀 뉴스 가져오기 및 요약", type="primary", use_container_width=True)
        
    return input_url, input_limit, is_submitted

# ==========================================
# 4. 메인 애플리케이션 (Main Execution)
# ==========================================
def main():
    """앱이 실행될 때 호출되는 메인 함수입니다."""
    setup_page()
    api_key = setup_environment()
    
    # 1) 헤더 타이틀 출력
    st.title("📰 AI 기반 IT 뉴스 큐레이터")
    st.markdown("관심 있는 IT 뉴스의 RSS 주소를 입력하면, **Gemini AI**가 핵심 내용을 알기 쉽게 요약해드립니다.")
    
    # 2) 필수 환경변수(API 접속 키) 사전 안정성 검사
    if not api_key or api_key == "your_gemini_api_key_here":
        st.error("🚨 **Gemini API 키가 누락되었습니다!** 프로젝트 내부의 `.env` 파일을 점검해주세요.")
        st.stop() # 검증 실패 시 실행 중단
        
    # 3) 사이드바 렌더링 및 사용자 입력값 받아오기
    rss_url, article_limit, user_clicked_button = render_sidebar()
    
    # 4) 사용자가 [뉴스 가져오기] 버튼을 누른 경우에만 메인 검색 로직 작동
    if user_clicked_button:
        if not rss_url.strip():
            st.warning("유효한 RSS 주소가 입력되지 않았습니다. 주소를 확인해주세요!")
            return
            
        # 스피너(로딩 애니메이션)를 화면에 띄웁니다.
        with st.spinner("뉴스를 수집하고 AI 3줄 요약을 작성 중입니다... ⏳"):
            try:
                # 데이터 로드 및 요약 캐싱 함수 호출
                news_results = load_and_summarize_news(rss_url, article_limit)
                
                st.success("✅ 요약이 성공적으로 완료되었습니다!")
                st.divider()
                
                # 받아온 기사 목록을 순회하며 카드 렌더링 헬퍼 함수 호출
                for article in news_results:
                    render_news_card(article)
                    
            except ValueError as val_err:
                st.error(f"주소에 문제가 있거나 기사를 찾을 수 없어요. 😅\n(세부 안내: {val_err})")
            except Exception as e:
                st.error(f"예상치 못한 통신 오류가 발생했습니다. 잠시 후 오류 없이 재시도해 보세요!\n(상세 에러 내역: {e})")
    else:
        # 최초 접속 시 혹은 버튼을 누르지 않았을 때 표시될 기본 안내 문구
        st.info("👈 왼쪽 사이드바에서 [RSS 주소]와 [개수]를 설정하고 **뉴스 가져오기** 버튼을 눌러주세요.")

# 파이썬 스크립트가 직접 실행될 때만 main() 구동
if __name__ == "__main__":
    main()
