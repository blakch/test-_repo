#!/usr/bin/env python3
"""영인에너지솔루션 주간 에너지 뉴스 PDF 생성기."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from weasyprint import HTML

ROOT = Path(__file__).resolve().parent
FONTS = ROOT / "fonts"
OUTPUT = ROOT / "output"


def week_of_month_monday(d: date) -> tuple[str, date, date]:
    """작성일이 속한 월~일 주간과 'YYYY년 M월 N주차'를 반환.

    1주차 = 해당 월 1일이 포함된 월요일~일요일 주.
    예: 2026-08-01(토)이 속한 주(7/27~8/2) = 2026년 8월 1주차
    """
    monday = d - timedelta(days=d.weekday())
    sunday = monday + timedelta(days=6)

    # 주가 두 달에 걸치면, 해당 월(일요일이 속한 달) 기준으로 표기
    # 예: 7/27~8/2 → 8월 1주차
    if monday.month != sunday.month:
        label_year, label_month = sunday.year, sunday.month
    else:
        label_year, label_month = monday.year, monday.month

    first_day = date(label_year, label_month, 1)
    first_monday = first_day - timedelta(days=first_day.weekday())
    week_num = ((monday - first_monday).days // 7) + 1
    label = f"{label_year}년 {label_month}월 {week_num}주차"
    return label, monday, sunday


def build_news() -> list[dict]:
    """해당 주간 선별 뉴스."""
    return [
        {
            "section": "전력·송변전",
            "title": "전력거래소, 이번 주 전력수요 최대 96.7GW 전망…수급은 안정적",
            "summary": "폭염과 휴가 종료에 따른 조업 회복으로 8월 2주차(10~14일) 전력수요가 92.9~96.7GW에 달할 것으로 전망됐다. 예비력은 10.3~14.4GW로 수급은 안정적일 것으로 보인다.",
            "bullets": [
                "전력거래소는 10일, 8월 2주차 전력수요를 92.9∼96.7GW로 전망한다고 발표",
                "상단 전망치(96.7GW)는 올여름 최고치(8월 7일 95.321GW)를 상회할 수 있는 수준",
                "지난 7일 오후 3시 기준 전력시장 안팎 총수요는 104.4GW로 기존 최대 기록 경신",
                "이번 주 공급능력 106.9~107.5GW, 예비력 10.3∼14.4GW(예비율 10.7∼15.5%) 전망",
                "여름휴가 종료 후 산업체 조업률 회복과 지속 무더위가 수요 증가의 주요 요인",
            ],
            "insights": [
                "하계 피크와 산업 조업 회복이 겹치는 시기에는 계통·설비 운영과 예비력 관리가 핵심 과제로 부각",
            ],
            "sources": [
                "연합뉴스, 「이번주 전력수요 최대 96.7GW 예상…\"안정적 수급 전망\"」, 2026.08.10.",
            ],
            "url": "https://www.yna.co.kr/view/AKR20260810113800003",
        },
        {
            "section": "신재생에너지·에너지 전환",
            "title": "재생에너지 이격거리 규제 상한 확정…태양광 주거지 200m·풍력 1,500m",
            "summary": "기후에너지환경부는 재생에너지 발전설비 이격거리 규제 상한을 담은 시행령 개정안이 11일 국무회의에서 의결됐다고 밝혔다. 9월 18일부터 시행된다.",
            "bullets": [
                "지자체가 조례로 정할 수 있는 이격거리 상한: 태양광은 주거지(최소 5가구 이상) 200m 이내",
                "풍력은 주거지 1,500m 이내·도로 500m 이내, 하한은 설비 높이의 2배",
                "태양광은 도로 이격거리 기준을 두지 않도록 조정(당초안 100m 상한 삭제)",
                "전국 228개 지자체 중 129곳이 제각각 규제 중이며, 과도한 상한 초과 조례는 완화 필요",
                "개정 재생에너지법·시행령은 2026년 9월 18일부터 시행",
            ],
            "insights": [
                "재생에너지 입지 규제의 예측 가능성이 높아지며 태양광·풍력 사업 추진 여건이 개선될 전망",
                "주민 수용성과 사업 속도 간 균형이 현장 인허가·계통연계 일정의 주요 변수로 작용할 가능성",
            ],
            "sources": [
                "기후에너지환경부·연합뉴스, 「태양광 주거지 이격거리 최대 200ｍ…풍력은 1천500ｍ」, 2026.08.11.",
                "헤럴드경제, 「재생에너지 이격거리 규제 상한 도입…태양광 200m, 풍력 1500m」, 2026.08.11.",
            ],
            "url": "https://www.yna.co.kr/view/AKR20260811053700530",
        },
        {
            "section": "신재생에너지·에너지 전환",
            "title": "12차 전기본 수요 재산정에 양수발전·햇빛소득마을 ESS 입찰 일정 지연",
            "summary": "기후부가 제12차 전력수급기본계획에 메가프로젝트 전력수요를 반영하며 양수발전 물량을 재산정하면서, 양수발전 사업자 선정과 햇빛소득마을 ESS 공모 일정이 하반기로 미뤄지고 있다.",
            "bullets": [
                "당초 6~7월 추진 예정이던 신규 양수발전 사업자 선정 일정을 하반기로 연기",
                "11차 전기본 반영 물량 1.25GW에 12차 전기본 추가 물량을 합쳐 입찰 규모 확대 검토",
                "12차 전기본 초안은 9~10월 제시 전망이며, 사업자 선정 공고는 4분기 말로 지연될 가능성",
                "정부는 양수발전을 2025년 4.7GW에서 2035년 7.9GW 이상으로 확대할 계획",
                "햇빛소득마을 ESS도 VPP 사업자 공모 구조로 전환했으나 8월 현재 공모 절차 미착수",
            ],
            "insights": [
                "계통 안정화용 양수·ESS 투자는 확대 방향이나, 전기본 일정에 연동된 발주 지연 가능성에 유의 필요",
                "재생에너지 확대에 따른 유연성 전원·저장장치 시장 기회와 일정 리스크를 함께 점검할 시점",
            ],
            "sources": [
                "아시아투데이, 「‘12차 전기본’ 재산정에… 양수발전·햇빛소득마을 입찰 지연」, 2026.08.10.",
            ],
            "url": "https://www.asiatoday.co.kr/kn/view.php?key=20260810010003228",
        },
        {
            "section": "주요 이해관계자 동향",
            "title": "삼성, 반도체 전력 확보 위해 발전사업 전담 법인 검토…내년 출범 추진",
            "summary": "삼성이 반도체 생산시설 전력의 직접 확보를 위해 발전사업 전담 법인 설립을 검토 중이다. 삼성물산 자회사 또는 별도 계열사 형태가 유력하며, 내년 출범을 목표로 조직·인력 구성을 진행하고 있다.",
            "bullets": [
                "평택캠퍼스와 호남 반도체 클러스터 등 대규모 투자에 대비한 전력 조달 역량 내재화가 배경",
                "최근 산업부·한전 출신 등 에너지·전력 전문 인력을 잇따라 영입 중",
                "당장 평택 1GW급 LNG 열병합은 기존 민간 발전사 참여 검토, 호남 클러스터부터 직접 발전 추진 가능성",
                "SK·GS·포스코·한화 등 주요 그룹의 발전사업 확대 흐름과 궤를 같이하는 움직임",
                "AI·반도체 전력수요 증가로 제조기업과 에너지기업의 경계가 축소되는 구조 변화 시사",
            ],
            "insights": [
                "대기업의 자가발전·전력망 연계 수요 확대는 송변전·발전 인프라 및 EPC 시장 기회를 확대할 수 있음",
                "반도체 클러스터 전력공급은 발전설비뿐 아니라 계통 접속·열병합 인프라 전반의 이슈로 확산",
            ],
            "sources": [
                "에너지경제신문, 「[단독] 삼성, 발전사업 전담 법인 검토…내년 출범 추진」, 2026.08.10.",
            ],
            "url": "https://www.ekn.kr/web/view.php?key=20260810021460998",
        },
        {
            "section": "해외 주요 동향",
            "title": "헝가리 팍슈 원전, 다뉴브강 수위 회복에 출력 증대 재개",
            "summary": "가뭄으로 냉각수 확보에 어려움을 겪던 헝가리 팍슈 원전이 다뉴브강 수위 상승에 힘입어 10일(현지시간)부터 출력 증대 절차에 들어갔다. 다만 강수 예보가 적어 수위 여건은 여전히 불안정하다.",
            "bullets": [
                "팍슈 원전은 헝가리 유일의 원전으로 국가 전력공급의 핵심 설비",
                "다뉴브강 수위가 전주 최저점 대비 약 19cm 상승하며 2호기 출력 증대 절차 개시",
                "극한 가뭄 시기 1·3·4호기는 정지, 2호기는 약 50% 출력으로 11일간 운영",
                "재가동은 다단계 안전·규제 감독 하에 진행되며, 출력은 위기 시 240MW대에서 단계적 회복",
                "향후 10일간 유의미한 강수 예보가 없어 수위 여건 재악화 가능성 상존",
            ],
            "insights": [
                "기후·수문 여건이 원전·기저전원 가동률에 직접 영향을 미치는 사례로, 냉각·수자원 리스크 관리 중요성 시사",
            ],
            "sources": [
                "Xinhua / The Star, 「Hungary's Paks nuclear plant increases output as Danube water level rises」, 2026.08.10.",
                "Euronews, 「Danube water level rising: Another Paks nuclear plant turbine may restart」, 2026.08.10.",
            ],
            "url": "https://www.euronews.com/my-europe/2026/08/10/danube-water-level-rising-another-paks-nuclear-plant-turbine-may-restart",
        },
        {
            "section": "해외 주요 동향",
            "title": "그리스 PPC, 헝가리·폴란드 ABO Energy 태양광 자산 인수 합의",
            "summary": "그리스 공영전력그룹 PPC가 독일 ABO Energy의 헝가리·폴란드 자회사 인수에 합의했다. 운영 중인 태양광 82MW와 약 2GW 개발 파이프라인이 포함된다.",
            "bullets": [
                "거래에는 양국 직원 38명, 운영 태양광 5곳(합계 82MW), 준공 임박 17MW 태양광 포함",
                "헝가리 Szarvas 태양광단지(2024년 준공) 소유권도 PPC로 이전 예정",
                "개발 파이프라인 규모는 약 2GW로, 동유럽 재생에너지 포트폴리오 확대가 목적",
                "규제 승인 후 연내 거래 종결을 목표로 하며, 거래 금액은 비공개",
                "ABO Energy는 구조조정·재무 안정화 과정의 일환으로 해당 자산을 매각",
            ],
            "insights": [
                "유럽 전력공기업의 재생에너지 M&A가 지속되는 가운데, 헝가리·중동부유럽 태양광 시장 재편이 진행 중",
            ],
            "sources": [
                "Energy Monitor, 「PPC to acquire ABO Energy assets in Poland and Hungary」, 2026.08.10.",
            ],
            "url": "https://www.energymonitor.ai/news/ppc-acquire-abo-energy-assets/",
        },
    ]


def render_html(week_label: str, monday: date, sunday: date, news: list[dict]) -> str:
    bold = (FONTS / "KoPubWorld-Dotum-Bold.otf").as_uri()
    medium = (FONTS / "KoPubWorld-Dotum-Medium.otf").as_uri()
    light = (FONTS / "KoPubWorld-Dotum-Light.otf").as_uri()
    period = f"{monday.strftime('%Y.%m.%d')} ~ {sunday.strftime('%Y.%m.%d')}"

    sections_order = [
        "전력·송변전",
        "신재생에너지·에너지 전환",
        "주요 이해관계자 동향",
        "해외 주요 동향",
    ]

    body_parts: list[str] = []
    current_section = None
    for item in news:
        if item["section"] != current_section:
            current_section = item["section"]
            # section index
            idx = sections_order.index(current_section) + 1
            body_parts.append(
                f'<div class="section-title"><span class="sec-num">{idx:02d}</span>{current_section}</div>'
            )

        bullets = "".join(f"<li>{b}</li>" for b in item["bullets"])
        insights = "".join(f"<li>{i}</li>" for i in item["insights"])
        sources = "".join(f"<li>{s}</li>" for s in item["sources"])

        body_parts.append(
            f"""
<article class="news">
  <div class="title-box">
    <div class="category">{item['section']}</div>
    <h2 class="news-title">{item['title']}</h2>
  </div>
  <p class="summary">{item['summary']}</p>
  <div class="block">
    <div class="block-label">▶ 주요 내용</div>
    <ul>{bullets}</ul>
  </div>
  <div class="insight">
    <div class="insight-label">■ 주요 시사점</div>
    <ul>{insights}</ul>
  </div>
  <div class="source">
    <div class="source-label">[출처]</div>
    <ul>{sources}</ul>
    <p class="link"><a href="{item['url']}">원문 보기 →</a></p>
  </div>
</article>
"""
        )

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8"/>
<title>WEEKLY ENERGY NEWS — {week_label}</title>
<style>
@font-face {{
  font-family: "KoPubWorld돋움체";
  src: url("{medium}") format("opentype");
  font-weight: 400;
  font-style: normal;
}}
@font-face {{
  font-family: "KoPubWorld돋움체";
  src: url("{bold}") format("opentype");
  font-weight: 700;
  font-style: normal;
}}
@font-face {{
  font-family: "KoPubWorld돋움체";
  src: url("{light}") format("opentype");
  font-weight: 300;
  font-style: normal;
}}

@page {{
  size: A4;
  margin: 14mm 15mm 15mm 15mm;
  @top-left {{
    content: "WEEKLY ENERGY NEWS";
    font-family: "KoPubWorld돋움체";
    font-weight: 700;
    font-size: 8pt;
    color: #163a5f;
    vertical-align: bottom;
    padding-bottom: 1.5mm;
    border-bottom: 0.6pt solid #c5d4e4;
    width: 100%;
  }}
  @top-right {{
    content: "{week_label} · {period}";
    font-family: "KoPubWorld돋움체";
    font-size: 8pt;
    color: #64748b;
    vertical-align: bottom;
    padding-bottom: 1.5mm;
    border-bottom: 0.6pt solid #c5d4e4;
    width: 100%;
  }}
  @bottom-center {{
    content: "- " counter(page) " -";
    font-family: "KoPubWorld돋움체";
    font-size: 9pt;
    color: #334155;
    padding-top: 1.5mm;
  }}
}}
@page :first {{
  margin-top: 11mm;
  @top-left {{ content: none; border-bottom: none; }}
  @top-right {{ content: none; border-bottom: none; }}
}}

* {{ box-sizing: border-box; }}
html, body {{
  margin: 0;
  padding: 0;
  font-family: "KoPubWorld돋움체", sans-serif;
  font-weight: 400;
  color: #1f2937;
  font-size: 9.6pt;
  line-height: 1.48;
}}

.top-bar {{
  position: fixed;
  left: -15mm;
  right: -15mm;
  top: -10mm;
  height: 4px;
  background: #2f8f6b;
}}
.bottom-bar {{
  position: fixed;
  left: -15mm;
  right: -15mm;
  bottom: -12mm;
  height: 3.5px;
  background: #1f4e79;
}}
.header {{
  text-align: center;
  margin: 1mm 0 4.5mm 0;
}}
.header .en-title {{
  font-weight: 700;
  font-size: 19pt;
  letter-spacing: 1.5px;
  color: #163a5f;
  margin: 0 0 2.5mm 0;
}}
.header .week {{
  font-weight: 700;
  font-size: 12.5pt;
  color: #1f2937;
  margin: 0 0 1.2mm 0;
}}
.header .period {{
  font-size: 10pt;
  color: #475569;
  margin: 0 0 3mm 0;
}}
.header-line {{
  height: 2px;
  background: #1f4e79;
  margin: 0 auto;
}}

.section-title {{
  font-weight: 700;
  font-size: 11.5pt;
  color: #163a5f;
  border-left: 4px solid #2f8f6b;
  padding: 1.2mm 0 1.2mm 2.8mm;
  margin: 4.5mm 0 3mm 0;
  page-break-after: avoid;
}}
.sec-num {{
  display: inline-block;
  margin-right: 2.2mm;
  color: #2f8f6b;
}}

.news {{
  margin-bottom: 4mm;
  break-inside: avoid;
  page-break-inside: avoid;
}}
.title-box {{
  background: #eef3f8;
  border: 1px solid #d5e0ec;
  padding: 2.6mm 3mm 2.4mm 3mm;
  margin-bottom: 2mm;
}}
.category {{
  font-size: 8pt;
  color: #2f6f9f;
  font-weight: 700;
  margin-bottom: 1mm;
}}
.news-title {{
  font-size: 11pt;
  font-weight: 700;
  color: #111827;
  margin: 0;
  line-height: 1.35;
}}
.summary {{
  margin: 0 0 2mm 0;
  color: #374151;
  font-size: 9.4pt;
}}
.block-label, .insight-label, .source-label {{
  font-weight: 700;
  color: #163a5f;
  margin-bottom: 0.8mm;
  font-size: 9.5pt;
}}
.block ul, .insight ul, .source ul {{
  margin: 0;
  padding-left: 4.2mm;
}}
.block li, .insight li, .source li {{
  margin-bottom: 0.55mm;
}}
.insight {{
  background: #f3f7fb;
  border: 1px solid #d9e4ef;
  padding: 2.2mm 2.8mm;
  margin: 2mm 0;
}}
.source {{
  margin-top: 1.5mm;
  font-size: 8.3pt;
  color: #4b5563;
}}
.source .link {{
  margin: 1.2mm 0 0 0;
}}
.source a {{
  color: #1f4e79;
  text-decoration: none;
  font-weight: 700;
}}
.footer-note {{
  margin-top: 4mm;
  padding-top: 2.5mm;
  border-top: 1px solid #cbd5e1;
  font-size: 7.5pt;
  color: #64748b;
  text-align: center;
  break-inside: avoid;
}}
</style>
</head>
<body>
  <div class="top-bar"></div>
  <header class="header">
    <p class="en-title">WEEKLY ENERGY NEWS</p>
    <p class="week">{week_label}</p>
    <p class="period">{period}</p>
    <div class="header-line"></div>
  </header>

  {''.join(body_parts)}

  <div class="footer-note">
    본 자료는 영인에너지솔루션 사내 공지용 주간 전력·에너지 산업동향 브리핑입니다.<br/>
    기사 원문의 사실관계를 바탕으로 정리하였으며, 투자 권유나 확정적 전망을 포함하지 않습니다.
  </div>
  <div class="bottom-bar"></div>
</body>
</html>
"""


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    today = date(2026, 8, 11)
    week_label, monday, sunday = week_of_month_monday(today)
    news = build_news()
    html = render_html(week_label, monday, sunday, news)

    html_path = OUTPUT / f"WEEKLY_ENERGY_NEWS_{monday.strftime('%Y%m%d')}.html"
    pdf_path = OUTPUT / f"WEEKLY_ENERGY_NEWS_{week_label.replace(' ', '_')}.pdf"
    # Normalize filename
    pdf_path = OUTPUT / f"WEEKLY_ENERGY_NEWS_2026년_8월_3주차.pdf"

    html_path.write_text(html, encoding="utf-8")
    HTML(string=html, base_url=str(ROOT)).write_pdf(str(pdf_path))
    print(f"Week: {week_label} ({monday} ~ {sunday})")
    print(f"HTML: {html_path}")
    print(f"PDF : {pdf_path}")
    print(f"News count: {len(news)}")


if __name__ == "__main__":
    main()
