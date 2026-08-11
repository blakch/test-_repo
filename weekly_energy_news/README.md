# 영인에너지솔루션 주간 에너지 뉴스 자동 생성

매주 전력·에너지 산업 뉴스를 자동으로 수집·정리하여 PDF 보고서를 생성하는 Python 자동화 도구입니다.

## 사용 방법

### 1. 의존성 설치

```bash
cd weekly_energy_news
pip install -r requirements.txt
```

### 2. KoPubWorld돋움체 준비

PDF 생성에 **KoPubWorld돋움체**가 필수입니다.

- `fonts/` 폴더에 포함된 woff2 파일을 사용하거나
- [한국출판인회의](https://www.kopus.org/biz-electronic-font2/)에서 다운로드하여 시스템에 설치

폰트가 없으면 프로그램이 중단되며 설치 안내를 출력합니다.

### 3. 날짜 설정

`config.py` 상단의 값을 수정합니다.

```python
REPORT_YEAR = 2026
REPORT_MONTH = 8
REPORT_WEEK = 2

START_DATE = "2026-08-10"
END_DATE = "2026-08-14"
```

### 4. 실행

```bash
python3 main.py
```

실행 한 번으로 다음 과정이 자동 완료됩니다.

1. 뉴스 크롤링 (Google News, Naver, RSS, 정부·공공기관)
2. 중복 제거 및 관련성 필터링
3. 섹션별 분류 (전력·송변전 / 신재생에너지 / 이해관계자 / 해외)
4. 기사 요약 및 시사점 생성
5. PDF 생성 → `./output/` 저장

## 출력 파일

```
./output/2026년 8월 2주차_주간 에너지 뉴스.pdf
```

## 프로젝트 구조

```
weekly_energy_news/
├── main.py              # 메인 실행 파일
├── config.py            # 설정값 (날짜, 키워드, 색상 등)
├── news_crawler.py      # 뉴스 크롤링
├── news_filter.py       # 필터링·분류·중복 제거
├── news_summarizer.py   # 기사 요약·시사점 생성
├── pdf_generator.py     # PDF 생성
├── fonts/               # KoPubWorld돋움체
├── data/                # 이전 주간 뉴스 중복 방지 기록
├── output/              # 생성된 PDF
└── requirements.txt
```

## PDF 구성

| 섹션 | 내용 |
|------|------|
| 01 전력·송변전 | 전력망, 송변전, 전력수급 등 |
| 02 신재생에너지·에너지 전환 | 태양광, 풍력, ESS, 탄소중립 등 |
| 03 주요 이해관계자 동향 | 한전, KHNP, 삼성, SK하이닉스 등 |
| 04 해외 주요 동향 | 미국, 미얀마, 에티오피아, 헝가리 |

## 선택 기능

환경변수 `OPENAI_API_KEY`를 설정하면 OpenAI API를 이용한 고품질 요약을 사용합니다.
설정하지 않으면 추출式 요약으로 동작합니다.

## 오류 처리

- 개별 뉴스 소스 실패 시 다른 소스 수집을 계속합니다.
- KoPubWorld돋움체 미설치 시 PDF 생성을 중단하고 안내합니다.
- 다른 폰트로 자동 대체하지 않습니다.
