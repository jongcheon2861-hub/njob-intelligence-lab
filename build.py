# -*- coding: utf-8 -*-
"""정적 사이트 빌드 스크립트.
결과물(HTML/CSS/JS)은 빌드 도구 없이 그대로 열리고 GitHub Pages에서 동작한다.
"""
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

for _a in AFFILIATES:
    assert _a["id"] in AFF_LINKS, "제휴 바로가기 누락: %s" % _a["id"]
for _p in PLAYBOOKS:
    assert _p["id"] in JOURNEY, "여정 누락: %s" % _p["id"]

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE_URL = "https://jongcheon2861-hub.github.io/njob-intelligence-lab"
BRAND = "N잡 인텔리전스 랩"
BRAND_EN = "N-JOB INTELLIGENCE LAB"
VERIFIED = "2026-12-19"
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
    """사이트 어디서든 내 파이프라인에 담는 토글 버튼."""
    p = _PB_MAP[pid]
    short_title = p["title"].split(" — ")[0]
    track = PLAYBOOK_TRACK.get(pid, "")
    cls = "pipe-toggle sm" if sm else "pipe-toggle"
    txt = "담기" if sm else "내 파이프라인에 추가"
    return (f'<button class="{cls}" type="button" data-pipe-toggle="{pid}" data-track="{track}" '
            f'data-title="{esc(short_title)}" aria-pressed="false" aria-label="내 파이프라인에 추가: {esc(short_title)}">'
            f'<span class="pt-ico" aria-hidden="true">+</span><span class="pt-txt">{txt}</span></button>')


NAV = [
    ("index", "index.html", "홈"),
    ("playbooks", "playbooks.html", "플레이북"),
    ("pipeline", "pipeline.html", "파이프라인"),
    ("affiliates", "affiliates.html", "제휴 채널 DB"),
    ("calculator", "calculator.html", "수익 계산기"),
    ("guides", "guides.html", "가이드"),
    ("about", "about.html", "소개"),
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
    """승인 후 ads-config.js에 pub ID를 넣으면 모든 페이지 <head>에 정적 태그가 생성된다."""
    if not ADS_CLIENT:
        return ""
    overlays = ' data-overlays="bottom"' if ADS_ANCHOR else ""
    return (f'<meta name="google-adsense-account" content="{ADS_CLIENT}">\n'
            f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={ADS_CLIENT}"'
            f'{overlays} crossorigin="anonymous" data-sih-adsense="1"></script>')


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
      <span class="brand-mark" aria-hidden="true">N</span>
      <span class="brand-txt"><strong>{BRAND}</strong><small>{BRAND_EN}</small></span>
    </a>
    <button class="nav-toggle" id="navToggle" aria-expanded="false" aria-controls="navMenu" aria-label="메뉴 열기">
      <span></span><span></span><span></span>
    </button>
    <nav class="nav" id="navMenu" aria-label="주요 메뉴">
      {''.join(links)}
      <a class="nav-cta" href="calculator.html">계산해 보기</a>
    </nav>
  </div>
</header>
<div class="verified-bar"><div class="wrap"><span class="dot"></span><span>모든 수치는 공개 자료로 확인 · <strong>최종 확인일 {VERIFIED}</strong> · 제휴 링크 포함 가능</span></div></div>
"""


def footer():
    return f"""</main>
<footer class="site-foot">
  <div class="wrap foot-grid">
    <div class="foot-brand">
      <a class="brand" href="index.html">
        <span class="brand-mark" aria-hidden="true">N</span>
        <span class="brand-txt"><strong>{BRAND}</strong><small>{BRAND_EN}</small></span>
      </a>
      <p>유튜브에서 반복되는 부업이 아니라, 실제 사업자·실무자 수준의 온라인 수익화 전략과 국내·글로벌 제휴(어필리에이트) 채널을 공개 출처로 검증해 정리하는 리서치 미디어입니다.</p>
      <p class="foot-small">확인일 {VERIFIED} · 수수료율·정산 조건은 각 플랫폼 사정으로 바뀔 수 있으므로 신청 전 공식 공지를 확인하세요.</p>
    </div>
    <div class="foot-col">
      <h4>콘텐츠</h4>
      <a href="playbooks.html">실전 플레이북 {len(PLAYBOOKS)}편</a>
      <a href="pipeline.html">내 파이프라인 빌더 (4단계 로드맵)</a>
      <a href="affiliates.html">제휴 채널 DB {len(AFFILIATES)}개</a>
      <a href="calculator.html">수익·마진 계산기</a>
      <a href="guides.html">심층 가이드 {len(GUIDES)}편</a>
    </div>
    <div class="foot-col">
      <h4>운영·정책</h4>
      <a href="about.html">소개·편집 원칙</a>
      <a href="contact.html">문의·오류 제보</a>
      <a href="privacy.html">개인정보처리방침</a>
      <a href="disclaimer.html">면책·제휴 고지</a>
    </div>
  </div>
  <div class="wrap foot-bottom">
    <span>© 2026 {BRAND}. 정보 제공 목적이며 수익을 보장하지 않습니다.</span>
    <span>이 사이트의 글에는 제휴 링크가 포함될 수 있으며, 이 경우 일정 수수료를 받을 수 있습니다.</span>
  </div>
</footer>
<button class="to-top" id="toTop" type="button" aria-label="페이지 맨 위로 이동"><span aria-hidden="true">↑</span><em>맨 위로</em></button>
{exit_toast()}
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
        "type": "상단 리더보드 · 인피드",
        "size": "반응형 디스플레이 · 970×90 / 320×100",
        "format": "auto", "layout": "",
        "role": "히어로 직후 첫 시선 구간. 첫 화면 100%를 가리지 않아 바운스를 막으면서 고단가 금융·제휴 광고를 노출합니다.",
    },
    "in-article": {
        "cls": "ad-slot--in-article", "key": "inarticle",
        "type": "본문 중간 인아티클",
        "size": "In-Article Fluid · 반응형 (높이 예약)",
        "format": "fluid", "layout": "in-article",
        "role": "본문 체류 구간. 읽던 흐름을 끊지 않고 결과·카드 사이에서 체류 시간을 수익으로 연결하는 고단가 자리입니다.",
    },
    "bottom-multiplex": {
        "cls": "ad-slot--bottom-multiplex", "key": "multiplex",
        "type": "하단 멀티플렉스 · 마무리 추천형",
        "size": "Multiplex (autorelaxed) · 추천 광고 2~8개",
        "format": "autorelaxed", "layout": "",
        "role": "본문 끝 푸터 위. 페이지를 다 읽은 방문자에게 관련 광고로 다음 페이지뷰를 유도합니다.",
    },
}


def ad_slot(role, placement, inline=False, extra_cls=""):
    """반응형 광고 컨테이너(.ad-slot). 미승인 시 CSS로 접히고 ?adpreview=1에서만 가이드 박스로 보인다."""
    m = AD_ROLE_META[role]
    fmt_attr = f' data-ad-format="{m["format"]}"' if m["format"] else ""
    lay_attr = f' data-ad-layout="{m["layout"]}"' if m["layout"] else ""
    cls = (m["cls"] + (" " + extra_cls if extra_cls else "")).strip()
    inner = f"""<aside class="ad-slot {cls}" data-ad-slot-role="{role}" data-ad-slot-key="{m['key']}"{fmt_attr}{lay_attr} data-ad-placement="{esc(placement)}" aria-label="광고 영역">
  <span class="ad-tag" aria-hidden="true">AD</span>
  <div class="ad-frame">
    <div class="ad-guide">
      <div class="ad-guide-head"><span class="ad-guide-type">{esc(m['type'])}</span><span class="ad-guide-size">{esc(m['size'])}</span></div>
      <strong class="ad-guide-title">{esc(placement)}</strong>
      <p class="ad-guide-role">{esc(m['role'])}</p>
      <div class="ad-guide-foot"><span>role: {role}</span><span>slot: {m['key']}</span><span>상태: 미승인 플레이스홀더</span></div>
    </div>
  </div>
</aside>"""
    if inline:
        return inner
    return f'<div class="ad-wrap">{inner}</div>'


NEXT_STEPS = {
    "index": [
        ("01", "수익 계산기로 내 숫자 확인", "방문·전환·객단가로 실수령액 역산", "calculator.html"),
        ("02", "파이프라인 빌더로 1단계 담기", "오늘 할 1단계만 골라 브라우저에 저장", "pipeline.html"),
        ("03", f"실전 플레이북 {len(PLAYBOOKS)}편", "가입 → 실행 → 수익화 3단계 로드맵", "playbooks.html"),
        ("04", f"제휴 채널 DB {len(AFFILIATES)}개", "수수료·쿠키·정산을 비교하고 바로 신청", "affiliates.html"),
    ],
    "playbooks": [
        ("01", "제휴 채널 DB에서 가입처 찾기", "수수료·쿠키·정산 비교 후 공식 신청", "affiliates.html"),
        ("02", "내 파이프라인에 담아 5단계로 관리", "담은 플레이북을 STEP별로 추적", "pipeline.html"),
        ("03", "수익 계산기로 환산하기", "내 트래픽의 실수령액 계산", "calculator.html"),
        ("04", "막히는 관문은 심층 가이드", "계좌·세금·승인·대가성 표시", "guides.html"),
    ],
    "pipeline": [
        ("01", "플레이북에서 STEP 1 열기", "가입·준비 체크리스트부터 실행", "playbooks.html"),
        ("02", "수익 계산기로 목표 역산", "필요 방문자·판매 건수 확인", "calculator.html"),
        ("03", "제휴 채널 DB에서 가입", "내 조건에 맞는 채널 필터링", "affiliates.html"),
        ("04", "계좌·세금 세팅 가이드", "Payoneer·Wise·PayPal·W-8BEN", "guides.html#g-account-setup"),
    ],
    "affiliates": [
        ("01", "내 트래픽으로 수익 계산", "수수료율·전환율로 실수령액 계산", "calculator.html"),
        ("02", "해당 플레이북 실행 로드맵", "가입 → 실행 → 수익화 3단계", "playbooks.html"),
        ("03", "파이프라인에 담아 관리", "1단계부터 하나씩 저장", "pipeline.html"),
        ("04", "가입·정산 계좌 세팅", "W-8BEN·국내 3.3%·출금 계좌", "guides.html#g-account-setup"),
    ],
    "calculator": [
        ("01", "결과를 파이프라인에 담기", "1단계 파이프라인 하나만 골라 저장", "pipeline.html"),
        ("02", "이 수치를 만들 플레이북", "방법·비용·첫 수익 기간 비교", "playbooks.html"),
        ("03", "실제 수수료율 제휴 DB", f"채널 {len(AFFILIATES)}개의 요율·쿠키·정산", "affiliates.html"),
        ("04", "세금·출금 실수령 가이드", "W-8BEN 10%·3.3%·Payoneer vs Wise", "guides.html#g-tax-payout"),
    ],
    "guides": [
        ("01", "애드센스 승인 → 미디어 플레이북", "검색 미디어 + 애드센스 로드맵", "playbooks.html#pb-adsense-media"),
        ("02", "계좌 세팅 후 파이프라인 시작", "1단계 파이프라인 하나만 담기", "pipeline.html"),
        ("03", "내 수익 계산해 보기", "실수령액과 필요 트래픽 역산", "calculator.html"),
        ("04", "제휴 채널 DB에서 수익원 찾기", f"채널 {len(AFFILIATES)}개 비교", "affiliates.html"),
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
            f'<p class="next-eyebrow">NEXT STEP · 다음 추천 단계</p>'
            f'<nav class="next-grid" aria-label="다음 추천 단계 바로가기">{cards}</nav>'
            f'</div></section>')


def exit_toast():
    """광고가 아닌 비침해적 이탈 방지 안내 — 앱 스크립트가 세션당 1회만 노출."""
    return """<div class="exit-toast" id="exitToast" role="region" aria-label="파이프라인 저장 제안" hidden>
  <button class="et-close" id="exitToastClose" type="button" aria-label="닫기">✕</button>
  <span class="et-badge">NEXT STEP · 저장 제안</span>
  <p class="et-title">지금 1단계 파이프라인 하나만 담아두고 저장하기</p>
  <p class="et-desc">고른 플레이북은 이 브라우저에만 저장되어 다음에 이어서 할 수 있어요.</p>
  <div class="et-actions">
    <a class="btn primary et-go" id="exitToastGo" href="pipeline.html">1단계 파이프라인 담기 →</a>
    <button class="et-mute" id="exitToastMute" type="button">다시 보지 않기</button>
  </div>
</div>"""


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


def build_glance_board(context="home"):
    """한눈에 보는 36대 수익 모델 통합 비교표 (Interactive Glance Board)."""
    flags_count = {k: 0 for k, _ in GLANCE_FILTERS}
    rows = ""
    for p in PLAYBOOKS:
        g = p.get("group", "platform")
        gl = p.get("glance", {})
        flags = gl.get("flags", [])
        for k in flags:
            if k in flags_count:
                flags_count[k] += 1
        short = p["title"].split(" — ")[0]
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
    for key, label in GLANCE_FILTERS:
        chips += (
            f'<button class="gchip" type="button" data-gfilter="{key}" aria-pressed="false">{esc(label)} <em>{flags_count[key]}</em></button>'
        )
    return f'''<div class="glance" id="glanceBoard" data-context="{context}">
  <div class="glance-bar">
    <div class="glance-chips" role="group" aria-label="통합 비교표 필터">{chips}</div>
    <div class="glance-meta"><span id="glanceCount" aria-live="polite">전체 {len(PLAYBOOKS)}개 모델</span><button class="btn small ghost" id="glanceExpand" type="button" aria-expanded="false">전체 펼치기</button></div>
  </div>
  <div class="glance-scroll" id="glanceScroll" tabindex="0">
    <table class="glance-table">
      <thead><tr><th scope="col" class="g-no">#</th><th scope="col">모델명</th><th scope="col">분야</th><th scope="col">초기자본</th><th scope="col">난이도</th><th scope="col">첫 수익</th><th scope="col">월 예상치 (가정)</th><th scope="col">핵심 병목 (1줄)</th><th scope="col" class="g-pipe">내 파이프라인</th><th scope="col"><span class="sr-only">상세</span></th></tr></thead>
      <tbody>{rows}</tbody>
    </table>
  </div>
  <p class="glance-empty" id="glanceEmpty" hidden>조건에 맞는 모델이 없습니다. 다른 필터나 '전체'를 눌러 주세요.</p>
  <p class="glance-note">행을 누르면 해당 상세 플레이북으로 바로 이동합니다. ‘+ 담기’를 누르면 <a href="pipeline.html">내 파이프라인 빌더</a>의 5단계 보드에 담깁니다. 월 예상치는 공개 자료·가정 기반이며 수익을 보장하지 않습니다. <a href="calculator.html">수익 계산기</a>로 내 숫자를 넣어 확인하세요.</p>
</div>'''


# ─────────────────────────── INDEX ───────────────────────────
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
  <dl class="mini-dl"><div><dt>쿠키</dt><dd>{esc(a['cookie_display'])}</dd></div><div><dt>최소 지급</dt><dd>{esc(a['min_payout'])}</dd></div></dl>
  <a class="text-link" href="affiliates.html#aff-{a['id']}">상세 조건 보기 →</a>
</article>"""

    pb_pick = ["ai-micro-saas", "ai-automation-agency", "ai-virtual-model", "minc-designhub", "meritz-partners", "naver-blog"]
    pbm = {p["id"]: p for p in PLAYBOOKS}
    pb_cards = ""
    for pid in pb_pick:
        p = pbm[pid]
        pb_cards += f"""<article class="pb-mini cat-{p['group']}">
  <div class="pb-mini-top"><span class="pb-mini-ic">{icon_svg(p['group'])}</span><span class="num">{p['no']:02d}</span></div>
  <div class="pb-mini-pills"><span class="pill group-pill">{esc(GROUP_LABEL[p['group']])}</span><span class="pill ghost">{esc(p['category'])}</span></div>
  <h3><a href="playbooks.html#pb-{p['id']}">{esc(p['title'].split(' — ')[0])}</a></h3>
  <p>{esc(p['tagline'])}</p>
  <div class="kpi-strip mini">
    <span class="kpi-chip"><i>예상 수익</i><b>{esc(p['meta']['earn'])}</b></span>
    <span class="kpi-chip"><i>초기 비용</i><b>{esc(p['meta']['capital'])}</b></span>
    <span class="kpi-chip"><i>난이도</i><b>{esc(p['meta']['difficulty'])}</b></span>
    <span class="kpi-chip"><i>정산 통화</i><b>{esc(p['meta']['currency'])}</b></span>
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
  <span class="pill">심층 가이드</span>
  <h3>{esc(g['title'])}</h3>
  <p>{esc(g['lead'])}</p>
  <span class="text-link">읽기 →</span>
</a>"""

    faqs = [
        ("이 사이트의 수수료율·정산 조건은 얼마나 믿을 수 있나요?",
         "모든 수치는 플랫폼 공식 페이지, 공식 약관, 국내외 공개 자료로 확인해 카드·표에 출처와 확인일을 함께 표시했습니다. 다만 플랫폼이 조건을 수시로 바꾸므로 신청·운영 직전에 공식 페이지에서 한 번 더 확인하세요."),
        ("0원으로 바로 시작할 수 있는 제휴 채널은 무엇인가요?",
         "쿠팡 파트너스, 네이버 브랜드 커넥트, 애드픽, 링크프라이스, 텐핑, 트립닷컴, 마이리얼트립, 알리익스프레스, 테무, PartnerStack 등 가입비가 없는 채널이 대부분입니다. 단, 쿠팡의 최종 승인(누적 판매 15만 원)이나 아마존의 180일·3건 조건처럼 '수익 전 관문'은 있습니다."),
        ("트립닷컴 어필리에이트 가입이 안 되는데 왜인가요?",
         "가입 신청과 계정 활성화·승인은 다른 단계입니다. 사업 정보(개인/콘텐츠/CPS/한국)와 채널 소개를 실제대로 입력해야 하고, 계정 심사에 영업일 1~14일이 걸린 사례가 있습니다. 팔로워 수를 요구하는 별도 '트립 크리에이터' 프로그램(IG·틱톡 약 5,000명 이상이 유리)과 제휴 CPS를 혼동하지 마세요."),
        ("블로그 없이 SNS만으로도 수익화할 수 있나요?",
         "가능한 곳과 아닌 곳이 갈립니다. 쿠팡 파트너스·애드픽·텐핑·테무는 SNS도 되지만, 아고다·클룩 제휴 파트너·부킹닷컴은 웹사이트가 필수입니다. 클룩 Kreator는 웹사이트 대신 팔로워 5,000명 이상과 프로모션 코드를 씁니다."),
        ("수익·마진 계산기는 어떻게 쓰나요?",
         "월 방문자 수, 링크 클릭률, 구매 전환율, 객단가, 수수료율, 비용·출금 수수료·세율을 넣으면 예상 월 실수령액과 목표 금액에 필요한 방문자·판매 건수를 계산합니다. '리커링 시뮬레이터' 탭에서는 구독형 제휴의 12개월 누적 커미션을 볼 수 있습니다."),
        ("해외 플랫폼 수익의 세금은 어떻게 되나요?",
         "미국 계열 플랫폼은 W-8BEN을 제출하면 한미 조세조약에 따라 원천징수 10%가 적용되고(미제출 30%, 3년마다 갱신), 국내에서는 전 세계 소득을 5월 종합소득세로 신고합니다. 국내 제휴는 지급 시 3.3%가 원천징수됩니다. 자세한 내용은 세금·정산 가이드에 정리했습니다."),
        ("미리캔버스·메리츠파트너스·유튜브 쇼핑은 어떻게 시작하나요?",
         "미리캔버스 디자인허브는 기여자 가입 후 요소를 제출해 심사를 받고, 신규는 심사 대기 20개 제한이 있습니다. 메리츠파트너스는 손해보험 설계사 시험(2과목 60점 이상)과 30시간 등록교육 후 위촉됩니다. 유튜브 쇼핑 제휴는 YPP 가입과 구독자 500명이 기준입니다. 각 절차·수수료는 해당 플레이북과 채널 카드에 정리했습니다."),
        ("AI로 할 수 있는 부업에는 무엇이 있나요?",
         "이 사이트에는 AI/자동화 플레이북이 8편 있습니다: AI 에이전트 파이프라인, AI 숏폼·상세페이지·썸네일 외주 대행, 노코드 AI 마이크로 SaaS, AI 챗봇·업무 자동화 에이전시, AI 음악·BGM 스톡, AI 가상 모델·룩북 대행, AI 내레이션·오디오북·다국어 더빙, AI 프롬프트·자동화 템플릿 판매. 홈 상단 통합 비교표에서 '자동화 가능' 필터로 한눈에 볼 수 있습니다."),
        ("한눈에 보는 통합 비교표(글랜스 보드)는 어떻게 쓰나요?",
         "모델명·분야·초기자본·난이도·첫 수익까지 기간·월 예상치(가정)·핵심 병목을 36개 모델 한 줄씩 비교합니다. 상단 필터 칩(초기자본 0원·얼굴/실명 비노출·자동화 가능·빠른 첫 수익 1~2주·고단가/월 100만+)을 누르면 해당 모델만 남고, 행을 누르면 상세 플레이북으로 바로 이동합니다."),
        ("가입 후 계좌·세금 정보는 무엇을 더 등록해야 하나요?",
         "플랫폼 가입만으로는 입금되지 않습니다. 해외 플랫폼은 W-8BEN 세금 정보와 지급 계좌(Payoneer 미국 가상계좌의 라우팅·어카운트 넘버, Wise, PayPal 인증)를, 국내 플랫폼은 통장사본·신분증·본인 명의 계좌를 등록해야 합니다. 각 플레이북 STEP 1·STEP 3의 '추가 가입·정산 계좌 세팅'과 심층 가이드 「가입·결제·정산 계좌 세팅」에 순서를 정리했습니다."),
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
{{"@type":"WebSite","name":"{BRAND}","url":"{SITE_URL}/","inLanguage":"ko","description":"온라인 수익화 플레이북과 국내·글로벌 제휴 채널 데이터베이스"}},
{{"@type":"Organization","name":"{BRAND}","url":"{SITE_URL}/","logo":"{SITE_URL}/favicon.svg"}},
{{"@type":"FAQPage","mainEntity":[{faq_json}]}}
]}}
</script>"""

    map_html = build_matrix()
    body = f"""<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="eyebrow">VERIFIED SIDE-INCOME &amp; AFFILIATE INTELLIGENCE · {VERIFIED}</p>
      <h1>유튜브에 돌아다니는 부업이 아니라,<br><span class="hl">사업자처럼 계산하는 수익화 지도.</span></h1>
      <p class="lead">{len(AFFILIATES)}개 제휴(어필리에이트) 채널의 수수료율·쿠키·최소 지급액·승인 조건을 공개 출처로 검증하고, {len(PLAYBOOKS)}개 실전 플레이북에 마진·세금·실패 지점까지 담았습니다. 숫자로 비교하고, 계산기로 내 트래픽의 실수령액을 확인하세요.</p>
      <div class="hero-cta">
        <a class="btn primary" href="#glance">한눈에 비교표 보기</a>
        <a class="btn ghost" href="pipeline.html">내 파이프라인 빌더</a>
        <a class="btn ghost" href="affiliates.html">제휴 채널 DB</a>
        <a class="btn ghost" href="calculator.html">수익 계산기</a>
      </div>
      <ul class="hero-chips">
        <li><strong>{len(AFFILIATES)}</strong> 검증 채널</li>
        <li><strong>{len(PLAYBOOKS)}</strong> 실전 플레이북</li>
        <li><strong>{len(GUIDES)}</strong> 심층 가이드</li>
        <li><strong>{zero_count}</strong> 무자본 시작 가능</li>
      </ul>
    </div>
    <aside class="hero-panel" aria-label="이번 주 핵심 수치">
      <div class="hp-head"><span class="dot"></span> 이번 주 먼저 볼 숫자</div>
      <div class="hp-row"><span>미리캔버스 디자인허브</span><strong>단일 35% · 월 10만 원~</strong></div>
      <div class="hp-row"><span>AI 마이크로 SaaS</span><strong>$29 × 100명 ≈ 월 $2,786</strong></div>
      <div class="hp-row"><span>Suno Pro</span><strong>$8~10 · 월 20곡 다운로드</strong></div>
      <div class="hp-row"><span>AI 챗봇 에이전시</span><strong>구축 $1,000~ + 월 $150~</strong></div>
      <div class="hp-row"><span>프롬프트 마켓</span><strong>PromptBase 20% · 추천 링크 0%</strong></div>
      <div class="hp-row"><span>메리츠파트너스</span><strong>수익자 첫 달 평균 150만 원</strong></div>
      <div class="hp-row"><span>쿠팡 파트너스</span><strong>기본 3% · 24시간</strong></div>
      <div class="hp-foot">출처·확인일은 각 채널 카드와 플레이북에 표시</div>
    </aside>
  </div>
</section>

{ad_slot("top-leaderboard", "홈 · 히어로 직후")}

<section class="section tight glance-sec" id="glance">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">GLANCE BOARD · 한눈에 보기</p><h2>한눈에 보는 {len(PLAYBOOKS)}대 수익 모델 통합 비교표</h2></div>
      <p class="sec-desc">스크롤을 길게 내리지 않아도 <strong>모델명 · 분야 · 초기자본 · 난이도 · 첫 수익까지 · 월 예상치(가정) · 핵심 병목</strong>을 한 줄씩 비교합니다. 위 필터 칩을 누르면 조건에 맞는 모델만 남고, 행을 누르면 해당 상세 플레이북으로 바로 열립니다.</p>
    </div>
    {build_glance_board('home')}
  </div>
</section>

{ad_slot("in-article", "홈 · 통합 비교표 직후")}

<section class="section tight" id="pipeline">
  <div class="wrap">
    <div class="pipe-promo">
      <div class="pipe-promo-copy">
        <p class="eyebrow">PIPELINE BUILDER · 단계별 성장 로드맵</p>
        <h2>내 파이프라인 빌더 — 하나씩 채우는 N잡 수익 파이프라인</h2>
        <p>플레이북 {len(PLAYBOOKS)}편을 읽고 끝내지 마세요. <strong>Stage 1 빠른 첫 수익 → Stage 2 트래픽 자산 → Stage 3 디지털 자동 판매 → Stage 4 고단가·리커링/AI 사업화</strong> 순서로 내 파이프라인을 하나씩 채웁니다. 파이프라인마다 5단계 스텝퍼(후보 담기 → 가입·계좌 → 첫 실행 → 첫 수익 → 루틴/자동화), 현재 월 수익, 체크리스트 진행률을 한 화면에서 관리하고, 데이터는 브라우저에만 저장됩니다. 비교표와 플레이북 카드의 <strong>‘+ 내 파이프라인에 추가’</strong> 버튼으로 어디서든 바로 담을 수 있습니다.</p>
        <div class="pipe-promo-cta">
          <a class="btn primary" href="pipeline.html">내 파이프라인 빌더 열기</a>
          <a class="btn ghost" href="pipeline.html#roadmap">4단계 로드맵 보기</a>
        </div>
      </div>
      <ol class="pipe-promo-stages">
        <li><span>STAGE 1</span><strong>무자본 빠른 첫 수익</strong><small>AI 제작 외주 · 좌담회 · 리뷰</small></li>
        <li><span>STAGE 2</span><strong>검색/SNS 트래픽 자산</strong><small>애드센스 · 스레드 · 쇼츠</small></li>
        <li><span>STAGE 3</span><strong>잠자는 동안 팔리는 디지털 자산</strong><small>KDP · 미리캔버스 · 전자책</small></li>
        <li><span>STAGE 4</span><strong>고단가 제휴·리커링·자동화</strong><small>SaaS 리커링 · 메리츠 · AI 마이크로 SaaS</small></li>
      </ol>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">START HERE · 3초 루트</p><h2>내 조건에서 3초 만에 출발점 찾기</h2></div>
      <p class="sec-desc">자본·언어·가진 채널에 따라 먼저 손대야 할 곳이 다릅니다. 아래 4개 경로 중 하나를 고르면 조건에 맞는 채널·플레이북만 걸러 보여줍니다.</p>
    </div>
    <div class="path-grid">
      <a class="path-card cat-domestic" href="affiliates.html?capital=zero&amp;english=none">
        <span class="path-tag">A · 무자본·한국어</span>
        <h3>블로그·SNS가 있다</h3>
        <p>쿠팡 파트너스 · 네이버 쇼핑 커넥트 · 리플알바 · 애드픽부터. 글 1편으로 방문자당 수익을 먼저 측정합니다.</p>
        <span class="text-link">해당 채널만 보기 →</span>
      </a>
      <a class="path-card cat-travel" href="affiliates.html?category=travel">
        <span class="path-tag">B · 여행 콘텐츠</span>
        <h3>여행 기록이 쌓여 있다</h3>
        <p>마이리얼트립(원화·7일)을 시작으로 트립닷컴·아고다·클룩. 객단가 30만 원의 5%를 계산해 봅니다.</p>
        <span class="text-link">여행 채널만 보기 →</span>
      </a>
      <a class="path-card cat-digital" href="playbooks.html?group=digital">
        <span class="path-tag">C · 디자인·지식 자산</span>
        <h3>만든 것을 팔고 싶다</h3>
        <p>미리캔버스 35% 로열티 · 크몽 전자책 · 탈잉 클래스 · KDP. 한 번 만들어 반복 판매하는 구조입니다.</p>
        <span class="text-link">디지털 상품 플레이북 →</span>
      </a>
      <a class="path-card cat-global" href="affiliates.html?category=global&amp;earn=recurring">
        <span class="path-tag">D · 영어·고단가</span>
        <h3>B2B·AI 리커링을 노린다</h3>
        <p>Writesonic 30% 평생, PartnerStack·Impact의 20~30% 리커링. 비교·대안 콘텐츠로 전환을 잡습니다.</p>
        <span class="text-link">글로벌 리커링만 보기 →</span>
      </a>
    </div>
  </div>
</section>

<section class="section" id="exec-flow">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">EXECUTION FLOW · 가입에서 입금까지</p><h2>플레이북을 열면 그대로 따라하는 3단계</h2></div>
      <p class="sec-desc">모든 플레이북에 <strong>STEP 1 가입·준비 → STEP 2 첫 실행 → STEP 3 수익화·정산</strong> 카드가 들어 있습니다. 각 항목은 체크하면 진행률이 브라우저에 저장되어, 다음 방문 때 이어서 할 수 있습니다.</p>
    </div>
    <div class="method-grid">
      <a class="method-card" href="playbooks.html">
        <span class="num">STEP 1</span><h3>가입 및 준비</h3>
        <p>어디서 가입하는지, 신분증·계좌·W-8BEN·사업자 여부 같은 준비물, 승인 조건과 소요 시간을 먼저 확인합니다.</p>
        <span class="text-link">플레이북 36편 보기 →</span>
      </a>
      <a class="method-card" href="affiliates.html">
        <span class="num">STEP 2</span><h3>첫 실행과 바로가기</h3>
        <p>가입 직후 첫 콘텐츠·상품·캠페인을 세팅하는 순서. 제휴 채널 59개는 <strong>가입 3줄 체크</strong>와 공식 신청 버튼으로 바로 이동합니다.</p>
        <span class="text-link">제휴 채널 DB 보기 →</span>
      </a>
      <a class="method-card" href="guides.html#g-account-setup">
        <span class="num">STEP 3</span><h3>수익화·정산 계좌 세팅</h3>
        <p>Payoneer 미국 가상계좌(라우팅·어카운트 넘버), Wise, PayPal 인증, W-8BEN, 국내 통장사본·3.3% 원천징수까지 한 편에 정리했습니다.</p>
        <span class="text-link">계좌·세금 세팅 가이드 →</span>
      </a>
    </div>
  </div>
</section>

<section class="section alt" id="income-map">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">N잡 수익화 지도</p><h2>한눈에 보는 N잡 수익화 지도</h2></div>
      <p class="sec-desc"><strong>수익화 유형(행) × 난이도(열)</strong>로 {len(PLAYBOOKS)}개 플레이북을 정리한 매트릭스입니다. 칸을 누르면 해당 플레이북으로 바로 이동하고, 칩 아래 작은 글씨는 예상 수익(가정 포함)입니다.</p>
    </div>
    <div class="map-legend" aria-label="범례">
      <span><i class="lg lg-easy"></i>쉬움</span><span><i class="lg lg-normal"></i>보통</span><span><i class="lg lg-hard"></i>어려움</span>
      <span class="map-legend-note">초기 자본·정산 통화는 각 플레이북 카드의 KPI 칩 참고</span>
    </div>
    {map_html}
    <div class="map-routes">
      <a class="route-chip" href="playbooks.html#pb-threads-funnel"><b>얼굴 없이 시작</b><span>스레드 → 블로그 → 제휴</span></a>
      <a class="route-chip" href="playbooks.html#pb-youtube-shorts-longform"><b>영상 공략</b><span>쇼츠로 도달 → 롱폼 → 쇼핑 제휴</span></a>
      <a class="route-chip" href="playbooks.html#pb-minc-designhub"><b>디자인 자산</b><span>미리캔버스 35% → 템플릿</span></a>
      <a class="route-chip" href="playbooks.html#pb-meritz-partners"><b>자격증형</b><span>손해보험 설계사 → 위촉 수수료</span></a>
      <a class="route-chip" href="playbooks.html#pb-naver-blog"><b>국내 검색</b><span>네이버 블로그 → 애드포스트·쇼핑 커넥트</span></a>
    </div>
  </div>
</section>

<section class="section alt">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">EDITOR'S PICKS</p><h2>이번 주 주목할 채널 4</h2></div>
      <p class="sec-desc">수수료율 하나만 보지 않고, 쿠키·최소 지급액·승인 조건·정산 통화를 함께 봤습니다.</p>
    </div>
    <div class="pick-grid">{picks}</div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">PLAYBOOKS</p><h2>실전 수익화 플레이북 {len(PLAYBOOKS)}편</h2></div>
      <a class="text-link" href="playbooks.html">전체 플레이북 보기 →</a>
    </div>
    <div class="pb-mini-grid">{pb_cards}</div>
  </div>
</section>

<section class="section alt">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">AFFILIATE DATABASE</p><h2>제휴 채널 DB 미리보기</h2></div>
      <a class="text-link" href="affiliates.html">필터·검색으로 전체 보기 →</a>
    </div>
    <div class="table-wrap">
      <table class="data-table">
        <thead><tr><th>채널</th><th>수수료율</th><th>쿠키·인정 기간</th><th>최소 지급</th><th>통화</th></tr></thead>
        <tbody>{tbl_rows}</tbody>
      </table>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap calc-teaser">
    <div>
      <p class="eyebrow">CALCULATOR</p>
      <h2>같은 방문 10,000명이라도 수익은 16배 차이</h2>
      <p class="lead">방문 10,000 · 링크 클릭 5% · 구매 전환 3% 기준, 쿠팡 파트너스(객단가 3만 원·3%)는 <strong>13,500원</strong>, 여행 제휴(객단가 30만 원·5%)는 <strong>225,000원</strong>입니다. 내 숫자로 계산해 보세요.</p>
      <a class="btn primary" href="calculator.html">내 트래픽으로 계산하기</a>
    </div>
    <div class="teaser-card">
      <div class="tc-row"><span>월 방문자</span><b>10,000</b></div>
      <div class="tc-row"><span>링크 클릭(5%) → 구매(3%)</span><b>15건</b></div>
      <div class="tc-row"><span>쿠팡 파트너스 · 3만 원 · 3%</span><b>13,500원</b></div>
      <div class="tc-row hl"><span>여행 제휴 · 30만 원 · 5%</span><b>225,000원</b></div>
      <p class="tc-note">세금·비용 차감 전 가정 예시</p>
    </div>
  </div>
</section>

{ad_slot("in-article", "홈 · 계산기 티저 직후")}

<section class="section alt">
  <div class="wrap">
    <div class="sec-head"><div><p class="eyebrow">DEEP GUIDES</p><h2>막히는 지점은 가이드로</h2></div><a class="text-link" href="guides.html">전체 가이드 →</a></div>
    <div class="guide-mini-grid">{guides_mini}</div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="sec-head"><div><p class="eyebrow">METHODOLOGY</p><h2>어떻게 검증했나</h2></div></div>
    <div class="method-grid">
      <div class="method-card"><span class="num">01</span><h3>공식 우선</h3><p>플랫폼 공식 약관·고객센터·요금 페이지를 1순위로 보고, 국내외 실무 정리 글은 보완·비교용으로만 씁니다.</p></div>
      <div class="method-card"><span class="num">02</span><h3>숫자마다 확인일</h3><p>수수료율·쿠키·최소 지급액·승인 조건에 출처 링크와 확인일({VERIFIED})을 붙였습니다.</p></div>
      <div class="method-card"><span class="num">03</span><h3>추정은 '가정' 표시</h3><p>계산 예시·단위 경제성은 가정임을 명시하고, 수익을 보장하지 않습니다.</p></div>
      <div class="method-card"><span class="num">04</span><h3>바뀌면 고친다</h3><p>요율·정산 조건 변경은 오류 제보를 받아 재확인 후 수정합니다.</p></div>
    </div>
  </div>
</section>

<section class="section alt">
  <div class="wrap narrow">
    <div class="sec-head"><div><p class="eyebrow">FAQ</p><h2>자주 묻는 질문</h2></div></div>
    <div class="faq-list">{faq_html}</div>
  </div>
</section>
{next_steps("index")}
{ad_slot("bottom-multiplex", "홈 · 본문 끝 푸터 위")}
"""
    return head(
        "index",
        f"{BRAND} — 실전 온라인 수익화 · 제휴 채널 DB · 수익 계산기",
        f"{len(AFFILIATES)}개 국내·글로벌 제휴(어필리에이트) 채널의 수수료율·쿠키·정산 조건을 공개 출처로 검증하고, {len(PLAYBOOKS)}개 실전 수익화 플레이북(가입 → 실행 → 수익화 3단계 로드맵·체크리스트)과 수익 계산기, 가입·정산 계좌 세팅 가이드를 제공합니다.",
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
    return f"""<section class="pb-sec pb-bep"><h3>손익분기 시뮬레이션 — 목표 월 실수령별 필요량</h3>
        <p class="bep-basis"><span class="pill group-pill">기준</span> {esc(bep['basis'])}</p>
        <div class="table-wrap"><table class="data-table compact bep-table"><thead><tr><th>목표 월 실수령</th><th>필요 판매·방문 (월)</th><th>일 필요량</th><th>원가·수수료 (가정)</th><th>검산 실수령 (가정)</th></tr></thead><tbody>{rows}</tbody></table></div>
        <p class="note">{esc(bep['note'])}</p>
      </section>"""


def render_template(p):
    tpl = p.get("template")
    if not tpl:
        return ""
    code = "\n".join(tpl["lines"])
    return f"""<section class="pb-sec pb-tpl"><h3>바로 쓰는 복붙 템플릿 · 체크리스트</h3>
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
        f"<li><div class=\"pit-trap\"><span class=\"pit-badge\">함정</span><strong>{esc(t)}</strong></div>"
        f"<div class=\"pit-fix\"><span class=\"pit-badge fix\">처방</span><p>{esc(f)}</p></div></li>"
        for t, f in pits
    )
    return f"""<section class="pb-sec pb-pit"><h3>실무 함정 &amp; 복구 처방전</h3><ol class="pit-list">{items}</ol></section>"""


def render_journey(p):
    """가입 → 실행 → 수익화 3단계 로드맵 + 추가 가입·정산 계좌 + 공식 바로가기 CTA."""
    j = JOURNEY[p["id"]]
    steps_meta = [("s1", "STEP 1", "가입 및 준비", j["step1"]),
                  ("s2", "STEP 2", "첫 실행 방법", j["step2"]),
                  ("s3", "STEP 3", "수익화 및 정산", j["step3"])]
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
            '<div class="pj-accounts"><h4>추가 가입 · 결제 · 정산 계좌 세팅</h4>'
            f'<ul class="pj-acc-list">{accs}</ul>'
            '<p class="pj-acc-note">계좌 예금주·영문 이름은 플랫폼 계정과 같아야 하고, 세금 정보(W-8BEN 등)와 지급 계좌를 모두 등록해야 실제 입금된다. 자세한 순서는 <a href="guides.html#g-account-setup">가입·결제·정산 계좌 세팅 가이드</a>.</p></div>'
        )
    links = j["links"]
    main = (f'<a class="btn primary pj-cta-main" href="{esc(links[0][1])}" target="_blank" rel="noopener noreferrer">{esc(links[0][0])}</a>')
    subs = "".join(
        f'<a class="btn ghost pj-cta-sub" href="{esc(u)}" target="_blank" rel="noopener noreferrer">{esc(lbl)}</a>'
        for lbl, u in links[1:]
    )
    common = (
        '<div class="pj-common" aria-label="공통 정산 계좌·세금 세팅"><span class="pj-common-t">공통 정산 세팅</span>'
        '<a href="https://www.payoneer.com/ko/" target="_blank" rel="noopener noreferrer">Payoneer 미국 가상계좌 ↗</a>'
        '<a href="https://wise.com/kr/" target="_blank" rel="noopener noreferrer">Wise 가입 ↗</a>'
        '<a href="https://www.paypal.com/kr/home" target="_blank" rel="noopener noreferrer">PayPal 계좌 인증 ↗</a>'
        '<a href="https://www.irs.gov/forms-pubs/about-form-w-8-ben" target="_blank" rel="noopener noreferrer">W-8BEN 안내 ↗</a>'
        '<a href="guides.html#g-account-setup">계좌·세금 세팅 가이드 →</a></div>'
    )
    return f"""<section class="pb-sec pb-journey" aria-label="가입 → 실행 → 수익화 3단계 로드맵">
        <div class="pj-head">
          <h3>가입 → 실행 → 수익화 3단계 실행 로드맵</h3>
          <div class="pj-progress" data-pj-progress="{p['id']}">
            <span class="pj-bar" aria-hidden="true"><i></i></span>
            <b class="pj-pct">0%</b><small class="pj-count">0 / 0 완료</small>
            <button class="pj-reset" type="button" data-pj-reset="{p['id']}" aria-label="이 플레이북 체크 초기화">초기화</button>
          </div>
        </div>
        <p class="pj-intro">각 항목을 체크하면 진행률이 브라우저에 저장됩니다(이 기기·이 브라우저에만). 아래 버튼으로 공식 가입·신청 페이지를 새 창에서 엽니다.</p>
        <ol class="pj-steps">{cards}</ol>
        {acc_html}
        {common}
        <div class="pj-cta" aria-label="공식 사이트 바로가기">{main}{subs}</div>
      </section>"""


def render_playbook(p):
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
        p["title"], p["tagline"], p["category"], GROUP_LABEL.get(g, ""),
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
    <h2>{esc(p['title'])}</h2>
    <p class="pb-tagline">{esc(p['tagline'])}</p>
    <div class="pb-kpis">
      <span class="kpi-chip"><i>예상 수익</i><b>{esc(p['meta'].get('earn', '—'))}</b></span>
      <span class="kpi-chip"><i>초기 비용</i><b>{esc(p['meta']['capital'])}</b></span>
      <span class="kpi-chip"><i>난이도</i><b>{esc(p['meta']['difficulty'])}</b></span>
      <span class="kpi-chip"><i>정산 통화</i><b>{esc(p['meta'].get('currency', 'KRW'))}</b></span>
    </div>
    <dl class="pb-meta">
      <div><dt>시작 자본</dt><dd>{esc(p['meta']['capital'])}</dd></div>
      <div><dt>첫 수익까지</dt><dd>{esc(p['meta']['first'])}</dd></div>
      <div><dt>난이도</dt><dd>{esc(p['meta']['difficulty'])}</dd></div>
      <div><dt>핵심 리스크</dt><dd>{esc(p['meta']['risk'])}</dd></div>
    </dl>
  </header>
  <details class="pb-body" open>
    <summary>플레이북 펼치기 / 접기</summary>
    <div class="pb-inner">
      <div class="pb-intro">{p['summary']}</div>
      {render_journey(p)}
      {render_bep(p)}
      {render_template(p)}
      {render_pitfalls(p)}
      <section class="pb-sec"><h3>실전 설계도</h3><ol class="step-list">{steps}</ol></section>
      <section class="pb-sec"><h3>오늘 바로 할 일 <small class="pj-sec-hint">체크하면 저장됩니다</small></h3><ul class="check-list cl-check">{today}</ul></section>
      <details class="pb-fold"><summary>구조 · 핵심 수치 · 단위 경제성 자세히 보기</summary>
        <div class="pb-fold-inner">
          <section class="pb-sec"><h3>구조 — 돈은 어디서 나오는가</h3>{structure}</section>
          <section class="pb-sec"><h3>핵심 수치</h3>
            <div class="table-wrap"><table class="data-table compact"><thead><tr><th>항목</th><th>값</th><th>비고</th></tr></thead><tbody>{numbers}</tbody></table></div>
          </section>
          <section class="pb-sec"><h3>{esc(p['unit']['title'])}</h3>
            <div class="unit-box"><ul>{unit_rows}</ul><p class="note">{esc(p['unit']['note'])}</p></div>
          </section>
        </div>
      </details>
      <details class="pb-fold"><summary>실패 지점 · 세무·정산 · 자동화 · 출처 자세히 보기</summary>
        <div class="pb-fold-inner">
          <section class="pb-sec"><h3>실패 지점</h3><ul class="warn-list">{failures}</ul></section>
          <div class="pb-two">
            <section class="pb-sec"><h3>세무·정산</h3><p>{esc(p['tax'])}</p></section>
            <section class="pb-sec"><h3>자동화 범위</h3><p>{esc(p['automation'])}</p></section>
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
{{"@context":"https://schema.org","@type":"CollectionPage","name":"실전 수익화 플레이북","inLanguage":"ko","url":"{SITE_URL}/playbooks.html","hasPart":[{{"@type":"ItemList","numberOfItems":{len(PLAYBOOKS)},"itemListElement":[{",".join('{"@type":"ListItem","position":%d,"name":%s,"url":"%s/playbooks.html#pb-%s"}' % (p['no'], json_str(p['title']), SITE_URL, p['id']) for p in PLAYBOOKS)}]}}]}}
</script>"""
    body = page_hero(
        "PLAYBOOKS",
        f"실전 수익화 플레이북 {len(PLAYBOOKS)}편",
        "단순 나열을 거부합니다. 각 플레이북은 <strong>가입 → 실행 → 수익화 3단계 로드맵(체크리스트·진행률 저장) → 손익분기 시뮬레이션 → 복붙 템플릿 → 함정&복구 처방전 → 설계도 → 오늘 할 일</strong> 순서로, 공식 가입·정산 계좌 세팅과 바로가기 버튼까지 담았습니다. 상단 <strong>통합 비교표</strong>에서 36개 모델을 한 화면으로 비교하거나, 아래 <strong>카테고리 탭과 키워드 검색</strong>으로 원하는 모델만 골라 보세요.",
        f'<div class="toc" aria-label="플레이북 목차">{toc}</div>',
    ) + ad_slot("top-leaderboard", "플레이북 · 히어로 직후") + f"""<section class="section tight" id="glance"><div class="wrap">
  <div class="sec-head">
    <div><p class="eyebrow">GLANCE BOARD</p><h2>한눈에 보는 {len(PLAYBOOKS)}대 수익 모델 통합 비교표</h2></div>
    <p class="sec-desc">모델명·분야·초기자본·난이도·첫 수익까지 기간·월 예상치(가정)·핵심 병목을 한 줄씩 비교합니다. 필터 칩을 누르면 조건에 맞는 모델만 남고, 행을 누르면 해당 상세 플레이북으로 바로 이동합니다.</p>
  </div>
  {build_glance_board('playbooks')}
</div></section>""" + f"""<section class="section tight"><div class="wrap">
  <div class="pb-toolbar" id="pbToolbar">
    <div class="pb-tabs" role="tablist" aria-label="플레이북 카테고리 필터">{tabs_html}</div>
    <div class="pb-tools">
      <div class="pb-search">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/></svg>
        <input id="pbSearch" type="search" placeholder="키워드 검색: 미리캔버스, 35%, 쇼츠, 메리츠, AI, SaaS" aria-label="플레이북 키워드 검색" autocomplete="off">
      </div>
      <span class="muted" id="pbCount">총 {len(PLAYBOOKS)}편</span>
      <button class="btn small ghost" id="toggleAllPb" type="button">모두 접기 / 펼치기</button>
    </div>
  </div>
  <div class="pb-progress-strip" id="pbGlobalProgress" aria-live="polite">
    <div class="pg-txt"><strong>전체 실행 체크리스트 진행률</strong><span id="pbGlobalCount">0 / 0 항목 완료</span></div>
    <span class="pg-bar" aria-hidden="true"><i id="pbGlobalBar"></i></span>
    <b id="pbGlobalPct">0%</b>
    <button class="btn small ghost" id="pbGlobalReset" type="button">전체 초기화</button>
  </div>
  <p class="empty-note" id="pbEmpty" hidden>조건에 맞는 플레이북이 없습니다. 다른 키워드나 카테고리를 선택해 보세요.</p>
  <div id="pbList">{arts}</div>
</div></section>""" + next_steps("playbooks") + ad_slot("bottom-multiplex", "플레이북 · 본문 끝 푸터 위")
    return head(
        "playbooks",
        f"실전 수익화 플레이북 {len(PLAYBOOKS)}편 — 가입·실행·수익화 3단계 로드맵 | {BRAND}",
        f"미리캔버스 35% 로열티, 메리츠파트너스, 리플알바, 유튜브 쇼츠·롱폼, 인스타 DM, 스레드 퍼널, 네이버 블로그, 크몽·탈잉, 해외구매대행, 이모티콘, 웹소설, 콜드메일, 뉴스레터, 리서치 패널, 정부 지원사업, AI 마이크로 SaaS, AI 자동화 에이전시, AI 음악·가상모델·더빙·프롬프트까지 {len(PLAYBOOKS)}개 수익화 모델의 손익분기·템플릿·함정·세금을 정리한 실전 플레이북.",
        "playbooks.html",
        ld,
    ) + body + footer()


# ─────────────────────────── PIPELINE BUILDER PAGE ───────────────────────────
def build_pipeline():
    pmeta = {}
    for p in PLAYBOOKS:
        g = p.get("group", "platform")
        pmeta[p["id"]] = {
            "id": p["id"], "no": p["no"],
            "title": p["title"].split(" — ")[0],
            "group": g, "groupLabel": GROUP_LABEL.get(g, g),
            "earn": p["meta"].get("earn", "—"),
            "capital": p["meta"].get("capital", "—"),
            "first": p["meta"].get("first", "—"),
            "clTotal": cl_total(p),
            "href": f"playbooks.html#pb-{p['id']}",
        }
    tracks = []
    for t in PIPELINE_TRACKS:
        tracks.append({
            "key": t["key"], "stage": t["stage"], "short": t["short"], "sub": t["sub"],
            "title": t["title"], "desc": t["desc"], "primary": t["primary"],
            "picks": [{"id": pid, "role": role, "why": why} for pid, role, why in t["picks"]],
        })
    payload = json.dumps({
        "goalDefault": 3000000,
        "steps": PIPE_STEPS,
        "playbooks": pmeta,
        "tracks": tracks,
    }, ensure_ascii=False).replace("</", "<\\/")

    ld = f"""<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"WebPage","name":"내 파이프라인 빌더","url":"{SITE_URL}/pipeline.html","inLanguage":"ko","description":"Stage 1→Stage 4 단계별 성장 로드맵과 5단계 스텝퍼로 나만의 온라인 수익 파이프라인을 하나씩 채우고 관리하는 무료 도구."}}
</script>"""
    hero = page_hero(
        "PIPELINE BUILDER · 단계별 성장 로드맵",
        "내 파이프라인 빌더 — 단계별로 하나씩 채우는<br>N잡 수익 파이프라인",
        "플레이북 36편을 한꺼번에 벌이지 마세요. <strong>Stage 1 빠른 첫 수익 → Stage 2 트래픽 자산 → Stage 3 디지털 자동 판매 → Stage 4 고단가·리커링/AI 사업화</strong> 순서로 파이프라인을 하나씩 채웁니다. 각 파이프라인은 <strong>5단계(① 후보 담기 → ② 가입·계좌 → ③ 첫 실행 → ④ 첫 수익 → ⑤ 루틴/자동화)</strong> 중 <strong>지금 할 1단계</strong>만 하이라이트합니다. 모든 데이터는 이 브라우저의 <code>localStorage</code>에만 저장됩니다.",
        '<div class="pipe-hero-actions">'
        '<button class="btn primary" id="pipeStartStage1" type="button">1단계부터 하나만 골라 시작하기</button>'
        '<button class="btn ghost" id="pipeApplySet" type="button">추천 4단계 로드맵 깔기</button>'
        '</div>'
        '<p class="pipe-hero-hint">처음이라면 <strong>‘1단계부터 하나만 골라 시작하기’</strong>로 Stage 1 추천 트랙을 열고 플레이북 1개만 담아 보세요. 익숙하면 <strong>‘추천 4단계 로드맵 깔기’</strong>로 4개 Stage를 한 번에 펼칠 수 있습니다.</p>',
    )
    body = hero + ad_slot("top-leaderboard", "파이프라인 · 히어로 직후") + f"""<div id="pipeApp">
<section class="section tight" aria-label="내 파이프라인 요약 KPI">
  <div class="wrap">
    <div class="pipe-kpi" id="pipeKpi">
      <div class="pipe-kpi-card"><span class="pk-lab">운영 중 파이프라인</span><strong id="kpiCount">0<em>개</em></strong><small id="kpiCountSub">아직 없음 — 아래에서 시작</small></div>
      <div class="pipe-kpi-card"><span class="pk-lab">완료 단계 합계</span><strong id="kpiSteps">0<em> / 0</em></strong><small>5단계 × 파이프라인 수</small></div>
      <div class="pipe-kpi-card goal"><label class="pk-lab" for="pipeGoal">목표 월 수익</label><span class="kpi-input"><input id="pipeGoal" type="number" inputmode="numeric" min="0" step="100000" value="3000000" aria-label="목표 월 수익(원)"><i>원</i></span><small>내 목표를 입력하면 달성률에 바로 반영됩니다</small></div>
      <div class="pipe-kpi-card income"><span class="pk-lab">현재 월 합산 수익</span><strong id="kpiIncome">0<em>원</em></strong><small id="kpiIncomeSub">목표의 0%</small></div>
      <div class="pipe-goalbar">
        <div class="pipe-goalbar-head"><span>목표 달성률 <b id="kpiPct">0%</b></span><span id="kpiRemain">남은 목표 3,000,000원</span></div>
        <span class="pg-bar pipe-goal-track" role="progressbar" aria-label="목표 월 수익 달성률" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" id="kpiTrack"><i id="kpiBar"></i></span>
      </div>
    </div>
  </div>
</section>

<section class="section tight" id="roadmap">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">STAGE ROADMAP · 4단계 성장 로드맵</p><h2>지금 몇 단계를 채우고 있나요?</h2></div>
      <p class="sec-desc">Stage 1에서 <strong>첫 수익(4단계)</strong>에 도달하면 Stage 2 추천 슬롯이 열리고, 그다음 Stage 3 → Stage 4 순서로 채웁니다. 한 번에 다 하지 않아도 됩니다. <strong>지금 단계 하나만</strong> 먼저 끝내세요.</p>
    </div>
    <ol class="stage-bar" id="stageBar" aria-label="Stage 1~4 성장 로드맵 진행 상태"></ol>
    <div class="track-grid" id="trackGrid"></div>
  </div>
</section>

{ad_slot("in-article", "파이프라인 · 로드맵과 카드 보드 사이")}

<section class="section tight" id="my-pipelines">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">MY PIPELINES · 내 파이프라인 보드</p><h2>내 파이프라인 카드 보드</h2></div>
      <div class="pipe-tools">
        <button class="btn small ghost" id="pipeExport" type="button">JSON 내보내기</button>
        <label class="btn small ghost pipe-import-label" for="pipeImport">JSON 가져오기</label>
        <input id="pipeImport" type="file" accept="application/json,.json" hidden>
        <button class="btn small ghost pipe-reset" id="pipeReset" type="button">전체 초기화</button>
      </div>
    </div>
    <p class="pipe-status" id="pipeStatus" role="status" aria-live="polite"></p>
    <div id="pipeBoard" class="pipe-board"></div>
    <p class="note">모든 데이터는 이 브라우저의 <code>localStorage</code>(<code>sih_pipeline_v1</code>)에만 저장되며 서버로 전송하지 않습니다. ‘JSON 내보내기’로 백업하고 다른 기기에서 ‘JSON 가져오기’로 복원할 수 있습니다. 플레이북 체크리스트 진행률(<code>sih_checklist_v1</code>)은 자동으로 연동됩니다.</p>
  </div>
</section>

<section class="section tight" id="next-slot">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">NEXT SLOT · 다음 채울 파이프라인</p><h2>다음에 채울 파이프라인 추천</h2></div>
      <p class="sec-desc">아직 비어 있는 Stage와 분야를 자동으로 분석해 2~3개를 제안합니다. 지금 채울 Stage가 가장 위에 강조됩니다.</p>
    </div>
    <div class="slot-grid" id="slotGrid"></div>
  </div>
</section>
</div>
<script type="application/json" id="pipeData">{payload}</script>""" + next_steps("pipeline") + ad_slot("bottom-multiplex", "파이프라인 · 본문 끝 푸터 위")
    return head(
        "pipeline",
        f"내 파이프라인 빌더 — 단계별 N잡 수익 파이프라인 로드맵 | {BRAND}",
        "Stage 1 빠른 첫 수익 → Stage 2 트래픽 자산 → Stage 3 디지털 자동 판매 → Stage 4 고단가·리커링까지, 4단계 성장 로드맵과 5단계 스텝퍼로 내 수익 파이프라인을 하나씩 채우고 월 수익·체크리스트를 관리하는 무료 파이프라인 빌더.",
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
    label = lk.get("label", "공식 가입·신청 바로가기 ↗")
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
        "AFFILIATE DATABASE",
        "국내·글로벌 제휴 채널 DB",
        f"<strong>{len(AFFILIATES)}개 채널</strong>의 수수료율, 쿠키 기간, 최소 정상액, 승인 조건, 장단점을 <strong>공개 출처 확인일 {VERIFIED}</strong> 기준으로 정리했습니다. 카드마다 <strong>가입 3줄 체크(준비물·승인 팁·정산 방식)</strong>와 <strong>공식 가입·신청 바로가기</strong> 버튼을 두어, 조건을 비교한 뒤 바로 신청할 수 있습니다. 초기자본·영어 필요 여부·심사 난이도·통화·수익 형태로 즉시 걸러 보세요.",
        f'<div class="hero-cats" aria-label="카테고리별 채널 수">{hero_cats}</div>',
    ) + ad_slot("top-leaderboard", "제휴 DB · 히어로 직후") + f"""<section class="section tight"><div class="wrap">
  <form class="filter-panel" id="affFilters" onsubmit="return false" aria-label="제휴 채널 필터">
    <div class="filter-search">
      <label for="affSearch">검색</label>
      <input id="affSearch" type="search" placeholder="예: 쿠팡, 여행, 리커링, $200, 쿠키 30일" autocomplete="off">
    </div>
    <div class="filter-grid">
      <div><label for="fCategory">분야</label><select id="fCategory"><option value="">전체</option>{cat_opts}</select></div>
      <div><label for="fCapital">초기 자본</label><select id="fCapital"><option value="">전체</option>{cap_opts}</select></div>
      <div><label for="fEnglish">영어 필요</label><select id="fEnglish"><option value="">전체</option>{eng_opts}</select></div>
      <div><label for="fDifficulty">심사 난이도</label><select id="fDifficulty"><option value="">전체</option>{diff_opts}</select></div>
      <div><label for="fCurrency">정산 통화</label><select id="fCurrency"><option value="">전체</option><option value="KRW">KRW</option><option value="USD">USD</option><option value="USD/KRW">USD/KRW</option><option value="KRW/USD">KRW/USD</option><option value="KRW/JPY">KRW/JPY</option><option value="JPY">JPY</option><option value="EUR">EUR</option></select></div>
      <div><label for="fEarn">수익 형태</label><select id="fEarn"><option value="">전체</option>{earn_opts}</select></div>
      <div><label for="fSort">정렬</label><select id="fSort">
        <option value="default">기본(편집 추천)</option>
        <option value="rate">수수료·보상 큰 순</option>
        <option value="cookie">쿠키 긴 순</option>
        <option value="min">최소 지급액 낮은 순</option>
        <option value="name">이름 가나다순</option>
      </select></div>
    </div>
    <div class="filter-foot"><span id="affCount" class="muted">총 {len(AFFILIATES)}개</span><button type="reset" class="btn small ghost" id="affReset">필터 초기화</button></div>
  </form>
  <div class="aff-grid" id="affGrid">{cards}</div>
  <p class="empty-note" id="affEmpty" hidden>조건에 맞는 채널이 없습니다. 필터를 줄여 보세요.</p>
</div></section>
<dialog class="drawer" id="affDrawer" aria-labelledby="drawerTitle">
  <div class="drawer-head"><div><p class="eyebrow" id="drawerEyebrow">제휴 채널 상세</p><h3 id="drawerTitle">채널</h3></div><button class="drawer-close" type="button" id="drawerClose" aria-label="닫기">✕</button></div>
  <div class="drawer-body" id="drawerBody"></div>
</dialog>
""" + next_steps("affiliates") + ad_slot("bottom-multiplex", "제휴 DB · 본문 끝 푸터 위")
    return head(
        "affiliates",
        f"제휴(어필리에이트) 채널 DB {len(AFFILIATES)}개 — 수수료율·쿠키·정산 비교 | {BRAND}",
        "쿠팡 파트너스, 네이버 브랜드 커넥트·스마트스토어, 알리익스프레스, 테무, 텐핑, 애드픽, 트립닷컴, 아고다, 클룩, PartnerStack, Impact, CJ, Amazon, ClickBank, Writesonic·ElevenLabs 등 AI 툴, n8n·Make·HeyGen·Descript·Gamma·PromptBase, 카카오·라인 이모티콘, 문피아·네이버 시리즈, 스티비·서브스택, 숨고, 한국리서치·엠브레인까지 수수료율·쿠키·최소 지급액을 비교합니다.",
        "affiliates.html",
    ) + body + footer()


# ─────────────────────────── CALCULATOR ───────────────────────────
def build_calculator():
    body = page_hero(
        "CALCULATOR",
        "수익·마진 계산기 &amp; 리커링 시뮬레이터",
        "목표 월 실수령액, 예상 트래픽·전환율, 객단가·수수료율, 플랫폼 비용·출금 수수료·세율을 넣으면 <strong>예상 실수령액과 필요 트래픽</strong>을 계산합니다. 구독형 제휴는 12개월 누적 커미션을 시뮬레이션합니다.",
    ) + ad_slot("top-leaderboard", "계산기 · 히어로 직후") + """<section class="section tight"><div class="wrap">
  <div class="calc-tabs" role="tablist" aria-label="계산기 모드">
    <button class="calc-tab active" role="tab" aria-selected="true" data-tab="tab-traffic" id="tabBtnTraffic" type="button">① 제휴 수익 계산기</button>
    <button class="calc-tab" role="tab" aria-selected="false" data-tab="tab-recurring" id="tabBtnRecurring" type="button">② 리커링 시뮬레이터</button>
  </div>

  <div class="calc-panel active" id="tab-traffic" role="tabpanel" aria-labelledby="tabBtnTraffic">
    <div class="preset-row" aria-label="프리셋">
      <span class="muted">프리셋:</span>
      <button type="button" class="chip-btn" data-preset="coupang">쿠팡 파트너스</button>
      <button type="button" class="chip-btn" data-preset="myrealtrip">마이리얼트립</button>
      <button type="button" class="chip-btn" data-preset="trip">트립닷컴</button>
      <button type="button" class="chip-btn" data-preset="agoda">아고다</button>
      <button type="button" class="chip-btn" data-preset="adsense">애드센스(트래픽형)</button>
    </div>
    <div class="calc-grid">
      <div class="calc-inputs">
        <h3>입력</h3>
        <div class="field"><label for="inAov">평균 객단가 (원)</label><input id="inAov" type="number" min="0" step="100" value="30000"></div>
        <div class="field"><label for="inRate">수수료율 (%)</label><input id="inRate" type="number" min="0" max="100" step="0.1" value="3"></div>
        <div class="field"><label for="inVisitors">월 방문자 수</label><input id="inVisitors" type="number" min="0" step="100" value="10000"></div>
        <div class="field"><label for="inCtr">링크 클릭률 (%) — 방문자 대비</label><input id="inCtr" type="number" min="0" max="100" step="0.1" value="5"></div>
        <div class="field"><label for="inCvr">구매 전환율 (%) — 클릭 대비</label><input id="inCvr" type="number" min="0" max="100" step="0.1" value="3"></div>
        <div class="field"><label for="inCancel">취소·반품률 (%)</label><input id="inCancel" type="number" min="0" max="100" step="0.1" value="5"></div>
        <div class="field"><label for="inCost">월 플랫폼·툴 비용 (원)</label><input id="inCost" type="number" min="0" step="1000" value="0"></div>
        <div class="field"><label for="inWithdraw">출금·환전 수수료 (%)</label><input id="inWithdraw" type="number" min="0" max="100" step="0.1" value="0"></div>
        <div class="field"><label for="inTax">예상 세율 (%)</label><input id="inTax" type="number" min="0" max="100" step="0.1" value="3.3"></div>
        <div class="field"><label for="inGoal">목표 월 실수령액 (원)</label><input id="inGoal" type="number" min="0" step="10000" value="1000000"></div>
        <p class="calc-hint">‘애드센스(트래픽형)’ 프리셋은 광고형 계산으로 전환합니다. 객단가 자리에 <strong>페이지 RPM ÷ 1,000</strong>(예: RPM 4,000원 → 4원)을 넣고 수수료율·클릭률·전환율을 100%로 두면 방문자 수 × RPM ÷ 1,000이 계산됩니다.</p>
      </div>
      <div class="calc-outputs" aria-live="polite">
        <h3>결과</h3>
        <div class="result-hero"><span>예상 월 실수령액</span><strong id="outNet">0원</strong><small id="outNetNote"></small></div>
        <div class="kpi-grid">
          <div class="kpi"><span>월 클릭 수</span><b id="outClicks">0</b></div>
          <div class="kpi"><span>월 구매 건수</span><b id="outSales">0</b></div>
          <div class="kpi"><span>세전 수수료 수입</span><b id="outGross">0원</b></div>
          <div class="kpi"><span>플랫폼·툴 비용</span><b id="outCost">0원</b></div>
          <div class="kpi"><span>출금·환전 차감</span><b id="outWithdraw">0원</b></div>
          <div class="kpi"><span>세금 차감</span><b id="outTax">0원</b></div>
          <div class="kpi wide"><span>목표 달성에 필요한 월 방문자</span><b id="outNeedVisitors">—</b></div>
          <div class="kpi wide"><span>필요 클릭 · 필요 판매 건</span><b id="outNeedDetail">—</b></div>
          <div class="kpi wide"><span>연간 환산 실수령</span><b id="outAnnual">—</b></div>
        </div>
        <div class="result-bars" id="resultBars" aria-hidden="true"></div>
      </div>
    </div>
  </div>

  <div class="calc-panel" id="tab-recurring" role="tabpanel" aria-labelledby="tabBtnRecurring" hidden>
    <div class="preset-row" aria-label="프리셋">
      <span class="muted">프리셋:</span>
      <button type="button" class="chip-btn" data-rpreset="writesonic">Writesonic 30% 평생</button>
      <button type="button" class="chip-btn" data-rpreset="synthesia">Synthesia 20%·12개월</button>
      <button type="button" class="chip-btn" data-rpreset="lemonsqueezy">Lemon Squeezy 30% 평생</button>
    </div>
    <div class="calc-grid">
      <div class="calc-inputs">
        <h3>입력</h3>
        <div class="field"><label for="inNewCust">월 신규 유료 고객 수</label><input id="inNewCust" type="number" min="0" step="1" value="5"></div>
        <div class="field"><label for="inSubPrice">월 구독료 (원)</label><input id="inSubPrice" type="number" min="0" step="100" value="27000"></div>
        <div class="field"><label for="inComm">커미션율 (%)</label><input id="inComm" type="number" min="0" max="100" step="0.1" value="30"></div>
        <div class="field"><label for="inChurn">월 이탈률 (%)</label><input id="inChurn" type="number" min="0" max="100" step="0.1" value="5"></div>
        <div class="field"><label for="inLimit">커미션 기간 (개월, 0=평생)</label><input id="inLimit" type="number" min="0" step="1" value="0"></div>
        <div class="field"><label for="inRWithdraw">출금·환전 수수료 (%)</label><input id="inRWithdraw" type="number" min="0" max="100" step="0.1" value="1.5"></div>
        <div class="field"><label for="inRTax">예상 세율 (%)</label><input id="inRTax" type="number" min="0" max="100" step="0.1" value="3.3"></div>
        <p class="calc-hint">월 이탈률이 0이면 '평생 유지'로 계산합니다. 커미션 기간이 12개월이면 고객별 12개월까지만 지급합니다.</p>
      </div>
      <div class="calc-outputs" aria-live="polite">
        <h3>12개월 시뮬레이션</h3>
        <div class="result-hero"><span>12개월 누적 실수령 (환산)</span><strong id="outR12">0원</strong><small id="outRNote"></small></div>
        <div class="kpi-grid">
          <div class="kpi"><span>12개월째 월 커미션(세전)</span><b id="outRMonth12">0원</b></div>
          <div class="kpi"><span>12개월째 유지 고객</span><b id="outRActive12">0명</b></div>
          <div class="kpi"><span>안정 상태 고객 수</span><b id="outRSteady">0명</b></div>
          <div class="kpi"><span>안정 상태 월 실수령</span><b id="outRSteadyNet">0원</b></div>
        </div>
        <div class="rchart" id="rChart" role="img" aria-label="월별 커미션 막대 그래프"></div>
        <div class="table-wrap"><table class="data-table compact" id="rTable"><thead><tr><th>월</th><th>유지 고객</th><th>세전 커미션</th><th>실수령(세후)</th></tr></thead><tbody></tbody></table></div>
      </div>
    </div>
  </div>
""" + ad_slot("in-article", "계산기 · 수익 계산 결과 바로 아래", extra_cls="ad-slot--result") + """
  <p class="calc-disclaimer">이 계산기는 가정치 기반 참고 도구입니다. 실제 수익은 전환율·취소율·플랫폼 정책·환율에 따라 달라지며 수익을 보장하지 않습니다. 수익이 나면 <a href="guides.html#g-account-setup">가입·결제·정산 계좌 세팅 가이드</a>에서 실제 입금 준비를 확인하세요.</p>
</div></section>
""" + next_steps("calculator") + ad_slot("bottom-multiplex", "계산기 · 본문 끝 푸터 위")
    ld = f"""<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"WebApplication","name":"제휴 수익·마진 계산기","url":"{SITE_URL}/calculator.html","applicationCategory":"FinanceApplication","operatingSystem":"Web","inLanguage":"ko","isAccessibleForFree":true}}
</script>"""
    return head(
        "calculator",
        f"제휴 수익·마진 계산기 — 필요 트래픽·실수령액 계산 | {BRAND}",
        "목표 월수익, 방문자 수, 클릭률, 전환율, 객단가, 수수료율, 플랫폼 비용, 출금·환전 수수료, 세율을 입력해 예상 실수령액과 필요한 트래픽을 계산하는 무료 도구. 리커링 제휴 12개월 시뮬레이터 포함.",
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


def build_guides():
    toc = "".join(f'<a href="#g-{g["id"]}">{esc(g["title"].split(" — ")[0])}</a>' for g in GUIDES)
    _g_parts = []
    for _i, _g in enumerate(GUIDES, 1):
        _g_parts.append(render_guide(_g))
        if _i in (2, 4):
            _g_parts.append(ad_slot("in-article", f"가이드 {_i}편과 {_i + 1}편 사이 · 인아티클", inline=True))
    arts = "".join(_g_parts)
    body = page_hero(
        "DEEP GUIDES",
        "심층 가이드 — 세금·정산·가입 계좌·고지·승인·자동화",
        "제휴 수익의 실수령액을 깎는 것은 수수료율이 아니라 세금·환전·고지·승인 관문입니다. Payoneer·Wise·PayPal 계좌 만들기, W-8BEN, 국내 3.3% 정산 등록까지 실제 신청과 정산에서 막히는 여섯 주제를 공식 자료 기준으로 정리했습니다.",
        f'<div class="toc" aria-label="가이드 목차">{toc}</div>',
    ) + ad_slot("top-leaderboard", "가이드 · 히어로 직후") + f"""<section class="section tight"><div class="wrap narrow">{arts}</div></section>
""" + next_steps("guides") + ad_slot("bottom-multiplex", "가이드 · 본문 끝 푸터 위")
    return head(
        "guides",
        f"심층 가이드 {len(GUIDES)}편 — 가입·정산 계좌(Payoneer·Wise·PayPal·W-8BEN), 세금, 대가성, 애드센스 | {BRAND}",
        "Payoneer 가입·미국 가상계좌(라우팅·어카운트 넘버)·Wise·PayPal 인증·W-8BEN 작성·국내 통장사본/3.3% 정산 등록, 해외 제휴 수익 W-8BEN 10%·국내 3.3%·종합소득세, 플랫폼별 대가성 문구, 애드센스 승인 체크리스트, 계정 심사 병목 지도, 자동화 스택 비용을 정리했습니다.",
        "guides.html",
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
<p><strong>{BRAND}</strong>는 온라인 수익화와 제휴(어필리에이트) 마케팅을 '유튜브식 요약'이 아니라 실제 사업자가 판단에 쓰는 숫자 — 수수료율, 쿠키 기간, 최소 지급액, 승인 조건, 세금·환전 비용 — 으로 정리하는 독립 리서치 미디어입니다.</p>
<h2>무엇을 다루나</h2>
<ul>
<li><strong>실전 플레이북 {len(PLAYBOOKS)}편</strong>: KDP·스톡·미리캔버스 디자인허브, AI 툴 리커링, B2B SaaS 제휴, 디지털 템플릿, 플리핑, 자동화 파이프라인, 유튜브 쇼츠·롱폼·쇼핑, 인스타 DM 자동화, 스레드 퍼널, 네이버 지식인·엑스퍼트, 네이버 블로그, 메리츠파트너스, 리플알바·체험단, 여행 OTA, 국내 CPA, 크몽·탈잉 전자책, 지식 상품 직판, 해외구매대행, 카카오·라인 이모티콘, 웹소설 연재, AI 제작 외주, B2B 콜드메일, 뉴스레터·커뮤니티, 리서치 패널, 정부·지자체 지원사업, AI 마이크로 SaaS, AI 자동화 에이전시, AI 음악·BGM 스톡, AI 가상 모델·룩북, AI 내레이션·다국어 더빙, AI 프롬프트·템플릿. 각 편에 <strong>가입 → 실행 → 수익화 3단계 로드맵(체크리스트·진행률 저장) · 추가 가입·정산 계좌 세팅 · 공식 바로가기 버튼 · 손익분기 시뮬레이션 · 복붙 템플릿 · 함정&복구 처방전</strong> 수록.</li>
<li><strong>한눈에 보는 {len(PLAYBOOKS)}대 수익 모델 통합 비교표</strong>: 홈·플레이북 상단에서 모델별 초기자본·난이도·첫 수익·월 예상치·핵심 병목을 한 화면에서 비교하고, 필터 칩(초기자본 0원·얼굴/실명 비노출·자동화 가능·빠른 첫 수익·고단가)으로 좁힐 수 있습니다.</li>
<li><strong>제휴 채널 DB {len(AFFILIATES)}개</strong>: 국내 커머스·CPA, 여행·숙박, 콘텐츠·크리에이터, 금융·보험, 글로벌 SaaS·AI, 트래픽 광고. 카드마다 <strong>가입 3줄 체크(준비물·승인 팁·정산 방식)</strong>와 <strong>공식 가입·신청 바로가기</strong> 버튼, 조건별 필터와 상세 드로어 제공.</li>
<li><strong>수익·마진 계산기</strong>: 방문자·전환율·객단가·수수료율·비용·세율로 실수령액과 필요 트래픽을 계산, 구독형 제휴 12개월 시뮬레이션.</li>
<li><strong>심층 가이드 {len(GUIDES)}편</strong>: 가입·결제·정산 계좌 세팅(Payoneer·Wise·PayPal·W-8BEN·국내 3.3%), 세금·정산, 대가성 표시, 애드센스 승인, 심사 병목, 자동화 스택.</li>
</ul>
<h2>편집 원칙</h2>
<ol>
<li><strong>공식 우선</strong>: 플랫폼 공식 약관·고객센터·요금 페이지를 1순위로 확인하고, 실무 정리 글은 보완·비교에만 사용합니다.</li>
<li><strong>확인일과 출처 표시</strong>: 모든 채널 카드와 플레이북에 출처 링크와 확인일({VERIFIED})을 표시합니다.</li>
<li><strong>추정과 사실 구분</strong>: 계산 예시·단위 경제성은 '가정'이라고 명시합니다. 수익을 보장하지 않습니다.</li>
<li><strong>대가성 표시</strong>: 이 사이트의 글에는 제휴 링크가 포함될 수 있으며, 그 경우 글 상단에 경제적 이해관계를 표시합니다.</li>
<li><strong>정정</strong>: 조건이 바뀌었거나 오류가 발견되면 확인 후 빠르게 수정하고, 수정 내역을 남깁니다.</li>
</ol>
<h2>운영 정보</h2>
<p>운영: {BRAND} 편집팀 · 문의·오류 제보: <a href="contact.html">문의 페이지</a> · 공개 저장소: <a href="{REPO_URL}" target="_blank" rel="noopener">{REPO_URL.replace('https://', '')}</a></p>
<p class="note">본 사이트는 특정 플랫폼의 공식 사이트가 아니며, 투자·법률·세무 자문을 제공하지 않습니다.</p>"""
    return simple_page("about", "about.html", "ABOUT", "소개·편집 원칙", f"{BRAND} 소개: 온라인 수익화 플레이북과 제휴 채널 DB를 공개 출처로 검증해 정리하는 리서치 미디어, 편집 원칙 안내.", h, "AboutPage")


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
                       f"{BRAND} 문의 및 오류 제보 안내: 공개 이슈 트래커, 응답 시간, 자주 있는 문의.", h, "ContactPage")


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
    pages = ["", "playbooks.html", "pipeline.html", "affiliates.html", "calculator.html", "guides.html",
             "about.html", "contact.html", "privacy.html", "disclaimer.html"]
    urls = ""
    for p in pages:
        loc = f"{SITE_URL}/" + p
        prio = "1.0" if p == "" else ("0.9" if p in ("affiliates.html", "playbooks.html", "pipeline.html", "calculator.html") else "0.7")
        urls += f"  <url><loc>{loc}</loc><lastmod>{VERIFIED}</lastmod><changefreq>weekly</changefreq><priority>{prio}</priority></url>\n"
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
        for href, label in [("index.html", "홈"), ("playbooks.html", "플레이북 36편"),
                            ("pipeline.html", "내 파이프라인 빌더"),
                            ("affiliates.html", "제휴 채널 DB 59개"), ("guides.html", "심가이드"),
                            ("calculator.html", "수익 계산기")]
    )
    body = page_hero(
        "404 · PAGE NOT FOUND",
        "요청하신 페이지를 찾을 수 없습니다",
        "주소가 바뀌었거나 삭제된 페이지입니다. 아래 바로가기로 이동하거나, 상단 메뉴에서 원하는 플레이북·제휴 채널을 찾아보세요.",
        f'<div class="hero-cta" style="margin-top:18px">{quick}</div>',
    ) + f"""<section class="section tight"><div class="wrap narrow prose">
<h2>이런 곳으로 가실 수 있습니다</h2>
<ul>
<li><a href="playbooks.html">실전 수익화 플레이북 {len(PLAYBOOKS)}편</a> — 가입 → 실행 → 수익화 3단계 로드맵·체크리스트</li>
<li><a href="affiliates.html">제휴 채널 DB {len(AFFILIATES)}개</a> — 가입 3줄 체크·공식 신청 바로가기</li>
<li><a href="guides.html">심층 가이드 {len(GUIDES)}편</a> — Payoneer·Wise·PayPal·W-8BEN·3.3% 정산</li>
<li><a href="calculator.html">수익·마진 계산기</a> — 내 트래픽으로 실수령 계산</li>
</ul>
<p class="note">주소 오류가 의심되면 홈(index.html)에서 다시 찾아보세요.</p>
</div></section>"""
    return head("404", f"페이지를 찾을 수 없습니다(404) | {BRAND}",
                f"{BRAND} 404 페이지 — 요청한 페이지를 찾을 수 없습니다. 플레이북·제휴 채널 DB·가이드 바로가기.",
                "404.html", robots="noindex, follow") + body + footer()


def main():
    files = {
        "index.html": build_index(),
        "playbooks.html": build_playbooks(),
        "pipeline.html": build_pipeline(),
        "affiliates.html": build_affiliates(),
        "calculator.html": build_calculator(),
        "guides.html": build_guides(),
        "about.html": build_about(),
        "privacy.html": build_privacy(),
        "contact.html": build_contact(),
        "disclaimer.html": build_disclaimer(),
        "404.html": build_404(),
    }
    for name, content in files.items():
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
