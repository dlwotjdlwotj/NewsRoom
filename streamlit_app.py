import streamlit as st
import os
from dotenv import load_dotenv
import gspread
from oauth2client.service_account import ServiceAccountCredentials

from services.rss_service import fetch_rss_items
from services.summary_service import summarize_news_items

# ==========================================
# 1. 초기화 및 설정 (Initialization & Setup)
# ==========================================
def setup_environment() -> str | None:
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
# 3. 구글 시트 연동 로직 (Google Sheets DB)
# ==========================================
def save_to_google_sheet(results_list: list[dict]):
    """
    gspread와 oauth2client를 사용하여 구글 스프레드시트에 요약 결과를 자동 저장합니다.
    - 대상 시트: newsroom_db
    - 대상 컬럼 구조: [title, summary]
    """
    scope = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive"
    ]
    
    # 인증 파일(credentials.json) 존재 여부 확인
    if not os.path.exists("credentials.json"):
        st.warning("⚠️ 인증 파일(`credentials.json`)이 발견되지 않아 구글 시트 저장을 건너뜁니다. 문서 가이드를 참고하여 파일을 생성해주세요.")
        return
        
    try:
        # 서비스 계정 키 파일로 Auth 인증 수행
        creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
        gc = gspread.authorize(creds)
        
        # 'newsroom_db' 스프레드시트 열기
        # 주의: 이 시트가 구글 드라이브에 존재해야 하며, credentials.json 내부의 client_email 주소로 공유(편집 권한)되어 있어야 합니다!
        sheet = gc.open("newsroom_db").sheet1
        
        # 삽입할 데이터 리스트 생성 (title, summary)
        rows_to_insert = []
        for item in results_list:
            title = item.get("title", "제목 없음")
            summary = item.get("ai_summary", "요약 없음")
            rows_to_insert.append([title, summary])
            
        # 생성된 데이터 리스트를 시트 마지막 행 아래에 일괄 추가 (Batch Insert)
        if rows_to_insert:
            sheet.append_rows(rows_to_insert)
            st.success("💾 요약 결과가 구글 스프레드시트(`newsroom_db`)에 성공적으로 저장되었습니다!")
            
    except gspread.exceptions.SpreadsheetNotFound:
        st.error("❌ 구글 드라이브에서 `newsroom_db` 스프레드시트를 찾을 수 없습니다. 1) 시트 이름이 맞는지, 2) 서비스 계정 이메일에 편집자 권한으로 공유되었는지 확인해주세요.")
    except Exception as e:
        st.error(f"❌ 구글 스프레드시트 저장 중 알 수 없는 오류가 발생했습니다: {str(e)}")

# ==========================================
# 4. 화면 UI 구성 헬퍼 (UI Components)
# ==========================================
def render_news_card(article: dict):
    """
    기사 데이터 1건을 입력받아 직관적인 카드 디자인으로 화면에 그려주는 UI 헬퍼 함수입니다.
    """
    with st.container(border=True):
        title = article.get('title', '제목 없음')
        published_date = article.get('published', '날짜 정보 없음')
        
        st.subheader(title)
        st.caption(f"📅 발행일: {published_date}")
        
        st.markdown("##### 📌 AI 3줄 요약")
        st.write(article.get('ai_summary', '요약 정보가 없습니다.'))
        
        st.markdown("##### 💡 왜 중요할까 (Why it matters)")
        st.write(article.get('why_it_matters', '설명이 없습니다.'))
        
        st.divider() # 시각적 구분선 배치
        
        btn_col, tags_col = st.columns([1, 2])
        with btn_col:
            source_link = article.get('link', '#')
            st.link_button("🔗 기사 원문 보기", url=source_link, use_container_width=True)
            
        with tags_col:
            keywords = article.get("keywords", [])
            if keywords:
                badge_style = "background-color: #f0f2f6; color: #31333f; padding: 4px 12px; border-radius: 16px; font-size: 13px; margin-right: 6px; display: inline-block; border: 1px solid #dcdcdc;"
                tags_html = "".join([f"<span style='{badge_style}'>#{kw}</span>" for kw in keywords])
                st.markdown(f"<div style='margin-top: 5px;'>{tags_html}</div>", unsafe_allow_html=True)

def render_sidebar():
    """왼쪽 사이드바 메뉴를 구성하고, 사용자가 선택한 URL과 기사 개수를 반환합니다."""
    with st.sidebar:
        st.header("⚙️ 뉴스 설정")
        input_url = st.text_input(
            "RSS 주소 입력", 
            value="https://news.google.com/rss/search?q=IT&hl=ko&gl=KR&ceid=KR:ko",
            help="구글 뉴스 등에서 제공하는 형태의 RSS 접속 주소를 넣어주세요."
        )
        input_limit = st.slider("가져올 뉴스 개수", min_value=1, max_value=10, value=3)
        is_submitted = st.button("🚀 뉴스 가져오기 및 요약", type="primary", use_container_width=True)
        
    return input_url, input_limit, is_submitted


# ==========================================
# 5. 메인 애플리케이션 (Main Execution)
# ==========================================
def main():
    """앱이 실행될 때 호출되는 메인 함수입니다."""
    setup_page()
    api_key = setup_environment()
    
    st.title("📰 AI 기반 IT 뉴스 큐레이터")
    st.markdown("관심 있는 IT 뉴스의 RSS 주소를 입력하면, **Gemini AI**가 핵심 내용을 알기 쉽게 요약해드립니다.")
    
    if not api_key or api_key == "your_gemini_api_key_here":
        st.error("🚨 **Gemini API 키가 누락되었습니다!** 프로젝트 내부의 `.env` 파일을 점검해주세요.")
        st.stop() # 검증 실패 시 실행 중단
        
    rss_url, article_limit, user_clicked_button = render_sidebar()
    
    if user_clicked_button:
        if not rss_url.strip():
            st.warning("유효한 RSS 주소가 입력되지 않았습니다. 주소를 확인해주세요!")
            return
            
        with st.spinner("뉴스를 수집하고 AI 3줄 요약을 작성 중입니다... ⏳"):
            try:
                # 1. 뉴스 데이터 가져오기 & 요약
                news_results = load_and_summarize_news(rss_url, article_limit)
                
                st.success("✅ 요약이 성공적으로 완료되었습니다!")
                st.divider()
                
                # 2. 결과 카드 출력
                for article in news_results:
                    render_news_card(article)
                
                # 3. 받아온 결과를 통째로 구글 시트에 업데이트
                st.divider()
                save_to_google_sheet(news_results)
                    
            except ValueError as val_err:
                st.error(f"주소에 문제가 있거나 기사를 찾을 수 없어요. 😅\n(세부 안내: {val_err})")
            except Exception as e:
                st.error(f"예상치 못한 통신 오류가 발생했습니다. 잠시 후 오류 없이 재시도해 보세요!\n(상세 에러 내역: {e})")
    else:
        st.info("👈 왼쪽 사이드바에서 [RSS 주소]와 [개수]를 설정하고 **뉴스 가져오기** 버튼을 눌러주세요.")


if __name__ == "__main__":
    main()
