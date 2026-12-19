#!/usr/bin/env bash
# N잡 인텔리전스 랩 — GitHub Pages 배포 스크립트
# 사용: bash deploy.sh [owner/repo]
set -euo pipefail

REPO="${1:-jongcheon2861-hub/njob-intelligence-lab}"
OWNER="${REPO%%/*}"
NAME="${REPO##*/}"
BRANCH="main"
SITE_URL="https://${OWNER}.github.io/${NAME}/"

cd "$(dirname "$0")"

echo "▶ 1) 빌드"
python3 build.py

echo "▶ 2) git 커밋"
git add -A
if ! git diff --cached --quiet; then
  git -c user.name="N-Job Intelligence Lab" -c user.email="${OWNER}@users.noreply.github.com" \
    commit -m "Update site build"
fi

echo "▶ 3) 저장소 확인/생성 + push"
if gh repo view "$REPO" >/dev/null 2>&1; then
  echo "  저장소가 이미 있습니다: $REPO"
  git remote remove origin >/dev/null 2>&1 || true
  git remote add origin "https://github.com/${REPO}.git"
  git push -u origin "$BRANCH"
else
  if ! gh repo create "$REPO" --public --source=. --remote=origin --push \
      --description "실전 온라인 수익화 플레이북과 국내·글로벌 제휴 채널 DB (정적 사이트)"; then
    echo "✖ 저장소 생성이 권한으로 막혔습니다(GitHub 연결 토큰은 기존 저장소만 접근 가능)."
    echo "  → github.com에서 빈 public 저장소 ${REPO} 를 만든 뒤 이 스크립트를 다시 실행하세요."
    exit 1
  fi
fi

echo "▶ 4) GitHub Pages 활성화"
if gh api "repos/${REPO}/pages" >/dev/null 2>&1; then
  gh api -X PUT "repos/${REPO}/pages" -f "source[branch]=${BRANCH}" -f "source[path]=/" >/dev/null || true
else
  gh api -X POST "repos/${REPO}/pages" -f "source[branch]=${BRANCH}" -f "source[path]=/" >/dev/null
fi

echo "▶ 5) 빌드 상태 확인 (최대 5분)"
for i in $(seq 1 30); do
  STATUS="$(gh api "repos/${REPO}/pages" --jq '.status' 2>/dev/null || echo unknown)"
  echo "  ...${STATUS} (${i}/30)"
  if [ "$STATUS" = "built" ]; then break; fi
  sleep 10
done

echo "▶ 6) 라이브 URL 확인: ${SITE_URL}"
curl -s -o /dev/null -w "HTTP %{http_code}\n" "${SITE_URL}"
echo "완료: ${SITE_URL}"
