# -*- coding: utf-8 -*-
"""정적 사이트 빌드 스크립트.
결과물(HTML/CSS/JS)은 빌드 도구 없이 그대로 열리고 GitHub Pages에서 동작한다.
"""
import datetime
import html
import json
import os
import re
from content_affiliates import (
    AFFILIATES, CATEGORY_LABEL, CAPITAL_LABEL, ENGLISH_LABEL, DIFFICULTY_LABEL, EARN_LABEL,
)
from content_playbooks import PLAYBOOKS
from content_enhance import GLANCE_FILTERS
from content_guides import GUIDES
from content_journey import JOURNEY
from content_affiliate_links import AFF_LINKS
from content_easy import EASY_START, EASY_ORDER, EASY_PB, WIZ_STEPS
from content_updates import (
    UPDATES, UPDATES_META, DEADLINES, CHECK_TABLE_HEAD, CHECK_TABLE, NEXT_CANDIDATE,
    PAST_ISSUES,
)

for _a in AFFILIATES:
    assert _a["id"] in AFF_LINKS, "제휴 바로가기 누락: %s" % _a["id"]
for _p in PLAYBOOKS:
    assert _p["id"] in JOURNEY, "여정 누락: %s" % _p["id"]
for _p in PLAYBOOKS:
    assert _p["id"] in EASY_PB, "쉬운 말 데이터 누락: %s" % _p["id"]
for _id, _e in EASY_PB.items():
    for _n in _e.get("next", []):
        assert _n in EASY_PB, "다음 추천 누락: %s -> %s" % (_id, _n)
assert set(EASY_ORDER) == set(EASY_PB.keys()), "EASY_ORDER 누락"
for _s in EASY_START:
    assert _s["pb"] in EASY_PB, "첫 화면 추천 누락: %s" % _s["pb"]

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE_URL = "https://njob.living1004.com"
BRAND = "부업 연구소"
BRAND_EN = "온라인 부업 정보 아카이브"
VERIFIED = "2026-12-28"
LASTMOD = datetime.date.today().isoformat()  # sitemap.xml lastmod — 빌드(배포) 날짜
REPO_URL = "https://github.com/jongcheon2861-hub/njob-intelligence-lab"
OG_IMAGE = SITE_URL + "/assets/img/og-cover.png"

# ── 수익화 유형(그룹) · 아이콘 ──
GROUP_LABEL = {
    "platform": "플랫폼 수익화",
    "affiliate": "제휴/CPA",
    "digital": "디지털 상품",
    "finance": "금융/보험",
    "ai": "AI/자동화",
    "service": "실무·사업",
}
GROUP_ORDER = ["platform", "affiliate", "digital", "finance", "ai", "service"]

ICONS = {
    "domestic": '<path d="M5.5 8h13l-1.1 11.5H6.6L5.5 8Z"/><path d="M9 8V6.2a3 3 0 0 1 6 0V8"/>',
    "travel": '<path d="M3 13.5 21 5l-4.2 15-4-5.6-5.4 2.6.8-4.8L3 13.5Z"/>',
    "global": '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.6 2.4 4 5.3 4 8.5s-1.4 6.1-4 8.5c-2.6-2.4-4-5.3-4-8.5s1.4-6.1 4-8.5Z"/>',
    "ads": '<path d="M4 10v4h3l5 4V6l-5 4H4Z"/><path d="M16 9a4.5 4.5 0 0 1 0 6M18.5 6.5a8 8 0 0 1 0 11"/>',
    "creator": '<path d="M4 20h4L19.5 8.5a2.1 2.1 0 0 0-3-3L5 17v3Z"/><path d="M14.5 7.5l3 3"/>',
    "finance": '<path d="M12 3.5 19 6v5.5c0 4.3-2.8 7.5-7 9-4.2-1.5-7-4.7-7-9V6l7-2.5Z"/><path d="m9 12 2.2 2.2L15.2 10"/>',
    "platform": '<rect x="3" y="5" width="18" height="13" rx="2.5"/><path d="m10 9 4.5 2.5L10 14V9Z"/><path d="M8 21h8"/>',
    "affiliate": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1.2 1.2"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1.2-1.2"/>',
    "digital": '<path d="M12 3.5 20 8v8l-8 4.5L4 16V8l8-4.5Z"/><path d="m4 8 8 4.5L20 8M12 12.5v8"/>',
    "ai": '<rect x="6" y="6" width="12" height="12" rx="2.5"/><path d="M9.5 3v3M14.5 3v3M9.5 18v3M14.5 18v3M3 9.5h3M3 14.5h3M18 9.5h3M18 14.5h3"/><path d="m10.5 13.5 1.5-3 1.5 3"/>',
    "service": '<rect x="3" y="7" width="18" height="13" rx="2.5"/><path d="M8.5 7V5.5a1.5 1.5 0 0 1 1.5-1.5h4a1.5 1.5 0 0 1 1.5 1.5V7"/><path d="M3 12h18M10 12v2h4v-2"/>',
}


def icon_svg(key):
    body = ICONS.get(key, ICONS["platform"])
    return ('<span class="ic ic-%s" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">%s</svg></span>') % (key, body)


def diff_bucket(d):
    if "어려움" in d and "쉬움" not in d:
        return "hard"
    if "쉬움" in d:
        return "easy"
    return "normal"


def esc(s):
    return html.escape(str(s), quote=True)


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", str(s))


# ─────────────────────────── 쉬운 말 바꾸기(초등학생·어르신용) ───────────────────────────
# 화면에 보이는 글자(텍스트 노드)만 바꾼다. 주소·클래스 이름·스크립트는 건드리지 않는다.
_KOREAN_WORDS = [
    ("PromptBase", "프롬프트베이스"),
    ("아마존 KDP", "아마존 책 출판"),
    ("N-JOB INTELLIGENCE LAB", "온라인 부업 정보 아카이브"),
    ("VERIFIED SIDE-INCOME & AFFILIATE INTELLIGENCE", "확인된 부업·제휴 수익 정보"),
    ("PIPELINE BUILDER · 단계별 성장 로드맵", "시작 순서 안내"),
    ("PIPELINE BUILDER · 4단계 로드맵", "시작 순서 안내"),
    ("GLANCE BOARD · 한눈에 보기", "한눈에 보기"),
    ("NEXT STEP · 다음 추천 단계", "다음에 볼 것"),
    ("NEXT STEP · 저장 제안", "저장 안내"),
    ("EXECUTION FLOW · 가입에서 입금까지", "시작 준비 3단계"),
    ("START HERE · 3초 루트", "방법 고르기"),
    ("AFFILIATE DATABASE", "제휴 채널 안내"),
    ("DEEP GUIDES", "도움말"),
    ("METHODOLOGY", "확인 방법"),
    ("EDITOR'S PICKS", "최근 확인한 채널"),
    ("CALCULATOR", "수익 계산기"),
    ("PLAYBOOKS", "부업 방법"),
    ("PIPELINE BUILDER", "시작 순서 안내"),
    ("PAGE NOT FOUND", "페이지를 찾을 수 없어요"),
    ("GLANCE BOARD", "한눈에 보기"),
    ("NEXT STEP", "다음 할 일"),
    ("VERIFIED", "확인함"),
    ("YouTube Studio", "유튜브 내 화면"),
    ("Google AdSense", "구글 광고"),
    ("STEP1", "1단계"),
    ("STAGE ", "코스 "),
    ("Stage ", "코스 "),
    ("STEP ", "단계 "),
    ("W-8BEN", "외국 수익 세금 서류"),
    ("LocalStorage", "이 기기 저장소"),
    ("localStorage", "이 기기 저장소"),
    ("프롬프트", "AI에게 시킬 말"),
    ("플레이북", "안내서"),
    ("파이프라인 빌더", "순서대로 따라하기"),
    ("내 파이프라인에 추가", "내 진행판에 담기"),
    ("내 파이프라인에 담김", "내 진행판에 담김"),
    ("내 파이프라인", "내 진행판"),
    ("파이프라인", "순서"),
    ("리커링", "매달 반복 수익"),
    ("어필리에이트", "제휴 수익"),
    ("제휴(어필리에이트)", "제휴 수익"),
    ("매트릭스", "지도"),
    ("병목", "힘든 점"),
    ("인텔리전스", "연구소"),
    ("퍼널", "이어지는 길"),
    ("리드젠", "손님 모으기"),
    ("콜드메일", "홍보 메일"),
    ("노코드", "코딩 없이"),
    ("에셋", "소재"),
    ("플리핑", "사서 팔기"),
    ("이커머스", "온라인 쇼핑"),
    ("커머스", "온라인 쇼핑"),
    ("대시보드", "내 화면"),
    ("랜딩페이지", "안내 페이지"),
    ("업셀", "추가 판매"),
    ("리테이너", "매달 받는 돈"),
    ("쿠키·인정 기간", "링크 유지 기간"),
    ("쿠키 기간", "링크 유지 기간"),
    ("쿠키", "링크 유지 기간"),
    ("트래픽", "방문자"),
    ("객단가", "한 번에 사는 금액"),
    ("전환율", "구매로 이어지는 비율"),
    ("롱테일 니치", "틈새 분야"),
    ("롱테일", "틈새"),
    ("니치", "틈새 분야"),
    (" vs ", " 대 "),
]

_LATIN_WORDS = {
    "RPM": "페이지 1천 번당 수익", "CPC": "클릭 1번당 수익",
    "CPA": "가입·구매 1건당 수익", "CPM": "광고 1천 번당 수익",
    "CTR": "클릭률", "CVR": "구매 비율", "CPS": "판매 1건당 수익",
    "CPE": "체험 1건당 수익", "BEP": "본전 찾는 지점", "API": "프로그램 연결",
    "SaaS": "구독형 앱", "B2B": "기업 대상", "BGM": "배경음악",
    "DM": "쪽지", "SNS": "소셜미디어", "SEO": "검색 잘 되게 하기",
    "ROI": "들인 돈 대비 수익", "MVP": "첫 시제품", "PV": "페이지 조회수",
    "YPP": "유튜브 수익 조건", "BSR": "아마존 판매 순위", "KDP": "아마존 책 출판",
    "OTA": "여행 예약 사이트", "VAT": "부가세", "MoR": "대신 신고해 주는 판매처",
    "PG": "결제 대행사", "TIN": "세금 번호", "ACH": "미국 계좌이체",
    "IBAN": "유럽 계좌번호", "SWIFT": "국제 송금 코드", "Routing": "은행 코드",
    "Account": "계좌번호", "Tax": "세금", "Form": "서식", "number": "번호",
    "settings": "설정", "Bank": "은행", "name": "이름", "USD": "달러",
    "KRW": "원", "EUR": "유로", "JPY": "엔", "DB": "목록", "PC": "컴퓨터",
    "FAQ": "자주 묻는 질문", "AD": "광고", "MP4": "영상 파일", "GIF": "움짤",
    "ID": "아이디", "PIN": "비밀번호", "JSON": "기록 파일", "vs": "대",
    "YouTube": "유튜브", "Google": "구글", "Amazon": "아마존",
    "Instagram": "인스타그램", "Threads": "스레드", "PayPal": "페이팔",
    "Payoneer": "페이오니어", "AdSense": "애드센스", "Canva": "캔바",
    "Notion": "노션", "Playbook": "안내서", "playbook": "안내서",
    "Pipeline": "따라하기", "pipeline": "따라하기", "Affiliate": "제휴 수익",
    "affiliate": "제휴 수익", "Dashboard": "내 화면", "dashboard": "내 화면",
    "Prompt": "AI에게 시킬 말", "prompt": "AI에게 시킬 말",
    "EBITDA": "세금·이자 떼기 전 이익", "VOD": "다시 보기 영상", "ACX": "오디오북 판매처",
    "GPTs": "AI 챗봇 앱", "GPT": "AI 챗봇 앱", "IRS": "미국 국세청",
    "W-8/W-9": "외국 수익 세금 서류", "W-9": "미국 세금 서류", "W-8": "외국 수익 세금 서류",
    "BEN-E": "외국 수익 세금 서류", "C-Rank": "블로그 신뢰 점수", "D.I.A.+": "검색 품질 점수",
    "D.I.A.": "검색 품질 점수", "CTA": "눌러 달라는 버튼", "LLM": "AI 모델",
    "CPCR": "카드 클릭당 수익", "CPV": "영상 1회 시청당 수익", "CPI": "앱 설치 1건당 수익",
    "CPC": "클릭 1번당 수익", "EPC": "클릭 1번당 기대 수익", "CP": "기획사",
    "CS": "고객 응대", "IG": "인스타그램", "FB": "페이스북", "MG": "최소 보장 금액",
    "CRM": "고객 관리 프로그램", "TT": "해외 송금", "HKD": "홍콩 달러", "MB": "메가바이트",
    "HD": "고화질", "KB": "킬로바이트", "KC": "안전 인증", "UTC": "세계 시간",
    "PLR": "재판매 권리", "PPC": "유료 검색 광고", "SFX": "효과음", "SKU": "상품 번호",
    "ARR": "1년 반복 매출", "B2C": "개인 대상", "MRR": "한 달 반복 매출",
    "CAC": "고객 모으는 비용", "GST": "해외 판매세", "BPM": "빠르기",
    "USDC": "달러 코인", "DIY": "직접 만들기", "BIC": "은행 국제 코드",
    "BV-T": "세금 뺀 금액", "OO": "정해진 말", "A/B": "두 가지 비교", "UI": "화면",
    "IP": "인터넷 주소", "TP": "추적 프로그램", "PDF": "문서 파일", "EPUB": "전자책 파일",
    "DOCX": "워드 문서", "HWP": "한글 문서", "PPT": "발표 문서", "CSV": "표 파일",
    "PNG": "그림 파일", "WEBP": "움직이는 그림 파일", "MP3": "음악 파일", "WAV": "소리 파일",
    "SRT": "자막 파일", "URL": "인터넷 주소", "HTML": "웹 문서",
}
import re as _re
_LATIN_RE = _re.compile(r"(?<![A-Za-z0-9])(?:" + "|".join(
    _re.escape(k) for k in sorted(_LATIN_WORDS, key=len, reverse=True)
) + r")(?![A-Za-z0-9])")


def humanize_text(s):
    s = str(s)
    for a, b in _KOREAN_WORDS:
        if a in s:
            s = s.replace(a, b)
    chunks = re.split(r"(\s+)", s)
    out = []
    for ch in chunks:
        if not ch or ch.isspace() or "://" in ch:
            out.append(ch)
        else:
            out.append(_LATIN_RE.sub(lambda m: _LATIN_WORDS.get(m.group(0), m.group(0)), ch))
    return "".join(out)


def humanize_html(html_text):
    """화면에 보이는 글자만 쉬운 한국어로 바꾼다(태그·스크립트·스타일은 그대로)."""
    parts = re.split(r"(<[^>]*>)", html_text)
    out, skip = [], 0
    for part in parts:
        if part.startswith("<"):
            low = part.lower()
            if low.startswith("<script") or low.startswith("<style") or low.startswith("<svg"):
                skip += 1
            elif low.startswith("</script") or low.startswith("</style") or low.startswith("</svg"):
                skip = max(0, skip - 1)
            out.append(part)
        else:
            out.append(part if skip else humanize_text(part))
    return "".join(out)


# ─────────────────────────── PIPELINE BUILDER (단계별 성장 트랙) ───────────────────────────
PIPELINE_TRACKS = [
    {
        "key": "stage1", "stage": 1, "short": "빠른 첫 수익",
        "sub": "기반 · 빠른 첫 수익",
        "title": "1호 파이프라인 · 무자본 빠른 첫 수익",
        "desc": "1~2주 안에 첫 현금 흐름을 만드는 단계입니다. 고단가 좌담회·리뷰·AI 제작 외주처럼 자본 0원으로 시작하는 실행형 파이프라인을 먼저 하나 채웁니다.",
        "primary": "ai-creative-outsourcing",
        "picks": [
            ("ai-creative-outsourcing", "주력", "샘플 3개로 1~3주 내 첫 의뢰·현금화"),
            ("research-panel", "보조", "패널 가입 즉시 좌담회 3~20만 원(가정)"),
            ("replyalba-cpa", "보조", "승인 1건 6천~4만 원대 · 2일~2주 정산"),
        ],
    },
    {
        "key": "stage2", "stage": 2, "short": "트래픽 자산",
        "sub": "트래픽 자산",
        "title": "2호 파이프라인 · 검색/SNS 트래픽 자산",
        "desc": "검색(티스토리·워드프레스·애드센스)과 SNS(스레드·쇼츠)에 콘텐츠를 쌓아 방문자가 반복해서 찾아오는 자산을 만듭니다. 첫 수익 파이프라인이 돌아가는 동안 같이 키웁니다.",
        "primary": "adsense-media",
        "picks": [
            ("adsense-media", "주력", "검색 미디어 + 애드센스 · RPM 5,000원 가정"),
            ("threads-funnel", "보조", "도달 10만 회 → 블로그·링크 유입 퍼널"),
            ("youtube-shorts-longform", "보조", "쇼츠·롱폼으로 유튜브 YPP 수익화"),
        ],
    },
    {
        "key": "stage3", "stage": 3, "short": "디지털 자동 판매",
        "sub": "디지털 · 자동 판매",
        "title": "3호 파이프라인 · 잠자는 동안 팔리는 디지털 자산",
        "desc": "아마존 KDP·미리캔버스·크몽 전자책·AI 프롬프트/BGM처럼 한 번 만들어 두면 반복 판매되는 디지털 상품을 쌓습니다. 트래픽 자산이 있으면 판매 속도가 붙습니다.",
        "primary": "kdp-niche",
        "picks": [
            ("kdp-niche", "주력", "아마존 KDP 틈새 출판 · 첫 판매 2~6주"),
            ("minc-designhub", "보조", "단일 요소 판매 시 35% 로열티"),
            ("kmong-taling", "보조", "크몽·탈잉 전자책 & 자동화 대행"),
        ],
    },
    {
        "key": "stage4", "stage": 4, "short": "고단가·리커링",
        "sub": "고단가 · 리커링/AI 사업화",
        "title": "4호 파이프라인 · 고단가 제휴/리커링/자동화",
        "desc": "해외 SaaS 리커링 제휴, 메리츠파트너스, 노코드 AI 마이크로 SaaS처럼 단가와 반복 수익이 큰 파이프라인으로 확장합니다. 앞의 세 파이프라인이 만든 트래픽·신뢰를 레버리지합니다.",
        "primary": "ai-tools-recurring",
        "picks": [
            ("ai-tools-recurring", "주력", "AI 툴 리커링 제휴 · 유지 50명 시 월 약 40만 원(가정)"),
            ("meritz-partners", "보조", "수익자 첫 달 평균 150만 원(공식) · 개인차"),
            ("ai-micro-saas", "보조", "노코드 AI 마이크로 SaaS · $29 × 100명 가정"),
        ],
    },
]

PIPE_STEPS = [
    {"label": "후보 담기", "no": "①",
     "action": "이 플레이북이 내 조건(시간·자본·언어)에 맞는지 5분 점검하고, 첫 실행 날짜를 정하세요. 오늘 할 일 1개만 골라도 충분합니다.",
     "cta": "플레이북 개요 보기", "href": ""},
    {"label": "가입·계좌", "no": "②",
     "action": "플레이북 STEP 1의 가입 체크리스트를 끝내고, 정산 계좌(Payoneer·Wise·PayPal·W-8BEN 또는 국내 계좌)를 등록하세요.",
     "cta": "가입·계좌 세팅 가이드", "href": "guides.html#g-account-setup"},
    {"label": "첫 실행", "no": "③",
     "action": "STEP 2의 첫 실행 항목을 1개 이상 완료해 첫 결과물·첫 상품·첫 제안을 세상에 올리세요. 완벽함보다 첫 공개가 먼저입니다.",
     "cta": "플레이북 STEP 2 열기", "href": ""},
    {"label": "첫 수익", "no": "④",
     "action": "첫 결제·정산을 확인하고, 수익이 난 채널과 문구를 기록하세요. 아래 ‘현재 월 수익’에 금액을 입력하면 KPI에 합산됩니다.",
     "cta": "플레이북 STEP 3 열기", "href": ""},
    {"label": "루틴/자동화", "no": "⑤",
     "action": "매주 반복할 루틴과 자동화 도구를 정해 투입 시간을 줄이세요. 루틴이 자리 잡으면 다음 Stage 파이프라인을 채울 차례입니다.",
     "cta": "자동화 스택 가이드", "href": "guides.html#g-automation-stack"},
]

_PB_MAP = {_p["id"]: _p for _p in PLAYBOOKS}
for _t in PIPELINE_TRACKS:
    assert _t["primary"] in _PB_MAP, "파이프라인 주력 플레이북 누락: %s" % _t["primary"]
    for _pid, _role, _why in _t["picks"]:
        assert _pid in _PB_MAP, "파이프라인 추천 플레이북 누락: %s" % _pid

PLAYBOOK_TRACK = {}
for _t in PIPELINE_TRACKS:
    for _pid in [_t["primary"]] + [_x[0] for _x in _t["picks"]]:
        PLAYBOOK_TRACK.setdefault(_pid, _t["key"])


def cl_total(p):
    """플레이북 체크리스트(data-cl) 항목 총수 — STEP1~3 + 오늘 할 일."""
    j = JOURNEY[p["id"]]
    return (len(j["step1"]["items"]) + len(j["step2"]["items"]) + len(j["step3"]["items"])
            + len(p["today"]))


def pipe_toggle_html(pid, sm=False):
    """사이트 어디서든 내 진행판에 담는 토글 버튼."""
    p = _PB_MAP[pid]
    short_title = EASY_PB[pid]["name"]
    track = PLAYBOOK_TRACK.get(pid, "")
    cls = "pipe-toggle sm" if sm else "pipe-toggle"
    txt = "담기" if sm else "내 진행판에 담기"
    return (f'<button class="{cls}" type="button" data-pipe-toggle="{pid}" data-track="{track}" '
            f'data-title="{esc(short_title)}" aria-pressed="false" aria-label="내 진행판에 담기: {esc(short_title)}">'
            f'<span class="pt-ico" aria-hidden="true">+</span><span class="pt-txt">{txt}</span></button>')


NAV = [
    ("index", "index.html", "홈"),
    ("updates", "updates.html", "이번 주 소식"),
    ("playbooks", "playbooks.html", f"부업 방법 {len(PLAYBOOKS)}개"),
    ("affiliates", "affiliates.html", "제휴 채널"),
    ("calculator", "calculator.html", "수익 계산기"),
    ("pipeline", "pipeline.html", "시작 순서"),
    ("guides", "guides.html#g-ai-setup", "도움말"),
]


FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" rx="14" fill="#0c1f33"/>
<path d="M16 46V18h7l14 19V18h7v28h-7L23 27v19z" fill="#19c38a"/>
<circle cx="48" cy="44" r="5" fill="#ffc857"/>
</svg>"""


# ── AdSense 중앙 설정(assets/js/ads-config.js) ↔ ads.txt · <head> 동기화 ──
ADS_CONFIG_PATH = os.path.join(ROOT, "assets", "js", "ads-config.js")


def _read_ads_config_flags():
    """ads-config.js 의 client · autoAds.anchor 를 읽어 ads.txt/head 정적 태그에 반영한다."""
    try:
        with open(ADS_CONFIG_PATH, "r", encoding="utf-8") as f:
            src = f.read()
    except OSError:
        return "", True
    m = re.search(r'client\s*:\s*["\']([^"\']+)["\']', src)
    cid = (m.group(1) if m else "").strip().replace(" ", "")
    if re.fullmatch(r"pub-\d{16}", cid):
        cid = "ca-" + cid
    if not (re.fullmatch(r"ca-pub-\d{16}", cid) and not re.fullmatch(r"ca-pub-0{16}", cid)):
        cid = ""
    ma = re.search(r'anchor\s*:\s*(true|false)', src)
    anchor = (ma.group(1) == "true") if ma else True
    return cid, anchor


ADS_CLIENT, ADS_ANCHOR = _read_ads_config_flags()


def adsense_head_tag():
    """승인 후 ads-config.js에 pub ID를 넣으면 모든 페이지 <head>에 태그가 생성된다.

    - <meta name="google-adsense-account"> 는 모든 환경에 그대로 둔다(소유 확인용, 네트워크 요청 없음).
    - adsbygoogle.js 는 인라인 가드가 프로덕션 도메인에서만 동적으로 삽입한다.
      127.0.0.1 · localhost · 사설 IP · file: 같은 로컬·테스트 환경에서는 정적 태그조차
      실행되지 않아 애드센스에 로컬 조회수가 잡히지 않는다.
    """
    if not ADS_CLIENT:
        return ""
    src = f"https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADS_CLIENT}"
    overlays = 's.setAttribute("data-overlays","bottom");' if ADS_ANCHOR else ""
    guard = (
        '<script data-sih-adsense-guard="1">\n'
        '(function(){try{'
        'var l=window.location,p=String(l.protocol||"").toLowerCase(),h=String(l.hostname||"").toLowerCase();'
        'if(p==="file:"||!h)return;'
        'if(h.charAt(0)==="["&&h.charAt(h.length-1)==="]")h=h.slice(1,-1);'
        'if(h==="localhost"||/\\.localhost$/.test(h)||h==="127.0.0.1"||/^127\\./.test(h)||h==="0.0.0.0"||'
        'h==="::1"||h==="0:0:0:0:0:0:0:1"||/^10\\./.test(h)||/^192\\.168\\./.test(h)||'
        '/^172\\.(1[6-9]|2\\d|3[01])\\./.test(h)||/\\.local$/.test(h))return;'
        'var s=document.createElement("script");s.async=true;s.crossOrigin="anonymous";'
        's.src="__SIH_ADSENSE_SRC__";s.setAttribute("data-sih-adsense","1");__SIH_OVERLAYS__'
        '(document.head||document.documentElement).appendChild(s);'
        '}catch(e){}})();\n'
        '</script>'
    )
    guard = guard.replace("__SIH_ADSENSE_SRC__", src).replace("__SIH_OVERLAYS__", overlays)
    return (f'<meta name="google-adsense-account" content="{ADS_CLIENT}">\n' + guard)


def head(page_id, title, description, canonical_path, extra_jsonld="", extra_css="", robots="index, follow"):
    canonical = f"{SITE_URL}/{canonical_path}" if canonical_path else SITE_URL + "/"
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="robots" content="{robots}">
<meta name="naver-site-verification" content="97b84e2e3f8d99fa2ca21359fc3c1328c1a67f4a" />
<meta name="theme-color" content="#0c1f33">
<link rel="canonical" href="{canonical}">
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}">
<meta name="twitter:image" content="{OG_IMAGE}">
<meta property="og:image" content="{OG_IMAGE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(title)}">
<meta name="author" content="{BRAND}">
<link rel="stylesheet" href="assets/css/style.css">
<script src="assets/js/ads-config.js"></script>
{adsense_head_tag()}
{extra_css}
{extra_jsonld}
</head>
<body data-page="{page_id}">
<a class="skip" href="#main">본문으로 건너뛰기</a>
{header(page_id)}
<main id="main">
"""


def header(page_id):
    links = []
    for pid, href, label in NAV:
        cur = ' aria-current="page"' if pid == page_id else ""
        links.append(f'<a href="{href}"{cur}>{label}</a>')
    return f"""<header class="site-head">
  <div class="wrap head-in">
    <a class="brand" href="index.html" aria-label="{BRAND} 홈">
      <span class="brand-mark" aria-hidden="true">₩</span>
      <span class="brand-txt"><strong>{BRAND}</strong><small>{BRAND_EN}</small></span>
    </a>
    <button class="nav-toggle" id="navToggle" aria-expanded="false" aria-controls="navMenu" aria-label="메뉴 열기">
      <span></span><span></span><span></span>
    </button>
    <nav class="nav" id="navMenu" aria-label="주요 메뉴">
      {''.join(links)}
    </nav>
  </div>
</header>
<div class="verified-bar"><div class="wrap"><span class="dot"></span><span>수치는 공개 자료로 확인해 확인일을 표기합니다 · <strong>마지막 확인 {VERIFIED}</strong> · 광고·제휴 링크가 포함될 수 있음 · 특정 플랫폼의 공식 사이트가 아님</span></div></div>
"""


def footer():
    return f"""</main>
<footer class="site-foot">
  <div class="wrap foot-grid">
    <div class="foot-brand">
      <a class="brand" href="index.html">
        <span class="brand-mark" aria-hidden="true">₩</span>
        <span class="brand-txt"><strong>{BRAND}</strong><small>{BRAND_EN}</small></span>
      </a>
      <p>온라인 부업 방법과 국내외 제휴 채널의 수수료·정산 조건·정책 변경을 공개 자료로 확인해 정리하는 정보 아카이브입니다. 수치는 확인일과 출처를 함께 표기하며, 수익을 보장하지 않습니다.</p>
      <p class="foot-small">운영: {BRAND} 편집팀(개인 운영) · 문의·오류 제보: <a href="contact.html">문의 페이지</a> · 확인일 {VERIFIED} · 수수료율·정산 조건은 플랫폼 공지에 따라 바뀔 수 있으니 각 공식 안내를 함께 확인하세요.</p>
    </div>
    <div class="foot-col">
      <h4>콘텐츠</h4>
      <a href="updates.html">이번 주 정책·수수료 변경</a>
      <a href="playbooks.html">부업 방법 {len(PLAYBOOKS)}개</a>
      <a href="pipeline.html">시작 순서 안내</a>
      <a href="affiliates.html">제휴 채널 {len(AFFILIATES)}곳</a>
      <a href="calculator.html">수익 계산기</a>
      <a href="guides.html#g-ai-setup">도움말(AI 세팅 가이드)</a>
    </div>
    <div class="foot-col">
      <h4>운영·정책</h4>
      <a href="about.html">소개·만드는 법</a>
      <a href="contact.html">문의·오류 제보</a>
      <a href="privacy.html">개인정보처리방침</a>
      <a href="disclaimer.html">면책·제휴 고지</a>
    </div>
  </div>
  <div class="wrap foot-bottom">
    <span>© 2026 {BRAND}. 정보 제공 목적의 사이트이며 수익을 보장하지 않습니다. 특정 플랫폼의 공식 사이트가 아닙니다.</span>
    <span>이 사이트의 글에는 제휴 링크가 포함될 수 있으며, 이 경우 일정 수수료를 받을 수 있습니다. · <a href="about.html">소개·편집 원칙</a></span>
  </div>
</footer>
<button class="to-top" id="toTop" type="button" aria-label="페이지 맨 위로 이동"><span aria-hidden="true">↑</span><em>맨 위로</em></button>
{exit_toast()}
<div class="copy-toast" id="copyToast" role="status" aria-live="polite" hidden></div>
<script src="assets/js/app.js" defer></script>
</body>
</html>
"""


def page_hero(eyebrow, h1, lead, extra=""):
    return f"""<section class="page-hero">
  <div class="wrap">
    <p class="eyebrow">{eyebrow}</p>
    <h1>{h1}</h1>
    <p class="lead">{lead}</p>
    {extra}
  </div>
</section>
"""


def badge(text, kind=""):
    return f'<span class="badge {kind}">{esc(text)}</span>'


# ─────────────────────────── ADSENSE 고단가 슬롯 · 다음 추천 단계 · 이탈 방지(v6) ───────────────────────────
AD_ROLE_META = {
    "top-leaderboard": {
        "cls": "ad-slot--top-leaderboard", "key": "leaderboard",
        "type": "맨 위 큰 배너",
        "size": "가로로 긴 배너 · 970×90 / 320×100",
        "format": "auto", "layout": "",
        "role": "첫 화면을 다 가리지 않으면서 맨 위에서 눈에 잘 띄는 광고 자리입니다.",
    },
    "in-article": {
        "cls": "ad-slot--in-article", "key": "inarticle",
        "type": "본문 중간 광고",
        "size": "글 사이에 들어가는 광고 · 높이 미리 잡아 둠",
        "format": "fluid", "layout": "in-article",
        "role": "읽던 글 사이에서 잠깐 쉬어 가는 자리입니다. 글을 끊지 않고 자연스럽게 보입니다.",
    },
    "bottom-multiplex": {
        "cls": "ad-slot--bottom-multiplex", "key": "multiplex",
        "type": "맨 아래 추천 광고",
        "size": "추천 광고 묶음 · 2~8개",
        "format": "autorelaxed", "layout": "",
        "role": "글을 다 읽은 분에게 비슷한 글을 더 보여 주는 맨 아래 자리입니다.",
    },
}


def ad_slot(role, placement, inline=False, extra_cls=""):
    """반응형 광고 컨테이너(.ad-slot). 미승인 시 CSS로 접히고 ?adpreview=1에서만 가이드 박스로 보인다."""
    m = AD_ROLE_META[role]
    fmt_attr = f' data-ad-format="{m["format"]}"' if m["format"] else ""
    lay_attr = f' data-ad-layout="{m["layout"]}"' if m["layout"] else ""
    cls = (m["cls"] + (" " + extra_cls if extra_cls else "")).strip()
    inner = f"""<aside class="ad-slot {cls}" data-ad-slot-role="{role}" data-ad-slot-key="{m['key']}"{fmt_attr}{lay_attr} data-ad-placement="{esc(placement)}" aria-label="광고 영역">
  <span class="ad-tag" aria-hidden="true">광고</span>
  <div class="ad-frame">
    <div class="ad-guide">
      <div class="ad-guide-head"><span class="ad-guide-type">{esc(m['type'])}</span><span class="ad-guide-size">{esc(m['size'])}</span></div>
      <strong class="ad-guide-title">{esc(placement)}</strong>
      <p class="ad-guide-role">{esc(m['role'])}</p>
      <div class="ad-guide-foot"><span>광고 자리 이름: {esc(m['type'])}</span><span>상태: 승인 전 미리보기</span></div>
    </div>
  </div>
</aside>"""
    if inline:
        return inner
    return f'<div class="ad-wrap">{inner}</div>'


NEXT_STEPS = {
    "updates": [
        ("01", f"부업 방법 {len(PLAYBOOKS)}개 안내서 보기", "정책이 바뀐 플랫폼의 준비·정산 순서", "playbooks.html"),
        ("02", "시작 순서 안내", "방법별 4단계 준비 순서를 이 기기에 저장", "pipeline.html"),
        ("03", "제휴 채널 안내에서 조건 찾기", "수수료·링크 유지 기간·최소 지급액 비교", "affiliates.html"),
        ("04", "수익 계산기로 계산해 보기", "가정한 방문자 수로 예상 수익 확인", "calculator.html"),
    ],
    "index": [
        ("01", "수익 계산기로 계산해 보기", "가정한 숫자로 예상 수익 확인", "calculator.html"),
        ("02", "시작 순서 안내", "방법별 4단계 준비 순서를 이 기기에 저장", "pipeline.html"),
        ("03", f"부업 방법 {len(PLAYBOOKS)}개 안내서", "방법마다 준비물·수수료·출처를 한눈에", "playbooks.html"),
        ("04", f"제휴 채널 {len(AFFILIATES)}곳 안내", "수수료·정산 조건을 확인하고 공식 페이지로 이동", "affiliates.html"),
    ],
    "playbooks": [
        ("01", "시작 순서 안내로 이어서 보기", "고른 방법의 4단계 준비 순서 확인", "pipeline.html"),
        ("02", "제휴 채널 안내에서 조건 찾기", "수수료·정산 조건 비교", "affiliates.html"),
        ("03", "수익 계산기로 계산해 보기", "가정한 방문자 수로 예상 수익 확인", "calculator.html"),
        ("04", "막히면 도움말 보기", "AI 활용 방법·정산 계좌·세금 안내", "guides.html#g-ai-setup"),
    ],
    "pipeline": [
        ("01", f"부업 방법 {len(PLAYBOOKS)}개 안내서 보기", "방법마다 AI에게 시킬 말이 들어 있습니다", "playbooks.html"),
        ("02", "수익 계산기로 계산해 보기", "필요한 방문자·판매 건수 확인", "calculator.html"),
        ("03", "제휴 채널 안내에서 조건 확인", "내 조건에 맞는 채널 골라 보기", "affiliates.html"),
        ("04", "정산 계좌·세금 도움말", "페이오니어·와이즈·페이팔·외국 수익 세금 서류", "guides.html#g-account-setup"),
    ],
    "affiliates": [
        ("01", "수익 계산기로 계산해 보기", "가정한 방문자 수로 예상 수익 확인", "calculator.html"),
        ("02", "이 채널로 하는 방법 보기", "준비 → 등록 → 정산 순서", "playbooks.html"),
        ("03", "시작 순서 안내", "1단계부터 하나씩 저장", "pipeline.html"),
        ("04", "정산 계좌·세금 도움말", "외국 수익 세금 서류·국내 3.3%·출금 계좌", "guides.html#g-account-setup"),
    ],
    "calculator": [
        ("01", "시작 순서 안내", "1단계부터 하나만 골라 저장", "pipeline.html"),
        ("02", "방법별 조건 찾아보기", "방법·비용·첫 수익 기간 비교", "playbooks.html"),
        ("03", "제휴 채널 목록", f"채널 {len(AFFILIATES)}곳의 수수료·기간·정산 비교", "affiliates.html"),
        ("04", "세금·정산 도움말", "외국 수익 세금 서류 10%·3.3%·페이오니어 대 와이즈", "guides.html#g-tax-payout"),
    ],
    "guides": [
        ("01", "AI 세팅 가이드 보기", "복사해서 붙여넣기만 하면 됩니다", "guides.html#g-ai-setup"),
        ("02", "정산 계좌 확인 후 순서대로 시작하기", "1단계부터 하나만 하기", "pipeline.html"),
        ("03", "수익 계산기로 계산해 보기", "가정한 방문자 수로 예상 수익 계산", "calculator.html"),
        ("04", "제휴 채널 안내에서 조건 찾기", f"채널 {len(AFFILIATES)}곳 비교", "affiliates.html"),
    ],
}


def next_steps(page_key):
    """전면광고(Vignette)는 내부 페이지 이동에서 노출 — 다음 행동으로 잇는 1줄 내비게이션 카드."""
    cards = "".join(
        f'<a class="next-card" href="{href}"><span class="nc-step" aria-hidden="true">{no}</span>'
        f'<span class="nc-body"><strong>{esc(title)}</strong><small>{esc(desc)}</small></span>'
        f'<span class="nc-arrow" aria-hidden="true">→</span></a>'
        for no, title, desc, href in NEXT_STEPS[page_key]
    )
    return (f'<section class="next-sec" aria-label="다음 추천 단계"><div class="wrap">'
            f'<p class="next-eyebrow">다음에 볼 것</p>'
            f'<nav class="next-grid" aria-label="다음에 볼 것 링크">{cards}</nav>'
            f'</div></section>')


def exit_toast():
    """이탈 유도 팝업 비활성화(검색등록 심사 대응 — 클릭 유도 요소 제거)."""
    return ""


def build_matrix():
    """홈: 한눈에 보는 N잡 수익화 지도 (유형 × 난이도)."""
    buckets = [
        ("easy", "쉬움", "첫 수익 2주~2개월"),
        ("normal", "보통", "학습·툴 준비 1~3개월"),
        ("hard", "어려움", "승인·자본·영어 장벽"),
    ]
    cells = {}
    for p in PLAYBOOKS:
        cells.setdefault((p["group"], diff_bucket(p["meta"]["difficulty"])), []).append(p)
    head = "".join(
        f'<th scope="col"><span class="mh mh-{b}">{label}</span><small>{sub}</small></th>'
        for b, label, sub in buckets
    )
    rows = ""
    for g in GROUP_ORDER:
        tds = ""
        for b, _, _ in buckets:
            items = cells.get((g, b), [])
            if items:
                chips = "".join(
                    f'<a class="map-chip" href="playbooks.html#pb-{p["id"]}"><b>{esc(p["title"].split(" — ")[0])}</b><small>{esc(p["meta"]["earn"])}</small></a>'
                    for p in items
                )
            else:
                chips = '<span class="map-none">—</span>'
            tds += f'<td>{chips}</td>'
        cnt = sum(1 for p in PLAYBOOKS if p["group"] == g)
        rows += (
            f'<tr class="map-row cat-{g}"><th scope="row"><div class="map-rowhead">{icon_svg(g)}'
            f'<span><strong>{esc(GROUP_LABEL[g])}</strong><small>{cnt}편</small></span></div></th>{tds}</tr>'
        )
    return f'''<div class="matrix-wrap"><table class="matrix">
<thead><tr><th scope="col" class="corner">유형 \\ 난이도</th>{head}</tr></thead>
<tbody>{rows}</tbody></table></div>'''


EASY_GLANCE_FILTERS = [
    ("zero", "돈 안 들여요"),
    ("faceless", "얼굴 안 나와요"),
    ("auto", "AI가 자동으로 해요"),
    ("fast", "1~2주에 첫 수익"),
    ("high", "한 달 100만 원 이상(가정)"),
]


def build_glance_board(context="home"):
    """한눈에 보는 36가지 방법 통합 비교표 (쉬운 말 버전)."""
    flags_count = {k: 0 for k, _ in GLANCE_FILTERS}
    rows = ""
    for p in PLAYBOOKS:
        g = p.get("group", "platform")
        gl = p.get("glance", {})
        flags = gl.get("flags", [])
        for k in flags:
            if k in flags_count:
                flags_count[k] += 1
        short = EASY_PB[p["id"]]["name"]
        db = diff_bucket(p["meta"]["difficulty"])
        rows += (
            f'<tr class="glance-row cat-{g}" data-id="{p["id"]}" data-group="{g}" data-flags="{" ".join(flags)}" '
            f'data-href="playbooks.html#pb-{p["id"]}" tabindex="0">'
            f'<td class="g-no">{p["no"]:02d}</td>'
            f'<td class="g-name"><a href="playbooks.html#pb-{p["id"]}"><span class="g-title">{esc(short)}</span></a>'
            f'<span class="g-bottleneck-m">{esc(gl.get("bottleneck", ""))}</span></td>'
            f'<td class="g-field"><span class="pill group-pill"><i class="g-dot"></i>{esc(GROUP_LABEL.get(g, g))}</span></td>'
            f'<td class="g-cap">{esc(gl.get("capital", "—"))}</td>'
            f'<td class="g-diff"><span class="badge diff-{db}">{esc(p["meta"]["difficulty"])}</span></td>'
            f'<td class="g-first">{esc(gl.get("first", "—"))}</td>'
            f'<td class="g-earn">{esc(p["meta"].get("earn", "—"))}</td>'
            f'<td class="g-bottleneck">{esc(gl.get("bottleneck", "—"))}</td>'
            f'<td class="g-pipe">{pipe_toggle_html(p["id"], sm=True)}</td>'
            f'<td class="g-go"><span aria-hidden="true">→</span></td>'
            f'</tr>'
        )
    chips = (
        f'<button class="gchip active" type="button" data-gfilter="" aria-pressed="true">전체 <em>{len(PLAYBOOKS)}</em></button>'
    )
    for key, label in EASY_GLANCE_FILTERS:
        chips += (
            f'<button class="gchip" type="button" data-gfilter="{key}" aria-pressed="false">{esc(label)} <em>{flags_count[key]}</em></button>'
        )
    return f'''<div class="glance" id="glanceBoard" data-context="{context}">
  <div class="glance-bar">
    <div class="glance-chips" role="group" aria-label="한눈에 보기 필터">{chips}</div>
    <div class="glance-meta"><span id="glanceCount" aria-live="polite">전체 {len(PLAYBOOKS)}개 방법</span><button class="btn small ghost" id="glanceExpand" type="button" aria-expanded="false">전체 펼치기</button></div>
  </div>
  <div class="glance-scroll" id="glanceScroll" tabindex="0">
    <table class="glance-table">
      <thead><tr><th scope="col" class="g-no">#</th><th scope="col">방법 이름</th><th scope="col">종류</th><th scope="col">처음 드는 돈</th><th scope="col">어려운 정도</th><th scope="col">첫 수익까지</th><th scope="col">한 달 예상 수익 (가정)</th><th scope="col">가장 힘든 점 (한 줄)</th><th scope="col" class="g-pipe">내 진행판</th><th scope="col"><span class="sr-only">자세히</span></th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
  </div>
  <p class="glance-empty" id="glanceEmpty" hidden>조건에 맞는 방법이 없습니다. 다른 버튼이나 '전체'를 눌러 주세요.</p>
  <p class="glance-note">줄을 누르면 그 방법의 안내서로 바로 이동합니다. ‘+ 담기’를 누르면 <a href="pipeline.html">순서대로 따라하기</a>의 내 진행판에 담깁니다. 한 달 예상 수익은 공개 자료와 가정으로 계산한 값이며 수익을 보장하지 않습니다. <a href="calculator.html">수익 계산기</a>로 내 숫자를 넣어 확인해 보세요.</p>
</div>'''


# ─────────────────────────── 입맛대로 고르기: 36개 전체 열기 + 필터 칩 ───────────────────────────
# 홈과 순서대로 따라하기 첫 화면에서 36개 전체를 처음부터 열어 두고, 큰 필터 칩으로 좁혀 고르게 한다.
HOME_POPULAR = [s["pb"] for s in EASY_START]  # 인기 3개 (인기 + 초보 추천 뱃지)
HOME_TASTE = {
    "write": {"naver-blog", "adsense-media", "threads-funnel", "naver-kin-expert", "webnovel-serialization",
              "newsletter-community", "cold-email-leadgen", "domestic-cpa", "travel-ota", "lead-cpa",
              "ai-tools-recurring", "b2b-saas"},
    "design": {"stock-assets", "digital-templates", "minc-designhub", "emoticon-creator",
               "ai-creative-outsourcing", "ai-virtual-model"},
    "video": {"youtube-shopping", "youtube-shorts-longform", "instagram-dm", "ai-creative-outsourcing",
              "ai-narration-dubbing"},
    "doc": {"kdp-niche", "knowledge-products", "digital-templates", "kmong-taling", "webnovel-serialization",
            "ai-prompt-templates"},
}
HOME_FILTERS = [
    ("", "전체"),
    ("beginner", "초보 추천"),
    ("zero", "0원 시작"),
    ("write", "글쓰기"),
    ("design", "그림·디자인"),
    ("auto", "AI 자동"),
    ("video", "영상"),
    ("doc", "전자책·자료"),
]


def pb_home_tags(p):
    """홈·따라하기 필터 칩에 걸리는 태그 목록(한 방법이 여러 태그에 들어갈 수 있음)."""
    pid = p["id"]
    flags = p.get("glance", {}).get("flags", [])
    tags = []
    if pid in HOME_POPULAR or diff_bucket(p["meta"].get("difficulty", "")) == "easy":
        tags.append("beginner")
    if "zero" in flags:
        tags.append("zero")
    if "auto" in flags:
        tags.append("auto")
    for k in ("write", "design", "video", "doc"):
        if pid in HOME_TASTE[k]:
            tags.append(k)
    return tags


def easy_one_line(desc):
    """쉬운 한 줄 설명: 첫 문장을 쓰고, 너무 짧으면 둘째 문장까지 붙인다."""
    s = str(desc).strip()
    parts = [x for x in re.split(r"(?<=[.!?])\s+", s) if x]
    out = parts[0] if parts else s
    if len(out) < 34 and len(parts) > 1:
        out = out + " " + parts[1]
    return out


def home_filter_counts():
    counts = {k: 0 for k, _ in HOME_FILTERS}
    for p in PLAYBOOKS:
        counts[""] += 1
        for t in pb_home_tags(p):
            if t in counts:
                counts[t] += 1
    return counts


def home_chooser_html():
    """홈: 36개 전체를 처음부터 펼쳐 두고, 필터 칩 + 카드마다 큰 시작 버튼."""
    counts = home_filter_counts()
    chips = ""
    for key, label in HOME_FILTERS:
        active = " active" if key == "" else ""
        pressed = "true" if key == "" else "false"
        chips += (f'<button class="hchip{active}" type="button" data-hfilter="{key}" aria-pressed="{pressed}">'
                  f'{esc(label)} <em>{counts[key]}</em></button>')
    cards = ""
    _by_id = {p["id"]: p for p in PLAYBOOKS}
    # 인기 3개를 맨 앞에 두어 눈에 잘 띄게 하고, 나머지는 번호 순서대로 이어 보여 준다.
    _ordered = [_by_id[pid] for pid in HOME_POPULAR] + [p for p in PLAYBOOKS if p["id"] not in HOME_POPULAR]
    for p in _ordered:
        ez = EASY_PB[p["id"]]
        tags = pb_home_tags(p)
        is_pop = p["id"] in HOME_POPULAR
        badges = ""
        if is_pop:
            badges += '<span class="hm-badge pop">인기</span>'
        if "beginner" in tags:
            badges += '<span class="hm-badge beg">초보 추천</span>'
        cards += f'''<article class="hm-card cat-{p["group"]}{" is-pop" if is_pop else ""}" data-home-card data-id="{p["id"]}" data-tags="{esc(" ".join(tags))}">
  <div class="hm-top"><span class="hm-no">{p["no"]:02d}</span><span class="hm-badges">{badges}</span><span class="hm-ic">{icon_svg(p["group"])}</span></div>
  <h3 class="hm-name">{esc(ez["name"])}</h3>
  <p class="hm-desc">{esc(easy_one_line(ez["desc"]))}</p>
  <ul class="hm-facts"><li><b>한 달 예상 수익(가정)</b><span>{esc(ez["earn"])}</span></li><li><b>첫 수익까지</b><span>{esc(p["meta"].get("first", "—"))}</span></li></ul>
  <a class="btn primary hm-go" href="pipeline.html?start={p["id"]}">시작 순서 보기 →</a>
  <a class="hm-more" href="playbooks.html#pb-{p["id"]}">안내서 자세히 보기 →</a>
</article>'''
    return f'''<div class="home-chooser" id="homeChooser">
  <div class="home-chips" role="group" aria-label="방법 필터">{chips}</div>
  <div class="home-chooser-meta"><span id="homeCount" aria-live="polite">전체 {len(PLAYBOOKS)}개 방법</span><span class="home-chooser-hint">칩을 누르면 조건에 맞는 방법만 표시됩니다.</span></div>
  <div class="hm-grid" id="homeGrid">{cards}</div>
  <p class="glance-empty" id="homeEmpty" hidden>조건에 맞는 방법이 없어요. ‘전체’를 눌러 주세요.</p>
</div>'''


# ─────────────────────────── INDEX ───────────────────────────
def easy_start_cards():
    cards = ""
    for s in EASY_START:
        cards += f"""<article class="easy-card">
  <div class="easy-emoji" aria-hidden="true">{s['emoji']}</div>
  <span class="pill group-pill easy-tag">{esc(s['tag'])}</span>
  <h3>{esc(s['title'])}</h3>
  <p class="easy-desc">{esc(s['desc'])}</p>
  <ul class="easy-facts">
    <li><b>난이도</b><span>{esc(s['difficulty'])}</span></li>
    <li><b>준비물</b><span>{esc(s['prep'])}</span></li>
    <li><b>예상 첫 수익</b><span>{esc(s['monthly'])} · {esc(s['first_income'])}</span></li>
  </ul>
  <a class="btn primary easy-go" href="pipeline.html?start={esc(s['pb'])}">시작 순서 보기 →</a>
</article>"""
    return cards


def home_data_json():
    names = {pid: EASY_PB[pid]["name"] for pid in EASY_PB}
    raw = json.dumps({"names": names, "steps": [s["title"] for s in WIZ_STEPS]}, ensure_ascii=False)
    return raw.replace("</", "<\\/")


def build_index():
    zero_count = sum(1 for a in AFFILIATES if a["capital"] == "zero")
    card_ids = ["coupang-partners", "minc-designhub", "myrealtrip", "writesonic"]
    amap = {a["id"]: a for a in AFFILIATES}
    picks = ""
    for cid in card_ids:
        a = amap[cid]
        picks += f"""<article class="pick-card cat-{a['category']}">
  <div class="pick-top"><span class="pick-ic">{icon_svg(a['category'])}</span><span class="pick-pills"><span class="pill group-pill">{esc(CATEGORY_LABEL[a['category']])}</span><span class="pill ghost">{esc(a['currency'])}</span></span></div>
  <h3>{esc(a['name'])}</h3>
  <p class="pick-rate">{esc(a['rate_display'])}</p>
  <p class="pick-note">{esc(a['rate_note'])}</p>
  <dl class="mini-dl"><div><dt>링크 기억</dt><dd>{esc(a['cookie_display'])}</dd></div><div><dt>최소 지급</dt><dd>{esc(a['min_payout'])}</dd></div></dl>
  <a class="text-link" href="affiliates.html#aff-{a['id']}">자세히 보기 →</a>
</article>"""

    pb_pick = ["naver-blog", "minc-designhub", "knowledge-products", "ai-micro-saas", "ai-creative-outsourcing", "youtube-shorts-longform"]
    pbm = {p["id"]: p for p in PLAYBOOKS}
    pb_cards = ""
    for pid in pb_pick:
        p = pbm[pid]
        ez = EASY_PB[pid]
        pb_cards += f"""<article class="pb-mini cat-{p['group']}">
  <div class="pb-mini-top"><span class="pb-mini-ic">{icon_svg(p['group'])}</span><span class="num">{p['no']:02d}</span></div>
  <div class="pb-mini-pills"><span class="pill group-pill">{esc(GROUP_LABEL[p['group']])}</span><span class="pill ghost">{esc(p['category'])}</span></div>
  <h3><a href="playbooks.html#pb-{p['id']}">{esc(ez['name'])}</a></h3>
  <p>{esc(ez['desc'])}</p>
  <div class="kpi-strip mini">
    <span class="kpi-chip"><i>한 달 예상 돈</i><b>{esc(ez['earn'])}</b></span>
    <span class="kpi-chip"><i>첫 돈까지</i><b>{esc(p['meta']['first'])}</b></span>
    <span class="kpi-chip"><i>난이도</i><b>{esc(ez['diff'])}</b></span>
    <span class="kpi-chip"><i>처음 드는 돈</i><b>{esc(p['meta']['capital'])}</b></span>
  </div>
</article>"""

    tbl_rows = ""
    for cid in ["coupang-partners", "naver-brand-connect", "myrealtrip", "klook", "writesonic", "partnerstack", "google-adsense"]:
        a = amap[cid]
        tbl_rows += f"""<tr>
  <td><a href="affiliates.html#aff-{a['id']}"><strong>{esc(a['name'])}</strong></a></td>
  <td>{esc(a['rate_display'])}</td>
  <td>{esc(a['cookie_display'])}</td>
  <td>{esc(a['min_payout'])}</td>
  <td>{esc(a['currency'])}</td>
</tr>"""

    guides_mini = ""
    _gmap = {g["id"]: g for g in GUIDES}
    for g in [_gmap[i] for i in ("tax-payout", "account-setup", "adsense-checklist") if i in _gmap]:
        guides_mini += f"""<a class="guide-mini" href="guides.html#g-{g['id']}">
  <span class="pill">도움말</span>
  <h3>{esc(g['title'])}</h3>
  <p>{esc(g['lead'])}</p>
  <span class="text-link">읽기 →</span>
</a>"""

    faqs = [
        ("처음 살펴볼 부업 방법은 무엇인가요?",
         "퇴근 후 1~2시간으로 준비할 수 있는 제휴 마케팅, AI 글쓰기·숏폼 외주, 디지털 템플릿·스톡 이미지 판매 등을 먼저 정리했습니다. 홈의 ‘초보 추천’ 필터로 초보자용 방법 36가지를 골라 볼 수 있습니다."),
        ("첫 수익까지 보통 얼마나 걸리나요?",
         "가입과 첫 글·첫 상품 준비는 하루면 되지만 첫 수익까지는 보통 몇 주에서 몇 달이 걸립니다. ‘수익 계산기’로 목표 금액에 필요한 방문자 수를 먼저 확인해 보세요."),
        ("이 사이트의 숫자는 어떻게 확인하나요?",
         "각 플랫폼의 공식 안내와 공개 자료를 확인해 카드와 표에 출처 링크와 확인일을 함께 표기합니다. 다만 플랫폼이 조건을 자주 바꾸므로 가입 전에 공식 안내를 한 번 더 확인하세요."),
        ("0원으로 시작할 수 있는 방법은 무엇인가요?",
         "쿠팡 파트너스, 네이버 브랜드 커넥트, 애드픽, 텐핑, 마이리얼트립, 클룩, PartnerStack처럼 가입비가 없는 곳이 대부분입니다. 다만 쿠팡은 누적 판매 15만 원 같은 '수익 전 조건'이 있습니다."),
        ("블로그 없이 소셜미디어만 있어도 되나요?",
         "되는 곳과 안 되는 곳이 다릅니다. 쿠팡 파트너스·애드픽·텐핑은 소셜미디어도 되지만, 아고다·클룩·부킹닷컴은 내 홈페이지(블로그)가 꼭 있어야 합니다."),
        ("수익 계산기는 어떻게 쓰나요?",
         "한 달 방문자 수, 링크를 누르는 비율, 구매 비율, 상품 금액, 수수료율, 세금을 넣으면 한 달 예상 수익과 목표 금액에 필요한 방문자 수를 계산합니다. 결과는 가정에 기반한 참고값입니다."),
        ("해외 사이트에서 받은 돈의 세금은 어떻게 되나요?",
         "미국 사이트는 '외국 수익 세금 서류'를 내면 세금이 30%에서 10%로 줄어듭니다. 국내에서는 5월에 종합소득세로 신고하고, 국내 제휴 수익은 받을 때 3.3%가 먼저 원천징수됩니다. 자세한 내용은 도움말의 세금 안내에 정리했습니다."),
        ("AI로 할 수 있는 부업에는 뭐가 있나요?",
         "AI 숏폼·상세페이지 외주, 노코드 AI 마이크로 SaaS, AI 챗봇·업무 자동화, AI 음악, AI 가상 모델, AI 내레이션·더빙, AI 프롬프트 판매 등 9가지가 있습니다. '부업 방법 36개'에서 'AI/자동화' 탭을 눌러 보세요."),
        ("한눈에 보는 표는 어떻게 쓰나요?",
         "36가지 방법을 한 줄씩 비교하는 표입니다. '돈 안 들여요', '얼굴 안 나와요', 'AI가 자동으로 해요' 같은 버튼을 누르면 조건에 맞는 방법만 표시됩니다."),
        ("가입만 하면 돈이 들어오나요?",
         "아니요. 가입한 뒤 정산 계좌(또는 페이팔·페이오니어)와 세금 정보를 등록해야 정산을 받을 수 있습니다. 각 방법의 4단계 '정산 계좌·세금 정보 확인'을 참고하세요."),
        ("처음에는 어떤 방법을 고르면 좋나요?",
         "홈 첫 화면에 36개 방법이 모두 표시됩니다. 위쪽 필터 칩(초보 추천·0원 시작·글쓰기·그림·디자인·AI 자동·영상·전자책·자료)으로 조건에 맞게 좁혀 보고, 안내서에서 준비 순서와 출처를 확인하세요."),
        ("이 사이트의 기록은 어디에 저장되나요?",
         "선택한 방법과 체크한 내용은 이 기기(브라우저)에만 저장됩니다. 서버로 보내지 않습니다."),
    ]
    faq_html = "".join(
        f'<details class="faq"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in faqs
    )
    faq_json = ",\n".join(
        '{"@type":"Question","name":%s,"acceptedAnswer":{"@type":"Answer","text":%s}}'
        % (json_str(q), json_str(a)) for q, a in faqs
    )
    ld = f"""<script type="application/ld+json">
{{"@context":"https://schema.org","@graph":[
{{"@type":"WebSite","name":"{BRAND}","alternateName":"부업 연구소 — 온라인 부업 정보 아카이브","url":"{SITE_URL}/","inLanguage":"ko","description":"온라인 부업 방법 36가지와 국내외 플랫폼의 수수료·정책 변경을 공개 자료로 확인해 정리하는 정보 제공 사이트. 모든 수치에 출처와 확인일을 표기합니다."}},
{{"@type":"Organization","name":"{BRAND}","url":"{SITE_URL}/","logo":"{SITE_URL}/favicon.svg"}},
{{"@type":"FAQPage","mainEntity":[{faq_json}]}}
]}}
</script>"""

    map_html = build_matrix()
    _start_cards = easy_start_cards()
    _home_data = home_data_json()
    body = f"""<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="eyebrow">온라인 부업 정보 아카이브 · 최종 확인 {VERIFIED}</p>
      <h1>온라인 부업 방법 36가지와<br><span class="hl">플랫폼 규정·수수료 정리</span></h1>
      <p class="lead">국내외 플랫폼의 공식 약관·공지와 공개 자료를 확인해 <strong>수수료·정산 조건·정책 변경</strong>을 확인일과 출처와 함께 기록하는 정보 제공 사이트입니다. 특정 플랫폼의 공식 사이트가 아니며 <strong>수익을 보장하지 않습니다</strong>.</p>
      <div class="hero-cta">
        <a class="btn primary" href="#weekly-updates">이번 주 정책 변경 보기 ↓</a>
        <a class="btn ghost" href="#start-here">부업 방법 36개</a>
        <a class="btn ghost" href="calculator.html">수익 계산기</a>
        <a class="btn ghost" href="about.html">사이트 소개·편집 원칙</a>
      </div>
      <ul class="hero-chips">
        <li><strong>36</strong> 가지 방법</li>
        <li><strong>{len(AFFILIATES)}</strong> 곳 제휴 채널</li>
        <li><strong>출처</strong> 링크 표기</li>
        <li><strong>확인일</strong> {VERIFIED}</li>
      </ul>
    </div>
    <aside class="hero-panel" aria-label="이 사이트에서 하는 일">
      <div class="hp-head"><span class="dot"></span> 이 사이트에서 하는 일</div>
      <ol class="hero-flow">
        <li><b>1</b><span><strong>이번 주 정책·수수료 변경 확인</strong><small>플랫폼 공식 공지를 확인해 정리한 4건</small></span></li>
        <li><b>2</b><span><strong>부업 방법 36가지 비교</strong><small>방법별 자본·난이도·첫 수익 기간</small></span></li>
        <li><b>3</b><span><strong>공식 출처로 원문 확인</strong><small>모든 수치에 출처 링크와 확인일 표기</small></span></li>
        <li><b>4</b><span><strong>가정으로 계산해 보기</strong><small>수익 계산기 · 수익을 보장하지 않음</small></span></li>
      </ol>
      <p class="hp-foot">모든 기록은 이 기기에만 저장됩니다.</p>
    </aside>
  </div>
</section>

{ad_slot("top-leaderboard", "홈 · 맨 위 배너")}

<section class="section tight" id="weekly-updates">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">매주 월요일 정기 업데이트 · {esc(UPDATES_META['issue'])}</p><h2>이번 주 플랫폼 정책·수수료 변경 4건</h2></div>
      <p class="sec-desc">플랫폼 공식 공지와 약관에서 확인한 <strong>수수료·정산·정책 변경</strong>만 골라 정리했습니다. 카드를 누르면 변경 내용, 숫자표, 확인 절차, 공식 출처를 볼 수 있습니다.</p>
    </div>
    <div class="up-grid">{updates_home_cards()}</div>
    <div class="up-more"><a class="btn primary" href="updates.html">이번 주 변경 전체 보기 →</a><span class="up-more-note">마지막 확인 {VERIFIED} · 수익을 보장하지 않습니다</span></div>
  </div>
</section>

<section class="section tight" id="start-here">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">부업 방법 36가지 목록</p><h2>방법별 조건을 비교하고 안내서를 확인하세요</h2></div>
      <p class="sec-desc"><strong>36가지 방법</strong>을 모두 표시했습니다. 위 필터로 글쓰기·디자인·영상·AI 자동화 등 종류를 좁혀 볼 수 있고, 카드의 ‘시작 순서 보기’를 누르면 방법별 준비 순서로 이동합니다. 한 달 예상 수익은 가정으로 계산한 값이며 수익을 보장하지 않습니다.</p>
    </div>
    {home_chooser_html()}
  </div>
</section>

<section class="section tight alt" id="my-progress">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">내 체크 기록</p><h2>선택한 방법과 진행 상황</h2></div>
      <p class="sec-desc">선택한 방법의 진행 상황을 이 기기에만 저장해 보여줍니다. 서버로 전송하지 않습니다.</p>
    </div>
    <div class="home-prog" id="homeProgress">
      <p class="hp-empty">아직 선택한 방법이 없습니다. 위 목록에서 방법을 고르면 진행 상황이 여기에 표시됩니다.</p>
      <a class="btn primary" href="#start-here">방법 목록 보기 ↑</a>
    </div>
  </div>
</section>
<script type="application/json" id="homeData">{_home_data}</script>

<section class="section tight" id="all-methods">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">한 줄 비교표</p><h2>36개 방법을 표로 한눈에 비교해요</h2></div>
      <p class="sec-desc">줄을 누르면 그 방법의 안내서로 이동해요. ‘돈 안 들여요’·‘AI가 자동으로 해요’ 같은 버튼으로 조건에 맞는 방법만 남겨 볼 수 있어요.</p>
    </div>
    {build_glance_board('home')}
  </div>
</section>

{ad_slot("in-article", "홈 · 전체 방법 표 직후")}

<section class="section tight" id="pipeline">
  <div class="wrap">
    <div class="pipe-promo">
      <div class="pipe-promo-copy">
        <p class="eyebrow">시작 순서 안내</p>
        <h2>방법별 준비 순서 4단계</h2>
        <p>방법을 고르면 ① 공식 가입 페이지 확인 → ② AI로 초안 만들기 → ③ 결과물 점검 후 올리기 → ④ 정산 계좌·세금 정보 확인 순서로 안내합니다. 진행 단계는 이 기기에만 저장됩니다.</p>
        <div class="pipe-promo-cta">
          <a class="btn primary" href="pipeline.html">시작 순서 안내 보기 →</a>
          <a class="btn ghost" href="playbooks.html">부업 방법 36개 보기</a>
        </div>
      </div>
      <ol class="pipe-promo-stages">
        <li><span>1단계</span><strong>공식 가입 페이지 확인</strong><small>플랫폼 공식 페이지에서 가입 조건 확인</small></li>
        <li><span>2단계</span><strong>AI로 초안 만들기</strong><small>AI에게 시킬 말을 복사해 붙여넣기</small></li>
        <li><span>3단계</span><strong>결과물 점검 후 올리기</strong><small>사실과 다른 내용이 없는지 확인 후 게시</small></li>
        <li><span>4단계</span><strong>정산 계좌·세금 정보 확인</strong><small>정산 조건과 세금 안내 확인</small></li>
      </ol>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">관심 분야별로 찾아보기</p><h2>관심 있는 분야에서 방법 찾기</h2></div>
      <p class="sec-desc">평소에 자주 하는 활동을 기준으로 방법을 분류했습니다.</p>
    </div>
    <div class="path-grid">
      <a class="path-card cat-domestic" href="playbooks.html#pb-naver-blog">
        <span class="path-tag">글쓰기</span>
        <h3>글쓰기 분야</h3>
        <p>네이버 블로그에 글을 올려 광고·쇼핑 커넥트 수익을 받는 방법입니다. 스마트폰으로도 시작할 수 있습니다.</p>
        <span class="text-link">안내서 보기 →</span>
      </a>
      <a class="path-card cat-travel" href="playbooks.html#pb-youtube-shorts-longform">
        <span class="path-tag">영상</span>
        <h3>영상 분야</h3>
        <p>짧은 영상으로 광고 수익과 쇼핑 수수료를 받는 방법입니다. 얼굴을 드러내지 않아도 됩니다.</p>
        <span class="text-link">안내서 보기 →</span>
      </a>
      <a class="path-card cat-digital" href="playbooks.html#pb-minc-designhub">
        <span class="path-tag">그림·디자인</span>
        <h3>디자인·그림 분야</h3>
        <p>그림·템플릿을 미리캔버스 디자인허브에 올려 이용될 때마다 로열티를 받는 방법입니다.</p>
        <span class="text-link">안내서 보기 →</span>
      </a>
      <a class="path-card cat-global" href="playbooks.html#pb-research-panel">
        <span class="path-tag">설문·참여</span>
        <h3>설문·참여형</h3>
        <p>설문·좌담회·체험단에 참여하고 사례금을 받는 방법입니다. 가입 후 며칠 안에 정산되는 경우가 있습니다.</p>
        <span class="text-link">안내서 보기 →</span>
      </a>
    </div>
  </div>
</section>

<section class="section" id="exec-flow">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">안내서 구성</p><h2>방법별 안내서에 담긴 3단계</h2></div>
      <p class="sec-desc">36개 방법 모두에 <strong>1단계 가입 준비 → 2단계 결과물 올리기 → 3단계 정산 계좌 확인</strong> 순서와 확인 항목이 들어 있습니다. 체크한 내용은 이 기기에만 저장됩니다.</p>
    </div>
    <div class="method-grid">
      <a class="method-card" href="playbooks.html">
        <span class="num">1단계</span><h3>가입 조건과 절차</h3>
        <p>무료인지, 무엇이 필요한지, 승인까지 며칠 걸리는지 먼저 확인합니다.</p>
        <span class="text-link">부업 방법 36개 보기 →</span>
      </a>
      <a class="method-card" href="guides.html#g-ai-setup">
        <span class="num">2단계</span><h3>AI 활용 방법 안내</h3>
        <p>AI에게 시킬 말을 복사해 붙여넣으면 초안을 만들 수 있습니다.</p>
        <span class="text-link">AI 활용 가이드 보기 →</span>
      </a>
      <a class="method-card" href="guides.html#g-account-setup">
        <span class="num">3단계</span><h3>정산 계좌·세금 안내</h3>
        <p>페이오니어·와이즈·페이팔, 외국 수익 세금 서류, 국내 3.3% 정산까지 한 편에 정리했습니다.</p>
        <span class="text-link">정산 계좌 도움말 →</span>
      </a>
    </div>
  </div>
</section>

<section class="section alt" id="income-map">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">한눈에 보는 지도</p><h2>한눈에 보는 36가지 방법 지도</h2></div>
      <p class="sec-desc"><strong>종류(가로줄) × 어려운 정도(세로줄)</strong>로 36가지 방법을 정리한 표예요. 칸을 누르면 그 방법의 안내서로 바로 이동해요.</p>
    </div>
    <div class="map-legend" aria-label="범례">
      <span><i class="lg lg-easy"></i>쉬움</span><span><i class="lg lg-normal"></i>보통</span><span><i class="lg lg-hard"></i>어려움</span>
      <span class="map-legend-note">처음 드는 돈과 받는 돈 종류는 각 방법 카드의 작은 칸 참고</span>
    </div>
    {map_html}
    <div class="map-routes">
      <a class="route-chip" href="playbooks.html#pb-threads-funnel"><b>얼굴 없이 시작</b><span>스레드 → 블로그 → 제휴</span></a>
      <a class="route-chip" href="playbooks.html#pb-youtube-shorts-longform"><b>영상 공략</b><span>짧은 영상으로 모아서 긴 영상 → 쇼핑 제휴</span></a>
      <a class="route-chip" href="playbooks.html#pb-minc-designhub"><b>그림 자산</b><span>미리캔버스 35% → 양식 판매</span></a>
      <a class="route-chip" href="playbooks.html#pb-meritz-partners"><b>시험형</b><span>손해보험 설계사 → 소개 수수료</span></a>
      <a class="route-chip" href="playbooks.html#pb-naver-blog"><b>국내 검색</b><span>네이버 블로그 → 애드포스트·쇼핑 커넥트</span></a>
    </div>
  </div>
</section>

<section class="section alt">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">최근 확인한 제휴 채널</p><h2>제휴 채널 4곳 요약</h2></div>
      <p class="sec-desc">수수료율만 보지 않고 링크 유지 기간·최소 지급액·가입 조건·정산 통화를 함께 정리했습니다.</p>
    </div>
    <div class="pick-grid">{picks}</div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">부업 방법 미리보기</p><h2>부업 방법 {len(PLAYBOOKS)}개 미리보기</h2></div>
      <a class="text-link" href="playbooks.html">전체 방법 보기 →</a>
    </div>
    <div class="pb-mini-grid">{pb_cards}</div>
  </div>
</section>

<section class="section alt">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">제휴 채널 미리보기</p><h2>제휴 채널별 수수료·정산 조건 미리보기</h2></div>
      <a class="text-link" href="affiliates.html">채널 {len(AFFILIATES)}곳 전체 보기 →</a>
    </div>
    <div class="table-wrap">
      <table class="data-table">
        <thead><tr><th>사이트</th><th>받는 비율</th><th>링크 기억 기간</th><th>최소 지급</th><th>화폐</th></tr></thead>
        <tbody>{tbl_rows}</tbody>
      </table>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap calc-teaser">
    <div>
      <p class="eyebrow">수익 계산기</p>
      <h2>방문자 10,000명 기준 수수료율별 예상 수익 예시</h2>
      <p class="lead">한 달 방문자 10,000명, 링크 누름 5%, 구매 3%를 가정한 예시입니다. 쿠팡 파트너스(상품 3만 원·3%)는 <strong>13,500원</strong>, 여행 예약(30만 원·5%)은 <strong>225,000원</strong>으로 계산됩니다. 실제 수익은 조건에 따라 달라집니다.</p>
      <a class="btn primary" href="calculator.html">계산기 열기</a>
    </div>
    <div class="teaser-card">
      <div class="tc-row"><span>한 달 방문자</span><b>10,000명</b></div>
      <div class="tc-row"><span>링크 누름(5%) → 구매(3%)</span><b>15건</b></div>
      <div class="tc-row"><span>쿠팡 파트너스 · 3만 원 · 3%</span><b>13,500원</b></div>
      <div class="tc-row hl"><span>여행 제휴 · 30만 원 · 5%</span><b>225,000원</b></div>
      <p class="tc-note">세금·비용 빼기 전 가정 예시</p>
    </div>
  </div>
</section>

{ad_slot("in-article", "홈 · 계산기 안내 직후")}

<section class="section alt">
  <div class="wrap">
    <div class="sec-head"><div><p class="eyebrow">도움말</p><h2>막히는 부분은 도움말로</h2></div><a class="text-link" href="guides.html">도움말 전체 보기 →</a></div>
    <div class="guide-mini-grid">{guides_mini}</div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="sec-head"><div><p class="eyebrow">확인 방법</p><h2>어떻게 확인했나</h2></div></div>
    <div class="method-grid">
      <div class="method-card"><span class="num">01</span><h3>공식 안내 먼저</h3><p>사이트 공식 약관·고객센터·요금 안내를 1순위로 보고, 정리 글은 비교용으로만 씁니다.</p></div>
      <div class="method-card"><span class="num">02</span><h3>숫자마다 확인한 날</h3><p>수수료·링크 기억 기간·최소 지급액·가입 조건에 출처 링크와 확인한 날({VERIFIED})을 붙였습니다.</p></div>
      <div class="method-card"><span class="num">03</span><h3>추정은 '가정'이라고 표시</h3><p>계산 예시는 가정이라고 적고, 수익을 보장하지 않습니다.</p></div>
      <div class="method-card"><span class="num">04</span><h3>바뀌면 바로 고칩니다</h3><p>조건이 바뀌었다는 제보를 받으면 다시 확인하고 고칩니다.</p></div>
    </div>
  </div>
</section>

<section class="section" id="about-site">
  <div class="wrap narrow">
    <div class="sec-head"><div><p class="eyebrow">사이트 안내</p><h2>운영 정보와 편집 원칙</h2></div></div>
    <div class="prose">
      <p><strong>{BRAND}</strong>는 온라인 부업 방법과 제휴 채널의 수수료·정산 조건·정책 변경을 공개 자료로 확인해 정리하는 <strong>정보 제공 아카이브</strong>입니다. 특정 플랫폼이나 업체의 공식 사이트가 아니며, 투자·법률·세무 자문을 제공하지 않습니다.</p>
      <ul>
        <li><strong>출처 표기</strong>: 모든 수치에 공식 안내 링크와 확인일({VERIFIED})을 표기합니다.</li>
        <li><strong>수익 미보장</strong>: 계산 예시와 ‘한 달 예상 수익’은 가정에 기반한 값이며 수익을 보장하지 않습니다.</li>
        <li><strong>광고·제휴 고지</strong>: 이 사이트에는 Google AdSense 광고와 제휴 링크가 포함될 수 있으며, 이를 통해 일정 수수료를 받을 수 있습니다.</li>
        <li><strong>문의·정정</strong>: 오류 제보와 정정 요청은 <a href="contact.html">문의 페이지</a>의 공개 이슈 트래커로 받습니다.</li>
      </ul>
      <p>자세한 내용은 <a href="about.html">소개·편집 원칙</a>과 <a href="disclaimer.html">면책·제휴 고지</a>에서 확인할 수 있습니다.</p>
    </div>
  </div>
</section>

<section class="section alt">
  <div class="wrap narrow">
    <div class="sec-head"><div><p class="eyebrow">자주 묻는 질문</p><h2>자주 묻는 질문</h2></div></div>
    <div class="faq-list">{faq_html}</div>
  </div>
</section>
{next_steps("index")}
{ad_slot("bottom-multiplex", "홈 · 맨 아래 추천 광고")}
"""
    return head(
        "index",
        f"{BRAND} | 온라인 부업 정보·규정 정리",
        f"온라인 부업 방법 36가지와 국내외 플랫폼의 수수료·정산·정책 변경을 공개 자료로 확인해 정리하는 정보 제공 사이트입니다. 모든 수치에 출처와 확인일을 표기하며 수익을 보장하지 않습니다.",
        "",
        ld,
    ) + body + footer()


def json_str(s):
    import json
    return json.dumps(s, ensure_ascii=False)


# ─────────────────────────── PLAYBOOKS ───────────────────────────
def render_bep(p):
    bep = p.get("bep")
    if not bep:
        return ""
    rows = "".join(
        f"<tr><th scope=\"row\">{esc(a)}</th><td><strong>{esc(b)}</strong></td><td>{esc(c)}</td><td>{esc(d)}</td><td><strong class=\"bep-net\">{esc(e)}</strong></td></tr>"
        for a, b, c, d, e in bep["rows"]
    )
    return f"""<section class="pb-sec pb-bep"><h3>목표 한 달 돈별로 필요한 양 (본전 계산)</h3>
        <p class="bep-basis"><span class="pill group-pill">기준</span> {esc(bep['basis'])}</p>
        <div class="table-wrap"><table class="data-table compact bep-table"><thead><tr><th>목표 한 달 돈</th><th>한 달 필요량</th><th>하루 필요량</th><th>원가·수수료 (가정)</th><th>실제 받는 돈 (가정)</th></tr></thead><tbody>{rows}</tbody></table></div>
        <p class="note">{esc(bep['note'])}</p>
      </section>"""


def render_template(p):
    tpl = p.get("template")
    if not tpl:
        return ""
    code = "\n".join(tpl["lines"])
    return f"""<section class="pb-sec pb-tpl"><h3>바로 쓰는 복사 템플릿</h3>
        <div class="tpl-box">
          <div class="tpl-head"><span class="pill group-pill">{esc(tpl['kind'])}</span><strong>{esc(tpl['title'])}</strong><button class="btn small ghost tpl-copy" type="button" data-copy>복사</button></div>
          <pre class="tpl-pre"><code>{esc(code)}</code></pre>
          <p class="tpl-tip">{esc(tpl['tip'])}</p>
        </div>
      </section>"""


def render_pitfalls(p):
    pits = p.get("pitfalls") or []
    if not pits:
        return ""
    items = "".join(
        f"<li><div class=\"pit-trap\"><span class=\"pit-badge\">실수</span><strong>{esc(t)}</strong></div>"
        f"<div class=\"pit-fix\"><span class=\"pit-badge fix\">고치기</span><p>{esc(f)}</p></div></li>"
        for t, f in pits
    )
    return f"""<section class="pb-sec pb-pit"><h3>자주 하는 실수와 고치는 법</h3><ol class="pit-list">{items}</ol></section>"""


def render_journey(p):
    """가입 → 올리기 → 돈 받기 3단계 + 통장 연결 + 공식 바로가기 CTA."""
    j = JOURNEY[p["id"]]
    ez = EASY_PB[p["id"]]
    signup_url = WIZ_SIGNUP_URL[p["id"]]
    steps_meta = [("s1", "1단계", "가입 조건 확인하고 준비하기", j["step1"]),
                  ("s2", "2단계", "첫 결과물 점검 후 올리기", j["step2"]),
                  ("s3", "3단계", "정산 계좌·세금 정보 확인", j["step3"])]
    cards = ""
    for key, badge_, label, st in steps_meta:
        lis = "".join(
            f'<li><label class="pj-check"><input type="checkbox" data-cl="pb|{p["id"]}|{key}|{i}">'
            f'<span>{esc(txt)}</span></label></li>'
            for i, txt in enumerate(st["items"])
        )
        cards += (
            f'<li class="pj-step pj-{key}">'
            f'<div class="pj-step-head"><span class="pj-badge">{badge_}</span><span class="pj-label">{esc(label)}</span></div>'
            f'<p class="pj-sub">{esc(st["t"])}</p>'
            f'<ul class="pj-list">{lis}</ul></li>'
        )
    accs = "".join(
        f'<li><div class="pj-acc-txt"><strong>{esc(a["n"])}</strong><p>{esc(a["d"])}</p></div>'
        f'<a class="btn small ghost" href="{esc(a["u"])}" target="_blank" rel="noopener noreferrer">{esc(a["c"])}</a></li>'
        for a in j.get("accounts", [])
    )
    acc_html = ""
    if accs:
        acc_html = (
            '<div class="pj-accounts"><h4>정산 계좌·세금 정보</h4>'
            f'<ul class="pj-acc-list">{accs}</ul>'
            '<p class="pj-acc-note">계좌 예금주와 영문 이름은 사이트 계정과 같아야 하며, 세금 정보(외국 수익 세금 서류 등)와 받을 계좌를 모두 등록해야 정산을 받을 수 있습니다. 자세한 순서는 <a href="guides.html#g-account-setup">정산 계좌 도움말</a>.</p></div>'
        )
    links = j["links"]
    main = (f'<a class="btn primary pj-cta-main" href="{esc(links[0][1])}" target="_blank" rel="noopener noreferrer">{esc(links[0][0])}</a>')
    subs = "".join(
        f'<a class="btn ghost pj-cta-sub" href="{esc(u)}" target="_blank" rel="noopener noreferrer">{esc(lbl)}</a>'
        for lbl, u in links[1:]
    )
    common = (
        '<div class="pj-common" aria-label="공통 정산 계좌 안내"><span class="pj-common-t">공통 정산 계좌 안내</span>'
        '<a href="https://www.payoneer.com/ko/" target="_blank" rel="noopener noreferrer">페이오니어 미국 계좌 안내 ↗</a>'
        '<a href="https://wise.com/kr/" target="_blank" rel="noopener noreferrer">와이즈 계좌 안내 ↗</a>'
        '<a href="https://www.paypal.com/kr/home" target="_blank" rel="noopener noreferrer">페이팔 계좌 안내 ↗</a>'
        '<a href="https://www.irs.gov/forms-pubs/about-form-w-8-ben" target="_blank" rel="noopener noreferrer">외국 수익 세금 서류 안내 ↗</a>'
        '<a href="guides.html#g-account-setup">정산 계좌 도움말 →</a></div>'
    )
    return f"""<section class="pb-sec pb-journey" aria-label="가입 → 올리기 → 정산 3단계">
        <div class="pj-head">
          <h3>가입 → 올리기 → 정산 확인 3단계</h3>
          <div class="pj-progress" data-pj-progress="{p['id']}">
            <span class="pj-bar" aria-hidden="true"><i></i></span>
            <b class="pj-pct">0%</b><small class="pj-count">0 / 0 완료</small>
            <button class="pj-reset" type="button" data-pj-reset="{p['id']}" aria-label="이 안내서 체크 지우기">처음부터</button>
          </div>
        </div>
        <p class="pj-intro">각 항목을 체크하면 진행률이 이 기기에 저장됩니다. 아래 초록 버튼으로 공식 가입 페이지를 새 창에서 엽니다.</p>
        <div class="pj-signup" data-pj-signup="{p['id']}">
          <p class="pj-signup-title">공식 가입 페이지 안내</p>
          <a class="btn primary pj-signup-btn" href="{esc(signup_url)}" target="_blank" rel="noopener noreferrer" data-pj-signup-link="{p['id']}">공식 가입 페이지 열기 ↗</a>
          <p class="pj-signup-site">가입할 곳: <b>{esc(ez['signup_site'])}</b> · 새 창으로 열려요</p>
          <p class="pj-signup-help">새 창에서 가입을 마쳤다면 이 화면으로 돌아와 아래 <b>[가입 확인 · 다음 단계]</b> 버튼을 누르세요.</p>
          <button type="button" class="btn wz-check pj-signup-next" data-pj-next="{p['id']}">가입 확인 · 다음 단계</button>
        </div>
        <ol class="pj-steps">{cards}</ol>
        {acc_html}
        {common}
        <div class="pj-cta" aria-label="공식 사이트 링크">{main}{subs}</div>
      </section>"""


def render_ai_box(p):
    ez = EASY_PB[p["id"]]
    return f'''<div class="pb-ai" data-ai-box="{p['id']}">
  <div class="pb-ai-head">
    <span class="pb-ai-badge">AI 활용 예시</span>
    <strong>{esc(ez['name'])}</strong>
  </div>
  <p class="pb-ai-lead">아래 ‘AI에게 시킬 말’을 복사해서 ChatGPT·Claude·피클AI에 그대로 붙여넣으세요. AI가 쓸 글·그림·순서를 다 만들어 줘요.</p>
  <pre class="pb-ai-prompt" id="aiPrompt-{p['id']}"><code>{esc(ez['prompt'])}</code></pre>
  <div class="pb-ai-actions">
    <button class="btn small primary pb-ai-copy" type="button" data-ai-copy="{p['id']}">AI에게 시킬 말 복사</button>
    <a class="btn small njob-btn" href="pipeline.html?start={p['id']}">이 방법 시작 순서 보기 →</a>
    <a class="btn small ghost" href="https://chatgpt.com/" target="_blank" rel="noopener noreferrer">ChatGPT 열기 ↗</a>
    <a class="btn small ghost" href="https://claude.ai/new" target="_blank" rel="noopener noreferrer">Claude 열기 ↗</a>
  </div>
  <p class="pb-ai-tip">피클AI에 시키고 싶다면? 복사한 말을 피클AI 채팅창에 그대로 붙여넣고 보내면 돼요.</p>
</div>'''


def render_playbook(p):
    ez = EASY_PB[p["id"]]
    numbers = "".join(
        f"<tr><th>{esc(a)}</th><td><strong>{esc(b)}</strong></td><td>{esc(c)}</td></tr>"
        for a, b, c in p["numbers"]
    )
    steps = "".join(
        f'<li><h4>{esc(t)}</h4><p>{esc(d)}</p></li>' for t, d in p["steps"]
    )
    failures = "".join(f"<li>{esc(x)}</li>" for x in p["failures"])
    today = "".join(
        f'<li><label class="pj-check"><input type="checkbox" data-cl="pb|{p["id"]}|today|{i}"><span>{esc(x)}</span></label></li>'
        for i, x in enumerate(p["today"])
    )
    unit_rows = "".join(f"<li>{esc(x)}</li>" for x in p["unit"]["rows"])
    sources = "".join(
        f'<a href="{esc(u)}" target="_blank" rel="noopener nofollow">{esc(n)} ↗</a>' for n, u in p["sources"]
    )
    structure = "".join(f"<p>{x}</p>" for x in p["structure"])
    g = p.get("group", "platform")
    gl = p.get("glance", {})
    search_blob = " ".join([
        ez["name"], ez["desc"], ez["prompt"], p["title"], p["tagline"], p["category"], GROUP_LABEL.get(g, ""),
        strip_tags(p["summary"]), p["meta"]["capital"], p["meta"].get("earn", ""),
        gl.get("bottleneck", ""),
        " ".join(a + " " + b for a, b, c in p["numbers"]),
        " ".join(x + " " + y for x, y in p.get("pitfalls", [])),
        p.get("template", {}).get("title", ""),
    ]).lower()
    return f"""<article class="playbook cat-{g}" id="pb-{p['id']}" data-group="{g}" data-pb="{p['id']}" data-search="{esc(search_blob)}">
  <header class="pb-head">
    <div class="pb-head-top">
      {icon_svg(g)}
      <div class="pb-kicker"><span class="num">{p['no']:02d}</span><span class="pill group-pill">{esc(GROUP_LABEL.get(g, g))}</span><span class="pill ghost">{esc(p['category'])}</span></div>
      <div class="pb-pipe">{pipe_toggle_html(p['id'])}</div>
    </div>
    <h2>{esc(ez['name'])}</h2>
    <p class="pb-orig">{esc(p['title'])}</p>
    <p class="pb-tagline">{esc(p['tagline'])}</p>
    <div class="pb-kpis">
      <span class="kpi-chip"><i>한 달 예상 수익(가정)</i><b>{esc(ez['earn'])}</b></span>
      <span class="kpi-chip"><i>처음 드는 돈</i><b>{esc(p['meta']['capital'])}</b></span>
      <span class="kpi-chip"><i>어려운 정도</i><b>{esc(ez['diff'])}</b></span>
      <span class="kpi-chip"><i>첫 수익까지</i><b>{esc(p['meta']['first'])}</b></span>
    </div>
    <dl class="pb-meta">
      <div><dt>처음 드는 돈</dt><dd>{esc(p['meta']['capital'])}</dd></div>
      <div><dt>첫 수익까지</dt><dd>{esc(p['meta']['first'])}</dd></div>
      <div><dt>어려운 정도</dt><dd>{esc(ez['diff'])}</dd></div>
      <div><dt>조심할 점</dt><dd>{esc(p['meta']['risk'])}</dd></div>
    </dl>
  </header>
  {render_ai_box(p)}
  <details class="pb-body" open>
    <summary>쉬운 안내서 펼치기 / 접기</summary>
    <div class="pb-inner">
      <div class="pb-intro">{p['summary']}</div>
      {render_journey(p)}
      {render_bep(p)}
      {render_template(p)}
      {render_pitfalls(p)}
      <section class="pb-sec"><h3>자세한 순서</h3><ol class="step-list">{steps}</ol></section>
      <section class="pb-sec"><h3>오늘 바로 할 일 <small class="pj-sec-hint">체크하면 저장돼요</small></h3><ul class="check-list cl-check">{today}</ul></section>
      <details class="pb-fold"><summary>돈이 어디서 나오는지 · 숫자 자세히 보기</summary>
        <div class="pb-fold-inner">
          <section class="pb-sec"><h3>돈은 어디서 나오나요</h3>{structure}</section>
          <section class="pb-sec"><h3>꼭 알아야 할 숫자</h3>
            <div class="table-wrap"><table class="data-table compact"><thead><tr><th>항목</th><th>값</th><th>비고</th></tr></thead><tbody>{numbers}</tbody></table></div>
          </section>
          <section class="pb-sec"><h3>{esc(p['unit']['title'])}</h3>
            <div class="unit-box"><ul>{unit_rows}</ul><p class="note">{esc(p['unit']['note'])}</p></div>
          </section>
        </div>
      </details>
      <details class="pb-fold"><summary>조심할 점 · 세금 · 자동화 · 출처 보기</summary>
        <div class="pb-fold-inner">
          <section class="pb-sec"><h3>실수하기 쉬운 점</h3><ul class="warn-list">{failures}</ul></section>
          <div class="pb-two">
            <section class="pb-sec"><h3>세금·돈 받기</h3><p>{esc(p['tax'])}</p></section>
            <section class="pb-sec"><h3>AI·자동화로 되는 것</h3><p>{esc(p['automation'])}</p></section>
          </div>
          <section class="pb-sec pb-sources"><h3>출처</h3><div class="source-links">{sources}</div></section>
        </div>
      </details>
    </div>
  </details>
</article>
"""


def build_playbooks():
    from collections import Counter
    counts = Counter(p["group"] for p in PLAYBOOKS)
    tabs = [("", "전체", len(PLAYBOOKS))] + [(g, GROUP_LABEL[g], counts.get(g, 0)) for g in GROUP_ORDER]
    tabs_html = "".join(
        f'<button class="pb-tab{" active" if g == "" else ""}" type="button" role="tab" aria-selected="{"true" if g == "" else "false"}" data-group="{g}">{esc(label)} <em>{n}</em></button>'
        for g, label, n in tabs
    )
    toc = "".join(
        f'<a href="#pb-{p["id"]}" data-group="{p["group"]}"><span>{p["no"]:02d}</span>{esc(p["title"].split(" — ")[0])}</a>' for p in PLAYBOOKS
    )
    _pb_parts = []
    for _i, _p in enumerate(PLAYBOOKS, 1):
        _pb_parts.append(render_playbook(_p))
        if _i in (12, 24):
            _pb_parts.append(ad_slot("in-article", f"플레이북 {_i}편 간격 · 인아티클", inline=True))
    arts = "".join(_pb_parts)
    ld = f"""<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"CollectionPage","name":"부업 방법 36가지 — 온라인 부업 안내서","description":"온라인 부업 방법 36가지를 공개 자료와 공식 안내로 정리한 안내서. 방법별 준비물, 예상 기간, 손익분기 계산과 출처를 표기합니다.","inLanguage":"ko","url":"{SITE_URL}/playbooks.html","hasPart":[{{"@type":"ItemList","numberOfItems":{len(PLAYBOOKS)},"itemListElement":[{",".join('{"@type":"ListItem","position":%d,"name":%s,"url":"%s/playbooks.html#pb-%s"}' % (p['no'], json_str(p['title']), SITE_URL, p['id']) for p in PLAYBOOKS)}]}}]}}
</script>"""
    body = page_hero(
        "부업 방법 36가지 · 온라인 부업 안내서",
        f"온라인 부업 방법 {len(PLAYBOOKS)}가지 안내서",
        "방법마다 맨 위 <strong>‘AI 활용 예시’</strong> 상자에서 AI에게 시킬 말을 복사할 수 있습니다. 각 방법은 ① 가입 준비 → ② 결과물 작성·점검 → ③ 정산 계좌 확인 순서로 정리했고, 모든 수치에는 공식 출처와 확인일을 표기했습니다. 특정 플랫폼의 공식 안내가 아니므로 가입 전 원문을 함께 확인하세요.",
        f'<div class="easy-usage">'
        f'<div class="eu-item"><b>1</b><span><strong>‘AI에게 시킬 말 복사’ 누르기</strong><small>카드 맨 위 상자에 있습니다</small></span></div>'
        f'<div class="eu-item"><b>2</b><span><strong>ChatGPT·Claude 등 AI에 붙여넣기</strong><small>초안을 만들 때 참고용으로 사용</small></span></div>'
        f'<div class="eu-item"><b>3</b><span><strong>‘이 방법 시작 순서 보기’ 누르기</strong><small>4단계 준비 순서 확인</small></span></div>'
        f'</div>'
        f'<div class="toc" aria-label="부업 방법 목차">{toc}</div>',
    ) + ad_slot("top-leaderboard", "부업 방법 · 맨 위 배너") + f"""<section class="section tight" id="glance"><div class="wrap">
  <div class="sec-head">
    <div><p class="eyebrow">한눈에 보기</p><h2>한눈에 보는 {len(PLAYBOOKS)}가지 방법 비교표</h2></div>
    <p class="sec-desc">방법 이름·종류·처음 드는 돈·어려운 정도·첫 수익까지·한 달 예상 수익(가정)·가장 어려운 점을 한 줄씩 비교합니다. 위 버튼을 누르면 조건에 맞는 방법만 표시되고, 줄을 누르면 그 방법의 안내서로 이동합니다.</p>
  </div>
  {build_glance_board('playbooks')}
</div></section>""" + f"""<section class="section tight"><div class="wrap">
  <div class="pb-toolbar" id="pbToolbar">
    <div class="pb-tabs" role="tablist" aria-label="플레이북 카테고리 필터">{tabs_html}</div>
    <div class="pb-tools">
      <div class="pb-search">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/></svg>
        <input id="pbSearch" type="search" placeholder="찾고 싶은 말: 미리캔버스, 35%, 쇼츠, 메리츠, AI, 자동화" aria-label="부업 방법 키워드 검색" autocomplete="off">
      </div>
      <span class="muted" id="pbCount">총 {len(PLAYBOOKS)}편</span>
      <button class="btn small ghost" id="toggleAllPb" type="button">모두 접기 / 펼치기</button>
    </div>
  </div>
  <div class="pb-progress-strip" id="pbGlobalProgress" aria-live="polite">
    <div class="pg-txt"><strong>전체 체크한 것</strong><span id="pbGlobalCount">0 / 0 항목 완료</span></div>
    <span class="pg-bar" aria-hidden="true"><i id="pbGlobalBar"></i></span>
    <b id="pbGlobalPct">0%</b>
    <button class="btn small ghost" id="pbGlobalReset" type="button">전체 지우기</button>
  </div>
  <p class="empty-note" id="pbEmpty" hidden>조건에 맞는 플레이북이 없습니다. 다른 키워드나 카테고리를 선택해 보세요.</p>
  <div id="pbList">{arts}</div>
</div></section>""" + next_steps("playbooks") + ad_slot("bottom-multiplex", "플레이북 · 본문 끝 푸터 위")
    return head(
        "playbooks",
        f"부업 방법 {len(PLAYBOOKS)}가지 — 온라인 부업 안내서 | {BRAND}",
        f"온라인 부업 방법 {len(PLAYBOOKS)}가지를 공개 자료와 공식 안내로 정리한 안내서입니다. 방법마다 준비물, 첫 수익까지 걸리는 기간, 손익분기 계산, AI 활용 예시와 출처를 담았습니다.",
        "playbooks.html",
        ld,
    ) + body + footer()


# ─────────────────────────── PIPELINE BUILDER PAGE ───────────────────────────
WIZ_UPLOAD_URL = {
    "kdp-niche": "https://kdp.amazon.com/",
    "stock-assets": "https://designhub.miricanvas.com/",
    "ai-tools-recurring": "https://blog.naver.com/",
    "b2b-saas": "https://blog.naver.com/",
    "digital-templates": "https://gumroad.com/",
    "flipping": "https://www.tistory.com/",
    "ai-agent-pipeline": "https://n8n.io/",
    "youtube-shopping": "https://studio.youtube.com/",
    "domestic-cpa": "https://blog.naver.com/",
    "travel-ota": "https://blog.naver.com/",
    "adsense-media": "https://blog.naver.com/",
    "lead-cpa": "https://blog.naver.com/",
    "knowledge-products": "https://kmong.com/",
    "minc-designhub": "https://designhub.miricanvas.com/",
    "meritz-partners": "https://meritzpartners.com/",
    "replyalba-cpa": "https://blog.naver.com/",
    "youtube-shorts-longform": "https://studio.youtube.com/",
    "instagram-dm": "https://www.instagram.com/",
    "threads-funnel": "https://www.threads.com/",
    "naver-kin-expert": "https://expert.naver.com/",
    "naver-blog": "https://blog.naver.com/",
    "kmong-taling": "https://kmong.com/",
    "overseas-dropship": "https://sell.smartstore.naver.com/",
    "emoticon-creator": "https://emoticonstudio.kakao.com/",
    "webnovel-serialization": "https://www.munpia.com/",
    "ai-creative-outsourcing": "https://kmong.com/",
    "cold-email-leadgen": "https://instantly.ai/",
    "newsletter-community": "https://stibee.com/",
    "research-panel": "https://www.panel.co.kr/",
    "gov-grant-contest": "https://www.k-startup.go.kr/",
    "ai-micro-saas": "https://n8n.io/",
    "ai-automation-agency": "https://n8n.io/",
    "ai-music-stock": "https://suno.com/",
    "ai-virtual-model": "https://on-model.com/pricing",
    "ai-narration-dubbing": "https://elevenlabs.io/",
    "ai-prompt-templates": "https://promptbase.com/sell",
}
for _p in PLAYBOOKS:
    assert _p["id"] in WIZ_UPLOAD_URL, "올리기 주소 누락: %s" % _p["id"]


# 36개 부업 모두 — 각 플랫폼의 실제 공식 회원가입/시작 페이지 (2026-12-20 공식 페이지 링크로 확인)
#   가입 버튼은 외부 사이트이므로 target="_blank" rel="noopener noreferrer"로 새 창에서 연다.
WIZ_SIGNUP_URL = {
    "kdp-niche": "https://kdp.amazon.com/signup",
    "stock-assets": "https://designhub.miricanvas.com/sign-up",
    "ai-tools-recurring": "https://elevenlabs.io/app/sign-up",
    "b2b-saas": "https://dash.partnerstack.com/signup",
    "digital-templates": "https://gumroad.com/signup",
    "flipping": "https://flippa.com/",
    "ai-agent-pipeline": "https://app.n8n.cloud/register",
    "youtube-shopping": "https://studio.youtube.com/",
    "domestic-cpa": "https://partners.coupang.com/",
    "travel-ota": "https://partner.myrealtrip.com/welcome/marketing_partner",
    "adsense-media": "https://www.google.com/adsense/start/",
    "lead-cpa": "https://tenping.kr/Member/Certify",
    "knowledge-products": "https://kmong.com/signup",
    "minc-designhub": "https://designhub.miricanvas.com/sign-up",
    "meritz-partners": "https://meritzpartners.com/",
    "replyalba-cpa": "https://replyalba.com/main/reg.step1.php",
    "youtube-shorts-longform": "https://studio.youtube.com/",
    "instagram-dm": "https://www.instagram.com/accounts/emailsignup/",
    "threads-funnel": "https://www.threads.com/signup",
    "naver-kin-expert": "https://expert.naver.com/mobile/expert/account/join/hub",
    "naver-blog": "https://nid.naver.com/account/signup/term",
    "kmong-taling": "https://kmong.com/signup",
    "overseas-dropship": "https://accounts.commerce.naver.com/signup?url=https%3A%2F%2Fsell.smartstore.naver.com%2F%23%2Flogin-callback%3FreturnUrl%3Dhttps%253A%252F%252Fsell.smartstore.naver.com%252F%2523%252Fhome%252Fdashboard",
    "emoticon-creator": "https://emoticonstudio.kakao.com/",
    "webnovel-serialization": "https://nssl.munpia.com/newMember",
    "ai-creative-outsourcing": "https://kmong.com/signup",
    "cold-email-leadgen": "https://app.instantly.ai/auth/signup",
    "newsletter-community": "https://stibee.com/join/step01",
    "research-panel": "https://www.panel.co.kr/auth/signup",
    "gov-grant-contest": "https://www.k-startup.go.kr/web/contents/webMEMB_JOIN.do",
    "ai-micro-saas": "https://dashboard.stripe.com/register",
    "ai-automation-agency": "https://app.n8n.cloud/register",
    "ai-music-stock": "https://suno.com/create",
    "ai-virtual-model": "https://app.on-model.com",
    "ai-narration-dubbing": "https://elevenlabs.io/app/sign-up",
    "ai-prompt-templates": "https://promptbase.com/sell",
}
for _p in PLAYBOOKS:
    assert _p["id"] in WIZ_SIGNUP_URL, "가입 주소 누락: %s" % _p["id"]
    assert WIZ_SIGNUP_URL[_p["id"]].startswith("https://"), "가입 주소는 https: %s" % _p["id"]


def wiz_payload():
    pb = {}
    for p in PLAYBOOKS:
        ez = EASY_PB[p["id"]]
        j = JOURNEY[p["id"]]
        g = p.get("group", "platform")
        pb[p["id"]] = {
            "id": p["id"], "no": p["no"], "name": ez["name"], "desc": ez["desc"],
            "line": easy_one_line(ez["desc"]),
            "earn": ez["earn"], "diff": ez["diff"], "prep": ez["prep"],
            "tags": pb_home_tags(p), "popular": p["id"] in HOME_POPULAR,
            "beginner": "beginner" in pb_home_tags(p),
            "first": humanize_text(p["meta"].get("first", "—")),
            "capital": humanize_text(p["meta"].get("capital", "—")),
            "group": g, "groupLabel": GROUP_LABEL.get(g, g),
            "signupSite": ez["signup_site"],
            "signupUrl": WIZ_SIGNUP_URL[p["id"]],
            "signupLine": ez["signup_line"],
            "prompt": ez["prompt"],
            "uploadSite": ez["upload_site"], "uploadUrl": WIZ_UPLOAD_URL[p["id"]], "uploadLine": ez["upload_line"],
            "payoutLine": ez["payout_line"],
            "href": "playbooks.html#pb-" + p["id"],
            "next": ez["next"],
        }
    raw = json.dumps({
        "playbooks": pb,
        "order": EASY_ORDER,
        "starters": [s["pb"] for s in EASY_START],
        "easyStart": EASY_START,
        "homeFilters": [{"key": k, "label": l} for k, l in HOME_FILTERS],
        "steps": WIZ_STEPS,
    }, ensure_ascii=False)
    return raw.replace("</", "<\\/")


def build_pipeline():
    payload = wiz_payload()
    ld = f"""<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"WebPage","name":"온라인 부업 시작 순서 4단계 안내","url":"{SITE_URL}/pipeline.html","inLanguage":"ko","description":"온라인 부업을 한 방법씩 차례로 준비하는 4단계 안내 도구. 공식 가입 페이지 확인 → AI로 초안 만들기 → 결과물 점검 후 올리기 → 정산 계좌·세금 정보 확인 순서."}}
</script>"""
    hero = page_hero(
        "부업 시작 순서 안내 · 4단계",
        "부업 방법을 고르면<br>준비 순서를 4단계로 안내합니다",
        "<strong>부업 방법 36가지</strong>가 필터와 함께 표시됩니다. 방법 하나를 고르면 ① 공식 가입 페이지 확인 → ② AI로 초안 만들기 → ③ 결과물 점검 후 올리기 → ④ 정산 계좌·세금 정보 확인 순서로 안내합니다. ‘했어요’를 누르면 다음 단계가 열리고, 기록은 이 기기에만 저장됩니다.",
        '<div class="pipe-hero-actions">'
        '<a class="btn primary" href="#wizRoot">방법 목록 보기 ↓</a>'
        '<a class="btn ghost" href="playbooks.html">부업 방법 36개 보기</a>'
        '</div>',
    )
    body = hero + ad_slot("top-leaderboard", "시작 순서 안내 · 맨 위 배너") + f"""<div id="wizApp">
<section class="section tight" id="wizRoot" aria-label="순서대로 따라하기">
  <div class="wrap">
    <div class="wiz-summary" id="wizSummary" aria-live="polite"></div>
    <div id="wizMain"></div>
  </div>
</section>

{ad_slot("in-article", "시작 순서 안내 · 단계 사이")}

<section class="section tight">
  <div class="wrap">
    <details class="all-methods" id="wizBackup">
      <summary>내 기록 저장·불러오기 (이 기기에만 저장돼요)</summary>
      <div class="all-methods-body">
        <p class="all-methods-note">휴대폰을 바꾸거나 기록을 지우고 싶을 때만 쓰세요. 보통은 안 눌러도 돼요. 고른 방법과 체크한 내용은 이 기기(브라우저)에만 저장되고 서버로 보내지 않아요.</p>
        <div class="pipe-tools">
          <button class="btn small ghost" id="wizExport" type="button">기록 파일로 내보내기</button>
          <label class="btn small ghost pipe-import-label" for="wizImport">기록 파일 불러오기</label>
          <input id="wizImport" type="file" accept="application/json,.json" hidden>
          <button class="btn small ghost pipe-reset" id="wizReset" type="button">처음부터 다시 하기</button>
        </div>
        <p class="pipe-status" id="wizStatus" role="status" aria-live="polite"></p>
      </div>
    </details>
  </div>
</section>
<script type="application/json" id="wizData">{payload}</script>
</div>""" + next_steps("pipeline") + ad_slot("bottom-multiplex", "시작 순서 안내 · 맨 아래 추천 광고")
    return head(
        "pipeline",
        f"부업 시작 순서 안내 — 4단계 준비 도구 | {BRAND}",
        "부업 방법을 하나 고르면 공식 가입 페이지 확인 → AI로 초안 만들기 → 결과물 점검 후 올리기 → 정산 계좌·세금 정보 확인 순서로 안내하는 무료 도구입니다. 기록은 이 기기에만 저장됩니다.",
        "pipeline.html",
        ld,
    ) + body + footer()


# ─────────────────────────── AFFILIATES ───────────────────────────
MIN_KRW = {
    "coupang-partners": 10000, "naver-brand-connect": 0, "naver-adpost": 50000, "aliexpress-portals": 23000,
    "temu-affiliate": 20000, "adminplus": 0, "tenping": 5000, "adpick": 50000, "linkprice": 20000,
    "trip-com": 280000, "myrealtrip": 100000, "agoda": 280000, "booking-com": 140000, "klook": 210000,
    "partnerstack": 7000, "impact-com": 0, "cj-affiliate": 70000, "amazon-associates": 14000,
    "clickbank": 14000, "lemon-squeezy": 0, "writesonic": 35000, "jasper": 35000, "synthesia": 45000,
    "elevenlabs": 0, "semrush": 0, "hubspot": 0, "shopify-affiliate": 0, "surfer-seo": 0, "google-adsense": 0,
    "meritz-partners": 0, "replyalba": 30000, "dbdbdeep": 30000, "leaderscpa": 0, "revu": 0,
    "gangnam-matjip": 10000, "minc-designhub": 100000, "naver-expert": 0, "kmong": 0, "taling": 33333,
    "youtube-shopping": 140000, "youtube-ypp": 140000, "adobe-stock": 0,
    "naver-smartstore": 0, "kakao-emoticon": 0, "line-creators": 15000, "munpia": 0, "naver-series": 0,
    "stibee": 0, "substack": 0, "soomgo": 0, "hri-panel": 0, "embrain-panel": 10000,
    "n8n": 160000, "make": 140000, "heygen": 140000, "descript": 0, "gamma": 0, "canva-creators": 14000, "promptbase": 42000,
}


def aff_check3(a):
    """가입 3줄 체크 — 준비물 · 승인 팁 · 정산 방식."""
    lk = AFF_LINKS[a["id"]]
    return (f'<div class="aff-check3">'
            f'<p><span class="ac-key">준비물</span><span>{esc(lk["prep"])}</span></p>'
            f'<p><span class="ac-key">승인 팁</span><span>{esc(lk["tip"])}</span></p>'
            f'<p><span class="ac-key">정산 방식</span><span>{esc(a["payout_cycle"])} · 최소 {esc(a["min_payout"])}</span></p>'
            f'</div>')


def aff_cta(a, cls="aff-cta"):
    lk = AFF_LINKS[a["id"]]
    label = lk.get("label", "공식 신청 페이지 ↗")
    return f'<a class="btn primary {cls}" href="{esc(lk["url"])}" target="_blank" rel="noopener noreferrer">{esc(label)}</a>'


def render_aff_card(a):
    min_krw = MIN_KRW.get(a["id"], 0)
    prose = "".join(f"<li>{esc(x)}</li>" for x in a["pros"])
    cons = "".join(f"<li>{esc(x)}</li>" for x in a["cons"])
    notes = "".join(f"<li>{esc(x)}</li>" for x in a["notes"])
    src2 = f' · <a href="{esc(a["source_url2"])}" target="_blank" rel="noopener nofollow">보조 출처 ↗</a>' if a.get("source_url2") else ""
    detail = f"""<div class="aff-detail" hidden>
  {aff_check3(a)}
  <div class="aff-cta-row">{aff_cta(a)}</div>
  <p class="aff-quick">{esc(a['rate_note'])}</p>  <dl class="detail-dl">
    <div><dt>수수료율</dt><dd>{esc(a['rate_display'])}</dd></div>
    <div><dt>쿠키·인정 기간</dt><dd>{esc(a['cookie_display'])}</dd></div>
    <div><dt>정산 주기</dt><dd>{esc(a['payout_cycle'])}</dd></div>
    <div><dt>최소 지급액</dt><dd>{esc(a['min_payout'])}</dd></div>
    <div><dt>정산 통화</dt><dd>{esc(a['currency'])}</dd></div>
    <div><dt>초기 자본</dt><dd>{esc(CAPITAL_LABEL[a['capital']])} — {esc(a['capital_note'])}</dd></div>
    <div><dt>영어 필요</dt><dd>{esc(ENGLISH_LABEL[a['english']])}</dd></div>
    <div><dt>심사 난이도</dt><dd>{esc(DIFFICULTY_LABEL[a['difficulty']])}</dd></div>
    <div><dt>수익 형태</dt><dd>{esc(EARN_LABEL[a['earn_type']])}</dd></div>
    <div><dt>유형</dt><dd>{esc(a['type'])}</dd></div>
  </dl>
  <h4>승인·가입 조건</h4><p>{esc(a['approval'])}</p>
  <div class="two-col"><div><h4>장점</h4><ul class="pro-list">{prose}</ul></div><div><h4>주의사항</h4><ul class="con-list">{cons}</ul></div></div>
  <h4>운영 메모</h4><ul class="note-list">{notes}</ul>
  <p class="aff-source">출처: <a href="{esc(a['source_url'])}" target="_blank" rel="noopener nofollow">{esc(a['source_name'])} ↗</a>{src2}<br>확인일 {esc(a['verified'])} · 조건은 변경될 수 있으니 신청 전 공식 공지 확인</p>
</div>"""
    return f"""<article class="aff-card cat-{a['category']}" id="aff-{a['id']}" data-category="{a['category']}" data-capital="{a['capital']}" data-english="{a['english']}" data-difficulty="{a['difficulty']}" data-currency="{a['currency']}" data-earn="{a['earn_type']}" data-rate="{a['rate_num']}" data-cookie="{a['cookie_days']}" data-min="{min_krw}" data-name="{esc(a['name'])}">
  <div class="aff-top">
    <div class="aff-id">{icon_svg(a['category'])}<div class="aff-id-txt"><span class="pill group-pill">{esc(CATEGORY_LABEL[a['category']])}</span><p class="aff-provider">{esc(a['provider'])} · {esc(a['type'])}</p></div></div>
    <span class="badges">{badge(DIFFICULTY_LABEL[a['difficulty']], 'diff-' + a['difficulty'])}{badge(EARN_LABEL[a['earn_type']], 'earn-' + a['earn_type'])}</span>
  </div>
  <h3>{esc(a['name'])}</h3>
  <p class="aff-rate">{esc(a['rate_display'])}</p>
  <p class="aff-rate-note">{esc(a['rate_note'])}</p>
  <div class="kpi-strip">
    <span class="kpi-chip"><i>예상 수익</i><b>{esc(a['rate_display'])}</b></span>
    <span class="kpi-chip"><i>초기 비용</i><b>{esc(CAPITAL_LABEL[a['capital']])}</b></span>
    <span class="kpi-chip"><i>난이도</i><b>{esc(DIFFICULTY_LABEL[a['difficulty']])}</b></span>
    <span class="kpi-chip"><i>정산 통화</i><b>{esc(a['currency'])}</b></span>
    <span class="kpi-chip"><i>쿠키</i><b>{esc(a['cookie_display'])}</b></span>
    <span class="kpi-chip"><i>최소 지급</i><b>{esc(a['min_payout'])}</b></span>
  </div>
  {aff_check3(a)}
  <div class="aff-cta-row">
    {aff_cta(a)}
    <button class="btn small ghost aff-open" type="button" data-target="aff-{a['id']}">상세 조건 보기</button>
  </div>
  {detail}
</article>
"""


def build_affiliates():
    _aff_parts = []
    _aff_mid = (len(AFFILIATES) + 1) // 2
    for _i, _a in enumerate(AFFILIATES, 1):
        _aff_parts.append(render_aff_card(_a))
        if _i == _aff_mid:
            _aff_parts.append(ad_slot("in-article", f"제휴 DB · {_i}번째 카드 뒤 카드 그리드 중간", inline=True,
                                      extra_cls="ad-slot--in-grid"))
    cards = "".join(_aff_parts)
    from collections import Counter
    cc = Counter(a["category"] for a in AFFILIATES)
    cat_order = [c for c in ["domestic", "travel", "creator", "finance", "global", "ads"] if cc.get(c)]
    hero_cats = "".join(
        f'<a class="hero-cat cat-{c}" href="affiliates.html?category={c}">{icon_svg(c)}<span>{esc(CATEGORY_LABEL[c])} <b>{cc[c]}</b></span></a>'
        for c in cat_order
    )
    # select 옵션
    def opts(d):
        return "".join(f'<option value="{k}">{v}</option>' for k, v in d.items())
    cat_opts = opts(CATEGORY_LABEL)
    cap_opts = opts(CAPITAL_LABEL)
    eng_opts = opts(ENGLISH_LABEL)
    diff_opts = opts(DIFFICULTY_LABEL)
    earn_opts = opts(EARN_LABEL)
    body = page_hero(
        "제휴 채널 안내 · 수수료·정산 조건 비교",
        "제휴 채널 목록 — 수수료·정산 조건을 한눈에",
        f"<strong>{len(AFFILIATES)}곳</strong>의 제휴 채널마다 <strong>수수료율, 링크 유지 기간, 최소 지급액, 가입 조건, 장점과 주의사항</strong>을 공개 자료 확인일 {VERIFIED} 기준으로 정리했습니다. 카드마다 <strong>가입 3줄 체크(준비물·승인 팁·정산 방식)</strong>와 <strong>공식 신청 페이지</strong> 링크가 있습니다. 처음 드는 돈·영어 필요 여부·가입 난이도로 걸러 볼 수 있습니다.",
        f'<div class="hero-cats" aria-label="종류별 채널 수">{hero_cats}</div>',
    ) + ad_slot("top-leaderboard", "제휴 채널 안내 · 맨 위 배너") + f"""<section class="section tight"><div class="wrap">
  <form class="filter-panel" id="affFilters" onsubmit="return false" aria-label="사이트 찾기">
    <div class="filter-search">
      <label for="affSearch">찾고 싶은 말</label>
      <input id="affSearch" type="search" placeholder="예: 쿠팡, 여행, 매달 반복, 달러, 링크 기억 30일" autocomplete="off">
    </div>
    <div class="filter-grid">
      <div><label for="fCategory">어떤 종류</label><select id="fCategory"><option value="">전체</option>{cat_opts}</select></div>
      <div><label for="fCapital">처음 드는 돈</label><select id="fCapital"><option value="">전체</option>{cap_opts}</select></div>
      <div><label for="fEnglish">영어 필요해요?</label><select id="fEnglish"><option value="">전체</option>{eng_opts}</select></div>
      <div><label for="fDifficulty">가입 쉬운 정도</label><select id="fDifficulty"><option value="">전체</option>{diff_opts}</select></div>
      <div><label for="fCurrency">받는 돈 종류</label><select id="fCurrency"><option value="">전체</option><option value="KRW">KRW</option><option value="USD">USD</option><option value="USD/KRW">USD/KRW</option><option value="KRW/USD">KRW/USD</option><option value="KRW/JPY">KRW/JPY</option><option value="JPY">JPY</option><option value="EUR">EUR</option></select></div>
      <div><label for="fEarn">수익 방식</label><select id="fEarn"><option value="">전체</option>{earn_opts}</select></div>
      <div><label for="fSort">순서</label><select id="fSort">
        <option value="default">기본 순서</option>
        <option value="rate">받는 돈 큰 순</option>
        <option value="cookie">링크 기억 긴 순</option>
        <option value="min">최소 지급액 적은 순</option>
        <option value="name">이름 가나다순</option>
      </select></div>
    </div>
    <div class="filter-foot"><span id="affCount" class="muted">총 {len(AFFILIATES)}곳</span><button type="reset" class="btn small ghost" id="affReset">다시 고르기</button></div>
  </form>
  <div class="aff-grid" id="affGrid">{cards}</div>
  <p class="empty-note" id="affEmpty" hidden>조건에 맞는 채널이 없습니다. 필터를 줄여 보세요.</p>
</div></section>
<dialog class="drawer" id="affDrawer" aria-labelledby="drawerTitle">
  <div class="drawer-head"><div><p class="eyebrow" id="drawerEyebrow">제휴 채널 상세</p><h3 id="drawerTitle">채널</h3></div><button class="drawer-close" type="button" id="drawerClose" aria-label="닫기">✕</button></div>
  <div class="drawer-body" id="drawerBody"></div>
</dialog>
""" + next_steps("affiliates") + ad_slot("bottom-multiplex", "제휴 DB · 본문 끝 푸터 위")
    ld = f"""<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"CollectionPage","name":"제휴 채널 목록 59곳 — 수수료·정산 조건 비교","description":"국내외 제휴 채널 59곳의 수수료율, 링크 유지 기간, 최소 지급액, 가입 조건을 공개 자료 확인일 기준으로 정리한 목록입니다.","inLanguage":"ko","url":"{SITE_URL}/affiliates.html","hasPart":[{{"@type":"ItemList","numberOfItems":{len(AFFILIATES)},"itemListElement":[{ ",".join('{"@type":"ListItem","position":%d,"name":%s,"url":"%s/affiliates.html#aff-%s"}' % (i + 1, json_str(a['name']), SITE_URL, a['id']) for i, a in enumerate(AFFILIATES))}]}}]}}
</script>"""
    return head(
        "affiliates",
        f"제휴 채널 목록 {len(AFFILIATES)}곳 — 수수료·정산 조건 비교 | {BRAND}",
        f"국내외 제휴 채널 {len(AFFILIATES)}곳의 수수료율, 링크 유지 기간, 최소 지급액, 가입 조건을 공개 자료 확인일 기준으로 정리한 목록입니다. 조건은 바뀔 수 있으므로 신청 전 공식 안내를 확인해야 합니다.",
        "affiliates.html",
        ld,
    ) + body + footer()


# ─────────────────────────── CALCULATOR ───────────────────────────
def build_calculator():
    body = page_hero(
        "수익 계산기 · 가정 기반 참고 도구",
        "수익 계산기 & 매달 반복 수익 계산",
        "한 달 방문자 수, 링크를 누르는 비율, 상품 금액, 수수료율을 넣으면 <strong>한 달 예상 수익</strong>과 <strong>목표 금액에 필요한 방문자 수</strong>를 계산합니다. 결과는 가정에 기반한 참고값이며 실제 수익을 보장하지 않습니다. 예시 버튼으로 기본값을 불러올 수 있습니다.",
    ) + ad_slot("top-leaderboard", "수익 계산기 · 맨 위 배너") + """<section class="section tight"><div class="wrap">
  <div class="calc-tabs" role="tablist" aria-label="계산기 종류">
    <button class="calc-tab active" role="tab" aria-selected="true" data-tab="tab-traffic" id="tabBtnTraffic" type="button">① 한 번에 받는 수수료 계산</button>
    <button class="calc-tab" role="tab" aria-selected="false" data-tab="tab-recurring" id="tabBtnRecurring" type="button">② 매달 반복 수익 계산</button>
  </div>

  <div class="calc-panel active" id="tab-traffic" role="tabpanel" aria-labelledby="tabBtnTraffic">
    <div class="preset-row" aria-label="자주 쓰는 예시">
      <span class="muted">예시 골라 누르기:</span>
      <button type="button" class="chip-btn" data-preset="coupang">쿠팡 파트너스</button>
      <button type="button" class="chip-btn" data-preset="myrealtrip">마이리얼트립</button>
      <button type="button" class="chip-btn" data-preset="trip">트립닷컴</button>
      <button type="button" class="chip-btn" data-preset="agoda">아고다</button>
      <button type="button" class="chip-btn" data-preset="adsense">구글 광고(방문자형)</button>
    </div>
    <div class="calc-grid">
      <div class="calc-inputs">
        <h3>여기에 숫자를 넣으세요</h3>
        <div class="field"><label for="inAov">손님이 한 번에 사는 금액 (원)</label><input id="inAov" type="number" min="0" step="100" value="30000"></div>
        <div class="field"><label for="inRate">내가 받는 비율 (%)</label><input id="inRate" type="number" min="0" max="100" step="0.1" value="3"></div>
        <div class="field"><label for="inVisitors">한 달에 블로그에 들어오는 사람 수</label><input id="inVisitors" type="number" min="0" step="100" value="10000"></div>
        <div class="field"><label for="inCtr">링크를 누르는 사람 비율 (%) — 들어온 사람 중</label><input id="inCtr" type="number" min="0" max="100" step="0.1" value="5"></div>
        <div class="field"><label for="inCvr">그중 실제로 사는 사람 비율 (%) — 누른 사람 중</label><input id="inCvr" type="number" min="0" max="100" step="0.1" value="3"></div>
        <div class="field"><label for="inCancel">취소·반품 비율 (%)</label><input id="inCancel" type="number" min="0" max="100" step="0.1" value="5"></div>
        <div class="field"><label for="inCost">한 달 사이트·도구 비용 (원)</label><input id="inCost" type="number" min="0" step="1000" value="0"></div>
        <div class="field"><label for="inWithdraw">돈을 뺄 때 드는 비율 (%)</label><input id="inWithdraw" type="number" min="0" max="100" step="0.1" value="0"></div>
        <div class="field"><label for="inTax">세금 비율 (%)</label><input id="inTax" type="number" min="0" max="100" step="0.1" value="3.3"></div>
        <div class="field"><label for="inGoal">목표 한 달 받는 돈 (원)</label><input id="inGoal" type="number" min="0" step="10000" value="1000000"></div>
        <p class="calc-hint">‘구글 광고(방문자형)’를 누르면 광고로 버는 계산으로 바뀝니다. 손님이 한 번에 사는 금액 자리에 <strong>페이지 1천 번당 수익 ÷ 1,000</strong>(예: 4,000원 → 4원)을 넣고, 비율 칸을 100%로 두면 돼요.</p>
      </div>
      <div class="calc-outputs" aria-live="polite">
        <h3>계산 결과</h3>
        <div class="result-hero"><span>한 달에 받는 돈 (예상)</span><strong id="outNet">0원</strong><small id="outNetNote"></small></div>
        <div class="kpi-grid">
          <div class="kpi"><span>한 달 누른 횟수</span><b id="outClicks">0</b></div>
          <div class="kpi"><span>한 달 산 건수</span><b id="outSales">0</b></div>
          <div class="kpi"><span>세금 떼기 전 수수료</span><b id="outGross">0원</b></div>
          <div class="kpi"><span>사이트·도구 비용</span><b id="outCost">0원</b></div>
          <div class="kpi"><span>돈을 뺄 때 든 비용</span><b id="outWithdraw">0원</b></div>
          <div class="kpi"><span>세금으로 나가는 돈</span><b id="outTax">0원</b></div>
          <div class="kpi wide"><span>목표를 위해 필요한 한 달 방문자</span><b id="outNeedVisitors">—</b></div>
          <div class="kpi wide"><span>필요한 누름 · 필요한 판매 건수</span><b id="outNeedDetail">—</b></div>
          <div class="kpi wide"><span>1년으로 바꾸면 받는 돈</span><b id="outAnnual">—</b></div>
        </div>
        <div class="result-bars" id="resultBars" aria-hidden="true"></div>
      </div>
    </div>
  </div>

  <div class="calc-panel" id="tab-recurring" role="tabpanel" aria-labelledby="tabBtnRecurring" hidden>
    <div class="preset-row" aria-label="자주 쓰는 예시">
      <span class="muted">예시 골라 누르기:</span>
      <button type="button" class="chip-btn" data-rpreset="writesonic">Writesonic 30% 평생</button>
      <button type="button" class="chip-btn" data-rpreset="synthesia">Synthesia 20%·12개월</button>
      <button type="button" class="chip-btn" data-rpreset="lemonsqueezy">Lemon Squeezy 30% 평생</button>
    </div>
    <div class="calc-grid">
      <div class="calc-inputs">
        <h3>여기에 숫자를 넣으세요</h3>
        <div class="field"><label for="inNewCust">한 달에 새로 돈을 내는 고객 수</label><input id="inNewCust" type="number" min="0" step="1" value="5"></div>
        <div class="field"><label for="inSubPrice">한 달 구독료 (원)</label><input id="inSubPrice" type="number" min="0" step="100" value="27000"></div>
        <div class="field"><label for="inComm">내가 받는 비율 (%)</label><input id="inComm" type="number" min="0" max="100" step="0.1" value="30"></div>
        <div class="field"><label for="inChurn">한 달에 그만두는 사람 비율 (%)</label><input id="inChurn" type="number" min="0" max="100" step="0.1" value="5"></div>
        <div class="field"><label for="inLimit">받는 기간 (개월, 0=평생)</label><input id="inLimit" type="number" min="0" step="1" value="0"></div>
        <div class="field"><label for="inRWithdraw">돈을 뺄 때 드는 비율 (%)</label><input id="inRWithdraw" type="number" min="0" max="100" step="0.1" value="1.5"></div>
        <div class="field"><label for="inRTax">세금 비율 (%)</label><input id="inRTax" type="number" min="0" max="100" step="0.1" value="3.3"></div>
        <p class="calc-hint">그만두는 비율이 0이면 ‘평생 유지’로 계산해요. 받는 기간이 12개월이면 고객마다 12개월까지만 받아요.</p>
      </div>
      <div class="calc-outputs" aria-live="polite">
        <h3>12개월 동안 받는 돈</h3>
        <div class="result-hero"><span>12개월 동안 받는 돈 (환산)</span><strong id="outR12">0원</strong><small id="outRNote"></small></div>
        <div class="kpi-grid">
          <div class="kpi"><span>12개월째 한 달 수수료(세금 떼기 전)</span><b id="outRMonth12">0원</b></div>
          <div class="kpi"><span>12개월째 남은 고객</span><b id="outRActive12">0명</b></div>
          <div class="kpi"><span>더 늘지 않는 고객 수</span><b id="outRSteady">0명</b></div>
          <div class="kpi"><span>더 늘지 않을 때 한 달 받는 돈</span><b id="outRSteadyNet">0원</b></div>
        </div>
        <div class="rchart" id="rChart" role="img" aria-label="달마다 버는 돈 막대 그래프"></div>
        <div class="table-wrap"><table class="data-table compact" id="rTable"><thead><tr><th>달</th><th>남은 고객</th><th>세금 떼기 전</th><th>받는 돈(세금 뺀 뒤)</th></tr></thead><tbody></tbody></table></div>
      </div>
    </div>
  </div>
""" + ad_slot("in-article", "수익 계산기 · 결과 바로 아래", extra_cls="ad-slot--result") + """
  <p class="calc-disclaimer">이 계산기는 가정으로 계산한 참고 도구입니다. 실제로 받는 돈은 사는 비율·취소율·사이트 정책·환율에 따라 달라지고, 수익을 보장하지 않습니다. 돈을 받으려면 <a href="guides.html#g-account-setup">통장 연결 도움말</a>을 확인하세요.</p>
</div></section>
""" + next_steps("calculator") + ad_slot("bottom-multiplex", "수익 계산기 · 맨 아래 추천 광고")
    ld = f"""<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"WebApplication","name":"수익 계산기 — 제휴 수수료·손익분기 계산","description":"한 달 방문자 수, 링크 누름 비율, 상품 금액, 수수료율, 세금을 넣으면 한 달 예상 수익과 목표 금액에 필요한 방문자 수를 계산하는 참고 도구.","url":"{SITE_URL}/calculator.html","applicationCategory":"FinanceApplication","operatingSystem":"Web","inLanguage":"ko","isAccessibleForFree":true}}
</script>"""
    return head(
        "calculator",
        f"수익 계산기 — 제휴 수수료·손익분기 계산 | {BRAND}",
        "한 달 방문자 수, 링크 누름 비율, 구매 비율, 상품 금액, 수수료율, 세금을 넣어 한 달 예상 수익과 목표 금액에 필요한 방문자 수를 계산하는 참고 도구입니다. 결과는 가정에 기반한 값입니다.",
        "calculator.html",
        ld,
    ) + body + footer()


# ─────────────────────────── GUIDES ───────────────────────────
def render_guide(g):
    secs = ""
    for s in g["sections"]:
        inner = f"<h3>{esc(s['h'])}</h3>"
        for para in s.get("p", []):
            inner += f"<p>{para}</p>"
        if s.get("table"):
            t = s["table"]
            head_row = "".join(f"<th>{esc(h)}</th>" for h in t["head"])
            rows = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in t["rows"])
            inner += f'<div class="table-wrap"><table class="data-table compact"><thead><tr>{head_row}</tr></thead><tbody>{rows}</tbody></table></div>'
        if s.get("list"):
            inner += "<ul class=\"check-list\">" + "".join(f"<li>{esc(x)}</li>" for x in s["list"]) + "</ul>"
        if s.get("note"):
            inner += f'<p class="note">{esc(s["note"])}</p>'
        secs += f'<section class="guide-sec">{inner}</section>'
    srcs = "".join(f'<a href="{esc(u)}" target="_blank" rel="noopener nofollow">{esc(n)} ↗</a>' for n, u in g["sources"])
    return f"""<article class="guide" id="g-{g['id']}">
  <h2>{esc(g['title'])}</h2>
  <p class="guide-lead">{esc(g['lead'])}</p>
  {secs}
  <div class="source-links">출처: {srcs}</div>
</article>
"""


AI_SETUP_GUIDE_HTML = """<article class="guide guide-easy" id="g-ai-setup">
  <span class="pill guide-easy-badge">먼저 읽어 보세요</span>
  <h2>AI 세팅 가이드 — 복사해서 붙여넣기만 하세요</h2>
  <p class="guide-lead">글을 잘 못 써도, 그림을 못 그려도 괜찮습니다. AI에게 시킬 말을 미리 정리해 두었습니다. 버튼을 눌러 복사하고 AI 채팅창에 붙여넣으면 됩니다.</p>
  <section class="guide-sec">
    <h3>딱 3가지만 기억하세요</h3>
    <ol class="guide-steps">
      <li><b>1</b><span><strong>복사하기</strong> — 원하는 방법 카드 맨 위 상자에서 <em>‘AI에게 시킬 말 복사’</em> 버튼을 한 번 누르세요. 통째로 복사됩니다.</span></li>
      <li><b>2</b><span><strong>붙여넣기</strong> — ChatGPT나 Claude를 열고, 채팅 입력칸을 길게 눌러 ‘붙여넣기’를 누르세요.</span></li>
      <li><b>3</b><span><strong>보내기</strong> — 종이비행기(또는 엔터)를 누르고 잠깐 기다리면 AI가 글·그림·순서를 만들어 줘요.</span></li>
    </ol>
  </section>
  <section class="guide-sec">
    <h3>어떤 AI를 쓰면 되나요?</h3>
    <div class="guide-ai-grid">
      <div class="guide-ai-card"><strong>ChatGPT</strong><p>chatgpt.com 에서 무료로 시작해요. 카드의 ‘ChatGPT 열기’ 버튼을 누르면 새 창이 열려요.</p></div>
      <div class="guide-ai-card"><strong>Claude</strong><p>claude.ai 에서 무료로 시작해요. 카드의 ‘Claude 열기’ 버튼을 누르면 새 창이 열려요.</p></div>
      <div class="guide-ai-card"><strong>피클AI</strong><p>복사한 ‘AI에게 시킬 말’을 피클AI 채팅창에 그대로 붙여넣고 보내면 돼요.</p></div>
    </div>
  </section>
  <section class="guide-sec">
    <h3>복사가 안 될 때</h3>
    <ul class="check-list">
      <li>상자 안의 글을 손가락으로 길게 누르고 ‘모두 선택 → 복사’를 눌러도 돼요.</li>
      <li>컴퓨터에서는 상자 안을 한 번 누르고 Ctrl+A(맥은 ⌘+A) → Ctrl+C(맥은 ⌘+C)를 누르세요.</li>
      <li>새 창이 안 열리면 인터넷 주소창에 chatgpt.com 이나 claude.ai 를 직접 적어 들어가세요.</li>
    </ul>
  </section>
  <section class="guide-sec">
    <h3>AI에게 말할 때 꼭 지켜 주세요</h3>
    <ul class="check-list">
      <li>주민등록번호·카드번호·비밀번호는 AI에게 적지 마세요.</li>
      <li>AI가 쓴 글은 올리기 전에 한 번 읽어 보고, 틀린 숫자나 내 얘기가 아닌 부분은 고치세요.</li>
      <li>돈을 먼저 내라고 하는 사이트는 멈추고 가족에게 물어보세요.</li>
    </ul>
  </section>
  <section class="guide-sec">
    <h3>마음에 안 들면 이렇게 다시 말해 보세요</h3>
    <ul class="check-list">
      <li>“더 짧고 쉽게 다시 써 줘. 초등학생도 이해할 수 있게.”</li>
      <li>“제목만 10개 더 만들어 줘.”</li>
      <li>“나는 스마트폰만 있어. 스마트폰으로 하는 방법으로 다시 알려 줘.”</li>
    </ul>
  </section>
</article>"""


def build_guides():
    toc = '<a href="#g-ai-setup">AI 세팅 가이드 (먼저 보기)</a>' + "".join(f'<a href="#g-{g["id"]}">{esc(g["title"].split(" — ")[0])}</a>' for g in GUIDES)
    _g_parts = [AI_SETUP_GUIDE_HTML]
    for _i, _g in enumerate(GUIDES, 1):
        _g_parts.append(render_guide(_g))
        if _i in (2, 4):
            _g_parts.append(ad_slot("in-article", f"도움말 {_i}편과 {_i + 1}편 사이 · 본문 중간 광고", inline=True))
    arts = "".join(_g_parts)
    body = page_hero(
        "도움말 · AI 세팅·정산 계좌·세금",
        "부업 시작 가이드 — AI 세팅·정산 계좌·세금",
        "맨 위 <strong>AI 세팅 가이드</strong>에서 복사·붙여넣기 방법을 안내합니다. 그 아래에는 정산 계좌(페이오니어·와이즈·페이팔·외국 수익 세금 서류), 세금, 광고 표시, 애드센스 승인, 자동화 도구 비용을 정리했습니다.",
        f'<div class="toc" aria-label="도움말 목차">{toc}</div>',
    ) + ad_slot("top-leaderboard", "도움말 · 맨 위 배너") + f"""<section class="section tight"><div class="wrap narrow">{arts}</div></section>
""" + next_steps("guides") + ad_slot("bottom-multiplex", "도움말 · 맨 아래 추천 광고")
    _g_items = [("AI 세팅 가이드 — 복사해서 붙여넣기만 하면 AI가 써 주는 부업 세팅", "g-ai-setup")] + [(g["title"], "g-" + g["id"]) for g in GUIDES]
    ld = f"""<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"CollectionPage","name":"부업 시작 가이드 — AI 세팅·정산 계좌·세금","description":"온라인 부업을 시작할 때 필요한 AI 활용 방법, 페이오니어·와이즈·페이팔 계좌 안내, 외국 수익 세금 서류(W-8BEN), 국내 3.3% 정산, 애드센스 승인, 자동화 도구 비용을 정리한 가이드.","inLanguage":"ko","url":"{SITE_URL}/guides.html","hasPart":[{{"@type":"ItemList","numberOfItems":{len(_g_items)},"itemListElement":[{ ",".join('{"@type":"ListItem","position":%d,"name":%s,"url":"%s/guides.html#%s"}' % (i + 1, json_str(t), SITE_URL, a) for i, (t, a) in enumerate(_g_items))}]}}]}}
</script>"""
    return head(
        "guides",
        f"부업 시작 가이드 — AI 세팅·정산 계좌·세금 | {BRAND}",
        "온라인 부업을 시작할 때 필요한 AI 활용 방법, 페이오니어·와이즈·페이팔 계좌 안내, 외국 수익 세금 서류(W-8BEN), 국내 3.3% 정산, 플랫폼별 광고 표시, 애드센스 승인 체크리스트, 자동화 도구 비용을 정리한 가이드입니다.",
        "guides.html",
        ld,
    ) + body + footer()


# ─────────────────────────── 주간 업데이트 (updates.html) ───────────────────────────
def update_card(u, href=None, home=False):
    """주간 업데이트 4건 카드 (홈·업데이트 페이지 공용)."""
    href = href or ("#" + u["id"] if home else "updates.html#" + u["id"])
    no_txt = f"이번 주 {u['no']}번"
    return f'''<a class="up-card cat-{u['cat']}" href="{href}">
  <span class="up-card-top"><span class="up-no">{no_txt}</span><span class="pill group-pill">{esc(u['diff'])}</span></span>
  <h3>{esc(u['card_title'])}</h3>
  <p class="up-card-change">{esc(u['card_change'])}</p>
  <span class="up-card-num"><b>{esc(u['card_num'])}</b><small>{esc(u['card_num_sub'])}</small></span>
  <span class="text-link">쉬운 설명·4단계 보기 →</span>
</a>'''


def updates_home_cards():
    """홈 '이번 주 부업 업데이트' 섹션용 카드 4장."""
    return "".join(update_card(u) for u in UPDATES)


def render_update_item(u, verified=None):
    """업데이트 1건 상세: 한 줄 요약 · 핵심 숫자 · 숫자표 · 바뀐 점 · 4단계 · AI 명령어 · 주의사항 · 출처."""
    kpis = "".join(
        f'<div class="up-kpi"><i>{esc(a)}</i><b>{esc(b)}</b><small>{esc(c)}</small></div>'
        for a, b, c in u["kpis"]
    )
    thead = "".join(f"<th>{esc(h)}</th>" for h in u["table_head"])
    trows = "".join(
        "<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in u["table"]
    )
    table_html = (
        '<section class="guide-sec"><h3>수익 구조·수수료·정산 조건</h3>'
        f'<div class="table-wrap"><table class="data-table compact"><thead><tr>{thead}</tr></thead>'
        f'<tbody>{trows}</tbody></table></div></section>'
    )
    changes_html = ""
    if u.get("changes"):
        lis = ""
        for ch in u["changes"]:
            pts = "".join(f"<li>{esc(p)}</li>" for p in ch["points"])
            lis += (
                f'<li><strong>{esc(ch["t"])}</strong><ul class="up-change-pts">{pts}</ul>'
                f'<a class="text-link" href="{esc(ch["url"])}" target="_blank" rel="noopener nofollow">{esc(ch["url_label"])} ↗</a></li>'
            )
        note_html = ""
        if u.get("changes_note"):
            note_html = f'<p class="note">{esc(u["changes_note"])}'
            if u.get("changes_note_link"):
                nl, nu = u["changes_note_link"]
                note_html += f' <a class="text-link" href="{esc(nu)}" target="_blank" rel="noopener nofollow">{esc(nl)} ↗</a>'
            note_html += "</p>"
        changes_html = (
            f'<section class="guide-sec"><h3>{esc(u["changes_title"])}</h3>'
            f'<ol class="up-change-list">{lis}</ol>{note_html}</section>'
        )
    steps = ""
    for i, st in enumerate(u["steps"], 1):
        subs = "".join(f"<li>{esc(d)}</li>" for d in st["d"])
        steps += f'<li><b>{i}</b><span><strong>{esc(st["t"])}</strong><ul class="up-sub">{subs}</ul></span></li>'
    steps_html = (
        '<section class="guide-sec"><h3>4단계 클릭 따라하기</h3>'
        f'<ol class="guide-steps up-steps">{steps}</ol></section>'
    )
    prompt_html = (
        '<section class="guide-sec"><h3>1클릭 AI 세팅 명령어 (복사해서 그대로 붙여넣기)</h3>'
        '<div class="tpl-box up-prompt"><div class="tpl-head">'
        '<span class="pill group-pill">AI에게 시킬 말</span><strong>내 상황에 맞게 [ ] 안만 바꿔서 붙여넣기</strong>'
        '<button class="btn small ghost tpl-copy" type="button" data-copy>복사</button></div>'
        f'<pre class="tpl-pre"><code>{esc(u["prompt"])}</code></pre>'
        '<p class="tpl-tip">ChatGPT·Claude·피클AI 채팅창에 붙여넣고 보내면 돼요.</p></div></section>'
    )
    cautions = "".join(f"<li>{c}</li>" for c in u["cautions"])
    cautions_html = (
        f'<section class="guide-sec up-caution-sec"><h3>초보자 진입 난이도 · 주의사항</h3>'
        f'<p class="up-diff-line"><span class="pill group-pill">난이도</span> <strong>{esc(u["diff"])}</strong></p>'
        f'<ul class="up-caution">{cautions}</ul></section>'
    )
    srcs = "".join(
        f'<a href="{esc(url)}" target="_blank" rel="noopener nofollow">{esc(label)} ↗</a>'
        for label, url in u["sources"]
    )
    sources_html = (
        f'<div class="source-links up-sources"><span class="up-src-label">공식 출처 ({verified or UPDATES_META["verified"]} 확인)</span>{srcs}</div>'
    )
    return f'''<article class="guide up-item cat-{u['cat']}" id="{u['id']}">
  <div class="up-head">
    <span class="up-no-badge">이번 주 {u['no']}번</span>
    <span class="pill group-pill">{esc(u['platform'])}</span>
    <span class="pill ghost">{esc(u['sub'])}</span>
    <span class="pill ghost">{esc(u['diff'])}</span>
  </div>
  <h2>{esc(u['title'])}</h2>
  <p class="guide-lead">{u['tagline']}</p>
  <div class="up-kpis">{kpis}</div>
  {table_html}
  {changes_html}
  {steps_html}
  {prompt_html}
  {cautions_html}
  {sources_html}
</article>'''


def render_issue_detail(issue, suffix="", with_ad=True):
    """이슈 1개(현재 회차 또는 지난 회차)의 본문: 4건 상세 + 마감일 달력 + 체크리스트 + 차주 후보 + 면책."""
    m = issue["meta"]
    parts = []
    for u in issue["updates"]:
        parts.append(render_update_item(u, m["verified"]))
        if with_ad and u["no"] == 2:
            parts.append(ad_slot("in-article", "이번 주 업데이트 2번과 3번 사이 · 본문 중간 광고", inline=True))
    items_html = "".join(parts)
    dl_rows = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in issue["deadlines"])
    deadlines_html = f'''<article class="guide up-extra" id="up-deadlines{suffix}">
  <span class="pill group-pill">기한 달력</span>
  <h2>이번 주 꼭 챙길 마감일·기한 달력</h2>
  <p class="guide-lead">날짜가 지나면 수수료가 달라지는 것만 모았어요. 달력에 적어 두세요.</p>
  <div class="table-wrap"><table class="data-table compact"><thead><tr><th>날짜</th><th>무엇을 해야 하나요</th><th>관련 항목</th></tr></thead><tbody>{dl_rows}</tbody></table></div>
</article>'''
    ck_head = "".join(f"<th>{esc(h)}</th>" for h in issue["check_head"])
    ck_rows = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in issue["check_table"])
    checklist_html = f'''<article class="guide up-extra" id="up-checklist{suffix}">
  <span class="pill group-pill">가입 전 30초 점검</span>
  <h2>플랫폼별 초보자용 30초 체크리스트</h2>
  <p class="guide-lead">가입하기 전에 꼭 확인해야 하는 것을 플랫폼별로 한 표에 정리했어요.</p>
  <div class="table-wrap"><table class="data-table compact up-check-table"><thead><tr>{ck_head}</tr></thead><tbody>{ck_rows}</tbody></table></div>
</article>'''
    nc = issue["next_candidate"]
    nc_facts = "".join(f"<tr><th scope=\"row\">{esc(a)}</th><td>{esc(b)}</td></tr>" for a, b in nc["facts"])
    more_html = ""
    if nc.get("more"):
        more_lis = ""
        for x in nc["more"]:
            link = ""
            if x.get("url"):
                link = f' <a class="text-link" href="{esc(x["url"])}" target="_blank" rel="noopener nofollow">원문 보기 ↗</a>'
            more_lis += f"<li><strong>{esc(x['name'])}</strong> — {esc(x['text'])}{link}</li>"
        more_html = f'<section class="guide-sec"><h3>함께 살펴볼 차주 후보</h3><ul class="up-caution">{more_lis}</ul></section>'
    next_html = f'''<article class="guide up-extra up-next" id="up-next{suffix}">
  <span class="pill up-next-badge">{esc(nc['badge'])}</span>
  <h2>이번 주 눈에 띄는 신규 — {esc(nc['name'])}</h2>
  <p class="guide-lead">{esc(nc['lead'])}</p>
  <section class="guide-sec"><h3>무엇을 하나요?</h3><p>{esc(nc['what'])}</p></section>
  <section class="guide-sec"><h3>공식 페이지에서 확인된 것</h3>
    <div class="table-wrap"><table class="data-table compact"><tbody>{nc_facts}</tbody></table></div>
  </section>
  {more_html}
  <p class="note"><strong>주의</strong>: {esc(nc['caution'])}</p>
</article>'''
    disclaimer_html = f'<p class="note up-disclaimer">{m["disclaimer"]}</p>'
    return items_html + deadlines_html + checklist_html + next_html + disclaimer_html


def build_updates():
    m = UPDATES_META
    toc = "".join(
        f'<a href="#{u["id"]}"><span>{u["no"]}</span>{esc(u["card_title"])}</a>' for u in UPDATES
    ) + ('<a href="#up-deadlines"><span>📅</span>마감일 달력</a>'
         '<a href="#up-checklist"><span>✓</span>30초 체크리스트</a>'
         '<a href="#up-next"><span>＋</span>차주 후보</a>')
    if PAST_ISSUES:
        first_aid = PAST_ISSUES[0].get("archive_id", "up-archive-1")
        toc += f'<a href="#{first_aid}"><span>🗂</span>지난 회차 다시 보기</a>'
    hero = page_hero(
        f"매주 정기 업데이트 · {esc(m['issue'])}",
        "이번 주 플랫폼 정책·수수료 변경",
        m["lead"],
        f'<div class="toc" aria-label="이번 주 업데이트 목차">{toc}</div>',
    )
    cards = "".join(update_card(u, href="#" + u["id"], home=True) for u in UPDATES)
    summary = f'''<section class="section tight" id="up-summary">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">이번 주 4건 요약</p><h2>이번 주에 바뀐 내용 4가지</h2></div>
      <p class="sec-desc">{m["reading_order"]}</p>
    </div>
    <div class="up-grid">{cards}</div>
  </div>
</section>'''
    items_html = render_issue_detail({
        "meta": m,
        "updates": UPDATES,
        "deadlines": DEADLINES,
        "check_head": CHECK_TABLE_HEAD,
        "check_table": CHECK_TABLE,
        "next_candidate": NEXT_CANDIDATE,
    })
    archive_html = ""
    if PAST_ISSUES:
        blocks = []
        for i, iss in enumerate(PAST_ISSUES, start=1):
            pm = iss["meta"]
            pcards = "".join(update_card(u, href="#" + u["id"], home=True) for u in iss["updates"])
            aid = iss.get("archive_id", f"up-archive-{i}")
            suf = iss.get("suffix", f"-{i}")
            detail = render_issue_detail(iss, suffix=suf, with_ad=False)
            blocks.append(f'''<section class="section tight" id="{aid}">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">지난 회차 · {esc(pm["issue"])}</p><h2>지난 회차 — {esc(pm["issue"])} 다시 보기</h2></div>
      <p class="sec-desc">{pm["lead"]}</p>
    </div>
    <div class="up-grid">{pcards}</div>
  </div>
  <div class="wrap narrow" style="margin-top:26px">{detail}</div>
</section>''')
        archive_html = "".join(blocks)
    body = (
        hero
        + ad_slot("top-leaderboard", "이번 주 업데이트 · 맨 위 배너")
        + summary
        + f'<section class="section tight"><div class="wrap narrow">{items_html}</div></section>\n'
        + archive_html
        + next_steps("updates")
        + ad_slot("bottom-multiplex", "이번 주 업데이트 · 맨 아래 추천 광고")
    )
    ld_items = ", ".join(
        '{"@type":"ListItem","position":%d,"name":%s,"url":"%s/updates.html#%s"}'
        % (u["no"], json_str(strip_tags(u["title"])), SITE_URL, u["id"])
        for u in UPDATES
    )
    ld = f'''<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"CollectionPage","name":"주간 플랫폼 정책·수수료 변경","description":"매주 플랫폼 공식 공지와 약관을 확인해 수수료·정산·정책이 바뀐 것만 정리한 업데이트. {esc(m["issue"])} {len(UPDATES)}건.","inLanguage":"ko","url":"{SITE_URL}/updates.html","hasPart":[{{"@type":"ItemList","numberOfItems":{len(UPDATES)},"itemListElement":[{ld_items}]}}]}}
</script>'''
    return head(
        "updates",
        f"주간 플랫폼 정책·수수료 변경 ({m['verified']}) | {BRAND}",
        m.get("desc", f"{m['verified']} 기준 공식 공지에서 확인한 수수료·정산·정책 변경 {len(UPDATES)}건을 공식 출처와 함께 정리했습니다. 조건은 바뀔 수 있으므로 원문 확인이 필요합니다."),
        "updates.html",
        ld,
    ) + body + footer()


# ─────────────────────────── POLICY PAGES ───────────────────────────
def simple_page(page_id, slug, eyebrow, title, desc, html_body, ld_type="WebPage"):
    ld = f"""<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"{ld_type}","name":{json_str(title)},"url":"{SITE_URL}/{slug}","inLanguage":"ko","description":{json_str(desc)}}}
</script>"""
    body = page_hero(eyebrow, title, "") + f'<section class="section tight"><div class="wrap narrow prose">{html_body}</div></section>'
    return head(page_id, f"{title} | {BRAND}", desc, slug, ld) + body + footer()


def build_about():
    h = f"""<p class="updated">최종 업데이트: {VERIFIED}</p>
<p><strong>{BRAND}</strong>는 온라인 부업 방법과 제휴 채널의 <strong>수수료율, 링크 유지 기간, 최소 지급액, 승인 조건, 세금·환전 비용</strong>을 공개 자료와 공식 안내로 확인해 정리하는 <strong>정보 제공 아카이브</strong>입니다. 특정 플랫폼이나 업체의 공식 사이트가 아니며, 수익을 보장하지 않습니다.</p>
<h2>무엇을 다루나</h2>
<ul>
<li><strong>부업 방법 안내서 {len(PLAYBOOKS)}편</strong>: 아마존 책 출판, 스톡 이미지, 미리캔버스 디자인허브, 제휴 마케팅, 블로그·유튜브·스레드, 전자책·이모티콘·웹소설, AI 활용 외주 등 온라인 부업 방법 36가지를 정리했습니다. 각 안내서에는 가입 준비 → 결과물 올리기 → 정산 확인 3단계 순서, 확인 항목, 손익분기 계산 예시, 출처 링크가 들어 있습니다.</li>
<li><strong>부업 방법 {len(PLAYBOOKS)}가지 비교표</strong>: 홈과 안내서 상단에서 방법별 초기 비용·난이도·첫 수익 기간·예상 수익(가정)·주요 어려움을 비교합니다.</li>
<li><strong>제휴 채널 목록 {len(AFFILIATES)}곳</strong>: 국내 온라인 쇼핑·제휴, 여행·숙박, 콘텐츠·크리에이터, 금융·보험, 글로벌 소프트웨어·AI, 광고 플랫폼. 카드마다 준비물·승인 팁·정산 방식과 공식 신청 페이지 링크, 출처를 표기합니다.</li>
<li><strong>수익 계산기</strong>: 방문자 수·링크 누름 비율·구매 비율·상품 금액·수수료율·세율을 입력해 예상 수익과 필요 방문자 수를 계산하는 참고 도구입니다.</li>
<li><strong>도움말 {len(GUIDES) + 1}편</strong>: AI 활용 방법, 정산 계좌(Payoneer·Wise·PayPal·W-8BEN·국내 3.3%), 세금·정산, 대가성 표시, 애드센스 승인, 자동화 도구 비용을 다룹니다.</li>
</ul>
<h2>편집 원칙</h2>
<ol>
<li><strong>공식 우선</strong>: 플랫폼 공식 약관·고객센터·요금 페이지를 1순위로 확인하고, 정리 글은 보완·비교에만 사용합니다.</li>
<li><strong>확인일과 출처 표시</strong>: 모든 채널 카드와 안내서에 출처 링크와 확인일({VERIFIED})을 표시합니다.</li>
<li><strong>추정과 사실 구분</strong>: 계산 예시·예상 수익은 '가정'이라고 명시합니다. 수익을 보장하지 않습니다.</li>
<li><strong>대가성 표시</strong>: 이 사이트의 글에는 제휴 링크가 포함될 수 있으며, 그 경우 경제적 이해관계를 표시합니다.</li>
<li><strong>정정</strong>: 조건이 바뀌었거나 오류가 발견되면 확인 후 수정하고, 수정 내역을 남깁니다.</li>
</ol>
<h2>운영 정보</h2>
<p>운영: {BRAND} 편집팀(개인 운영) · 문의·오류 제보: <a href="contact.html">문의 페이지</a> · 공개 저장소: <a href="{REPO_URL}" target="_blank" rel="noopener">{REPO_URL.replace('https://', '')}</a></p>
<p>수익 구조: 이 사이트는 Google AdSense 광고와 제휴 링크를 통해 운영 비용을 충당합니다. 광고·제휴 여부는 콘텐츠의 편집 방향에 영향을 주지 않습니다. 자세한 내용은 <a href="disclaimer.html">면책·제휴 고지</a>를 참고하세요.</p>
<p class="note">본 사이트는 특정 플랫폼의 공식 사이트가 아니며, 투자·법률·세무 자문을 제공하지 않습니다.</p>"""
    return simple_page("about", "about.html", "ABOUT", "소개·편집 원칙", f"{BRAND} 소개와 편집 원칙, 운영 정보, 문의 방법 안내.", h, "AboutPage")


def build_privacy():
    h = f"""<p class="updated">최종 업데이트: {VERIFIED}</p>
<p>{BRAND}(이하 "사이트")는 이용자의 개인정보를 소중히 다루며, 아래와 같이 개인정보 처리방침을 안내합니다. 이 사이트는 정적(HTML/CSS/JS) 웹사이트로, 회원가입·로그인 기능이 없으며 운영자가 직접 이름·전화번호 등 개인정보를 수집하는 양식을 운영하지 않습니다.</p>
<h2>1. 수집하는 정보</h2>
<ul>
<li>운영자는 이용자의 이름·전화번호·주민등록번호 등 개인을 식별하는 정보를 수집하지 않습니다.</li>
<li>문의를 위해 이메일이나 공개 저장소 이슈를 이용하는 경우, 이용자가 자발적으로 제공한 내용(이메일 주소·메시지)만 처리합니다.</li>
<li>호스팅 사업자(GitHub Pages)와 브라우저는 접속 로그·IP 주소 등 기술 정보를 자동으로 기록할 수 있습니다.</li>
</ul>
<h2>2. 쿠키와 광고(Google AdSense)</h2>
<ul>
<li>이 사이트는 Google AdSense 등 제3자 광고 서비스를 게재할 수 있습니다.</li>
<li>Google을 포함한 제3자 광고 사업자는 쿠키를 사용하여 이용자가 이전에 방문한 사이트에 기반한 광고를 게재할 수 있습니다.</li>
<li>Google은 광고 쿠키를 통해 광고를 게재할 수 있으며, 이용자는 <a href="https://myadcenter.google.com/" target="_blank" rel="noopener nofollow">Google 광고 설정</a>에서 맞춤 광고를 비활성화할 수 있습니다. 제3자 광고 사업자의 쿠키는 <a href="https://www.aboutads.info/choices/" target="_blank" rel="noopener nofollow">aboutads.info</a>에서 거부할 수 있습니다.</li>
<li>브라우저 설정에서 쿠키를 차단할 수 있으나, 일부 기능이 제한될 수 있습니다.</li>
</ul>
<h2>3. 제휴 링크</h2>
<ul>
<li>이 사이트의 글에는 쿠팡 파트너스·네이버 브랜드 커넥트·여행 OTA·해외 제휴 프로그램 등의 제휴 링크가 포함될 수 있습니다.</li>
<li>이용자가 제휴 링크를 통해 제3자 사이트에서 상품을 구매·예약하면, 사이트 운영자가 일정 수수료를 받을 수 있습니다. 이는 이용자가 지불하는 가격에 영향을 주지 않습니다.</li>
<li>제3자 사이트의 개인정보 처리는 해당 사업자의 방침을 따릅니다.</li>
</ul>
<h2>4. 정보의 이용·보관·파기</h2>
<ul>
<li>문의 메시지는 답변 후 지체 없이 파기합니다.</li>
<li>운영자는 이용자의 개인정보를 제3자에게 판매하지 않습니다.</li>
</ul>
<h2>5. 이용자의 권리</h2>
<p>이용자는 언제든지 문의 채널을 통해 자신이 제공한 정보의 열람·정정·삭제를 요청할 수 있습니다.</p>
<h2>6. 문의</h2>
<p>개인정보 관련 문의는 <a href="contact.html">문의 페이지</a>를 참고해 주세요.</p>
<p class="note">이 방침은 법령·서비스 변경에 따라 개정될 수 있으며, 개정 시 이 페이지에 최종 업데이트 일자를 표시합니다.</p>"""
    return simple_page("privacy", "privacy.html", "PRIVACY", "개인정보처리방침",
                       f"{BRAND} 개인정보처리방침: 수집 정보, 쿠키·Google AdSense 광고 쿠키, 제휴 링크, 정보 이용·파기, 이용자 권리 안내.", h, "PrivacyPolicy")


def build_contact():
    h = f"""<p class="updated">최종 업데이트: {VERIFIED}</p>
<p>사이트 내용에 대한 오류 제보, 수정 요청, 제안은 아래 공개 저장소의 이슈(Issues)로 남겨 주세요. 운영자가 확인 후 답변·수정합니다.</p>
<div class="contact-box">
<h2>문의·오류 제보 채널</h2>
<p><strong>공개 이슈 트래커</strong>: <a href="{REPO_URL}/issues" target="_blank" rel="noopener">{REPO_URL.replace('https://', '')}/issues</a></p>
<p class="muted">이슈 등록 시 사이트 주소·페이지명·틀린 내용·확인한 공식 출처를 함께 적어 주시면 빠르게 처리할 수 있습니다.</p>
</div>
<h2>응답 안내</h2>
<ul>
<li>영업일 기준 2~5일 이내 확인을 목표로 합니다.</li>
<li>수수료율·정산 조건 변경 제보는 원문 출처를 확인한 뒤 반영합니다.</li>
<li>플랫폼 가입·승인·정산에 대한 개별 대행이나 세무·법률 상담은 제공하지 않습니다.</li>
</ul>
<h2>자주 있는 문의</h2>
<ul>
<li><strong>광고·제휴 문의</strong>: 이 사이트의 운영 정책상 유료 광고 글은 게재하지 않습니다.</li>
<li><strong>정보 수정 요청</strong>: 변경된 공식 공지 링크를 이슈에 남겨 주세요.</li>
</ul>"""
    return simple_page("contact", "contact.html", "CONTACT", "문의·오류 제보",
                       f"{BRAND} 문의·오류 제보 안내입니다. 공개 이슈 트래커와 응답 기준을 확인할 수 있습니다.", h, "ContactPage")


def build_disclaimer():
    h = f"""<p class="updated">최종 업데이트: {VERIFIED}</p>
<h2>1. 정보 제공 목적</h2>
<p>이 사이트의 모든 콘텐츠는 온라인 수익화·제휴 마케팅에 대한 <strong>일반 정보 제공</strong>을 목적으로 하며, 투자·법률·세무·회계 자문이 아닙니다. 수익화 방법을 실행할지의 판단과 그 결과에 대한 책임은 이용자 본인에게 있습니다.</p>
<h2>2. 수익 미보장</h2>
<p>플레이북과 계산기에 표시된 금액·수수료·전환율·단위 경제성은 공개 자료 또는 <strong>가정에 기반한 계산 예시</strong>이며, 어떤 경우에도 실제 수익을 보장하지 않습니다. 같은 방법을 써도 콘텐츠·트래픽·플랫폼 정책·시장 상황에 따라 결과는 크게 달라집니다.</p>
<h2>3. 제휴 링크 고지</h2>
<p>이 사이트에는 제휴(어필리에이트) 프로그램의 링크가 포함될 수 있습니다. 이용자가 해당 링크를 통해 상품·서비스를 구매하거나 가입하면 사이트 운영자가 일정 수수료를 받을 수 있으며, 이용자가 지불하는 가격에는 영향이 없습니다. 제휴 관계는 콘텐츠의 방향(비교·주의사항 포함)에 영향을 주지 않도록 편집합니다.</p>
<h2>4. 정보의 정확성과 변경</h2>
<p>수수료율, 쿠키 기간, 최소 지급액, 승인 조건 등은 각 플랫폼이 수시로 변경합니다. 모든 수치는 확인일({VERIFIED}) 기준이며, 이용자가 실제로 가입·운영하기 전에 <strong>각 플랫폼의 공식 공지·약관</strong>을 반드시 확인해야 합니다. 운영자는 정보의 오류·지연으로 발생한 손해에 대해 책임을 지지 않습니다.</p>
<h2>5. 외부 링크</h2>
<p>사이트에서 연결하는 외부 사이트의 콘텐츠·개인정보 처리·거래 조건은 해당 사업자가 책임집니다.</p>
<h2>6. 세금·법률</h2>
<p>종합소득세, 부가가치세, 원천징수, 표시광고 등에 관한 내용은 일반적인 안내이며 개별 상황에 따라 달라집니다. 실제 신고·의사결정 전에는 세무사·변호사 등 전문가와 상담하세요.</p>"""
    return simple_page("disclaimer", "disclaimer.html", "DISCLAIMER", "면책·제휴 고지",
                       f"{BRAND} 면책 및 제휴 고지: 정보 제공 목적, 수익 미보장, 제휴 링크 고지, 정보 변경 안내.", h, "WebPage")


# ─────────────────────────── TECH FILES ───────────────────────────
def build_tech():
    pages = ["", "updates.html", "playbooks.html", "pipeline.html", "affiliates.html", "calculator.html", "guides.html",
             "about.html", "contact.html", "privacy.html", "disclaimer.html"]
    urls = ""
    for p in pages:
        loc = f"{SITE_URL}/" + p
        prio = "1.0" if p == "" else ("0.9" if p in ("updates.html", "affiliates.html", "playbooks.html", "pipeline.html", "calculator.html") else "0.7")
        urls += f"  <url><loc>{loc}</loc><lastmod>{LASTMOD}</lastmod><changefreq>weekly</changefreq><priority>{prio}</priority></url>\n"
    sitemap = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}</urlset>
"""
    robots = f"""User-agent: *
Allow: /

Sitemap: {SITE_URL}/sitemap.xml
"""
    if ADS_CLIENT:
        _pub = ADS_CLIENT[3:] if ADS_CLIENT.startswith("ca-") else ADS_CLIENT
        ads = (f"# ads.txt — assets/js/ads-config.js 의 client 값으로 자동 생성됩니다 ({ADS_CLIENT})\n"
               f"google.com, {_pub}, DIRECT, f08c47fec0942fa0\n")
    else:
        ads = """# ads.txt — assets/js/ads-config.js 의 client 값을 발급받은 pub ID로 바꾸고 build.py를 다시 실행하면 자동 생성됩니다.
# 형식: google.com, pub-XXXXXXXXXXXXXXXX, DIRECT, f08c47fec0942fa0
# 승인 후 Google 애드센스 > 사이트 > ads.txt 에서 발급된 pub ID를 ads-config.js 한 곳에 입력하세요.
# google.com, pub-0000000000000000, DIRECT, f08c47fec0942fa0
"""
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(sitemap)
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(robots)
    with open(os.path.join(ROOT, "ads.txt"), "w", encoding="utf-8") as f:
        f.write(ads)
    with open(os.path.join(ROOT, "favicon.svg"), "w", encoding="utf-8") as f:
        f.write(FAVICON)
    with open(os.path.join(ROOT, ".nojekyll"), "w", encoding="utf-8") as f:
        f.write("")


def build_404():
    quick = "".join(
        f'<a class="btn ghost" href="{href}">{esc(label)}</a>'
        for href, label in [("index.html", "홈"), ("updates.html", "이번 주 소식"), ("playbooks.html", "부업 방법 36개"),
                            ("pipeline.html", "시작 순서 안내"),
                            ("affiliates.html", "제휴 채널 59곳"), ("guides.html", "도움말"),
                            ("calculator.html", "수익 계산기")]
    )
    body = page_hero(
        "페이지를 찾을 수 없어요",
        "요청하신 페이지를 찾을 수 없습니다",
        "주소가 바뀌었거나 지워진 페이지예요. 아래 버튼으로 이동하거나, 위쪽 메뉴에서 원하는 방법을 찾아보세요.",
        f'<div class="hero-cta" style="margin-top:18px">{quick}</div>',
    ) + f"""<section class="section tight"><div class="wrap narrow prose">
<h2>이런 곳으로 가실 수 있습니다</h2>
<ul>
<li><a href="playbooks.html">부업 방법 {len(PLAYBOOKS)}개</a> — 준비 → 올리기 → 정산 안내서</li>
<li><a href="affiliates.html">제휴 채널 {len(AFFILIATES)}곳</a> — 가입 3줄 체크·공식 신청 페이지</li>
<li><a href="guides.html">도움말</a> — AI 세팅·정산 계좌·세금</li>
<li><a href="calculator.html">수익 계산기</a> — 가정한 방문자 수로 예상 수익 계산</li>
</ul>
<p class="note">주소가 틀렸다면 홈에서 다시 찾아보세요.</p>
</div></section>"""
    return head("404", f"페이지를 찾을 수 없습니다(404) | {BRAND}",
                f"{BRAND} 404 페이지 — 요청한 페이지를 찾을 수 없습니다. 부업 방법·제휴 채널·도움말 안내.",
                "404.html", robots="noindex, follow") + body + footer()


def main():
    files = {
        "index.html": build_index(),
        "playbooks.html": build_playbooks(),
        "pipeline.html": build_pipeline(),
        "affiliates.html": build_affiliates(),
        "calculator.html": build_calculator(),
        "guides.html": build_guides(),
        "updates.html": build_updates(),
        "about.html": build_about(),
        "privacy.html": build_privacy(),
        "contact.html": build_contact(),
        "disclaimer.html": build_disclaimer(),
        "404.html": build_404(),
    }
    for name, content in files.items():
        if name.endswith(".html"):
            content = humanize_html(content)
        with open(os.path.join(ROOT, name), "w", encoding="utf-8") as f:
            f.write(content)
        # 실명 노출 금지 점검 (이름을 소스에 그대로 적지 않고 유니코드로 비교)
        _banned = "\uae40\uc885\ucc9c"
        assert _banned not in content, name
    build_tech()
    print("built:", ", ".join(files.keys()))
    print("affiliates:", len(AFFILIATES), "playbooks:", len(PLAYBOOKS), "guides:", len(GUIDES))


if __name__ == "__main__":
    main()
