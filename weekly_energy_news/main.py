#!/usr/bin/env python3
"""
영인에너지솔루션 주간 에너지 뉴스 자동 생성
main.py 실행 한 번으로 크롤링 → 필터링 → 요약 → PDF 생성까지 완료됩니다.

사용법:
    python main.py

설정 변경:
    config.py 상단의 REPORT_YEAR, REPORT_MONTH, REPORT_WEEK,
    START_DATE, END_DATE 값을 수정하세요.
"""

import os
import sys
from datetime import datetime

# 프로젝트 루트를 path에 추가
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
from news_crawler import crawl_all
from news_filter import deduplicate, filter_and_categorize, select_representative
from news_summarizer import summarize_all
from pdf_generator import generate_pdf, get_output_filename, register_fonts


def validate_config() -> None:
    """설정값 유효성 검사"""
    try:
        start = datetime.strptime(config.START_DATE, "%Y-%m-%d")
        end = datetime.strptime(config.END_DATE, "%Y-%m-%d")
    except ValueError as e:
        print(f"오류: 날짜 형식이 올바르지 않습니다. (YYYY-MM-DD) - {e}")
        sys.exit(1)

    if start > end:
        print("오류: START_DATE가 END_DATE보다 늦습니다.")
        sys.exit(1)


def print_completion(start_date: str, end_date: str, news_count: int, pdf_path: str) -> None:
    """실행 완료 안내"""
    start_fmt = start_date.replace("-", ".")
    end_fmt = end_date.replace("-", ".")

    print("\n" + "=" * 40)
    print("영인에너지솔루션 주간 에너지 뉴스 생성 완료")
    print("=" * 40)
    print(f"\n수집 기간:")
    print(f"{start_fmt} ~ {end_fmt}")
    print(f"\n선정 뉴스:")
    print(f"총 {news_count}건")
    print(f"\nPDF 파일:")
    print(pdf_path)
    print(f"\nPDF 생성이 완료되었습니다.")
    print("=" * 40)


def main() -> None:
    print("=" * 40)
    print("영인에너지솔루션 주간 에너지 뉴스 생성 시작")
    print("=" * 40)

    validate_config()

    # 폰트 사전 확인 (PDF 생성 전)
    print("\n[폰트 확인]")
    register_fonts()
    print("  KoPubWorld돋움체 확인 완료")

    # ① 뉴스 크롤링
    print("\n[1/5] 뉴스 크롤링")
    raw_news = crawl_all(config.START_DATE, config.END_DATE)

    if not raw_news:
        print("\n[경고] 수집된 뉴스가 없습니다. PDF는 빈 템플릿으로 생성됩니다.")

    # ② 중복 제거
    print("\n[2/5] 중복 제거")
    unique_news = deduplicate(raw_news)

    # ③ 필터링 및 분류
    print("\n[3/5] 뉴스 선별 및 분류")
    filtered_news = filter_and_categorize(unique_news)
    final_news = select_representative(filtered_news)

    # ④ 요약
    print("\n[4/5] 뉴스 요약")
    summarized_news = summarize_all(final_news)

    # ⑤ PDF 생성
    print("\n[5/5] PDF 생성")
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    filename = get_output_filename(config.REPORT_YEAR, config.REPORT_MONTH, config.REPORT_WEEK)
    pdf_path = os.path.join(config.OUTPUT_DIR, filename)

    try:
        generate_pdf(
            news_list=summarized_news,
            year=config.REPORT_YEAR,
            month=config.REPORT_MONTH,
            week=config.REPORT_WEEK,
            start_date=config.START_DATE,
            end_date=config.END_DATE,
            output_path=pdf_path,
        )
    except SystemExit:
        raise
    except Exception as e:
        print(f"\n오류: PDF 생성 실패 - {e}")
        sys.exit(1)

    print_completion(config.START_DATE, config.END_DATE, len(summarized_news), pdf_path)


if __name__ == "__main__":
    main()
