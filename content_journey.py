# -*- coding: utf-8 -*-
"""플레이북 36편의 「가입 → 실행 → 수익화 → 바로가기」 여정 데이터 통합본."""
from content_journey_a import JOURNEY_A
from content_journey_b import JOURNEY_B
from content_playbooks import PLAYBOOKS

JOURNEY = {}
JOURNEY.update(JOURNEY_A)
JOURNEY.update(JOURNEY_B)

_missing = [p["id"] for p in PLAYBOOKS if p["id"] not in JOURNEY]
assert not _missing, "여정 데이터 누락: %s" % _missing
_extra = [k for k in JOURNEY if k not in {p["id"] for p in PLAYBOOKS}]
assert not _extra, "여정 데이터 과잉: %s" % _extra
for _pid, _j in JOURNEY.items():
    for _k in ("step1", "step2", "step3"):
        assert _j.get(_k) and _j[_k].get("items"), "%s %s 비어 있음" % (_pid, _k)
    assert _j.get("links") and _j["links"][0][1].startswith("https://"), "%s 대표 링크 누락" % _pid
    for _l in _j["links"]:
        assert _l[1].startswith("http"), "%s 링크 형식 오류: %s" % (_pid, _l[1])
    for _a in _j.get("accounts", []):
        assert _a["u"].startswith("http"), "%s 계좌 링크 오류" % _pid
