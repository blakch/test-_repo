"""
뉴스 크롤러 모듈
Google News RSS, Naver News, RSS 피드 등에서 뉴스를 수집합니다.
개별 소스 실패 시에도 다른 소스 수집을 계속합니다.
"""

import re
import time
import urllib.parse
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from xml.etree import ElementTree

import feedparser
import requests
from bs4 import BeautifulSoup
from dateutil import parser as date_parser

import config


@dataclass
class RawNews:
    """수집된 원본 뉴스 데이터"""
    title: str
    url: str
    source: str
    published: datetime
    snippet: str = ""
    language: str = "ko"


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7",
}


def _parse_date(date_str: str) -> Optional[datetime]:
    """다양한 형식의 날짜 문자열을 datetime으로 변환"""
    if not date_str:
        return None
    try:
        return date_parser.parse(date_str).replace(tzinfo=None)
    except (ValueError, TypeError):
        return None


def _in_date_range(dt: datetime, start: datetime, end: datetime) -> bool:
    """날짜가 수집 기간 내인지 확인 (종료일 포함)"""
    if dt is None:
        return False
    start_day = start.replace(hour=0, minute=0, second=0, microsecond=0)
    end_day = end.replace(hour=23, minute=59, second=59, microsecond=999999)
    return start_day <= dt <= end_day


def _safe_get(url: str, **kwargs) -> Optional[requests.Response]:
    """HTTP GET 요청 (오류 시 None 반환)"""
    try:
        resp = requests.get(
            url,
            headers=HEADERS,
            timeout=config.REQUEST_TIMEOUT,
            **kwargs,
        )
        resp.raise_for_status()
        return resp
    except Exception as e:
        print(f"  [경고] 요청 실패: {url[:80]}... ({e})")
        return None


def _extract_source_from_google_title(title: str) -> tuple[str, str]:
    """Google News RSS 제목에서 '제목 - 출처' 분리"""
    if " - " in title:
        parts = title.rsplit(" - ", 1)
        return parts[0].strip(), parts[1].strip()
    return title.strip(), "Google News"


def crawl_google_news(start: datetime, end: datetime) -> list[RawNews]:
    """Google News RSS에서 키워드별 뉴스 수집"""
    results: list[RawNews] = []
    seen_urls: set[str] = set()

    for query in config.SEARCH_QUERIES:
        encoded = urllib.parse.quote(query)
        url = (
            f"https://news.google.com/rss/search?q={encoded}"
            f"&hl=ko&gl=KR&ceid=KR:ko"
        )
        print(f"  Google News 검색: {query}")
        resp = _safe_get(url)
        if not resp:
            time.sleep(config.REQUEST_DELAY)
            continue

        try:
            feed = feedparser.parse(resp.content)
        except Exception as e:
            print(f"  [경고] RSS 파싱 실패: {e}")
            time.sleep(config.REQUEST_DELAY)
            continue

        for entry in feed.entries:
            try:
                pub = _parse_date(entry.get("published", ""))
                if not _in_date_range(pub, start, end):
                    continue

                link = entry.get("link", "")
                if not link or link in seen_urls:
                    continue

                title_raw = entry.get("title", "")
                title, source = _extract_source_from_google_title(title_raw)
                snippet = entry.get("summary", "")

                # 영문 뉴스 감지
                lang = "en" if re.search(r"[a-zA-Z]{4,}", title) and not re.search(r"[가-힣]", title) else "ko"

                seen_urls.add(link)
                results.append(RawNews(
                    title=title,
                    url=link,
                    source=source,
                    published=pub,
                    snippet=_clean_html(snippet),
                    language=lang,
                ))
            except Exception as e:
                print(f"  [경고] 항목 처리 실패: {e}")
                continue

        time.sleep(config.REQUEST_DELAY)

    print(f"  Google News: {len(results)}건 수집")
    return results


def crawl_naver_news(start: datetime, end: datetime) -> list[RawNews]:
    """Naver News 검색에서 뉴스 수집"""
    results: list[RawNews] = []
    seen_urls: set[str] = set()

    start_str = start.strftime("%Y.%m.%d")
    end_str = end.strftime("%Y.%m.%d")

    queries = config.KEYWORDS_POWER[:6] + config.KEYWORDS_RENEWABLE[:6]

    for query in queries:
        params = {
            "where": "news",
            "query": query,
            "pd": "3",
            "ds": start_str,
            "de": end_str,
            "sort": "1",
        }
        url = "https://search.naver.com/search.naver?" + urllib.parse.urlencode(params)
        print(f"  Naver News 검색: {query}")
        resp = _safe_get(url)
        if not resp:
            time.sleep(config.REQUEST_DELAY)
            continue

        try:
            soup = BeautifulSoup(resp.text, "lxml")
            news_items = soup.select("div.news_wrap, li.bx")

            for item in news_items:
                try:
                    title_el = item.select_one("a.news_tit, a.api_txt_lines")
                    if not title_el:
                        continue

                    title = title_el.get("title", "") or title_el.get_text(strip=True)
                    link = title_el.get("href", "")
                    if not link or link in seen_urls:
                        continue

                    source_el = item.select_one("a.info.press, span.press")
                    source = source_el.get_text(strip=True) if source_el else "Naver News"

                    date_el = item.select_one("span.info")
                    pub = None
                    if date_el:
                        date_text = date_el.get_text(strip=True)
                        pub = _parse_naver_date(date_text, start)

                    if pub and not _in_date_range(pub, start, end):
                        continue

                    desc_el = item.select_one("div.news_dsc, div.dsc_wrap")
                    snippet = desc_el.get_text(strip=True) if desc_el else ""

                    seen_urls.add(link)
                    results.append(RawNews(
                        title=title,
                        url=link,
                        source=source,
                        published=pub or start,
                        snippet=snippet,
                        language="ko",
                    ))
                except Exception:
                    continue
        except Exception as e:
            print(f"  [경고] Naver 파싱 실패: {e}")

        time.sleep(config.REQUEST_DELAY)

    print(f"  Naver News: {len(results)}건 수집")
    return results


def _parse_naver_date(text: str, fallback: datetime) -> Optional[datetime]:
    """Naver 날짜 형식 파싱"""
    text = text.strip()
    patterns = [
        (r"(\d{4})\.(\d{1,2})\.(\d{1,2})", "%Y-%m-%d"),
        (r"(\d{1,2})시간\s*전", "hours_ago"),
        (r"(\d{1,2})일\s*전", "days_ago"),
    ]
    m = re.match(r"(\d{4})\.(\d{1,2})\.(\d{1,2})", text)
    if m:
        return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return fallback


def crawl_rss_feeds(start: datetime, end: datetime) -> list[RawNews]:
    """설정된 RSS 피드에서 뉴스 수집"""
    results: list[RawNews] = []

    for source_name, feed_url in config.RSS_FEEDS:
        print(f"  RSS 피드: {source_name}")
        resp = _safe_get(feed_url)
        if not resp:
            time.sleep(config.REQUEST_DELAY)
            continue

        try:
            feed = feedparser.parse(resp.content)
        except Exception as e:
            print(f"  [경고] RSS 파싱 실패 ({source_name}): {e}")
            time.sleep(config.REQUEST_DELAY)
            continue

        for entry in feed.entries:
            try:
                pub = _parse_date(entry.get("published", ""))
                if not _in_date_range(pub, start, end):
                    continue

                title = entry.get("title", "").strip()
                link = entry.get("link", "")
                if not title or not link:
                    continue

                snippet = entry.get("summary", "")
                lang = "en" if source_name in ("Reuters Energy", "AP News", "BBC") else "ko"

                results.append(RawNews(
                    title=title,
                    url=link,
                    source=source_name,
                    published=pub,
                    snippet=_clean_html(snippet),
                    language=lang,
                ))
            except Exception as e:
                print(f"  [경고] RSS 항목 처리 실패: {e}")
                continue

        time.sleep(config.REQUEST_DELAY)

    print(f"  RSS 피드: {len(results)}건 수집")
    return results


def crawl_government_sites(start: datetime, end: datetime) -> list[RawNews]:
    """정부·공공기관 보도자료 페이지에서 뉴스 수집"""
    results: list[RawNews] = []

    gov_sources = [
        ("산업통상자원부", "https://www.motie.go.kr/motie/ne/press/press/list.do"),
        ("전력거래소", "https://www.kpx.or.kr/main.do"),
    ]

    for source_name, base_url in gov_sources:
        print(f"  정부·공공기관: {source_name}")
        resp = _safe_get(base_url)
        if not resp:
            time.sleep(config.REQUEST_DELAY)
            continue

        try:
            soup = BeautifulSoup(resp.text, "lxml")
            links = soup.find_all("a", href=True)

            for link_el in links:
                href = link_el.get("href", "")
                title = link_el.get_text(strip=True)

                if not title or len(title) < 10:
                    continue

                # 에너지·전력 관련 키워드 포함 여부
                all_keywords = config.KEYWORDS_POWER + config.KEYWORDS_RENEWABLE
                if not any(kw in title for kw in all_keywords):
                    continue

                if href.startswith("/"):
                    parsed = urllib.parse.urlparse(base_url)
                    href = f"{parsed.scheme}://{parsed.netloc}{href}"
                elif not href.startswith("http"):
                    continue

                results.append(RawNews(
                    title=title,
                    url=href,
                    source=source_name,
                    published=start,
                    snippet="",
                    language="ko",
                ))
        except Exception as e:
            print(f"  [경고] {source_name} 파싱 실패: {e}")

        time.sleep(config.REQUEST_DELAY)

    print(f"  정부·공공기관: {len(results)}건 수집")
    return results


def _clean_html(html: str) -> str:
    """HTML 태그 제거"""
    if not html:
        return ""
    soup = BeautifulSoup(html, "lxml")
    return soup.get_text(strip=True)


def crawl_all(start_date: str, end_date: str) -> list[RawNews]:
    """모든 소스에서 뉴스 수집"""
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")

    print(f"\n뉴스 수집 시작: {start_date} ~ {end_date}")
    all_news: list[RawNews] = []

    sources = [
        ("Google News", crawl_google_news),
        ("Naver News", crawl_naver_news),
        ("RSS 피드", crawl_rss_feeds),
        ("정부·공공기관", crawl_government_sites),
    ]

    for name, func in sources:
        print(f"\n[{name}]")
        try:
            news = func(start, end)
            all_news.extend(news)
        except Exception as e:
            print(f"  [오류] {name} 수집 실패 (계속 진행): {e}")

    print(f"\n총 {len(all_news)}건 원본 뉴스 수집 완료")
    return all_news
