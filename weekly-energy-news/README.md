# WEEKLY ENERGY NEWS

영인에너지솔루션 사내 공지용 **주간 전력·에너지 산업동향** PDF 생성 도구입니다.

## 주차 기준

- 수집 기간: 월요일 ~ 일요일
- 1주차: 해당 월 1일이 포함된 주
- 표기: `YYYY년 M월 N주차` / `YYYY.MM.DD ~ YYYY.MM.DD`

예시 (작성일 2026-08-11):

- **2026년 8월 3주차**
- **2026.08.10 ~ 2026.08.16**

## 생성 방법

```bash
pip install weasyprint
python3 weekly-energy-news/generate_weekly_pdf.py
```

출력 파일:

- `weekly-energy-news/output/WEEKLY_ENERGY_NEWS_2026년_8월_3주차.pdf`

## 디자인 규칙 요약

- A4 세로, 로고 미사용
- 글꼴: KoPubWorld돋움체 (Bold / Medium·Regular)
- 섹션: 전력·송변전 / 신재생에너지·에너지 전환 / 주요 이해관계자 동향 / 해외 주요 동향
- 각 뉴스: 제목 → 요약 → 주요 내용 → 시사점 → 출처 → 원문 링크
