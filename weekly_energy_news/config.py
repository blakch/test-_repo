"""
영인에너지솔루션 주간 에너지 뉴스 - 설정 파일
사용자는 아래 값만 변경하면 해당 기간의 PDF가 자동 생성됩니다.
"""

# ── 보고서 주차 설정 ──────────────────────────────────────────
REPORT_YEAR = 2026
REPORT_MONTH = 8
REPORT_WEEK = 2

# ── 뉴스 수집 기간 (YYYY-MM-DD) ───────────────────────────────
START_DATE = "2026-08-10"
END_DATE = "2026-08-14"

# ── 출력 경로 ─────────────────────────────────────────────────
OUTPUT_DIR = "./output"

# ── 섹션 정의 ─────────────────────────────────────────────────
SECTIONS = [
    ("01", "전력·송변전"),
    ("02", "신재생에너지·에너지 전환"),
    ("03", "주요 이해관계자 동향"),
    ("04", "해외 주요 동향"),
]

# ── 수집 키워드 ───────────────────────────────────────────────
KEYWORDS_POWER = [
    "전력", "송전", "배전", "변전", "전력망", "전력계통", "전력수급",
    "전력시장", "송변전", "전력 인프라", "전력설비", "계통 보강", "전력산업",
]

KEYWORDS_RENEWABLE = [
    "태양광", "풍력", "해상풍력", "육상풍력", "ESS", "수소", "원전",
    "에너지 전환", "탄소중립", "신재생에너지", "에너지 정책", "발전사업",
    "에너지 인프라",
]

# ── 주요 이해관계자 ───────────────────────────────────────────
STAKEHOLDERS = [
    "한국전력", "한국수력원자력", "한전", "KHNP", "KEPCO",
    "삼성전자", "SK하이닉스", "포스코", "명운산업",
    "대한전기협회", "전기산업진흥회", "한국전기공사협회",
    "산업통상자원부", "에너지공단", "전력거래소",
]

# ── 관심 국가 ─────────────────────────────────────────────────
COUNTRIES = {
    "korea": ["한국", "국내", "정부", "국회"],
    "usa": ["미국", "US", "USA", "Trump", "Biden", "America"],
    "myanmar": ["미얀마", "Myanmar"],
    "ethiopia": ["에티오피아", "Ethiopia"],
    "hungary": ["헝가리", "Hungary"],
}

FOREIGN_COUNTRIES = ["usa", "myanmar", "ethiopia", "hungary"]

# ── 뉴스 출처 우선순위 ────────────────────────────────────────
SOURCE_PRIORITY = {
    "산업통상자원부": 1, "기획재정부": 1, "환경부": 1, "한국전력": 1,
    "한국수력원자력": 1, "전력거래소": 1, "에너지공단": 1,
    "Reuters": 2, "AP": 2, "Bloomberg": 2, "BBC": 2, "연합뉴스": 2,
    "Yonhap": 2, "한국경제": 3, "매일경제": 3, "전기신문": 3,
    "에너지경제": 3, "전자신문": 4,
}

# ── 크롤링 설정 ───────────────────────────────────────────────
MAX_NEWS_PER_SECTION = 8
MIN_NEWS_PER_SECTION = 1
REQUEST_TIMEOUT = 15
REQUEST_DELAY = 0.5  # 초 (서버 부하 방지)

# ── Google News 검색 쿼리 ─────────────────────────────────────
SEARCH_QUERIES = [
    "전력 송변전", "전력수급", "전력망", "신재생에너지",
    "태양광 발전", "풍력 발전", "ESS", "탄소중립 에너지",
    "한국전력", "전력시장", "원전", "수소 에너지",
    "energy policy US", "renewable energy", "power grid",
    "Myanmar energy", "Ethiopia power", "Hungary energy",
]

# ── RSS 피드 ──────────────────────────────────────────────────
RSS_FEEDS = [
    ("연합뉴스", "https://www.yonhapnewstv.co.kr/category/news/energy/feed/"),
    ("Reuters Energy", "https://feeds.reuters.com/reuters/environment"),
    ("AP News", "https://rsshub.app/apnews/topics/apf-business"),
]

# ── 이전 주간 뉴스 중복 방지 파일 ─────────────────────────────
USED_NEWS_HISTORY_FILE = "./data/used_news_history.json"

# ── PDF 디자인 색상 ───────────────────────────────────────────
COLOR_GREEN_BAND = "#2E7D32"
COLOR_BLUE_BAND = "#1565C0"
COLOR_BLUE_LINE = "#1976D2"
COLOR_TITLE_BG = "#E3F2FD"
COLOR_TEXT = "#212121"
COLOR_TEXT_LIGHT = "#616161"

# ── 폰트 탐색 경로 ────────────────────────────────────────────
FONT_SEARCH_PATHS = [
    "./fonts/KoPubWorld-Dotum-Medium.woff2",
    "./fonts/KoPubWorld-Dotum-Medium.ttf",
    "./fonts/KoPubWorld-Dotum-Medium.otf",
    "/usr/share/fonts/truetype/kopub/KoPubWorld Dotum Medium.ttf",
    "/usr/share/fonts/opentype/kopub/KoPubWorld Dotum Medium.otf",
    "/Library/Fonts/KoPubWorld Dotum Medium.otf",
    "C:/Windows/Fonts/KoPubWorld Dotum Medium.ttf",
    "/usr/local/share/fonts/KoPubWorld-Dotum-Medium.otf",
]

FONT_BOLD_SEARCH_PATHS = [
    "./fonts/KoPubWorld-Dotum-Bold.woff2",
    "./fonts/KoPubWorld-Dotum-Bold.ttf",
    "./fonts/KoPubWorld-Dotum-Bold.otf",
    "/usr/share/fonts/truetype/kopub/KoPubWorld Dotum Bold.ttf",
    "/usr/share/fonts/opentype/kopub/KoPubWorld Dotum Bold.otf",
    "/Library/Fonts/KoPubWorld Dotum Bold.otf",
    "C:/Windows/Fonts/KoPubWorld Dotum Bold.ttf",
    "/usr/local/share/fonts/KoPubWorld-Dotum-Bold.otf",
]
