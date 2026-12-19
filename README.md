# N잡 인텔리전스 랩 — 실전 부업·제휴 사이트

온라인 수익화 플레이북과 국내·글로벌 제휴(어필리에이트) 채널 DB를 공개 출처로 검증해 정리한 **정적 웹사이트**입니다.
빌드 도구 없이 HTML/CSS/JS만으로 열리고, GitHub Pages에서 그대로 동작합니다.

## 구성

| 파일 | 내용 |
|---|---|
| `index.html` | 홈 — **한눈에 보는 36대 수익 모델 통합 비교표(Interactive Glance Board, 필터 5종)**, 3초 출발 루트, **한눈에 보는 N잡 수익화 지도(유형×난이도 매트릭스)**, 주목 채널, 플레이북 미리보기, 계산기 티저, 검증 방법, FAQ(JSON-LD) |
| `playbooks.html` | 실전 수익화 플레이북 **36편**(AI/자동화 8편 포함) — 상단 통합 비교표 + 카테고리 탭 필터(전체·플랫폼 수익화·제휴/CPA·디지털 상품·금융/보험·AI/자동화·실무·사업) + 키워드 검색, KPI 칩, **손익분기 시뮬레이션 · 복붙 템플릿(복사 버튼) · 함정&복구 처방전** · 설계도 · 오늘 할 일 + 접이식 심화 블록(구조·핵심 수치·단위 경제성·실패 지점·세무·자동화·출처) |
| `affiliates.html` | 제휴 채널 DB **59개**(판매 채널·크리에이터 10종 + AI/자동화 어필리에이트 7종 포함) — 카테고리 컬러·SVG 아이콘·KPI 칩, 필터(분야·자본·영어·난이도·통화·수익 형태·정렬), 검색, 상세 드로어 |
| `calculator.html` | 제휴 수익·마진 계산기 + 리커링 12개월 시뮬레이터 |
| `guides.html` | 심층 가이드 5편 (세금·정산, 대가성 표시, 애드센스 승인, 심사 병목, 자동화 스택) |
| `about.html` `privacy.html` `contact.html` `disclaimer.html` | 소개·편집 원칙, 개인정보처리방침, 문의, 면책·제휴 고지 |
| `robots.txt` `sitemap.xml` `ads.txt` `favicon.svg` `.nojekyll` | 검색·애드센스 기술 파일 |
| `assets/css/style.css` `assets/js/app.js` | 스타일·프론트엔드 스크립트 (외부 라이브러리 없음) |
| `build.py` `content_*.py` | 정적 HTML을 생성하는 빌드 스크립트와 콘텐츠 데이터(원천 자료) |

## 확인 기준

- 모든 수수료율·쿠키·최소 지급액·승인 조건은 **공개 출처 확인일 2026-12-19** 기준이며, 각 채널 카드·플레이북에 출처 링크를 표시했습니다.
- 계산 예시·단위 경제성은 '가정'으로 명시했고 수익을 보장하지 않습니다.
- 실명·개인정보는 사이트 어디에도 표기하지 않습니다(운영 표기는 브랜드 `N잡 인텔리전스 랩`).

## 로컬에서 보기

```bash
cd projects/side-income-hub
python3 -m http.server 8000
# 브라우저에서 http://localhost:8000/index.html
```

`index.html`을 파일 탐색기에서 바로 열어도 동작합니다(상대 경로만 사용).

## 수정·재빌드

콘텐츠를 바꾸려면 `content_affiliates.py` / `content_affiliates_ext.py` / `content_affiliates_v3.py` / `content_playbooks.py` / `content_playbooks_ext.py` / `content_playbooks_v3.py` / `content_playbooks_v4.py` / `content_enhance_a.py` / `content_enhance_b.py` / `content_enhance.py` / `content_guides.py` 또는 `build.py`의 템플릿을 고친 뒤:

```bash
python3 build.py
```

- 사이트 주소(저장소 이름)를 바꾸면 `build.py`의 `SITE_URL`을 고치고 다시 빌드하세요(canonical·sitemap에 반영).
- 애드센스 승인 후 `ads.txt`의 주석 처리된 `google.com, pub-..., DIRECT, f08c47fec0942fa0` 줄을 발급받은 pub ID로 바꾸세요.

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
