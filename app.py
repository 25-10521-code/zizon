import streamlit as st
import feedparser
from datetime import datetime
import time

# ── 페이지 설정 ──────────────────────────────────────────────
st.set_page_config(
    page_title="AI in Education · News Radar",
    page_icon="🎓",
    layout="wide",
)

# ── 스타일 ────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=DM+Sans:wght@300;400;500&display=swap');

/* ── root ── */
:root {
    --bg: #0d0f14;
    --surface: #13161e;
    --surface2: #1a1e28;
    --border: #252a38;
    --accent: #4f9eff;
    --accent2: #a78bfa;
    --text: #e2e8f8;
    --muted: #6b7899;
    --bbc: #bb1919;
    --guardian: #1a6b3c;
    --reuters: #f47c20;
}

html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'DM Sans', sans-serif;
}

/* header */
.radar-header {
    text-align: center;
    padding: 3rem 0 2rem;
    position: relative;
}
.radar-header h1 {
    font-family: 'Playfair Display', serif;
    font-size: clamp(2rem, 5vw, 3.6rem);
    font-weight: 900;
    background: linear-gradient(135deg, #4f9eff 0%, #a78bfa 60%, #f472b6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    line-height: 1.1;
}
.radar-header p {
    color: var(--muted);
    font-size: 0.95rem;
    margin-top: 0.5rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}
.dot {
    display: inline-block;
    width: 8px; height: 8px;
    border-radius: 50%;
    background: #4f9eff;
    margin-right: 8px;
    animation: pulse 2s infinite;
}
@keyframes pulse {
    0%, 100% { opacity: 1; box-shadow: 0 0 0 0 rgba(79,158,255,.6); }
    50% { opacity: .6; box-shadow: 0 0 0 8px rgba(79,158,255,0); }
}

/* controls */
.controls-bar {
    display: flex;
    gap: 1rem;
    align-items: center;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1rem 1.4rem;
    margin-bottom: 1.8rem;
}

/* stats strip */
.stats-strip {
    display: flex;
    gap: 2rem;
    margin-bottom: 1.6rem;
    padding: 0.8rem 1.2rem;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    font-size: 0.82rem;
    color: var(--muted);
}
.stats-strip strong { color: var(--text); font-size: 1.1rem; }

/* source badge */
.badge {
    display: inline-block;
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: .08em;
    text-transform: uppercase;
    padding: 2px 8px;
    border-radius: 99px;
    margin-bottom: 6px;
}
.badge-bbc      { background: rgba(187,25,25,.18);   color: #e87878; border: 1px solid rgba(187,25,25,.35); }
.badge-guardian { background: rgba(26,107,60,.18);   color: #5cba8a; border: 1px solid rgba(26,107,60,.35); }
.badge-reuters  { background: rgba(244,124,32,.18);  color: #f9a862; border: 1px solid rgba(244,124,32,.35); }

/* article card */
.article-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 0.9rem;
    transition: border-color .2s, transform .15s;
    position: relative;
    overflow: hidden;
}
.article-card::before {
    content: '';
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 3px;
    background: linear-gradient(180deg, var(--accent), var(--accent2));
    opacity: 0;
    transition: opacity .2s;
}
.article-card:hover { border-color: #354060; transform: translateY(-1px); }
.article-card:hover::before { opacity: 1; }
.article-card a {
    font-family: 'Playfair Display', serif;
    font-size: 1.08rem;
    font-weight: 700;
    color: var(--text);
    text-decoration: none;
    line-height: 1.4;
}
.article-card a:hover { color: var(--accent); }
.article-meta {
    font-size: 0.78rem;
    color: var(--muted);
    margin-top: 6px;
}
.article-meta span { margin-right: 12px; }

/* section header */
.section-title {
    font-family: 'Playfair Display', serif;
    font-size: 1.05rem;
    color: var(--muted);
    border-bottom: 1px solid var(--border);
    padding-bottom: 6px;
    margin: 1.4rem 0 1rem;
    letter-spacing: .04em;
}

/* no-results */
.no-results {
    text-align: center;
    padding: 4rem 2rem;
    color: var(--muted);
    font-size: 0.95rem;
}

/* streamlit overrides */
div[data-testid="stTextInput"] input {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.9rem !important;
    padding: 0.55rem 1rem !important;
}
div[data-testid="stTextInput"] input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(79,158,255,.2) !important;
}
div[data-testid="stButton"] button {
    background: linear-gradient(135deg, #2563eb, #4f46e5) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 500 !important;
    padding: 0.5rem 1.4rem !important;
    transition: opacity .2s !important;
}
div[data-testid="stButton"] button:hover { opacity: .85 !important; }
div[data-testid="stSelectbox"] > div > div {
    background: var(--surface2) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--text) !important;
}
.stSpinner > div { border-top-color: var(--accent) !important; }

/* sidebar */
section[data-testid="stSidebar"] {
    background: var(--surface) !important;
    border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] * { color: var(--text) !important; }

/* hide streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── RSS 피드 설정 ─────────────────────────────────────────────
RSS_FEEDS = {
    "BBC": {
        "urls": [
            "http://feeds.bbci.co.uk/news/technology/rss.xml",
            "http://feeds.bbci.co.uk/news/education/rss.xml",
            "http://feeds.bbci.co.uk/news/science_and_environment/rss.xml",
        ],
        "badge": "badge-bbc",
        "label": "BBC",
    },
    "The Guardian": {
        "urls": [
            "https://www.theguardian.com/technology/artificialintelligenceai/rss",
            "https://www.theguardian.com/education/rss",
            "https://www.theguardian.com/technology/rss",
        ],
        "badge": "badge-guardian",
        "label": "Guardian",
    },
    "Reuters": {
        "urls": [
            "https://feeds.reuters.com/reuters/technologyNews",
            "https://feeds.reuters.com/Reuters/domesticNews",
        ],
        "badge": "badge-reuters",
        "label": "Reuters",
    },
}

DEFAULT_KEYWORDS = [
    "ai", "artificial intelligence", "school", "learn", "homework",
    "education", "student", "classroom", "teacher", "chatgpt",
    "machine learning", "ethics", "academic",
]

# ── 헬퍼 함수 ─────────────────────────────────────────────────
def parse_date(entry):
    for attr in ("published_parsed", "updated_parsed"):
        t = getattr(entry, attr, None)
        if t:
            try:
                return datetime(*t[:6])
            except Exception:
                pass
    return datetime.min

def fetch_feed(source_name: str, config: dict) -> list[dict]:
    articles = []
    for url in config["urls"]:
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries:
                title = getattr(entry, "title", "").strip()
                link  = getattr(entry, "link",  "").strip()
                summary = getattr(entry, "summary", "").strip()
                if not title or not link:
                    continue
                articles.append({
                    "source":  source_name,
                    "badge":   config["badge"],
                    "label":   config["label"],
                    "title":   title,
                    "link":    link,
                    "summary": summary,
                    "date":    parse_date(entry),
                })
        except Exception:
            pass
    return articles

@st.cache_data(ttl=300, show_spinner=False)
def load_all_feeds() -> list[dict]:
    all_articles: list[dict] = []
    for source_name, config in RSS_FEEDS.items():
        all_articles.extend(fetch_feed(source_name, config))
    all_articles.sort(key=lambda x: x["date"], reverse=True)
    return all_articles

def keyword_match(article: dict, keywords: list[str]) -> bool:
    """Return True if any keyword appears in title or summary."""
    haystack = (article["title"] + " " + article["summary"]).lower()
    return any(kw.lower() in haystack for kw in keywords)

def highlight(text: str, query: str) -> str:
    if not query:
        return text
    import re
    escaped = re.escape(query)
    return re.sub(f"({escaped})", r'<mark style="background:#2a3f6a;color:#93c5fd;border-radius:3px;padding:0 2px">\1</mark>', text, flags=re.IGNORECASE)

# ── 헤더 ──────────────────────────────────────────────────────
st.markdown("""
<div class="radar-header">
  <h1>AI in Education · News Radar</h1>
  <p><span class="dot"></span>실시간 헤드라인 수집 · BBC · The Guardian · Reuters</p>
</div>
""", unsafe_allow_html=True)

# ── 사이드바: 키워드 관리 ──────────────────────────────────────
with st.sidebar:
    st.markdown("### 🔑 키워드 설정")
    st.markdown("수집 기준 키워드 (하나씩 입력)")

    if "keywords" not in st.session_state:
        st.session_state.keywords = DEFAULT_KEYWORDS.copy()

    new_kw = st.text_input("키워드 추가", placeholder="예: chatgpt, homework …", key="kw_input")
    if st.button("추가", key="add_kw") and new_kw.strip():
        kw = new_kw.strip().lower()
        if kw not in st.session_state.keywords:
            st.session_state.keywords.append(kw)

    st.markdown("**현재 키워드 목록**")
    to_remove = []
    for i, kw in enumerate(st.session_state.keywords):
        col1, col2 = st.columns([5, 1])
        col1.markdown(f"`{kw}`")
        if col2.button("✕", key=f"rm_{i}"):
            to_remove.append(kw)
    for kw in to_remove:
        st.session_state.keywords.remove(kw)

    st.divider()
    st.markdown("### 📡 출처 필터")
    sources_available = list(RSS_FEEDS.keys())
    selected_sources = st.multiselect(
        "표시할 출처",
        options=sources_available,
        default=sources_available,
        key="sources_filter",
    )

# ── 컨트롤 바 ─────────────────────────────────────────────────
col_search, col_sort, col_btn = st.columns([4, 2, 1])
with col_search:
    search_query = st.text_input("", placeholder="🔍  제목 검색 …", label_visibility="collapsed")
with col_sort:
    sort_by = st.selectbox("", ["최신순", "출처별"], label_visibility="collapsed")
with col_btn:
    refresh = st.button("↻  새로고침")

if refresh:
    st.cache_data.clear()

# ── 데이터 로드 ───────────────────────────────────────────────
with st.spinner("헤드라인을 수집하는 중 …"):
    raw_articles = load_all_feeds()

# ── 필터링 ────────────────────────────────────────────────────
# 1) 키워드 필터
filtered = [a for a in raw_articles if keyword_match(a, st.session_state.keywords)]

# 2) 출처 필터
filtered = [a for a in filtered if a["source"] in selected_sources]

# 3) 텍스트 검색
if search_query.strip():
    q = search_query.strip().lower()
    filtered = [a for a in filtered if q in a["title"].lower()]

# ── 통계 바 ───────────────────────────────────────────────────
total_raw = len([a for a in raw_articles if a["source"] in selected_sources])
last_updated = datetime.now().strftime("%H:%M:%S")

st.markdown(f"""
<div class="stats-strip">
  <div>수집 기사 <strong>{total_raw}</strong></div>
  <div>키워드 매칭 <strong>{len(filtered)}</strong></div>
  <div>키워드 수 <strong>{len(st.session_state.keywords)}</strong></div>
  <div>마지막 업데이트 <strong>{last_updated}</strong></div>
</div>
""", unsafe_allow_html=True)

# ── 기사 렌더링 ───────────────────────────────────────────────
def render_article(article: dict, query: str = ""):
    title_html = highlight(article["title"], query)
    date_str = article["date"].strftime("%Y-%m-%d  %H:%M") if article["date"] != datetime.min else "날짜 미상"
    st.markdown(f"""
<div class="article-card">
  <span class="badge {article['badge']}">{article['label']}</span><br>
  <a href="{article['link']}" target="_blank">{title_html}</a>
  <div class="article-meta">
    <span>📅 {date_str}</span>
    <span>🔗 {article['source']}</span>
  </div>
</div>
""", unsafe_allow_html=True)

if not filtered:
    st.markdown("""
<div class="no-results">
  😶 조건에 맞는 헤드라인이 없습니다.<br>
  키워드를 추가하거나 검색어를 바꿔 보세요.
</div>""", unsafe_allow_html=True)
else:
    if sort_by == "출처별":
        for source in selected_sources:
            group = [a for a in filtered if a["source"] == source]
            if group:
                st.markdown(f'<div class="section-title">📌 {source} ({len(group)}건)</div>', unsafe_allow_html=True)
                for art in group:
                    render_article(art, search_query)
    else:
        for art in filtered:
            render_article(art, search_query)
