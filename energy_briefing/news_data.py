"""Daily news data – no duplicate URLs across sections."""

BRIEFING_DATE = "2026-08-11"
WEEKDAY = "화요일"

# 전력·송변전 (unique URLs only)
POWER_NEWS = [
    {
        "제목": "이번주 전력수요 최대 96.7GW 예상…\"안정적 수급 전망\"",
        "핵심내용": (
            "전력거래소는 8월 2주차(10~14일) 전력수요가 92.9~96.7GW에 달할 것으로 전망했다. "
            "예비력 10.3~14.4GW(예비율 10.7~15.5%)로 수급은 안정적일 것으로 보인다."
        ),
        "출처": "연합뉴스",
        "링크": "https://www.yna.co.kr/view/AKR20260810113800003",
    },
    {
        "제목": "한전 이사회 \"전기요금 인상, 유가·환율보다 에너지 전환으로 설득해야\"",
        "핵심내용": (
            "한전 12차 이사회는 전기요금 인상 필요성을 경제지표보다 에너지 대전환 투자·"
            "전력 서비스 품질 유지 관점에서 설명해야 한다는 의견이 제시됐다."
        ),
        "출처": "스트레이트뉴스",
        "링크": "https://www.straightnews.co.kr/news/articleView.html?idxno=308632",
    },
]

# 신재생에너지·에너지 전환
RENEWABLE_NEWS: list[dict] = []

# 주요 이해관계자 (URLs not used in POWER_NEWS)
STAKEHOLDER_NEWS = [
    {
        "이해관계자": "한국 정부",
        "제목": "靑, 8/10 제2차 메가프로젝트 민관합동 점검회의 개최",
        "핵심내용": (
            "정부는 삼성전자·SK하이닉스 등과 호남·충청·영남 메가프로젝트의 "
            "전력·용수 지원 및 규제 완화 법안을 점검한다."
        ),
        "출처": "매일경제",
        "링크": "https://www.mk.co.kr/news/it/12117972",
    },
]

# 해외 주요 동향 (Korean titles, unique URLs)
OVERSEAS_NEWS = [
    {
        "국가": "미국",
        "제목": "트럼프 행정부, RWE에 12억달러 지급해 해상풍력 프로젝트 중단",
        "핵심내용": (
            "RWE가 뉴욕·캘리포니아·루이지애나 해상풍력 임대권을 포기하고 "
            "12억달러 보상을 받기로 합의했다. 연방 정부의 임대권 환수 비용은 올해 약 40억달러다."
        ),
        "출처": "BBC",
        "링크": "https://www.bbc.com/news/articles/c1e1vg0gjl5o",
    },
    {
        "국가": "헝가리",
        "제목": "다누브 수위 상승…Paks 원전 2번째 터빈 재가동 시작",
        "핵심내용": (
            "8월 10일 다누브 수위가 상승하면서 Paks 원전의 두 번째 터빈 재가동을 시작했다. "
            "가뭄으로 출력이 10% 수준까지 줄었던 전력 위기가 완화되고 있다."
        ),
        "출처": "Reuters",
        "링크": "https://kelo.com/2026/08/10/hungary-switching-one-paks-turbine-back-on-as-danube-level-rises/",
    },
    {
        "국가": "에티오피아",
        "제목": "전력 연결 분할납부 이자 최대 9% 면제…가구 접속 확대",
        "핵심내용": (
            "에티오피아 전력공사(EEU)가 신규 전력 연결 분할납부 시 "
            "최대 9% 이자를 면제해 가구 전력 접속을 확대한다."
        ),
        "출처": "Birr Metrics",
        "링크": "https://birrmetrics.com/eeu-drops-up-to-9-interest-on-credit-based-power-connections/",
    },
    {
        "국가": "미얀마",
        "제목": "미·태, 전력·에너지 협력 MOU 체결 논의",
        "핵심내용": (
            "8월 6일 미얀마·태국 에너지장관이 전력·에너지 협력 MOU 체결과 "
            "송배전망 확대·천연가스 투자 확대 방안을 논의했다."
        ),
        "출처": "Eleven Media Group",
        "링크": "https://elevenmyanmar.com/news/myanmar-thailand-discuss-signing-of-memorandum-of-understanding-mou-on-cooperation-in?language=en",
    },
]
