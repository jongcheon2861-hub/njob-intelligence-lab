# -*- coding: utf-8 -*-
"""제휴 채널 59개의 공식 가입·신청 바로가기와 '가입 3줄 체크'용 데이터.
prep = 준비물 · tip = 승인 팁 · 정산 방식은 기존 payout_cycle/min_payout 필드를 그대로 쓴다.
URL은 공식 사이트·공식 안내 페이지(2026-12-19 확인)."""

AFF_LINKS = {
    "coupang-partners": {
        "url": "https://partners.coupang.com/",
        "prep": "쿠팡 계정 · 휴대폰 본인 인증 · 활동 채널 주소(블로그·SNS)",
        "tip": "게시물마다 대가성 문구 필수. 누적 판매 15만 원을 넘기면 최종 승인.",
    },
    "naver-brand-connect": {
        "url": "https://brandconnect.naver.com/",
        "prep": "네이버 계정 · 크리에이터 채널(블로그·SNS) · 정산 계좌",
        "tip": "크리에이터 가입 후 스페이스에 채널을 연동해야 캠페인·쇼핑 커넥트가 열린다.",
    },
    "naver-adpost": {
        "url": "https://adpost.naver.com/",
        "prep": "만 19세 이상 네이버 계정 · 블로그 미디어 · 본인 계좌",
        "tip": "미디어 등록 후 영업일 5일 내 검수. 수입 지급 설정(계좌·Npay)을 따로 해야 한다.",
    },
    "aliexpress-portals": {
        "url": "https://portals.aliexpress.com/",
        "prep": "홍보 채널(웹사이트·SNS) · 이메일 · 정산 정보",
        "tip": "채널 심사 후 추적 링크 발급. 쿠키 3일이라 구매 직전 콘텐츠가 유리.",
    },
    "temu-affiliate": {
        "url": "https://www.temu.com/affiliate_recruit.html",
        "prep": "Temu 계정 · 이메일 · 홍보 채널 링크",
        "tip": "등록 즉시 공유 가능. 출금 전 트래픽 검증(1~3영업일)을 미리 통과하라.",
    },
    "adminplus": {
        "url": "https://www.adminplus.co.kr/",
        "prep": "사업자등록증 · 위탁판매 계약 · 가입비 80만+월 30만 원",
        "tip": "월 매출 200만 원 이상일 때 검토. 고정비를 덮을 매출을 먼저 계산.",
    },
    "tenping": {
        "url": "https://tenping.kr/",
        "prep": "회원가입 · 활동 채널 · 출금 계좌(신분증·통장사본)",
        "tip": "캠페인별 유효 기준을 먼저 읽고, 인출 최소 5,000원을 확인.",
    },
    "adpick": {
        "url": "https://ad.adpick.co.kr/",
        "prep": "회원가입 · 블로그/SNS 채널 등록 · 출금 계좌",
        "tip": "상품별 승인 조건·금지 키워드 확인. 5만 포인트부터 다음 주 목요일 출금.",
    },
    "linkprice": {
        "url": "https://www.linkprice.com/",
        "prep": "회원가입 · 매체(사이트·블로그) 등록 · 정산 계좌",
        "tip": "매체 심사 후 광고주별 승인 신청을 따로 해야 링크가 열린다.",
    },
    "trip-com": {
        "url": "https://kr.trip.com/partners/",
        "prep": "사업 정보(개인/콘텐츠/CPS/한국) · 채널 소개 · 정산 계좌",
        "tip": "계정 심사 영업일 1~14일. 활성화 상태를 확인한 뒤 링크를 발급받는다.",
    },
    "myrealtrip": {
        "url": "https://partner.myrealtrip.com/",
        "prep": "채널(블로그·SNS) · 정산 계좌 · 세금 정보",
        "tip": "여행 완료 건만 정산. 월 10만 원 이상부터 지급.",
    },
    "agoda": {
        "url": "https://partners.agoda.com/",
        "prep": "웹사이트(필수) · 정산 계좌 · W-8BEN",
        "tip": "웹사이트 심사 필수, 최소 지급 $200. 체크아웃 다음 달 지급.",
    },
    "booking-com": {
        "url": "https://www.booking.com/affiliate-program/v2/index.ko.html",
        "prep": "웹사이트 · Awin/CJ 등 네트워크 계정 · 정산 정보",
        "tip": "세션 기반 쿠키, 최소 지급 €100. 네트워크 경유 신청.",
    },
    "klook": {
        "url": "https://affiliate.klook.com/",
        "prep": "웹사이트 또는 Kreator(팔로워 5,000+) · 정산 정보",
        "tip": "예약 3개월 후 검증, 최소 $150. Kreator는 별도 프로그램.",
    },
    "partnerstack": {
        "url": "https://partnerstack.com/",
        "prep": "프로필 · 채널 · 트래픽 유형(8~10개 항목) · W-8BEN",
        "tip": "승인 후 마켓플레이스에서 프로그램을 5개 이상 신청해 1~2개 승인을 노린다.",
    },
    "impact-com": {
        "url": "https://impact.com/",
        "prep": "파트너 계정 · 채널 · 트래픽 정보 · 세금 정보",
        "tip": "브랜드별 별도 승인. 3~10영업일 소요.",
    },
    "cj-affiliate": {
        "url": "https://www.cj.com/",
        "prep": "웹사이트 · 트래픽 정보 · 정산 정보",
        "tip": "광고주별 별도 승인·사이트 심사. 주제 일치가 핵심.",
    },
    "amazon-associates": {
        "url": "https://affiliate-program.amazon.com/",
        "prep": "웹사이트·SNS · 트래픽 · 세금 정보(W-8BEN) · 지급 계좌",
        "tip": "180일 내 3건 판매(또는 링크 클릭) 관문. W-8BEN 미제출 시 30%.",
    },
    "clickbank": {
        "url": "https://www.clickbank.com/",
        "prep": "계정 · 이메일 · PayPal/Payoneer · W-8BEN",
        "tip": "상품별 승인·환불률 확인. $5 이상 출금.",
    },
    "lemon-squeezy": {
        "url": "https://www.lemonsqueezy.com/",
        "prep": "계정 · 지급 계좌 · 세금 정보",
        "tip": "2026.11.16 신규 판매 종료 공지 — 제휴 조건을 공식 문서에서 재확인.",
    },
    "writesonic": {
        "url": "https://writesonic.com/",
        "prep": "채널 · 트래픽 · PayPal/은행 계좌",
        "tip": "30% 평생 리커링·쿠키 30일·최소 $25. 공식 제휴 페이지에서 현재 조건 확인.",
    },
    "jasper": {
        "url": "https://www.jasper.ai/",
        "prep": "채널 · 트래픽 · 세금 정보",
        "tip": "2025년 프로그램 중단 이력 — 현재 운영 여부를 먼저 확인.",
    },
    "synthesia": {
        "url": "https://www.synthesia.io/",
        "prep": "채널 · B2B 콘텐츠 · 지급 정보",
        "tip": "20% 리커링(최대 12개월)·쿠키 30~60일.",
    },
    "elevenlabs": {
        "url": "https://elevenlabs.io/affiliate-partner-guide",
        "prep": "채널 · 지급 계좌 · 세금 정보",
        "tip": "요율 자료가 엇갈림 — 가입 화면의 공식 요율을 확인.",
    },
    "semrush": {
        "url": "https://www.semrush.com/",
        "prep": "웹사이트 · 트래픽 · Impact 계정",
        "tip": "Impact 경유 신청. $50~$450/건 + $10/체험.",
    },
    "hubspot": {
        "url": "https://www.hubspot.com/",
        "prep": "웹사이트 · B2B 콘텐츠 · Impact 계정",
        "tip": "30% 리커링(최대 1년)·쿠키 180일.",
    },
    "shopify-affiliate": {
        "url": "https://www.shopify.com/affiliates",
        "prep": "웹사이트 · 콘텐츠 · 지급 정보",
        "tip": "최대 $150/적격 추천·쿠키 30일.",
    },
    "surfer-seo": {
        "url": "https://surferseo.com/affiliate/",
        "prep": "웹사이트 · SEO 콘텐츠 · 지급 정보",
        "tip": "제휴 페이지에서 현재 요율·쿠키를 확인하고 신청.",
    },
    "google-adsense": {
        "url": "https://www.google.com/adsense/start/",
        "prep": "독자 콘텐츠 사이트 · 정책 페이지 4종 · W-8BEN · 계좌",
        "tip": "만 19세 이상, 승인 1~2주. PIN 우편 인증 후 지급.",
    },
    "replyalba": {
        "url": "https://replyalba.com/",
        "prep": "네이버 블로그 · 스마트폰 · 신분증 · 통장사본",
        "tip": "평균 5~10일 승인(15일 자동). 30,000원부터 출금.",
    },
    "dbdbdeep": {
        "url": "https://www.dbdbdeep.com/",
        "prep": "블로그 · 본인 인증 · 출금 계좌",
        "tip": "3~7일 승인·20일 자동 승인, 30,000원부터 출금.",
    },
    "leaderscpa": {
        "url": "http://www.iminju.net/news/articleView.html?idxno=112643",
        "label": "미지급 보도 확인 ↗",
        "prep": "가입 전 운영 여부 확인 필수",
        "tip": "수익금 미지급 사태·홈페이지 소실 이력 — 신규 가입 비권장.",
    },
    "revu": {
        "url": "https://www.revu.net/",
        "prep": "블로그 미디어 등록 · 본인 인증 · 계좌",
        "tip": "미디어 심사 후 캠페인 신청. 프리미어는 방문자 3,000명 이상.",
    },
    "gangnam-matjip": {
        "url": "https://xn--939au0g4vj8sq.net/",
        "prep": "네이버 블로그 · 휴대폰 본인확인 · 실명 가입(만 14세+)",
        "tip": "내 정보에서 네이버 블로그 인증. 배너 등록은 PC에서만.",
    },
    "minc-designhub": {
        "url": "https://designhub.miricanvas.com/",
        "prep": "기여자 가입 · 원본 파일 · 상업용 라이선스 확인 · 계좌",
        "tip": "승인 콘텐츠 슬롯 20개. 심사를 통과한 요소만 회전·교체.",
    },
    "naver-expert": {
        "url": "https://expert.naver.com/",
        "prep": "네이버 계정 · 경력·자격 증빙 · 정산 계좌",
        "tip": "전문가 심사 3~5일, 상품 검수 3~5일·하루 10개 제한.",
    },
    "kmong": {
        "url": "https://kmong.com/",
        "prep": "판매자 가입 · 신분증 · 계좌 · 상품 원본",
        "tip": "상품 심사 후 판매. 수수료 이용료 16.4%+결제망 3.3%.",
    },
    "taling": {
        "url": "https://www.taling.me/",
        "prep": "튜터 가입 · 본인 인증 · 계좌",
        "tip": "원데이 15%·다회차 14%·전자책/VOD 20% 수수료.",
    },
    "meritz-partners": {
        "url": "https://meritzpartners.com/",
        "prep": "신분증 · 계좌 · 손해보험 설계사 시험(2과목 60점) · 30시간 교육",
        "tip": "상담 신청→시험→등록교육→위촉 6단계. SNS 광고는 사전심의.",
    },
    "youtube-shopping": {
        "url": "https://support.google.com/youtube/answer/13376398?hl=ko",
        "prep": "YouTube 채널 · YPP 가입 · 구독자 500명 · AdSense",
        "tip": "Studio에서 쇼핑 제휴 연결. 영상 안 대가성 고지 필수.",
    },
    "youtube-ypp": {
        "url": "https://www.youtube.com/creators/",
        "prep": "Google 계정 · 구독자 1,000명+4,000시간/쇼츠 1,000만 · AdSense",
        "tip": "신청 후 검토. AdSense·W-8BEN·PIN 인증을 연결해야 입금.",
    },
    "adobe-stock": {
        "url": "https://contributor.stock.adobe.com/",
        "prep": "Adobe ID · 포트폴리오 · W-8BEN · 지급 계좌",
        "tip": "기여자 심사 후 업로드. AI 생성물은 플랫폼 표시 규칙 준수.",
    },
    "naver-smartstore": {
        "url": "https://sell.smartstore.naver.com/",
        "prep": "사업자등록증 · 정산 계좌 · 신분증 · 판매 상품",
        "tip": "사업자만 개설. 카테고리 수수료와 Npay 수수료를 합산해 계산.",
    },
    "kakao-emoticon": {
        "url": "https://emoticonstudio.kakao.com/",
        "prep": "카카오계정 · 규격 이미지 · 계좌 · 신분증",
        "tip": "제안 심사 2~4주. 생성형 AI 이미지는 입점 제한.",
    },
    "line-creators": {
        "url": "https://creator.line.me/ko/",
        "prep": "LINE 계정 · PayPal · 조세조약 신청서",
        "tip": "최소 1,000엔, PayPal 2.0%(상한 5,000엔), 원천세 20.42%.",
    },
    "munpia": {
        "url": "https://www.munpia.com/",
        "prep": "회원가입 · 본인 인증 · 계좌 · 원고 25화",
        "tip": "연재 7일·7.5만 자(로맨스 5만) 넘으면 일반연재 승급 신청.",
    },
    "naver-series": {
        "url": "https://series.naver.com/",
        "prep": "네이버 계정 · 실명 인증 · 계좌 · 원고",
        "tip": "작가 등록 후 챌린지리그 → 베스트리그 → 정식연재 순서.",
    },
    "stibee": {
        "url": "https://stibee.com/",
        "prep": "계정 · 결제 카드 · PG 정산 계좌 · 사업자 정보",
        "tip": "유료 구독은 스탠다드 이상. PG 3.2%만 차감, 매월 25일 정산.",
    },
    "substack": {
        "url": "https://substack.com/",
        "prep": "계정 · Stripe 연결(한국 계좌 미지원)",
        "tip": "매출 10% + Stripe 수수료. 무료 발행은 얼마든지 가능.",
    },
    "soomgo": {
        "url": "https://soomgo.com/pro",
        "prep": "고수 가입 · 본인 인증 · 필수 인증 서류 · 캐시 충전",
        "tip": "필수 인증 서비스는 사업자등록증·자격증 검수(3~5일).",
    },
    "hri-panel": {
        "url": "https://www.hrc-ms.com/",
        "prep": "본인 명의 휴대폰 · 실명 인증 · 계좌 · 1·2차 기초설문",
        "tip": "기초정보 설문을 끝내야 조사 배정이 들어온다.",
    },
    "embrain-panel": {
        "url": "https://www.panel.co.kr/",
        "prep": "PASS 휴대폰 인증 · 프로필 설문(만 14~80세)",
        "tip": "1인 1아이디. 출금은 앱에서 1만 원 이상 신청.",
    },
    "n8n": {
        "url": "https://n8n.io/affiliates/",
        "prep": "계정 · 채널 · 지급 정보",
        "tip": "제휴 신청 후 승인. 쿠키·지급 조건은 공식 제휴 페이지에서 확인.",
    },
    "make": {
        "url": "https://www.make.com/affiliate",
        "prep": "계정 · 채널 · 지급 정보",
        "tip": "제휴 신청 페이지에서 현재 커미션·쿠키 확인 후 신청.",
    },
    "heygen": {
        "url": "https://www.heygen.com/geniverse/affiliate-program",
        "prep": "계정 · 채널 · 지급 정보",
        "tip": "가입 후 승인. 커미션 조건은 공식 페이지에서 확인.",
    },
    "descript": {
        "url": "https://www.descript.com/affiliate",
        "prep": "계정 · 채널 · 지급 정보",
        "tip": "공식 제휴 페이지에서 요율·쿠키 확인 후 신청.",
    },
    "gamma": {
        "url": "https://gamma.app/",
        "prep": "계정 · PartnerStack 프로필",
        "tip": "PartnerStack 마켓에서 Gamma 프로그램을 신청.",
    },
    "canva-creators": {
        "url": "https://www.canva.com/creators/",
        "prep": "Canva 계정 · 공개 포트폴리오 5~10개 · W-8/W-9",
        "tip": "템플릿 크리에이터 베타 신청. 요소 크리에이터는 신규 모집 중단.",
    },
    "promptbase": {
        "url": "https://promptbase.com/sell",
        "prep": "판매자 등록 · Stripe · W-8BEN · 프롬프트 예시",
        "tip": "마켓 20% 수수료, 출금 $30 이상(30일 경과).",
    },
}
