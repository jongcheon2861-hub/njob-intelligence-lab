/* ==========================================================================
   N잡 인텔리전스 랩 — Google AdSense 중앙 설정 (사이트 전체의 유일한 수정 지점)
   --------------------------------------------------------------------------
   애드센스 승인 후 아래 두 가지만 바꾸면 전 페이지의 모든 광고 슬롯과
   Auto Ads(공식 전면광고 Vignette · 하단 앵커)가 즉시 작동합니다.

   1) client : 애드센스에서 발급받은 게시자 ID  (예: "ca-pub-1234567890123456")
   2) slots  : 광고 단위에서 만든 슬롯 ID 3종
               leaderboard = 상단 리더보드/인피드
               inarticle   = 본문 중간 인아티클
               multiplex   = 하단 멀티플렉스(마무리 추천형)

   - 값을 바꾼 뒤 `python3 build.py` 를 실행하면 ads.txt 와 <head>의
     애드센스 스크립트(정적 태그)까지 이 파일의 client 값으로 자동 동기화됩니다.
   - 승인 전(플레이스홀더)에는 광고 영역이 display:none 으로 접혀 있고,
     `?adpreview=1` 로 접속할 때만 고단가 배치 가이드 박스가 보입니다.
   - Auto Ads 설정 메모
       · 하단 앵커 : anchor: true → script 에 data-overlays="bottom" 자동 적용
       · Vignette(전면광고) : 애드센스 > 광고 > 사이트 편집 >
         오버레이 형식에서 "Vignette ads" ON (태그가 있으면 페이지 이동 시 노출)
       · 페이지뷰 순환을 위한 "다음 추천 단계" 링크가 모든 콘텐츠 페이지에 있습니다.
   ========================================================================== */
(function () {
  "use strict";

  var CONFIG = {
    client: "ca-pub-4409875039737384", // N잡 인텔리전스 랩(부업 연구소) 게시자 ID — living1004.com 하위 도메인 승인 사용
    slots: {
      leaderboard: "7215826090", // 부업연구소 상단 리더보드 (디스플레이)
      inarticle: "6077325623",   // 부업연구소 본문 인아티클 (인아티클)
      multiplex: "9187383316"    // 부업연구소 하단 멀티플렉스 (멀티플렉스)
    },
    autoAds: {
      enabled: true,
      anchor: true,   // 하단 앵커(data-overlays="bottom") 자동 적용
      vignette: true  // 전면광고: 애드센스 대시보드 오버레이 형식에서 ON 필요
    },
    previewParam: "adpreview"
  };

  window.SIH_ADS_CONFIG = CONFIG;

  var docEl = document.documentElement;
  var ROLE_TO_KEY = {
    "top-leaderboard": "leaderboard",
    "in-article": "inarticle",
    "bottom-multiplex": "multiplex"
  };

  function clean(v) {
    return String(v == null ? "" : v).replace(/\s+/g, "");
  }

  function isPlaceholderId(v) {
    var s = clean(v);
    if (!s) return true;
    if (/x{4,}/i.test(s)) return true;
    var digits = s.replace(/[^0-9]/g, "");
    if (digits && /^0+$/.test(digits)) return true;
    return false;
  }

  function normalizeClient(v) {
    var s = clean(v);
    if (/^pub-\d{16}$/.test(s)) s = "ca-" + s;
    return s;
  }

  function isValidClient(v) {
    var s = normalizeClient(v);
    return /^ca-pub-\d{16}$/.test(s) && !isPlaceholderId(s);
  }

  function isValidSlot(v) {
    var s = clean(v);
    return /^\d{6,}$/.test(s) && !isPlaceholderId(s);
  }

  function getSlot(key) {
    var slots = CONFIG.slots || {};
    return clean(slots[key] || "");
  }

  function isConfigured() {
    if (!isValidClient(CONFIG.client)) return false;
    var keys = ["leaderboard", "inarticle", "multiplex"];
    for (var i = 0; i < keys.length; i++) {
      if (!isValidSlot(getSlot(keys[i]))) return false;
    }
    return true;
  }

  // ── 미리보기(?adpreview=1) 판별 — head 에서 즉시 실행되어 깜빡임 없음 ──
  var paramName = CONFIG.previewParam || "adpreview";
  var previewValue = null;
  try {
    if (window.URLSearchParams) previewValue = new URLSearchParams(window.location.search).get(paramName);
  } catch (e) {
    previewValue = null;
  }
  if (previewValue === null) {
    var re = new RegExp("[?&]" + paramName + "=1(?:&|$)");
    previewValue = re.test(window.location.search) ? "1" : null;
  }
  var PREVIEW = previewValue === "1";
  if (PREVIEW) docEl.classList.add("si-ad-preview");

  var CONFIGURED = isConfigured();
  var LIVE = CONFIGURED && !PREVIEW;

  function keyForSlot(slot) {
    var explicit = slot.getAttribute("data-ad-slot-key");
    if (explicit) return explicit;
    var role = slot.getAttribute("data-ad-slot-role") || "";
    return ROLE_TO_KEY[role] || "";
  }

  function hydrateLiveSlots(client) {
    var slots = document.querySelectorAll(".ad-slot[data-ad-slot-role]");
    Array.prototype.forEach.call(slots, function (slot) {
      var key = keyForSlot(slot);
      var slotId = getSlot(key);
      if (!isValidSlot(slotId)) return;

      var frame = slot.querySelector(".ad-frame");
      if (!frame) {
        frame = document.createElement("div");
        frame.className = "ad-frame";
        slot.appendChild(frame);
      }
      var guide = slot.querySelector(".ad-guide");
      if (guide && guide.parentNode) guide.parentNode.removeChild(guide);

      var ins = document.createElement("ins");
      ins.className = "adsbygoogle ad-unit";
      ins.style.display = "block";
      ins.setAttribute("data-ad-client", client);
      ins.setAttribute("data-ad-slot", slotId);

      var fmt = slot.getAttribute("data-ad-format");
      if (fmt) ins.setAttribute("data-ad-format", fmt);
      var layout = slot.getAttribute("data-ad-layout");
      if (layout) ins.setAttribute("data-ad-layout", layout);
      if (!fmt || fmt === "auto") ins.setAttribute("data-full-width-responsive", "true");

      frame.appendChild(ins);
      (window.adsbygoogle = window.adsbygoogle || []).push({});
    });
  }

  function ensureAutoAdsScript(client) {
    if (!CONFIG.autoAds || CONFIG.autoAds.enabled === false) return;
    var existing = document.querySelector('script[src*="adsbygoogle.js"]');
    if (existing) {
      if (!existing.getAttribute("data-sih-adsense")) existing.setAttribute("data-sih-adsense", "1");
      if (CONFIG.autoAds.anchor && !existing.getAttribute("data-overlays")) existing.setAttribute("data-overlays", "bottom");
      return;
    }
    var s = document.createElement("script");
    s.async = true;
    s.setAttribute("data-sih-adsense", "1");
    s.setAttribute("crossorigin", "anonymous");
    if (CONFIG.autoAds.anchor) s.setAttribute("data-overlays", "bottom");
    s.src = "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=" + encodeURIComponent(client);
    (document.head || docEl).appendChild(s);
  }

  function boot() {
    if (PREVIEW) return; // 가이드 박스 모드 — 광고 스크립트를 불러오지 않음
    if (!LIVE) return;   // 미승인 플레이스홀더 — 광고 영역은 CSS로 접혀 있음
    var client = normalizeClient(CONFIG.client);
    docEl.classList.add("si-ads-live");
    hydrateLiveSlots(client);
    ensureAutoAdsScript(client);
  }

  window.SIH_ADS = {
    preview: PREVIEW,
    configured: CONFIGURED,
    live: LIVE,
    isConfigured: isConfigured
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
