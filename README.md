# N잡 인텔리전스 랩 — 실전 부업·제휴 사이트

온라인 수익화 플레이북과 국내·글로벌 제휴(어필리에이트) 채널 DB를 공개 출처로 검증해 정리한 **정적 웹사이트**입니다.
빌드 도구 없이 HTML/CSS/JS만으로 열리고, GitHub Pages에서 그대로 동작합니다.

## 구성

| 파일 | 내용 |
|---|---|
| `index.html` | 홈 — **한눈에 보는 36대 수익 모델 통합 비교표(Interactive Glance Board, 필터 5종)**, 3초 출발 루트, **한눈에 보는 N잡 수익화 지도(유형×난이도 매트릭스)**, 주목 채널, 플레이북 미리보기, 계산기 티저, 검증 방법, FAQ(JSON-LD) |
| `playbooks.html` | 실전 수익화 플레이북 **36편**(AI/자동화 8편 포함) — 상단 통합 비교표 + 카테고리 탭 필터 + 키워드 검색, **가입 → 실행 → 수익화 3단계 실행 로드맵(체크박스·진행률 localStorage 저장·개별/전체 초기화)**, **추가 가입·결제·정산 계좌 세팅(Payoneer·Wise·PayPal·W-8BEN·국내 계좌)**, **공식 사이트 바로가기 CTA 버튼**, **손익분기 시뮬레이션 · 복붙 템플릿 · 함정&복구 처방전** · 설계도 · 오늘 할 일(체크 저장) + 접이식 심화 블록. 각 카드에 **`+ 내 파이프라인에 추가` 토글** |
| `pipeline.html` | **내 파이프라인 빌더** — **Stage 1 빠른 첫 수익 → Stage 2 트래픽 자산 → Stage 3 디지털 자동 판매 → Stage 4 고단가·리커링/AI 사업화** 4단계 성장 로드맵(현재 Stage 강조·다음 슬롯 활성화), 파이프라인별 **5단계 스텝퍼(① 후보 담기 → ② 가입·계좌 → ③ 첫 실행 → ④ 첫 수익 → ⑤ 루틴/자동화)** 와 **‘지금 할 1단계’ 집중 카드(이 단계 완료 → 다음 단계로)**, 상단 KPI 바(운영 중 파이프라인·완료 단계 합계·목표 월 수익·현재 월 합산 수익 프로그레스), 체크리스트(`sih_checklist_v1`) 진행률 연동, 다음 채울 파이프라인 추천 슬롯, JSON 내보내기/가져오기/초기화. 데이터는 브라우저 `localStorage`(`sih_pipeline_v1`)에만 저장 |
| `affiliates.html` | 제휴 채널 DB **59개** — 카드마다 **가입 3줄 체크(준비물·승인 팁·정산 방식)** + **공식 가입·신청 바로가기** 버튼(카드·상세 드로어 양쪽), 필터·검색·드로어 |
| `calculator.html` | 제휴 수익·마진 계산기 + 리커링 12개월 시뮬레이터 |
| `guides.html` | 심층 가이드 6편 (세금·정산, 대가성 표시, 애드센스 승인, 심사 병목, 자동화 스택, **가입·결제·정산 계좌 세팅 — Payoneer·Wise·PayPal·W-8BEN·국내 3.3%**) |
| `about.html` `privacy.html` `contact.html` `disclaimer.html` `404.html` | 소개·편집 원칙, 개인정보처리방침, 문의, 면책·제휴 고지, 커스텀 404 |
| `robots.txt` `sitemap.xml` `ads.txt` `favicon.svg` `assets/img/og-cover.png` `.nojekyll` | 검색·애드센스·소셜 미리보기(OG 1200×630) 파일 |
| `assets/css/style.css` `assets/js/app.js` `assets/js/ads-config.js` | 스타일·프론트엔드 스크립트, **Google AdSense 중앙 설정(1곳 수정)** · 고단가 슬롯 가이드 · 다음 추천 단계 · 이탈 방지 토스트 (외부 라이브러리 없음) |
| `build.py` `content_*.py` | 정적 HTML을 생성하는 빌드 스크립트와 콘텐츠 데이터(원천 자료) |

## 확인 기준

- 모든 수수료율·쿠키·최소 지급액·승인 조건은 **공개 출처 확인일 2026-12-19** 기준이며, 각 채널 카드·플레이북에 출처 링크를 표시했습니다.
- 계산 예시·단위 경제성은 '가정'으로 명시했고 수익을 보장하지 않습니다.
- 실명·개인정보는 사이트 어디에도 표기하지 않습니다(운영 표기는 브랜드 `N잡 인텔리전스 랩`).
- 모든 페이지에 Open Graph·Twitter 카드 메타태그와 1200×630 대표 이미지(`assets/img/og-cover.png`)를 넣었고, 커스텀 `404.html`(noindex)을 둡니다.
- 체크리스트 진행률은 브라우저 `localStorage`(`sih_checklist_v1`)에만 저장되며 서버로 전송하지 않습니다. 내 파이프라인 빌더 데이터도 `localStorage`(`sih_pipeline_v1`)에만 저장됩니다.

## 로컬에서 보기

```bash
cd projects/side-income-hub
python3 -m http.server 8000
# 브라우저에서 http://localhost:8000/index.html
```

`index.html`을 파일 탐색기에서 바로 열어도 동작합니다(상대 경로만 사용).

## 수정·재빌드

콘텐츠를 바꾸려면 `content_affiliates.py` / `content_affiliates_ext.py` / `content_affiliates_v3.py` / `content_playbooks.py` / `content_playbooks_ext.py` / `content_playbooks_v3.py` / `content_playbooks_v4.py` / `content_enhance_a.py` / `content_enhance_b.py` / `content_enhance.py` / `content_guides.py` / `content_guides_setup.py` / `content_journey*.py` / `content_affiliate_links.py` 또는 `build.py`의 템플릿을 고친 뒤:

```bash
python3 build.py
```

- 사이트 주소(저장소 이름)를 바꾸면 `build.py`의 `SITE_URL`을 고치고 다시 빌드하세요(canonical·sitemap에 반영).
- 애드센스 승인 후에는 아래 **「애드센스 승인 후 설정」**대로 `assets/js/ads-config.js` 한 곳만 수정하고 `python3 build.py`를 다시 실행하세요(`ads.txt`·`<head>` 태그 자동 동기화).

## 애드센스 승인 후 설정 (1곳만 수정)

1. `assets/js/ads-config.js`의 `client`에 발급받은 게시자 ID(`ca-pub-...`)를, `slots`에 광고 단위 슬롯 ID 3종(`leaderboard`·`inarticle`·`multiplex`)을 입력합니다.
2. `python3 build.py`를 실행하면 `ads.txt`의 `google.com, pub-..., DIRECT, f08c47fec0942fa0` 줄과 모든 페이지 `<head>`의 애드센스 스크립트(하단 앵커 `data-overlays="bottom"`)가 자동으로 생성되고, 모든 `.ad-slot`이 실광고로 전환됩니다.
3. 애드센스 > 광고 > 사이트 편집 > 오버레이 형식에서 **Vignette ads(전면광고)**를 ON으로 두면 내부 페이지 이동 시 Vignette가 노출됩니다. Auto Ads 스크립트가 전 페이지에 들어가므로 앵커·전면광고가 공식 방식으로 동작합니다.

- 미승인 상태(플레이스홀더)에서는 모든 광고 슬롯이 `display:none`으로 접혀 방문자에게 빈 회색 박스가 보이지 않습니다.
- `?adpreview=1`로 접속할 때만 고단가 배치 위치·슬롯 타입·예상 역할을 담은 가이드 박스가 보입니다(광고 스크립트는 불러오지 않음).
- 이탈 방지 토스트(광고 아님): 스크롤 65% 이상 또는 데스크톱 상단 이탈 의도 시 세션당 1회만 표시되고, 닫기·`다시 보지 않기`(localStorage)를 지원합니다. 모바일에서는 하단 슬라이드업으로 화면을 가리지 않습니다.

## 배포 (GitHub Pages)

```bash
bash deploy.sh          # 저장소 생성 → push → Pages 활성화 → 상태 확인
```

수동 절차:

```bash
gh repo create jongcheon2861-hub/njob-intelligence-lab --public --source=. --remote=origin --push
gh api -X POST repos/jongcheon2861-hub/njob-intelligence-lab/pages \
  -f "source[branch]=main" -f "source[path]=/"
# 1~2분 뒤
curl -I https://jongcheon2861-hub.github.io/njob-intelligence-lab/
```

> 이 환경의 GitHub 연결 토큰은 신규 저장소 생성(`POST /user/repos` → `Resource not accessible by integration`)이 막혀 있습니다.
> 저장소를 먼저 GitHub 웹/앱에서 빈 public 저장소로 만들거나 GitHub 연결에 저장소 생성 권한을 준 뒤 `deploy.sh`를 실행하면 됩니다.
