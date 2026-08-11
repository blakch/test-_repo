"""
PDF 생성 모듈
영인에너지솔루션 주간 에너지 뉴스 PDF를 A4 세로형으로 생성합니다.
KoPubWorld돋움체 필수 (미설치 시 중단).
"""

import os
import sys
from pathlib import Path

import config
from news_filter import FilteredNews


def _find_font(paths: list[str], keyword: str = "medium") -> str | None:
    """폰트 파일 탐색 (ttf, otf, woff, woff2)"""
    for p in paths:
        if os.path.isfile(p):
            return os.path.abspath(p)

    search_dirs = [
        "/usr/share/fonts",
        "/usr/local/share/fonts",
        os.path.expanduser("~/Library/Fonts"),
        os.path.expanduser("~/.fonts"),
        "C:/Windows/Fonts",
        os.path.abspath("./fonts"),
    ]
    for d in search_dirs:
        if not os.path.isdir(d):
            continue
        for root, _, files in os.walk(d):
            for f in files:
                fl = f.lower()
                if "kopubworld" in fl and "dotum" in fl:
                    if keyword == "bold" and "bold" in fl:
                        return os.path.join(root, f)
                    if keyword == "medium" and ("medium" in fl or "regular" in fl):
                        return os.path.join(root, f)
    return None


def register_fonts() -> tuple[str, str]:
    """KoPubWorld돋움체 확인. 없으면 프로그램 중단."""
    regular_path = _find_font(config.FONT_SEARCH_PATHS, "medium")
    bold_path = _find_font(config.FONT_BOLD_SEARCH_PATHS, "bold")

    if not regular_path:
        print("\n" + "=" * 50)
        print("오류: KoPubWorld돋움체가 설치되어 있지 않습니다.")
        print("=" * 50)
        print("\nKoPubWorld돋움체 설치 방법:")
        print("1. https://www.kopus.org/biz-electronic-font2/ 에서 다운로드")
        print("2. 또는 weekly_energy_news/fonts/ 폴더에 다음 파일 배치:")
        print("   - KoPubWorld-Dotum-Medium.woff2 (또는 .otf / .ttf)")
        print("   - KoPubWorld-Dotum-Bold.woff2 (또는 .otf / .ttf)")
        print("\n폰트 설치 후 다시 실행해 주세요.")
        print("=" * 50)
        sys.exit(1)

    return regular_path, bold_path or regular_path


def _escape_html(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _font_face_css(regular_path: str, bold_path: str) -> str:
    """@font-face CSS 생성"""
    reg_uri = Path(regular_path).as_uri()
    bold_uri = Path(bold_path).as_uri()

    def fmt(path: str) -> str:
        ext = path.rsplit(".", 1)[-1].lower()
        if ext == "woff2":
            return f"url('{Path(path).as_uri()}') format('woff2')"
        if ext == "woff":
            return f"url('{Path(path).as_uri()}') format('woff')"
        if ext == "otf":
            return f"url('{Path(path).as_uri()}') format('opentype')"
        return f"url('{Path(path).as_uri()}') format('truetype')"

    return f"""
    @font-face {{
        font-family: 'KoPubWorldDotum';
        src: {fmt(regular_path)};
        font-weight: 400;
        font-style: normal;
    }}
    @font-face {{
        font-family: 'KoPubWorldDotum';
        src: {fmt(bold_path)};
        font-weight: 700;
        font-style: normal;
    }}
    """


def _build_html(
    news_list: list[FilteredNews],
    year: int,
    month: int,
    week: int,
    start_date: str,
    end_date: str,
    regular_path: str,
    bold_path: str,
) -> str:
    """HTML 문서 생성"""
    start_fmt = start_date.replace("-", ".")
    end_fmt = end_date.replace("-", ".")
    week_label = f"{year}년 {month}월 {week}주차"

    section_map: dict[str, list[FilteredNews]] = {s[0]: [] for s in config.SECTIONS}
    for news in news_list:
        section_map.setdefault(news.section, []).append(news)

    sections_html = ""
    for sec_id, sec_name in config.SECTIONS:
        section_news = section_map.get(sec_id, [])
        if not section_news:
            continue

        news_html = ""
        for news in section_news:
            news_html += f"""
            <div class="news-item">
                <div class="news-meta">{_escape_html(news.published)} | {_escape_html(news.source)}</div>
                <div class="news-title">{_escape_html(news.title)}</div>
                <div class="news-summary">{_escape_html(news.summary)}</div>
                <div class="implication-label">■ 주요 시사점</div>
                <div class="implication-body">{_escape_html(news.implication)}</div>
                <div class="news-link"><a href="{_escape_html(news.url)}">원문 보기 →</a></div>
            </div>
            """

        sections_html += f"""
        <div class="section">
            <h2 class="section-title">{sec_id} {sec_name}</h2>
            {news_html}
        </div>
        """

    if not sections_html:
        sections_html = """
        <div class="section">
            <p class="news-summary">해당 기간에 수집된 관련 뉴스가 없습니다.
            날짜 설정을 확인하거나 인터넷 연결 상태를 점검해 주세요.</p>
        </div>
        """

    font_css = _font_face_css(regular_path, bold_path)

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<style>
{font_css}

@page {{
    size: A4 portrait;
    margin: 14mm 20mm 18mm 20mm;
    @bottom-center {{
        content: "- " counter(page) " -";
        font-family: 'KoPubWorldDotum', sans-serif;
        font-size: 9pt;
        color: {config.COLOR_TEXT_LIGHT};
    }}
}}

body {{
    font-family: 'KoPubWorldDotum', sans-serif;
    font-weight: 400;
    color: {config.COLOR_TEXT};
    margin: 0;
    padding: 0;
    font-size: 10pt;
    line-height: 1.6;
}}

.top-band {{
    position: fixed;
    top: -14mm;
    left: -20mm;
    right: -20mm;
    height: 6mm;
    background: {config.COLOR_GREEN_BAND};
}}

.bottom-band {{
    position: fixed;
    bottom: -18mm;
    left: -20mm;
    right: -20mm;
    height: 5mm;
    background: {config.COLOR_BLUE_BAND};
}}

.header {{
    text-align: left;
    margin-bottom: 6mm;
}}

.main-title {{
    font-weight: 700;
    font-size: 22pt;
    margin: 4mm 0 2mm 0;
    text-align: left;
}}

.week-title {{
    font-weight: 700;
    font-size: 16pt;
    margin: 0 0 2mm 0;
    text-align: left;
}}

.date-range {{
    font-size: 12pt;
    color: {config.COLOR_TEXT_LIGHT};
    margin: 0 0 5mm 0;
    text-align: left;
}}

.divider {{
    border: none;
    border-top: 1.5px solid {config.COLOR_BLUE_LINE};
    margin: 4mm 0;
}}

.section-title {{
    font-weight: 700;
    font-size: 14pt;
    color: {config.COLOR_BLUE_BAND};
    margin: 8mm 0 5mm 0;
    text-align: left;
}}

.news-item {{
    margin-bottom: 6mm;
    page-break-inside: avoid;
}}

.news-meta {{
    font-size: 9pt;
    color: {config.COLOR_TEXT_LIGHT};
    margin-bottom: 2mm;
}}

.news-title {{
    font-weight: 700;
    font-size: 11pt;
    background: {config.COLOR_TITLE_BG};
    padding: 6px 8px;
    margin-bottom: 3mm;
    line-height: 1.5;
}}

.news-summary {{
    margin-bottom: 3mm;
    text-align: justify;
}}

.implication-label {{
    font-weight: 700;
    font-size: 10pt;
    margin: 2mm 0 1mm 0;
}}

.implication-body {{
    margin-bottom: 2mm;
}}

.news-link {{
    margin-bottom: 5mm;
}}

.news-link a {{
    color: {config.COLOR_BLUE_BAND};
    text-decoration: none;
    font-size: 9pt;
}}

.news-item + .news-item {{
    border-top: 1px solid #E0E0E0;
    padding-top: 4mm;
}}
</style>
</head>
<body>
<div class="top-band"></div>
<div class="bottom-band"></div>

<div class="header">
    <div class="main-title">WEEKLY ENERGY NEWS</div>
    <div class="week-title">{week_label}</div>
    <div class="date-range">{start_fmt} ~ {end_fmt}</div>
    <hr class="divider">
</div>

{sections_html}

</body>
</html>"""


def _validate_pdf_data(news_list: list[FilteredNews]) -> list[str]:
    """PDF 생성 전 자동 확인"""
    warnings = []
    if not news_list:
        warnings.append("선정된 뉴스가 없습니다.")
    for news in news_list:
        if not news.source:
            warnings.append(f"출처 없음: {news.title[:30]}")
        if not news.url:
            warnings.append(f"URL 없음: {news.title[:30]}")
    return warnings


def generate_pdf(
    news_list: list[FilteredNews],
    year: int,
    month: int,
    week: int,
    start_date: str,
    end_date: str,
    output_path: str,
) -> str:
    """PDF 생성 메인 함수"""
    regular_path, bold_path = register_fonts()

    warnings = _validate_pdf_data(news_list)
    for w in warnings:
        print(f"  [확인] {w}")

    html = _build_html(
        news_list, year, month, week, start_date, end_date,
        regular_path, bold_path,
    )

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    try:
        from weasyprint import HTML
        HTML(string=html, base_url=os.path.abspath(".")).write_pdf(output_path)
    except ImportError:
        print("오류: weasyprint 패키지가 필요합니다. pip install weasyprint")
        sys.exit(1)
    except Exception as e:
        print(f"오류: PDF 생성 실패 - {e}")
        sys.exit(1)

    return output_path


def get_output_filename(year: int, month: int, week: int) -> str:
    """PDF 파일명 생성"""
    return f"{year}년 {month}월 {week}주차_주간 에너지 뉴스.pdf"
