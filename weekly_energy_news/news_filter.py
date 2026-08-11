"""
뉴스 필터링·분류·중복 제거 모듈
"""

import json
import os
import re
import unicodedata
from dataclasses import dataclass, field
from difflib import SequenceMatcher
from pathlib import Path

import config
from news_crawler import RawNews


@dataclass
class FilteredNews:
    """필터링·분류된 뉴스"""
    title: str
    url: str
    source: str
    published: str  # YYYY.MM.DD
    section: str    # "01", "02", "03", "04"
    section_name: str
    language: str = "ko"
    snippet: str = ""
    summary: str = ""
    implication: str = ""


def _normalize_title(title: str) -> str:
    """제목 정규화 (중복 비교용)"""
    title = unicodedata.normalize("NFKC", title)
    title = re.sub(r"[^\w\s가-힣a-zA-Z]", "", title)
    title = re.sub(r"\s+", " ", title).strip().lower()
    return title


def _title_similarity(a: str, b: str) -> float:
    """두 제목의 유사도 (0~1)"""
    na, nb = _normalize_title(a), _normalize_title(b)
    if not na or not nb:
        return 0.0
    return SequenceMatcher(None, na, nb).ratio()


def _contains_keywords(text: str, keywords: list[str]) -> bool:
    """텍스트에 키워드 포함 여부"""
    text_lower = text.lower()
    return any(kw.lower() in text_lower for kw in keywords)


def _is_relevant(news: RawNews) -> bool:
    """전력·에너지 관련성 판단"""
    text = f"{news.title} {news.snippet}"
    all_kw = config.KEYWORDS_POWER + config.KEYWORDS_RENEWABLE
    if _contains_keywords(text, all_kw):
        return True
    if _contains_keywords(text, config.STAKEHOLDERS):
        return True
    for country_kws in config.COUNTRIES.values():
        if _contains_keywords(text, country_kws):
            if _contains_keywords(text, ["전력", "에너지", "energy", "power", "renewable", "grid"]):
                return True
    return False


def _is_excluded(news: RawNews) -> bool:
    """제외 대상 뉴스 (사고·연예·일반 경제 등)"""
    exclude_patterns = [
        r"교통사고", r"살인", r"횡령(?!.*전력)", r"연예", r"드라마",
        r"축구", r"야구", r"골프", r"K-POP", r"아이돌",
    ]
    text = f"{news.title} {news.snippet}"
    for pat in exclude_patterns:
        if re.search(pat, text):
            return True
    return False


def _detect_foreign(news: RawNews) -> bool:
    """해외 뉴스 여부"""
    text = f"{news.title} {news.snippet} {news.source}"
    if news.language == "en":
        return True
    for country_key in config.FOREIGN_COUNTRIES:
        if _contains_keywords(text, config.COUNTRIES[country_key]):
            return True
    foreign_sources = ["Reuters", "AP", "Bloomberg", "BBC", "CNN", "Financial Times"]
    return any(s in news.source for s in foreign_sources)


def _categorize(news: RawNews) -> str:
    """뉴스 섹션 분류 (01~04)"""
    text = f"{news.title} {news.snippet}"

    # 해외 뉴스 → 04
    if _detect_foreign(news):
        return "04"

    # 이해관계자 → 03
    if _contains_keywords(text, config.STAKEHOLDERS):
        return "03"

    # 신재생에너지 → 02
    if _contains_keywords(text, config.KEYWORDS_RENEWABLE):
        return "02"

    # 전력·송변전 → 01
    if _contains_keywords(text, config.KEYWORDS_POWER):
        return "01"

    return "01"


def _source_priority(source: str) -> int:
    """출처 우선순위 (낮을수록 높음)"""
    for name, priority in config.SOURCE_PRIORITY.items():
        if name in source:
            return priority
    return 5


def _load_used_history() -> set[str]:
    """이전 주간 브리핑에 사용된 뉴스 URL 로드"""
    path = Path(config.USED_NEWS_HISTORY_FILE)
    if not path.exists():
        return set()
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return set(data.get("urls", []))
    except Exception:
        return set()


def _save_used_history(urls: list[str]) -> None:
    """사용된 뉴스 URL 저장"""
    path = Path(config.USED_NEWS_HISTORY_FILE)
    path.parent.mkdir(parents=True, exist_ok=True)

    existing = _load_used_history()
    existing.update(urls)

    # 최근 500건만 유지
    url_list = list(existing)[-500:]
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"urls": url_list}, f, ensure_ascii=False, indent=2)


def deduplicate(news_list: list[RawNews], threshold: float = 0.72) -> list[RawNews]:
    """중복 뉴스 제거 (유사 제목 + 동일 URL)"""
    used_history = _load_used_history()
    unique: list[RawNews] = []
    seen_urls: set[str] = set()

    # 출처 우선순위로 정렬
    sorted_news = sorted(news_list, key=lambda n: _source_priority(n.source))

    for news in sorted_news:
        if news.url in seen_urls:
            continue
        if news.url in used_history:
            continue

        is_dup = False
        for existing in unique:
            if _title_similarity(news.title, existing.title) >= threshold:
                is_dup = True
                break

        if not is_dup:
            seen_urls.add(news.url)
            unique.append(news)

    print(f"중복 제거: {len(news_list)}건 → {len(unique)}건")
    return unique


def filter_and_categorize(raw_news: list[RawNews]) -> list[FilteredNews]:
    """관련성 필터링 및 섹션 분류"""
    filtered: list[FilteredNews] = []

    for news in raw_news:
        if not _is_relevant(news):
            continue
        if _is_excluded(news):
            continue

        section = _categorize(news)
        section_name = dict(config.SECTIONS).get(section, "")

        filtered.append(FilteredNews(
            title=news.title.strip(),
            url=news.url,
            source=news.source,
            published=news.published.strftime("%Y.%m.%d"),
            section=section,
            section_name=section_name,
            language=news.language,
            snippet=news.snippet,
        ))

    print(f"관련성 필터링: {len(filtered)}건 선정")

    # 섹션별 최대 건수 제한
    section_counts: dict[str, int] = {}
    limited: list[FilteredNews] = []

    # 출처 우선순위로 재정렬
    filtered.sort(key=lambda n: _source_priority(n.source))

    for news in filtered:
        count = section_counts.get(news.section, 0)
        if count >= config.MAX_NEWS_PER_SECTION:
            continue
        section_counts[news.section] = count + 1
        limited.append(news)

    for sec_id, sec_name in config.SECTIONS:
        cnt = section_counts.get(sec_id, 0)
        print(f"  {sec_id} {sec_name}: {cnt}건")

    return limited


def select_representative(news_list: list[FilteredNews]) -> list[FilteredNews]:
    """섹션별 대표 기사 선정 (이미 dedup + limit 적용됨)"""
    _save_used_history([n.url for n in news_list])
    return news_list
