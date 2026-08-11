"""
영인에너지솔루션 데일리 에너지 뉴스 브리핑 PDF 생성기 (WeasyPrint)
"""
from __future__ import annotations

import html
from pathlib import Path

from weasyprint import HTML

from create_logo import create_logo
from news_data import (
    BRIEFING_DATE,
    OVERSEAS_NEWS,
    POWER_NEWS,
    RENEWABLE_NEWS,
    STAKEHOLDER_NEWS,
    WEEKDAY,
)

BASE = Path(__file__).parent
LOGO_PATH = BASE / "assets" / "youngin_logo.png"
FONT_DIR = BASE / "assets" / "fonts"


def _esc(text: str) -> str:
    return html.escape(text, quote=True)


def _news_cards(items: list[dict], *, prefix_key: str = "") -> str:
    blocks: list[str] = []
    for item in items:
        title = item["제목"]
        if prefix_key and item.get(prefix_key):
            title = f"{item[prefix_key]} | {title}"
        blocks.append(
            f"""
            <article class="card">
              <h3 class="card-title">{_esc(title)}</h3>
              <p class="card-body">{_esc(item['핵심내용'])}</p>
              <p class="card-meta">출처 | {_esc(item['출처'])}</p>
              <p class="card-link"><a href="{_esc(item['링크'])}">원문 보기 →</a></p>
            </article>
            """
        )
    return "\n".join(blocks)


def _section(title: str, items: list[dict], *, prefix_key: str = "") -> str:
    if not items:
        return ""
    return f"""
    <section class="section">
      <h2 class="section-title">{_esc(title)}</h2>
      {_news_cards(items, prefix_key=prefix_key)}
    </section>
    """


def build_html() -> str:
    if not LOGO_PATH.exists():
        create_logo()

    logo_uri = LOGO_PATH.resolve().as_uri()
    date_str = BRIEFING_DATE.replace("-", ".")

    sections = [
        _section("전력 · 송변전", POWER_NEWS),
        _section("신재생에너지 · 에너지 전환", RENEWABLE_NEWS),
        _section("주요 이해관계자 뉴스", STAKEHOLDER_NEWS, prefix_key="이해관계자"),
        _section("해외 주요 동향", OVERSEAS_NEWS, prefix_key="국가"),
    ]

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8"/>
<style>
@page {{
  size: A4 portrait;
  margin: 18mm 20mm 20mm 20mm;
  @bottom-center {{
    content: "- " counter(page) " -";
    font-family: 'KoPubWorld Dotum', sans-serif;
    font-size: 8pt;
    color: #666;
  }}
}}
@font-face {{
  font-family: 'KoPubWorld Dotum';
  src: url('{FONT_DIR.resolve().as_uri()}/KoPubWorld-Dotum-Medium.woff') format('woff');
  font-weight: 400;
  font-style: normal;
}}
@font-face {{
  font-family: 'KoPubWorld Dotum';
  src: url('{FONT_DIR.resolve().as_uri()}/KoPubWorld-Dotum-Bold.woff') format('woff');
  font-weight: 700;
  font-style: normal;
}}
* {{ box-sizing: border-box; }}
body {{
  font-family: 'KoPubWorld Dotum', sans-serif;
  font-size: 9.5pt;
  color: #222;
  line-height: 1.55;
  margin: 0;
}}
.header {{
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 8mm;
  gap: 8mm;
}}
.header-left {{ flex: 1; min-width: 0; }}
.header-title {{
  font-weight: 700;
  font-size: 18pt;
  color: #1B4F9C;
  margin: 0 0 4px 0;
  letter-spacing: 0.5px;
}}
.header-date {{
  font-size: 11pt;
  margin: 0;
  color: #222;
}}
.header-logo {{
  flex-shrink: 0;
  margin-top: 0;
}}
.header-logo img {{
  height: 13mm;
  width: auto;
  display: block;
}}
.header-rule {{
  height: 1.5px;
  background: #8DC63F;
  margin-bottom: 8mm;
}}
.section {{ margin-bottom: 6mm; }}
.section-title {{
  background: #1B4F9C;
  color: #fff;
  font-weight: 700;
  font-size: 12pt;
  padding: 7px 10px;
  margin: 0 0 4mm 0;
}}
.card {{
  background: #F7F9FC;
  border: 0.5px solid #D5DDE8;
  padding: 10px 12px;
  margin-bottom: 5mm;
  break-inside: avoid;
  page-break-inside: avoid;
}}
.card-title {{
  font-weight: 700;
  font-size: 10.5pt;
  color: #1B4F9C;
  margin: 0 0 6px 0;
  line-height: 1.4;
}}
.card-body {{
  margin: 0 0 6px 0;
  color: #222;
}}
.card-meta {{
  margin: 0 0 3px 0;
  font-size: 8.5pt;
  color: #666;
}}
.card-link {{
  margin: 0;
  font-size: 8.5pt;
}}
.card-link a {{
  color: #1B4F9C;
  text-decoration: none;
}}
</style>
</head>
<body>
  <header class="header">
    <div class="header-left">
      <p class="header-title">DAILY ENERGY NEWS</p>
      <p class="header-date">{_esc(date_str)} ({_esc(WEEKDAY)})</p>
    </div>
    <div class="header-logo">
      <img src="{logo_uri}" alt="영인에너지솔루션"/>
    </div>
  </header>
  <div class="header-rule"></div>
  {''.join(sections)}
</body>
</html>
"""


def build_pdf(output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    html_str = build_html()
    HTML(string=html_str, base_url=str(BASE)).write_pdf(str(output_path))
    return output_path


if __name__ == "__main__":
    out = BASE / f"Youngin_Daily_Energy_News_{BRIEFING_DATE.replace('-', '')}.pdf"
    path = build_pdf(out)
    print(f"Generated: {path}")
