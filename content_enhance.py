# -*- coding: utf-8 -*-
"""플레이북 보강 데이터 통합 모듈.
- GLANCE: 통합 비교 보드(한눈에 보는 36대 수익 모델)용 요약 메타
- ENHANCE: 플레이북별 손익분기 시뮬레이션(bep) · 복붙 템플릿(template) · 함정&복구(pitfalls)
"""
from content_enhance_a import ENHANCE_A
from content_enhance_b import ENHANCE_B

ENHANCE = {}
ENHANCE.update(ENHANCE_A)
ENHANCE.update(ENHANCE_B)

# 통합 비교 보드 필터 정의: (key, 라벨)
GLANCE_FILTERS = [
    ("zero", "초기자본 0원"),
    ("faceless", "얼굴/실명 비노출"),
    ("auto", "자동화 가능"),
    ("fast", "빠른 첫 수익(1~2주)"),
    ("high", "고단가/월 100만+"),
]

# 비교 보드 행 데이터: 짧은 초기자본 · 짧은 첫 수익 · 필터 플래그 · 핵심 병목 1줄
GLANCE = {
    "kdp-niche": {"capital": "0원~2만 원/월", "first": "2~6주", "flags": ["zero", "faceless", "auto", "high"], "bottleneck": "롱테일 니치 선정·리뷰 확보"},
    "stock-assets": {"capital": "0원", "first": "1~3개월", "flags": ["zero", "faceless", "auto", "high"], "bottleneck": "심사 통과·1다운로드 단가"},
    "ai-tools-recurring": {"capital": "0원", "first": "1~3개월", "flags": ["zero", "faceless", "auto"], "bottleneck": "유지 고객 수·리커링 기간"},
    "b2b-saas": {"capital": "0원", "first": "2~6개월", "flags": ["zero", "faceless", "auto", "high"], "bottleneck": "고단가 키워드·전환"},
    "digital-templates": {"capital": "0~1만 원", "first": "2주~2개월", "flags": ["zero", "faceless"], "bottleneck": "트래픽을 누가 데려오는가"},
    "flipping": {"capital": "소액(1~2만 원)", "first": "6~18개월", "flags": ["faceless", "high"], "bottleneck": "수익 분산·매각 타이밍"},
    "ai-agent-pipeline": {"capital": "월 1~5만 원", "first": "즉시~1개월", "flags": ["faceless", "auto"], "bottleneck": "사람 검수 게이트·실패 알림"},
    "youtube-shopping": {"capital": "0원~소액", "first": "1~3개월", "flags": ["zero", "faceless"], "bottleneck": "조회 대비 클릭·쿠키 24시간"},
    "domestic-cpa": {"capital": "0원", "first": "2주~2개월", "flags": ["zero", "faceless"], "bottleneck": "대가성 문구·최종 승인 15만 원"},
    "travel-ota": {"capital": "0원", "first": "1~3개월", "flags": ["zero", "faceless"], "bottleneck": "취소율·정산 시차"},
    "adsense-media": {"capital": "0~5만 원/년", "first": "2~6개월", "flags": ["zero", "faceless", "auto", "high"], "bottleneck": "승인·주제 RPM"},
    "lead-cpa": {"capital": "0원", "first": "2주~2개월", "flags": ["zero", "faceless"], "bottleneck": "유효율·과장 광고"},
    "knowledge-products": {"capital": "0원", "first": "2주~2개월", "flags": ["zero", "faceless", "auto"], "bottleneck": "유입·환불 문구"},
    "minc-designhub": {"capital": "0원", "first": "1~3개월", "flags": ["zero", "faceless", "auto", "high"], "bottleneck": "20개 슬롯·승인율"},
    "meritz-partners": {"capital": "0원", "first": "2~4주", "flags": ["zero", "high"], "bottleneck": "시험·등록교육·해지 환수"},
    "replyalba-cpa": {"capital": "0원", "first": "2일~2주", "flags": ["zero", "faceless", "fast"], "bottleneck": "유효율·광고주 승인"},
    "youtube-shorts-longform": {"capital": "0원~소액", "first": "3~12개월", "flags": ["zero", "faceless", "auto"], "bottleneck": "YPP 조건·RPM"},
    "instagram-dm": {"capital": "0~2,450원", "first": "1~3개월", "flags": ["zero", "faceless", "auto"], "bottleneck": "릴스 도달·DM 전환"},
    "threads-funnel": {"capital": "0원", "first": "1~3개월", "flags": ["zero", "faceless", "auto"], "bottleneck": "도달→블로그 유입"},
    "naver-kin-expert": {"capital": "0원", "first": "2주~2개월", "flags": ["zero", "faceless"], "bottleneck": "심사·상담 전환"},
    "naver-blog": {"capital": "0원", "first": "1~3개월", "flags": ["zero", "faceless", "auto"], "bottleneck": "검색 상위노출·검수"},
    "kmong-taling": {"capital": "0원", "first": "2주~2개월", "flags": ["zero", "faceless", "high"], "bottleneck": "수수료 21.7%·수정 관리"},
    "overseas-dropship": {"capital": "10~30만 원", "first": "2~4주", "flags": ["faceless", "auto", "high"], "bottleneck": "면세선·반품·마진 25%"},
    "emoticon-creator": {"capital": "0원", "first": "2~4개월", "flags": ["zero", "faceless", "high"], "bottleneck": "승인률·출시 대기"},
    "webnovel-serialization": {"capital": "0원", "first": "4~6개월", "flags": ["zero", "faceless", "high"], "bottleneck": "선호작 1,000·초반 순위"},
    "ai-creative-outsourcing": {"capital": "0~3만 원/월", "first": "1~3주", "flags": ["zero", "faceless", "auto", "fast", "high"], "bottleneck": "수정 범위·리뷰·단가"},
    "cold-email-leadgen": {"capital": "월 5~30만 원", "first": "1~2개월", "flags": ["faceless", "auto", "high"], "bottleneck": "도메인 평판·미팅 품질 정의"},
    "newsletter-community": {"capital": "0~8,900원", "first": "2~6개월", "flags": ["zero", "faceless", "auto", "high"], "bottleneck": "유료 전환율·이탈"},
    "research-panel": {"capital": "0원", "first": "즉시~2주", "flags": ["zero", "fast"], "bottleneck": "타깃 매칭·왕복 시간"},
    "gov-grant-contest": {"capital": "0원", "first": "2~6개월", "flags": ["zero", "high"], "bottleneck": "선정 경쟁 50:1·정산 증빙"},
    "ai-micro-saas": {"capital": "월 1~10만 원", "first": "2~8주", "flags": ["faceless", "auto", "high"], "bottleneck": "니치 선택·유료 전환"},
    "ai-automation-agency": {"capital": "월 3~15만 원", "first": "2~6주", "flags": ["faceless", "auto", "high"], "bottleneck": "첫 고객·범위 확정"},
    "ai-music-stock": {"capital": "월 1~4만 원", "first": "1~3개월", "flags": ["faceless", "auto"], "bottleneck": "상업 라이선스·Content ID"},
    "ai-virtual-model": {"capital": "월 3~7만 원", "first": "1~4주", "flags": ["faceless", "auto", "high"], "bottleneck": "상품 왜곡·상업권"},
    "ai-narration-dubbing": {"capital": "월 1~3만 원", "first": "2~6주", "flags": ["faceless", "auto", "high"], "bottleneck": "ACX 금지·분당 툴 비용"},
    "ai-prompt-templates": {"capital": "0원", "first": "1~4주", "flags": ["zero", "faceless", "auto", "fast"], "bottleneck": "차별화·플랫폼 정책"},
}
