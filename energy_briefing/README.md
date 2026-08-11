# 영인에너지솔루션 데일리 에너지 뉴스 브리핑

## 생성 방법

```bash
cd energy_briefing
pip install -r requirements.txt
python generate_pdf.py
```

## 출력 파일

- `Youngin_Daily_Energy_News_YYYYMMDD.pdf`

## 뉴스 데이터 수정

`news_data.py`에서 섹션별 뉴스를 수정합니다.

- 동일 URL은 PDF 전체에서 1회만 사용
- 해외 뉴스 제목은 한국어로 작성
- 「오늘의 주요 뉴스」 섹션 없음

## 디자인 규격

- A4 세로, KoPubWorld돋움체
- 첫 페이지 우측 상단 로고 (1회만)
- 좌측: DAILY ENERGY NEWS + 날짜

## 공식 로고 교체

`assets/youngin_logo.png`에 「영인국문로고.png」를 덮어쓰면 PDF에 반영됩니다.
