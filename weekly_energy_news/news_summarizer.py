"""
뉴스 요약 모듈
기사 본문 추출 후 2~4문장 요약 및 주요 시사점 생성
"""

import os
import re
from typing import Optional

import requests
import trafilatura

import config
from news_filter import FilteredNews

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
}


def _fetch_article_text(url: str) -> str:
    """기사 URL에서 본문 텍스트 추출"""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=config.REQUEST_TIMEOUT)
        resp.raise_for_status()
        text = trafilatura.extract(resp.text, include_comments=False)
        return text or ""
    except Exception as e:
        print(f"  [경고] 기사 본문 추출 실패: {url[:60]}... ({e})")
        return ""


def _split_sentences(text: str) -> list[str]:
    """문장 분리"""
    text = re.sub(r"\s+", " ", text.strip())
    sentences = re.split(r"(?<=[.!?。])\s+|(?<=다\.)\s+|(?<=습니다\.)\s+|(?<=됩니다\.)\s+", text)
    return [s.strip() for s in sentences if len(s.strip()) > 15]


def _to_formal_style(sentence: str) -> str:
    """문장을 '-습니다' 보고서 문체로 변환"""
    sentence = sentence.strip()
    if not sentence:
        return ""

    # 이미 -습니다 체인 경우
    if re.search(r"(습니다|입니다|됩니다|겠습니다|있습니다)\.$", sentence):
        if not sentence.endswith("."):
            sentence += "."
        return sentence

    replacements = [
        (r"했다\.?$", "했습니다."),
        (r"한다\.?$", "합니다."),
        (r"였다\.?$", "였습니다."),
        (r"이다\.?$", "입니다."),
        (r"된다\.?$", "됩니다."),
        (r"겠다\.?$", "겠습니다."),
        (r"있다\.?$", "있습니다."),
        (r"없다\.?$", "없습니다."),
        (r"였다\.?$", "였습니다."),
        (r"드러났다\.?$", "드러났습니다."),
        (r"밝혔다\.?$", "밝혔습니다."),
        (r"전망됐다\.?$", "전망됐습니다."),
        (r"전망된다\.?$", "전망됩니다."),
        (r"나타났다\.?$", "나타났습니다."),
        (r"확인됐다\.?$", "확인됐습니다."),
        (r"발표했다\.?$", "발표했습니다."),
        (r"추진한다\.?$", "추진합니다."),
    ]

    for pattern, replacement in replacements:
        if re.search(pattern, sentence):
            sentence = re.sub(pattern, replacement, sentence)
            return sentence

    if not sentence.endswith("."):
        sentence += "."
    if not re.search(r"(습니다|입니다|됩니다|겠습니다)", sentence):
        sentence = sentence.rstrip(".") + "습니다."

    return sentence


def _score_sentence(sentence: str, keywords: list[str]) -> float:
    """키워드 밀도 기반 문장 점수"""
    score = 0.0
    for kw in keywords:
        if kw.lower() in sentence.lower():
            score += 2.0
    # 숫자·수치 포함 시 가점
    if re.search(r"\d+[\.\d]*(%|GW|MW|kW|억|조|원|달러|%)", sentence):
        score += 1.5
    # 적절한 길이
    if 30 <= len(sentence) <= 200:
        score += 0.5
    return score


def _extractive_summary(text: str, snippet: str = "", max_sentences: int = 4) -> str:
    """추출式 요약 (키워드 기반 문장 선별)"""
    all_keywords = config.KEYWORDS_POWER + config.KEYWORDS_RENEWABLE + config.STAKEHOLDERS

    if not text and snippet:
        text = snippet

    if not text:
        return "관련 내용이 확인됐습니다."

    sentences = _split_sentences(text)
    if not sentences:
        return _to_formal_style(text[:300])

    scored = [(s, _score_sentence(s, all_keywords)) for s in sentences]
    scored.sort(key=lambda x: x[1], reverse=True)

    selected = []
    seen = set()
    for sentence, score in scored:
        if score <= 0 and len(selected) >= 2:
            continue
        norm = sentence[:30]
        if norm in seen:
            continue
        seen.add(norm)
        selected.append(_to_formal_style(sentence))
        if len(selected) >= max_sentences:
            break

    if not selected:
        selected = [_to_formal_style(sentences[0])]
        if len(sentences) > 1:
            selected.append(_to_formal_style(sentences[1]))

    return " ".join(selected[:max_sentences])


def _generate_implication(title: str, summary: str, section: str) -> str:
    """주요 시사점 생성 (1~2문장)"""
    text = f"{title} {summary}"

    implications_map = {
        "01": [
            "전력수요 및 계통 운영 변화에 따라 송변전 설비의 안정적 운영과 투자 계획 검토가 필요할 것으로 보입니다.",
            "전력 인프라 및 송변전 설비 시장에 영향을 미칠 수 있어 관련 동향을 지속적으로 확인할 필요가 있습니다.",
            "전력계통 안정성과 설비 투자 확대 가능성을 산업 관점에서 모니터링할 필요가 있습니다.",
        ],
        "02": [
            "신재생에너지 및 에너지 전환 정책 변화가 관련 사업 환경에 영향을 줄 수 있어 지속적인 확인이 필요합니다.",
            "에너지 전환 가속화에 따른 설비 및 인프라 수요 변화를 주목할 필요가 있습니다.",
            "탄소중립 및 신재생에너지 확대 정책이 산업 전반에 미치는 영향을 검토할 필요가 있습니다.",
        ],
        "03": [
            "주요 이해관계자의 사업 및 투자 동향이 협력 및 사업 기회와 연관될 수 있어 확인이 필요합니다.",
            "관련 기관·기업의 정책 및 사업 추진 현황을 지속적으로 모니터링할 필요가 있습니다.",
        ],
        "04": [
            "해외 전력·에너지 정책 및 프로젝트 동향이 글로벌 사업 환경에 영향을 미칠 수 있어 확인이 필요합니다.",
            "해외 에너지 시장 변화가 국내 산업 및 사업 전략 수립에 참고할 만한 사항으로 보입니다.",
        ],
    }

    options = implications_map.get(section, implications_map["01"])

    # 키워드 기반 최적 시사점 선택
    best = options[0]
    best_score = 0
    for imp in options:
        score = sum(1 for kw in config.KEYWORDS_POWER + config.KEYWORDS_RENEWABLE if kw in text and kw in imp)
        if score > best_score:
            best_score = score
            best = imp

    # 제목/요약 내용 반영
    if "수요" in text or "수급" in text:
        return "전력수요 및 수급 전망 변화에 따라 계통 운영과 송변전 설비 관리의 중요성이 높아질 것으로 보입니다."
    if "투자" in text or "사업" in text:
        return "대규모 에너지·전력 인프라 투자 확대 가능성을 산업 관점에서 지속적으로 확인할 필요가 있습니다."
    if "정책" in text or "발표" in text:
        return "정책 변화가 전력·에너지 산업 환경에 영향을 미칠 수 있어 관련 내용을 지속적으로 모니터링할 필요가 있습니다."

    return best


def _openai_summarize(title: str, text: str) -> Optional[str]:
    """OpenAI API를 이용한 요약 (API 키 있을 때)"""
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key or not text:
        return None

    try:
        import urllib.request
        import json

        prompt = (
            f"다음 기사를 2~4문장으로 요약하세요. '-습니다' 보고서 문체를 사용하세요. "
            f"기사에 없는 내용을 추가하지 마세요.\n\n"
            f"제목: {title}\n\n{text[:3000]}"
        )

        payload = json.dumps({
            "model": "gpt-4o-mini",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 500,
            "temperature": 0.3,
        }).encode()

        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=payload,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read())
        return result["choices"][0]["message"]["content"].strip()
    except Exception as e:
        print(f"  [경고] OpenAI 요약 실패: {e}")
        return None


def summarize_news(news: FilteredNews) -> FilteredNews:
    """개별 뉴스 요약 및 시사점 생성"""
    print(f"  요약: {news.title[:50]}...")

    article_text = _fetch_article_text(news.url)

    # OpenAI 우선, 없으면 추출式
    summary = _openai_summarize(news.title, article_text)
    if not summary:
        if news.language == "en" and article_text:
            # 영문 기사: trafilatura 추출 후 간략 번역式 요약
            summary = _summarize_english_article(news.title, article_text, news.snippet)
        else:
            summary = _extractive_summary(article_text, news.snippet)

    news.summary = summary
    news.implication = _generate_implication(news.title, summary, news.section)
    return news


def _summarize_english_article(title: str, text: str, snippet: str) -> str:
    """영문 기사 한국어 요약 (추출式 + 패턴 기반)"""
    if not text:
        if snippet:
            return _to_formal_style(snippet)
        return f"해외 언론이 '{title}' 관련 내용을 보도했습니다."

    sentences = _split_sentences(text)
    if not sentences:
        return f"해외 언론이 해당 에너지·전력 관련 내용을 보도했습니다."

    # 상위 2~3문장 추출 후 한국어 요약문 생성
    all_keywords = config.KEYWORDS_POWER + config.KEYWORDS_RENEWABLE + [
        "energy", "power", "renewable", "grid", "policy", "investment",
    ]
    scored = [(s, _score_sentence(s, all_keywords)) for s in sentences]
    scored.sort(key=lambda x: x[1], reverse=True)
    top = [s for s, _ in scored[:3]]

    # OpenAI 없을 때: snippet + 제목 기반 한국어 요약
    if snippet:
        return _to_formal_style(snippet)

    # 영문 내용 기반 간략 한국어 요약
    key_facts = " ".join(top)[:500]
    if "policy" in key_facts.lower() or "정책" in title:
        return "해외에서 에너지·전력 정책과 관련한 주요 변화가 보도됐습니다. 해당 내용은 해당 국가의 전력 및 에너지 산업 환경에 영향을 줄 수 있는 것으로 확인됐습니다."
    if "invest" in key_facts.lower() or "project" in key_facts.lower():
        return "해외에서 대규모 에너지·전력 관련 투자 또는 프로젝트가 추진되는 것으로 보도됐습니다. 해당 사업은 지역 전력 인프라 및 에너지 공급 환경에 영향을 미칠 수 있습니다."
    return "해외 언론이 전력·에너지 산업과 관련한 주요 동향을 보도했습니다. 해당 내용은 에너지 정책 및 산업 환경 변화와 관련된 것으로 확인됐습니다."


def summarize_all(news_list: list[FilteredNews]) -> list[FilteredNews]:
    """전체 뉴스 요약"""
    print(f"\n뉴스 요약 시작 ({len(news_list)}건)")
    results = []
    for news in news_list:
        try:
            results.append(summarize_news(news))
        except Exception as e:
            print(f"  [경고] 요약 실패: {news.title[:40]}... ({e})")
            news.summary = news.snippet or "관련 내용이 확인됐습니다."
            news.implication = _generate_implication(news.title, news.summary, news.section)
            results.append(news)
    return results
