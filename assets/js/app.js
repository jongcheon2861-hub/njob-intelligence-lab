/* N잡 인텔리전스 랩 — 프론트엔드 스크립트 (외부 의존성 없음) */
(function () {
  "use strict";

  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); };

  // 해시 앵커 이동 시 이전 페이지 스크롤 복원이 더해져 과도하게 내려가는 것을 막는다
  try { if ("scrollRestoration" in history) history.scrollRestoration = "manual"; } catch (e) {}

  /* ── 1. 모바일 메뉴 ── */
  function initNav() {
    var btn = $("#navToggle"), menu = $("#navMenu");
    if (!btn || !menu) return;
    btn.addEventListener("click", function () {
      var open = menu.classList.toggle("open");
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      btn.setAttribute("aria-label", open ? "메뉴 닫기" : "메뉴 열기");
    });
    $$(".nav a", menu).forEach(function (a) {
      a.addEventListener("click", function () {
        menu.classList.remove("open");
        btn.setAttribute("aria-expanded", "false");
      });
    });
  }

  /* ── 2. 플레이북 필터·검색·모두 접기/펼치기 ── */
  function initPlaybooks() {
    var articles = $$("#pbList article.playbook");
    if (!articles.length) return;
    var btn = $("#toggleAllPb");
    var search = $("#pbSearch");
    var tabs = $$(".pb-tab");
    var countEl = $("#pbCount");
    var emptyEl = $("#pbEmpty");
    var tocLinks = $$(".toc a[data-group]");
    var state = { group: "" };

    function setActiveTab(group) {
      tabs.forEach(function (x) {
        var on = (x.getAttribute("data-group") || "") === group;
        x.classList.toggle("active", on);
        x.setAttribute("aria-selected", on ? "true" : "false");
      });
    }

    function apply() {
      var text = (search && search.value || "").trim().toLowerCase();
      var shown = 0;
      articles.forEach(function (a) {
        var okGroup = !state.group || a.getAttribute("data-group") === state.group;
        var hay = (a.getAttribute("data-search") || "") + " " + (a.textContent || "").toLowerCase();
        var okText = !text || hay.indexOf(text) !== -1;
        var on = okGroup && okText;
        a.classList.toggle("is-hidden", !on);
        if (on) shown++;
      });
      tocLinks.forEach(function (a) {
        var on = !state.group || a.getAttribute("data-group") === state.group;
        a.classList.toggle("is-hidden", !on);
      });
      if (countEl) {
        countEl.textContent = (state.group || text)
          ? ("총 " + articles.length + "편 중 " + shown + "편 표시")
          : ("총 " + articles.length + "편");
      }
      if (emptyEl) emptyEl.hidden = shown !== 0;
    }

    tabs.forEach(function (t) {
      t.addEventListener("click", function () {
        state.group = t.getAttribute("data-group") || "";
        setActiveTab(state.group);
        apply();
      });
    });
    if (search) search.addEventListener("input", apply);

    // URL ?group= 반영
    try {
      var q = new URLSearchParams(window.location.search);
      var g = q.get("group");
      if (g && tabs.some(function (t) { return (t.getAttribute("data-group") || "") === g; })) {
        state.group = g;
        setActiveTab(g);
      }
    } catch (e) {}

    if (btn) {
      btn.addEventListener("click", function () {
        var visible = articles.filter(function (a) { return !a.classList.contains("is-hidden"); });
        var anyOpen = visible.some(function (d) { var b = $(".pb-body", d); return b && b.open; });
        visible.forEach(function (d) { var b = $(".pb-body", d); if (b) b.open = !anyOpen; });
      });
    }

    function handleHash() {
      var h = window.location.hash;
      if (!h || h.indexOf("#pb-") !== 0) return;
      var el = document.getElementById(h.slice(1));
      if (!el) return;
      if (el.classList.contains("is-hidden")) {
        state.group = "";
        if (search) search.value = "";
        setActiveTab("");
        apply();
      }
      var body = $(".pb-body", el);
      if (body) body.open = true;
      setTimeout(function () { el.scrollIntoView({ behavior: "instant", block: "start" }); }, 60);
    }
    window.addEventListener("hashchange", handleHash);
    apply();
    if (window.location.hash) {
      setTimeout(handleHash, 120);
      // 브라우저의 네이티브 앵커 점프(load 이후) 뒤에 한 번 더 보정한다
      window.addEventListener("load", function () { if (window.location.hash) setTimeout(handleHash, 40); });
      setTimeout(handleHash, 600);
    }
  }

  /* ── 3. 제휴 채널 DB 필터·정렬·드로어 ── */
  function initAffiliates() {
    var grid = $("#affGrid");
    if (!grid) return;
    var cards = $$(".aff-card", grid);
    var search = $("#affSearch");
    var sel = {
      category: $("#fCategory"), capital: $("#fCapital"), english: $("#fEnglish"),
      difficulty: $("#fDifficulty"), currency: $("#fCurrency"), earn: $("#fEarn")
    };
    var sortSel = $("#fSort");
    var countEl = $("#affCount"), emptyEl = $("#affEmpty");
    var resetBtn = $("#affReset");
    var form = $("#affFilters");
    var original = cards.slice();
    var drawer = $("#affDrawer"), dTitle = $("#drawerTitle"), dBody = $("#drawerBody"), dEyebrow = $("#drawerEyebrow");

    // URL 파라미터 반영
    try {
      var q = new URLSearchParams(window.location.search);
      Object.keys(sel).forEach(function (k) {
        if (q.get(k) && sel[k]) sel[k].value = q.get(k);
      });
    } catch (e) {}

    function apply() {
      var text = (search.value || "").trim().toLowerCase();
      var shown = 0;
      cards.forEach(function (c) {
        var ok = true;
        Object.keys(sel).forEach(function (k) {
          var v = sel[k] ? sel[k].value : "";
          if (v && c.getAttribute("data-" + k) !== v) ok = false;
        });
        if (ok && text) {
          var hay = (c.textContent || "").toLowerCase() + " " + (c.getAttribute("data-name") || "").toLowerCase();
          if (hay.indexOf(text) === -1) ok = false;
        }
        c.classList.toggle("is-hidden", !ok);
        if (ok) shown++;
      });
      countEl.textContent = "총 " + cards.length + "개 중 " + shown + "개 표시";
      emptyEl.hidden = shown !== 0;
      sortCards();
    }

    function sortCards() {
      var mode = sortSel.value;
      var sorted = original.slice();
      if (mode === "rate") sorted.sort(function (a, b) { return (+b.dataset.rate) - (+a.dataset.rate); });
      else if (mode === "cookie") sorted.sort(function (a, b) { return (+b.dataset.cookie) - (+a.dataset.cookie); });
      else if (mode === "min") sorted.sort(function (a, b) { return (+a.dataset.min) - (+b.dataset.min); });
      else if (mode === "name") sorted.sort(function (a, b) { return (a.dataset.name || "").localeCompare(b.dataset.name || "", "ko"); });
      // 카드 그리드 중간의 인아티클 광고 슬롯은 "보이는 카드" 중간에 유지한다
      var adSlot = grid.querySelector(".ad-slot");
      var visible = sorted.filter(function (c) { return !c.classList.contains("is-hidden"); });
      var midCard = visible.length ? visible[Math.ceil(visible.length / 2) - 1] : null;
      sorted.forEach(function (c) {
        grid.appendChild(c);
        if (adSlot && c === midCard) grid.appendChild(adSlot);
      });
      if (adSlot && visible.length === 0) grid.appendChild(adSlot);
    }

    Object.keys(sel).forEach(function (k) {
      if (sel[k]) sel[k].addEventListener("change", apply);
    });
    sortSel.addEventListener("change", apply);
    search.addEventListener("input", apply);
    if (form) {
      form.addEventListener("reset", function () {
        setTimeout(function () {
          Object.keys(sel).forEach(function (k) { if (sel[k]) sel[k].value = ""; });
          if (sortSel) sortSel.value = "default";
          apply();
        }, 0);
      });
    }

    function openDrawer(card) {
      if (!drawer || !card) return;
      var detail = $(".aff-detail", card);
      if (!detail) return;
      dTitle.textContent = $("h3", card) ? $("h3", card).textContent : "";
      dEyebrow.textContent = ($(".pill", card) || {}).textContent || "제휴 채널 상세";
      dBody.innerHTML = detail.innerHTML;
      dBody.scrollTop = 0;
      if (typeof drawer.showModal === "function") drawer.showModal();
      else drawer.setAttribute("open", "");
    }
    function closeDrawer() {
      if (!drawer) return;
      if (typeof drawer.close === "function") drawer.close();
      else drawer.removeAttribute("open");
    }
    grid.addEventListener("click", function (e) {
      var btn = e.target.closest(".aff-open");
      if (!btn) return;
      var card = btn.closest(".aff-card");
      openDrawer(card);
    });
    if (drawer) {
      $("#drawerClose").addEventListener("click", closeDrawer);
      drawer.addEventListener("click", function (e) {
        if (e.target === drawer) closeDrawer();
      });
    }

    function handleHash() {
      var h = window.location.hash;
      if (!h || h.indexOf("#aff-") !== 0) return;
      var card = document.getElementById(h.slice(1));
      if (!card) return;
      // 필터 때문에 숨겨져 있으면 필터 초기화
      if (card.classList.contains("is-hidden")) {
        Object.keys(sel).forEach(function (k) { if (sel[k]) sel[k].value = ""; });
        search.value = "";
        apply();
      }
      card.scrollIntoView({ behavior: "smooth", block: "center" });
      card.classList.add("flash");
      setTimeout(function () { card.classList.remove("flash"); }, 1800);
      openDrawer(card);
    }

    apply();
    if (window.location.hash) setTimeout(handleHash, 120);
    window.addEventListener("hashchange", handleHash);
  }

  /* ── 4. 계산기 ── */
  function fmtWon(n) {
    if (!isFinite(n)) return "—";
    var neg = n < 0; n = Math.round(Math.abs(n));
    return (neg ? "−" : "") + n.toLocaleString("ko-KR") + "원";
  }
  function fmtShort(n) {
    if (!isFinite(n)) return "—";
    var a = Math.abs(n), s = n < 0 ? "−" : "";
    if (a >= 100000000) return s + (a / 100000000).toFixed(1) + "억";
    if (a >= 10000) return s + Math.round(a / 10000) + "만";
    return s + Math.round(a).toLocaleString("ko-KR");
  }
  function num(id, dflt) {
    var el = document.getElementById(id);
    if (!el) return dflt || 0;
    var v = parseFloat(el.value);
    return isFinite(v) ? v : (dflt || 0);
  }
  function setVal(id, v) { var el = document.getElementById(id); if (el) el.value = v; }

  function initTabs() {
    var tabs = $$(".calc-tab");
    if (!tabs.length) return;
    tabs.forEach(function (t) {
      t.addEventListener("click", function () {
        tabs.forEach(function (x) {
          var on = x === t;
          x.classList.toggle("active", on);
          x.setAttribute("aria-selected", on ? "true" : "false");
          var panel = document.getElementById(x.dataset.tab);
          if (panel) { panel.classList.toggle("active", on); panel.hidden = !on; }
        });
      });
    });
  }

  function calcTraffic() {
    var aov = num("inAov"), rate = num("inRate"), visitors = num("inVisitors");
    var ctr = num("inCtr"), cvr = num("inCvr"), cancel = num("inCancel");
    var cost = num("inCost"), withdraw = num("inWithdraw"), tax = num("inTax"), goal = num("inGoal");
    var clicks = visitors * ctr / 100;
    var salesGross = clicks * cvr / 100;
    var salesNet = salesGross * (1 - cancel / 100);
    var gross = salesNet * aov * rate / 100;
    var afterWithdraw = gross * (1 - withdraw / 100);
    var withCost = afterWithdraw - cost;
    var taxAmt = Math.max(0, withCost) * tax / 100;
    var net = withCost - taxAmt;

    $("#outNet").textContent = fmtWon(net);
    var note = $("#outNetNote");
    if (goal > 0) {
      var pct = net / goal * 100;
      if (net >= goal) note.textContent = "목표 " + fmtWon(goal) + " 이뤘어요 (" + pct.toFixed(0) + "%)";
      else {
        var needMore = goal - net;
        note.textContent = "목표 " + fmtWon(goal) + "까지 " + fmtWon(needMore) + " 모자라요 (" + pct.toFixed(1) + "% 이뤘어요)";
      }
    } else note.textContent = "";

    $("#outClicks").textContent = Math.round(clicks).toLocaleString("ko-KR") + "회";
    $("#outSales").textContent = Math.round(salesNet).toLocaleString("ko-KR") + "건";
    $("#outGross").textContent = fmtWon(gross);
    $("#outCost").textContent = fmtWon(cost);
    $("#outWithdraw").textContent = fmtWon(gross - afterWithdraw);
    $("#outTax").textContent = fmtWon(taxAmt);
    $("#outAnnual").textContent = fmtWon(net * 12);

    // 역산: 목표 달성에 필요한 방문자
    var unitPerVisitor = (ctr / 100) * (cvr / 100) * (1 - cancel / 100) * aov * (rate / 100) * (1 - withdraw / 100);
    var needVisitorsEl = $("#outNeedVisitors"), needDetailEl = $("#outNeedDetail");
    if (goal > 0 && unitPerVisitor > 0 && tax < 100) {
      var grossNeeded = (goal / (1 - tax / 100) + cost) / (1 - withdraw / 100);
      var salesNeeded = grossNeeded / (aov * rate / 100);
      var clicksNeeded = salesNeeded / ((cvr / 100) * (1 - cancel / 100));
      var visitorsNeeded = clicksNeeded / (ctr / 100);
      needVisitorsEl.textContent = Math.ceil(visitorsNeeded).toLocaleString("ko-KR") + "명 / 월";
      needDetailEl.textContent = Math.ceil(clicksNeeded).toLocaleString("ko-KR") + "클릭 · " + Math.ceil(salesNeeded).toLocaleString("ko-KR") + "건";
    } else {
      needVisitorsEl.textContent = "—";
      needDetailEl.textContent = "손님이 사는 금액·받는 비율·누르는 비율·사는 비율을 확인하세요";
    }

    // 구성 막대
    var maxV = Math.max(gross, Math.abs(net), 1);
    var rows = [
      ["세금 떼기 전 수수료", gross, ""],
      ["돈을 뺄 때 비용", gross - afterWithdraw, "dim"],
      ["사이트·도구 비용", cost, "dim"],
      ["세금", taxAmt, "dim"],
      ["실제 받는 돈", Math.max(net, 0), ""]
    ];
    $("#resultBars").innerHTML = rows.map(function (r) {
      var w = Math.min(100, Math.abs(r[1]) / maxV * 100);
      return '<div class="bar-line"><span>' + r[0] + '</span><div class="track"><div class="fill ' + r[2] + '" style="width:' + w.toFixed(1) + '%"></div></div><b>' + fmtWon(r[1]) + '</b></div>';
    }).join("");
  }

  var TRAFFIC_PRESETS = {
    coupang: { inAov: 30000, inRate: 3, inVisitors: 10000, inCtr: 5, inCvr: 3, inCancel: 5, inCost: 0, inWithdraw: 0, inTax: 3.3, inGoal: 1000000 },
    myrealtrip: { inAov: 400000, inRate: 7, inVisitors: 3000, inCtr: 6, inCvr: 2.5, inCancel: 15, inCost: 0, inWithdraw: 0, inTax: 3.3, inGoal: 1000000 },
    trip: { inAov: 350000, inRate: 5, inVisitors: 3000, inCtr: 6, inCvr: 2.5, inCancel: 15, inCost: 0, inWithdraw: 1.5, inTax: 3.3, inGoal: 1000000 },
    agoda: { inAov: 250000, inRate: 4.5, inVisitors: 3000, inCtr: 5, inCvr: 2.5, inCancel: 15, inCost: 0, inWithdraw: 1.5, inTax: 3.3, inGoal: 1000000 },
    adsense: { inAov: 4, inRate: 100, inVisitors: 50000, inCtr: 100, inCvr: 100, inCancel: 0, inCost: 0, inWithdraw: 0, inTax: 3.3, inGoal: 1000000 }
  };

  function initTrafficCalc() {
    if (!$("#tab-traffic")) return;
    var ids = ["inAov", "inRate", "inVisitors", "inCtr", "inCvr", "inCancel", "inCost", "inWithdraw", "inTax", "inGoal"];
    ids.forEach(function (id) {
      var el = document.getElementById(id);
      if (el) el.addEventListener("input", calcTraffic);
    });
    $$("[data-preset]").forEach(function (b) {
      b.addEventListener("click", function () {
        var p = TRAFFIC_PRESETS[b.dataset.preset];
        if (!p) return;
        Object.keys(p).forEach(function (k) { setVal(k, p[k]); });
        calcTraffic();
      });
    });
    calcTraffic();
  }

  function calcRecurring() {
    var newCust = num("inNewCust"), price = num("inSubPrice"), comm = num("inComm");
    var churn = Math.min(100, Math.max(0, num("inChurn"))), limit = Math.max(0, Math.floor(num("inLimit")));
    var withdraw = num("inRWithdraw"), tax = num("inRTax");
    var r = churn / 100;
    var months = 12;
    var series = []; // {gross, net, active}
    for (var t = 1; t <= months; t++) {
      var gross = 0, active = 0;
      for (var m = 1; m <= t; m++) {
        var age = t - m; // 0-based month since first payment
        var kept = r === 0 ? newCust : newCust * Math.pow(1 - r, age);
        active += kept;
        if (limit === 0 || age < limit) gross += kept * price * comm / 100;
      }
      var net = gross * (1 - withdraw / 100) * (1 - tax / 100);
      series.push({ gross: gross, net: net, active: active });
    }
    var cum = series.reduce(function (s, x) { return s + x.net; }, 0);
    var m12 = series[months - 1];
    $("#outR12").textContent = fmtWon(cum);
    $("#outRNote").textContent = "한 달 새 고객 " + newCust + "명 · 한 달 구독료 " + fmtWon(price) + " · 내 비율 " + comm + "% · 그만두는 비율 " + churn + "%/달" + (limit ? " · " + limit + "개월까지만" : " · 평생");

    $("#outRMonth12").textContent = fmtWon(m12.gross);
    $("#outRActive12").textContent = Math.round(m12.active).toLocaleString("ko-KR") + "명";

    // 안정 상태
    var steadyGross = 0, steadyActive = 0;
    var K = limit > 0 ? limit : 1200; // 평생이면 1200개월(=사실상 무한)까지 합산
    if (r === 0) {
      if (limit === 0) K = 0; // 무한 증가
      else K = limit;
    }
    if (r === 0 && limit === 0) {
      $("#outRSteady").textContent = "계속 증가";
      $("#outRSteadyNet").textContent = "그만두는 사람 0% 기준";
    } else {
      for (var k = 0; k < K; k++) {
        var keptS = r === 0 ? newCust : newCust * Math.pow(1 - r, k);
        steadyActive += keptS;
        steadyGross += keptS * price * comm / 100;
      }
      if (r === 0) steadyActive = newCust * Math.floor(K);
      var steadyNet = steadyGross * (1 - withdraw / 100) * (1 - tax / 100);
      $("#outRSteady").textContent = Math.round(steadyActive).toLocaleString("ko-KR") + "명";
      $("#outRSteadyNet").textContent = fmtWon(steadyNet) + " / 월";
    }

    // 차트
    var maxNet = Math.max.apply(null, series.map(function (x) { return x.net; }).concat([1]));
    $("#rChart").innerHTML = series.map(function (x, i) {
      var h = Math.max(2, x.net / maxNet * 100);
      return '<div class="rbar" title="' + (i + 1) + '개월: ' + fmtWon(x.net) + '"><em>' + fmtShort(x.net) + '</em><i style="height:' + h.toFixed(1) + '%"></i><span>' + (i + 1) + '월</span></div>';
    }).join("");

    // 표
    var tb = $("#rTable tbody");
    if (tb) {
      tb.innerHTML = series.map(function (x, i) {
        return "<tr><td>" + (i + 1) + "개월</td><td>" + Math.round(x.active).toLocaleString("ko-KR") + "명</td><td>" + fmtWon(x.gross) + "</td><td><strong>" + fmtWon(x.net) + "</strong></td></tr>";
      }).join("");
    }
  }

  var RECUR_PRESETS = {
    writesonic: { inNewCust: 5, inSubPrice: 27000, inComm: 30, inChurn: 5, inLimit: 0, inRWithdraw: 1.5, inRTax: 3.3 },
    synthesia: { inNewCust: 3, inSubPrice: 40000, inComm: 20, inChurn: 5, inLimit: 12, inRWithdraw: 1.5, inRTax: 3.3 },
    lemonsqueezy: { inNewCust: 8, inSubPrice: 15000, inComm: 30, inChurn: 6, inLimit: 0, inRWithdraw: 1, inRTax: 3.3 }
  };

  function initRecurringCalc() {
    if (!$("#tab-recurring")) return;
    var ids = ["inNewCust", "inSubPrice", "inComm", "inChurn", "inLimit", "inRWithdraw", "inRTax"];
    ids.forEach(function (id) {
      var el = document.getElementById(id);
      if (el) el.addEventListener("input", calcRecurring);
    });
    $$("[data-rpreset]").forEach(function (b) {
      b.addEventListener("click", function () {
        var p = RECUR_PRESETS[b.dataset.rpreset];
        if (!p) return;
        Object.keys(p).forEach(function (k) { setVal(k, p[k]); });
        calcRecurring();
      });
    });
    calcRecurring();
  }

  /* ── 5. 통합 비교 보드(Glance Board) ── */
  function initGlance() {
    var board = document.getElementById("glanceBoard");
    if (!board) return;
    var rows = $$(".glance-row", board);
    var chips = $$(".gchip", board);
    var countEl = document.getElementById("glanceCount");
    var emptyEl = document.getElementById("glanceEmpty");
    var expandBtn = document.getElementById("glanceExpand");
    var current = "";

    function apply() {
      var shown = 0;
      rows.forEach(function (r) {
        var flags = (r.getAttribute("data-flags") || "").split(/\s+/);
        var ok = !current || flags.indexOf(current) !== -1;
        r.classList.toggle("is-hidden", !ok);
        if (ok) shown++;
      });
      chips.forEach(function (c) {
        var on = (c.getAttribute("data-gfilter") || "") === current;
        c.classList.toggle("active", on);
        c.setAttribute("aria-pressed", on ? "true" : "false");
      });
      if (countEl) countEl.textContent = current
        ? ("조건에 맞는 방법 " + shown + "개 / 전체 " + rows.length + "개")
        : ("전체 " + rows.length + "개 방법");
      if (emptyEl) emptyEl.hidden = shown !== 0;
    }

    chips.forEach(function (c) {
      c.addEventListener("click", function () {
        var f = c.getAttribute("data-gfilter") || "";
        current = (f === "" || current === f) ? "" : f;
        apply();
      });
    });

    if (expandBtn) {
      expandBtn.addEventListener("click", function () {
        var on = board.classList.toggle("expanded");
        expandBtn.setAttribute("aria-expanded", on ? "true" : "false");
        expandBtn.textContent = on ? "접기" : "전체 펼치기";
      });
    }

    function go(row) {
      var id = row.getAttribute("data-id");
      var page = document.body.getAttribute("data-page");
      if (page === "playbooks") {
        var el = document.getElementById("pb-" + id);
        if (!el) return;
        if (el.classList.contains("is-hidden")) {
          var tabAll = document.querySelector('.pb-tab[data-group=""]');
          if (tabAll) tabAll.click();
          var search = document.getElementById("pbSearch");
          if (search && search.value) { search.value = ""; search.dispatchEvent(new Event("input")); }
        }
        var body = $(".pb-body", el);
        if (body) body.open = true;
        try { history.replaceState(null, "", "#pb-" + id); } catch (e) {}
        var far = Math.abs(el.getBoundingClientRect().top) > 3000;
        el.scrollIntoView({ behavior: far ? "instant" : "smooth", block: "start" });
        return;
      }
      window.location.href = "playbooks.html#pb-" + id;
    }

    rows.forEach(function (r) {
      r.addEventListener("click", function (e) {
        // 파이프라인 담기 버튼은 행 이동(플레이북 열기)을 트리거하지 않는다
        if (e.target.closest && e.target.closest(".pipe-toggle, .g-pipe")) return;
        var a = e.target.closest("a");
        if (a) {
          // 같은 페이지(플레이북)에서는 앵커 이동을 막고 부드럽게 스크롤, 다른 페이지는 앵커 기본 이동에 맡긴다
          if (document.body.getAttribute("data-page") === "playbooks") {
            e.preventDefault();
            go(r);
          }
          return;
        }
        go(r);
      });
      r.addEventListener("keydown", function (e) {
        if (e.target.closest && e.target.closest(".pipe-toggle")) return;
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(r); }
      });
    });

    apply();
  }

  /* ── 5b. 홈: 36개 전체 입맛 필터 (처음부터 모두 열림) ── */
  function initHomeChooser() {
    var wrap = document.getElementById("homeChooser");
    if (!wrap) return;
    var cards = $$("[data-home-card]", wrap);
    var chips = $$("[data-hfilter]", wrap);
    var countEl = document.getElementById("homeCount");
    var emptyEl = document.getElementById("homeEmpty");
    var current = "";

    function apply() {
      var shown = 0;
      cards.forEach(function (c) {
        var tags = (c.getAttribute("data-tags") || "").split(/\s+/);
        var ok = !current || tags.indexOf(current) !== -1;
        c.classList.toggle("is-hidden", !ok);
        if (ok) shown++;
      });
      chips.forEach(function (c) {
        var on = (c.getAttribute("data-hfilter") || "") === current;
        c.classList.toggle("active", on);
        c.setAttribute("aria-pressed", on ? "true" : "false");
      });
      if (countEl) countEl.textContent = current
        ? ("조건에 맞는 방법 " + shown + "개 / 전체 " + cards.length + "개")
        : ("전체 " + cards.length + "개 방법");
      if (emptyEl) emptyEl.hidden = shown !== 0;
    }

    chips.forEach(function (c) {
      c.addEventListener("click", function () {
        var f = c.getAttribute("data-hfilter") || "";
        current = (f === "" || current === f) ? "" : f;
        apply();
      });
    });
    apply();
  }
  function fallbackCopy(text, cb) {
    try {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.left = "-9999px";
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      document.body.removeChild(ta);
      cb();
    } catch (e) { cb(); }
  }

  var toastTimer = null;
  function showToast(msg) {
    var t = document.getElementById("copyToast");
    if (!t) return;
    t.textContent = msg || "복사했어요!";
    t.hidden = false;
    requestAnimationFrame(function () {
      requestAnimationFrame(function () { t.classList.add("show"); });
    });
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
      t.classList.remove("show");
      setTimeout(function () { t.hidden = true; }, 260);
    }, 3200);
  }

  function copyText(text, cb) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(cb, function () { fallbackCopy(text, cb); });
    } else {
      fallbackCopy(text, cb);
    }
  }

  function initCopy() {
    $$("[data-copy]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var box = btn.closest(".tpl-box");
        if (!box) return;
        var pre = $(".tpl-pre", box);
        var text = pre ? (pre.innerText || pre.textContent || "") : "";
        copyText(text, function () {
          btn.textContent = "복사됨 ✓";
          btn.classList.add("copied");
          showToast("복사했어요! 원하는 곳에 붙여넣으세요.");
          setTimeout(function () { btn.textContent = "복사"; btn.classList.remove("copied"); }, 1800);
        });
      });
    });

    // 안내서 카드의 ‘AI에게 시킬 말 복사하기’ · 순서대로 따라하기의 복사 버튼 (다시 그려져도 동작하도록 위임)
    document.addEventListener("click", function (e) {
      var btn = e.target.closest ? e.target.closest("[data-ai-copy],[data-wiz-copy]") : null;
      if (!btn) return;
      var box = btn.closest(".pb-ai") || btn.closest(".wz-step") || btn.closest(".wz-step-body");
      var pre = box ? $(".pb-ai-prompt, .wz-prompt", box) : null;
      var text = pre ? (pre.innerText || pre.textContent || "") : "";
      if (!text) {
        // 위자드 프롬프트는 id로도 찾는다
        var id = btn.getAttribute("data-wiz-copy");
        var byId = id ? document.getElementById("wzPrompt-" + id) : null;
        text = byId ? (byId.innerText || byId.textContent || "") : "";
      }
      if (!text) return;
      copyText(text, function () {
        var old = btn.textContent;
        btn.textContent = "복사했어요 ✓";
        btn.classList.add("is-copied");
        showToast("복사했어요! ChatGPT·Claude·피클AI 채팅창에 붙여넣고 보내세요.");
        setTimeout(function () { btn.textContent = old; btn.classList.remove("is-copied"); }, 2400);
      });
    });
  }

  /* ── 7. 실행 체크리스트 진행률 (localStorage 저장) ── */
  var CL_KEY = "sih_checklist_v1";
  function loadCl() {
    try { return JSON.parse(window.localStorage.getItem(CL_KEY) || "{}") || {}; }
    catch (e) { return {}; }
  }
  function saveCl(map) {
    try { window.localStorage.setItem(CL_KEY, JSON.stringify(map)); } catch (e) {}
  }
  function initChecklist() {
    var boxes = $$("input[data-cl]");
    if (!boxes.length) return;
    var map = loadCl();

    function paintArticle(art) {
      var id = art.getAttribute("data-pb");
      var list = $$("input[data-cl]", art);
      var done = list.filter(function (b) { return b.checked; }).length;
      var pct = list.length ? Math.round(done / list.length * 100) : 0;
      var box = $('[data-pj-progress="' + id + '"]', art);
      if (box) {
        var pctEl = $(".pj-pct", box), cntEl = $(".pj-count", box), barEl = $(".pj-bar i", box);
        if (pctEl) pctEl.textContent = pct + "%";
        if (cntEl) cntEl.textContent = done + " / " + list.length + " 완료";
        if (barEl) barEl.style.width = pct + "%";
      }
      var s1 = list.filter(function (b) { return (b.getAttribute("data-cl") || "").indexOf("pb|" + id + "|s1|") === 0; });
      var s1Done = s1.length > 0 && s1.every(function (b) { return b.checked; });
      var nextBtn = $('[data-pj-next="' + id + '"]', art);
      if (nextBtn) {
        nextBtn.classList.toggle("is-done", s1Done);
        nextBtn.textContent = s1Done ? "✓ 가입 끝! 2단계가 열렸어요" : "✓ 가입 끝! 다음 단계 열기";
      }
      return [done, list.length];
    }
    function paintAll() {
      var tot = 0, done = 0;
      $$("#pbList article.playbook").forEach(function (art) {
        var r = paintArticle(art);
        done += r[0]; tot += r[1];
      });
      var pct = tot ? Math.round(done / tot * 100) : 0;
      var gc = $("#pbGlobalCount"), gb = $("#pbGlobalBar"), gp = $("#pbGlobalPct");
      if (gc) gc.textContent = done + " / " + tot + " 항목 완료";
      if (gb) gb.style.width = pct + "%";
      if (gp) gp.textContent = pct + "%";
    }

    boxes.forEach(function (b) { b.checked = !!map[b.getAttribute("data-cl")]; });
    paintAll();

    document.addEventListener("change", function (e) {
      var b = e.target;
      if (!b || !b.matches || !b.matches("input[data-cl]")) return;
      var k = b.getAttribute("data-cl");
      if (b.checked) map[k] = 1; else delete map[k];
      saveCl(map);
      paintAll();
    });

    $$("[data-pj-reset]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var id = btn.getAttribute("data-pj-reset");
        var art = document.getElementById("pb-" + id);
        if (!art) return;
        $$("input[data-cl]", art).forEach(function (b) { b.checked = false; delete map[b.getAttribute("data-cl")]; });
        saveCl(map);
        paintAll();
      });
    });
    $$("[data-pj-next]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var id = btn.getAttribute("data-pj-next");
        var art = document.getElementById("pb-" + id);
        if (!art) return;
        $$('input[data-cl^="pb|' + id + '|s1|"]', art).forEach(function (b) {
          b.checked = true; map[b.getAttribute("data-cl")] = 1;
        });
        saveCl(map);
        paintAll();
        var s2 = $(".pj-s2", art);
        if (s2 && s2.scrollIntoView) {
          try { s2.scrollIntoView({ behavior: "smooth", block: "center" }); } catch (e) { s2.scrollIntoView(); }
        }
        showToast("1단계 가입을 마쳤어요! 이제 2단계를 해 보세요.");
      });
    });
    var greset = $("#pbGlobalReset");
    if (greset) {
      greset.addEventListener("click", function () {
        boxes.forEach(function (b) { b.checked = false; delete map[b.getAttribute("data-cl")]; });
        saveCl(map);
        paintAll();
      });
    }
  }

  /* ── 7b. 순서대로 따라하기 (한 번에 딱 1개 · 4단계 위자드) ── */
  var PIPE_KEY = "sih_pipeline_v1";
  var PIPE_GOAL_DEFAULT = 3000000;

  function pipeBlank() { return { v: 2, goal: PIPE_GOAL_DEFAULT, items: [], celebrate: "" }; }
  function pipeLoad() {
    try {
      var raw = window.localStorage.getItem(PIPE_KEY);
      var s = raw ? JSON.parse(raw) : null;
      if (s && typeof s === "object" && !Array.isArray(s)) {
        if (!Array.isArray(s.items)) s.items = [];
        var items = [];
        s.items.forEach(function (x) {
          var it = pipeSanitizeItem(x);
          if (it && !items.some(function (y) { return y.id === it.id; })) items.push(it);
        });
        return {
          v: 2,
          goal: (typeof s.goal === "number" && isFinite(s.goal) && s.goal >= 0) ? s.goal : PIPE_GOAL_DEFAULT,
          items: items,
          celebrate: typeof s.celebrate === "string" ? s.celebrate : ""
        };
      }
    } catch (e) {}
    return pipeBlank();
  }
  function pipeSave(s) {
    try { window.localStorage.setItem(PIPE_KEY, JSON.stringify(s)); } catch (e) {}
  }
  function pipeHas(s, id) {
    for (var i = 0; i < s.items.length; i++) if (s.items[i].id === id) return true;
    return false;
  }
  function pipeAdd(s, id, track) {
    if (pipeHas(s, id)) return false;
    s.items.push({
      id: id, track: track || "", step: 1, done: [false, false, false, false],
      income: 0, memo: "", addedAt: new Date().toISOString()
    });
    return true;
  }
  function pipeRemove(s, id) {
    var before = s.items.length;
    s.items = s.items.filter(function (x) { return x.id !== id; });
    return s.items.length !== before;
  }
  function pipeEsc(s) {
    return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function pipeSanitizeItem(x) {
    if (!x || typeof x.id !== "string") return null;
    var step = Math.round(Number(x.step));
    if (!isFinite(step) || step < 1) step = 1;
    if (step > 5) step = 5;
    var done = [];
    for (var i = 0; i < 4; i++) {
      var d = Array.isArray(x.done) ? !!x.done[i] : false;
      done.push(d || step > i + 1);
    }
    var income = Math.round(Number(x.income));
    if (!isFinite(income) || income < 0) income = 0;
    return {
      id: x.id, track: typeof x.track === "string" ? x.track : "",
      step: step, done: done, income: income,
      memo: typeof x.memo === "string" ? x.memo.slice(0, 200) : "",
      addedAt: typeof x.addedAt === "string" ? x.addedAt : new Date().toISOString()
    };
  }

  /* 사이트 전역: '+ 담기 / ✓ 담김' 토글 (한 번에 1개 원칙: 이미 하는 방법이 있으면 '다음에 할 것'으로 담김) */
  function initPipelineToggles() {
    var btns = $$("[data-pipe-toggle]");
    if (!btns.length) return;
    var state = pipeLoad();

    function paintToggle(b, on) {
      var short = b.classList.contains("sm");
      b.classList.toggle("is-on", on);
      b.setAttribute("aria-pressed", on ? "true" : "false");
      var ico = $(".pt-ico", b), txt = $(".pt-txt", b);
      if (ico) ico.textContent = on ? "✓" : "+";
      if (txt) txt.textContent = on ? (short ? "담김" : "내 진행판에 담김") : (short ? "담기" : "내 진행판에 담기");
      var title = b.getAttribute("data-title") || "";
      b.setAttribute("aria-label", (on ? "내 진행판에서 빼기: " : "내 진행판에 담기: ") + title);
    }
    function paintAll() {
      state = pipeLoad();
      btns.forEach(function (b) { paintToggle(b, pipeHas(state, b.getAttribute("data-pipe-toggle"))); });
    }
    btns.forEach(function (b) {
      b.addEventListener("click", function (e) {
        e.stopPropagation();
        var id = b.getAttribute("data-pipe-toggle");
        state = pipeLoad();
        if (pipeHas(state, id)) {
          pipeRemove(state, id);
          pipeSave(state);
          paintAll();
          showToast("내 진행판에서 뺐어요.");
          return;
        }
        pipeAdd(state, id, b.getAttribute("data-track") || "");
        pipeSave(state);
        paintAll();
        var act = null;
        for (var i = 0; i < state.items.length; i++) if (state.items[i].step < 5) { act = state.items[i]; break; }
        if (act && act.id === id) showToast("내 진행판에 담았어요! ‘순서대로 따라하기’에서 1단계를 시작하세요.");
        else showToast("‘다음에 할 것’에 담았어요. 지금 하는 1개를 끝내면 열려요.");
      });
      b.addEventListener("keydown", function (e) { e.stopPropagation(); });
    });
    paintAll();
    window.addEventListener("pageshow", paintAll);
    window.addEventListener("storage", function (e) { if (e.key === PIPE_KEY) paintAll(); });
  }

  /* 홈: 한 번에 1개씩 채우는 내 진행판 요약 */
  function initHomeProgress() {
    var box = document.getElementById("homeProgress");
    var dataEl = document.getElementById("homeData");
    if (!box || !dataEl) return;
    var data;
    try { data = JSON.parse(dataEl.textContent); } catch (e) { return; }
    var names = data.names || {}, steps = data.steps || [];

    function render() {
      var s = pipeLoad();
      if (!s.items.length) return;
      var act = null;
      for (var i = 0; i < s.items.length; i++) if (s.items[i].step < 5) { act = s.items[i]; break; }
      var doneItems = s.items.filter(function (x) { return x.step >= 5; });
      if (!act) {
        box.innerHTML = '<p class="hp-empty">🎉 지금까지 <strong>' + doneItems.length + '개</strong> 부업을 끝냈어요! 정말 대단해요.</p>' +
          '<div class="hp-foot-row"><span>다음에 할 부업을 1개 골라 볼까요?</span>' +
          '<a class="btn primary" href="pipeline.html#wizRoot">다음 부업 고르러 가기 →</a></div>' +
          (doneItems.length ? '<ul class="hp-done-list">' + doneItems.map(function (x) {
            return '<li>✓ ' + pipeEsc(names[x.id] || x.id) + '</li>';
          }).join("") + '</ul>' : '');
        return;
      }
      var step = Math.max(1, Math.min(4, act.step));
      var pct = Math.round((step - 1) / 4 * 100);
      var doneHtml = doneItems.length ? '<ul class="hp-done-list">' + doneItems.map(function (x) {
        return '<li>✓ ' + pipeEsc(names[x.id] || x.id) + '</li>';
      }).join("") + '</ul>' : '';
      box.innerHTML =
        '<div class="hp-row"><span class="hp-badge">지금 내가 하는 것</span>' +
        '<strong class="hp-name">' + pipeEsc(names[act.id] || act.id) + '</strong>' +
        '<span class="hp-step">' + step + ' / 4 단계</span></div>' +
        '<div class="hp-bar" role="progressbar" aria-valuemin="0" aria-valuemax="4" aria-valuenow="' + (step - 1) + '" aria-label="진행 정도"><i style="width:' + pct + '%"></i></div>' +
        '<div class="hp-foot-row"><span>다음에 할 일: <b>' + pipeEsc(steps[step - 1] || ("단계 " + step)) + '</b></span>' +
        '<a class="btn primary" href="pipeline.html#wizRoot">이어하기 →</a></div>' + doneHtml;
    }
    render();
    window.addEventListener("pageshow", render);
    window.addEventListener("storage", function (e) { if (e.key === PIPE_KEY) render(); });
    document.addEventListener("visibilitychange", function () { if (!document.hidden) render(); });
  }

  /* 순서대로 따라하기 페이지 (pipeline.html) */
  function initWizard() {
    var app = document.getElementById("wizApp");
    if (!app) return;
    var dataEl = document.getElementById("wizData");
    if (!dataEl) return;
    var data;
    try { data = JSON.parse(dataEl.textContent); } catch (e) { return; }
    var PB = data.playbooks || {}, ORDER = data.order || [], STARTERS = data.easyStart || [];
    var main = document.getElementById("wizMain");
    var summaryEl = document.getElementById("wizSummary");
    var statusEl = document.getElementById("wizStatus");
    var state = pipeLoad();
    var picking = false;
    var chooserFilter = "";

    function setStatus(msg, warn) {
      if (!statusEl) return;
      if (!msg) { statusEl.classList.remove("show", "warn"); statusEl.textContent = ""; return; }
      statusEl.textContent = msg;
      statusEl.classList.add("show");
      statusEl.classList.toggle("warn", !!warn);
    }
    function pb(id) { return PB[id] || null; }
    function activeItem() {
      for (var i = 0; i < state.items.length; i++) if (state.items[i].step < 5) return state.items[i];
      return null;
    }
    function completedItems() { return state.items.filter(function (x) { return x.step >= 5; }); }
    function findItem(id) {
      for (var i = 0; i < state.items.length; i++) if (state.items[i].id === id) return state.items[i];
      return null;
    }

    function startItem(id) {
      if (!PB[id]) return;
      picking = false;
      chooserFilter = "";
      state = pipeLoad();
      var existed = pipeHas(state, id);
      if (!existed) pipeAdd(state, id, "");
      state.celebrate = "";
      pipeSave(state);
      render();
      var el = document.getElementById("wizRoot");
      if (el && el.scrollIntoView) {
        try { el.scrollIntoView({ behavior: "smooth", block: "start" }); } catch (e) { el.scrollIntoView(); }
      }
      var it = findItem(id);
      if (it && it.step < 5) {
        var act = activeItem();
        if (act && act.id !== id) showToast("‘다음에 할 것’에 담았어요. 지금 하는 1개를 끝내면 이어서 열려요.");
        else showToast("좋아요! 1단계부터 시작해요.");
      }
    }

    function pickGrid() {
      return '<div class="wz-chooser-grid">' + ORDER.map(function (id) {
        var p = PB[id];
        if (!p) return "";
        return '<button type="button" class="wz-pick" data-wiz-start="' + id + '">' + pipeEsc(p.name) +
          '<small>' + pipeEsc(p.diff) + ' · ' + pipeEsc(p.earn) + '</small></button>';
      }).join("") + '</div>';
    }

    function chooserCounts() {
      var c = {};
      ORDER.forEach(function (id) {
        var p = PB[id];
        if (!p) return;
        (p.tags || []).forEach(function (t) { c[t] = (c[t] || 0) + 1; });
      });
      return c;
    }

    function chooserChipsHtml(counts) {
      var defs = data.homeFilters || [{ key: "", label: "전체" }];
      return defs.map(function (f) {
        var n = f.key === "" ? ORDER.length : (counts[f.key] || 0);
        var on = (chooserFilter || "") === f.key;
        return '<button type="button" class="hchip' + (on ? ' active' : '') + '" data-wz-filter="' + f.key + '" aria-pressed="' + (on ? 'true' : 'false') + '">' +
          pipeEsc(f.label) + ' <em>' + n + '</em></button>';
      }).join("");
    }

    function chooserCardsHtml() {
      return ORDER.map(function (id) {
        var p = PB[id];
        if (!p) return "";
        var tags = p.tags || [];
        var badges = "";
        if (p.popular) badges += '<span class="hm-badge pop">인기</span>';
        if (tags.indexOf("beginner") !== -1) badges += '<span class="hm-badge beg">초보 추천</span>';
        var hit = !chooserFilter || tags.indexOf(chooserFilter) !== -1;
        return '<button type="button" class="wz-pick cat-' + pipeEsc(p.group) + (p.popular ? ' is-pop' : '') + (hit ? '' : ' is-hidden') + '" data-wiz-start="' + id + '" data-tags="' + pipeEsc(tags.join(" ")) + '">' +
          '<span class="wzp-top"><span class="wzp-no">' + ("0" + p.no).slice(-2) + '</span><span class="hm-badges">' + badges + '</span></span>' +
          '<strong class="wzp-name">' + pipeEsc(p.name) + '</strong>' +
          '<small class="wzp-desc">' + pipeEsc(p.line || p.desc) + '</small>' +
          '<small class="wzp-meta">' + pipeEsc(p.diff) + ' · ' + pipeEsc(p.earn) + '</small>' +
          '</button>';
      }).join("");
    }

    function chooserCountText() {
      var shown = 0;
      var cards = main ? main.querySelectorAll(".wz-pick") : [];
      for (var i = 0; i < cards.length; i++) if (!cards[i].classList.contains("is-hidden")) shown++;
      return chooserFilter
        ? ("조건에 맞는 방법 " + shown + "개 / 전체 " + ORDER.length + "개")
        : ("전체 " + ORDER.length + "개 방법");
    }

    function applyChooserFilter() {
      if (!main) return;
      var cards = main.querySelectorAll(".wz-pick");
      for (var i = 0; i < cards.length; i++) {
        var tags = (cards[i].getAttribute("data-tags") || "").split(/\s+/);
        cards[i].classList.toggle("is-hidden", !!chooserFilter && tags.indexOf(chooserFilter) === -1);
      }
      var chips = main.querySelectorAll("[data-wz-filter]");
      for (var j = 0; j < chips.length; j++) {
        var on = (chips[j].getAttribute("data-wz-filter") || "") === (chooserFilter || "");
        chips[j].classList.toggle("active", on);
        chips[j].setAttribute("aria-pressed", on ? "true" : "false");
      }
      var cnt = document.getElementById("wzChooserCount");
      if (cnt) cnt.textContent = chooserCountText();
    }

    function renderChooser() {
      var counts = chooserCounts();
      var hasItems = state.items.length > 0;
      var act = activeItem();
      var note = hasItems
        ? '<p class="wz-chooser-note">새 방법을 누르면 ‘다음에 할 것’에 담겨요. 지금 하는 ' + (act && PB[act.id] ? '‘' + pipeEsc(PB[act.id].name) + '’' : '부업') + '을 끝내면 이어서 열려요.</p>'
        : '';
      main.innerHTML = '<div class="wizard"><div class="wz-chooser" id="wzChooser">' +
        '<div class="wz-chooser-head"><span class="pill group-pill">36개 전체 열림</span><span class="pill ghost">처음부터 다 보여요</span></div>' +
        '<h3>마음에 드는 방법 1개를 고르세요</h3>' +
        '<p>처음부터 <strong>36개 전체</strong>가 열려 있어요. 위의 버튼(초보 추천·0원 시작·글쓰기·그림·디자인·AI 자동·영상·전자책·자료)으로 입맛대로 골라 보고, 마음에 드는 <strong>1개만</strong> 누르면 바로 1단계가 열려요. 모든 기록은 이 기기에만 저장돼요.</p>' +
        note +
        '<div class="hchooser-chips" role="group" aria-label="입맛 필터">' + chooserChipsHtml(counts) + '</div>' +
        '<div class="glance-meta"><span id="wzChooserCount" aria-live="polite">' + chooserCountText() + '</span></div>' +
        '<div class="wz-chooser-grid" id="wzChooserGrid">' + chooserCardsHtml() + '</div>' +
        (hasItems ? '<p class="wz-back-link"><button type="button" data-wiz-cancel-pick="1">← 지금 하던 방법 화면으로 돌아가기</button></p>' : '') +
        '</div></div>';
      applyChooserFilter();
    }

    function guide(list) {
      return '<ol class="wz-guide">' + list.map(function (x) { return '<li>' + x + '</li>'; }).join("") + '</ol>';
    }

    function stepHtml(it, k, p, st, bodyHtml, title) {
      var stateTxt = st === "done" ? "✓ 끝났어요" : st === "now" ? "지금 할 것" : "🔒 앞 단계를 끝내면 열려요";
      var no = st === "done" ? "✓" : String(k);
      return '<section class="wz-step ' + st + '" data-wz-step="' + k + '"' + (st === "now" ? ' aria-current="step"' : '') + '>' +
        '<div class="wz-step-head"><span class="wz-no" aria-hidden="true">' + no + '</span>' +
        '<h3 class="wz-step-title">' + k + '단계 · ' + title + '</h3>' +
        '<span class="wz-state">' + stateTxt + '</span></div>' + bodyHtml + '</section>';
    }

    function checkBtn(it, k, label, doneLabel) {
      var st = (it.done[k - 1] || it.step > k) ? "done" : "now";
      return '<button type="button" class="btn wz-check' + (st === "done" ? " is-done" : "") + '" data-wz-done="' + k +
        '" data-wz-id="' + it.id + '">' + (st === "done" ? doneLabel : label) + '</button>';
    }

    function stepState(it, k) {
      if (it.done[k - 1] || it.step > k) return "done";
      if (it.step === k) return "now";
      return "locked";
    }

    function waitingHtml(p) {
      var rows = [];
      state.items.forEach(function (x) {
        if (x.id !== p.id && x.step < 5 && PB[x.id]) {
          rows.push({ id: x.id, queued: true });
        }
      });
      (p.next || []).forEach(function (id) {
        if (id !== p.id && !pipeHas(state, id) && !rows.some(function (r) { return r.id === id; }) && PB[id]) {
          rows.push({ id: id, queued: false });
        }
      });
      ORDER.forEach(function (id) {
        if (rows.length < 3 && id !== p.id && !pipeHas(state, id) && !rows.some(function (r) { return r.id === id; }) && PB[id]) {
          rows.push({ id: id, queued: false });
        }
      });
      return '<div class="wz-wait"><h3>🔒 다음에 할 것</h3>' +
        '<p>한 번에 1개만 해요. 지금 하는 ‘' + pipeEsc(p.name) + '’을 끝내면 아래 방법이 열려요.</p>' +
        '<ul class="wz-wait-list">' + rows.slice(0, 3).map(function (r) {
          var q = PB[r.id];
          return '<li class="wz-wait-item"><div class="ww-txt"><strong>' + pipeEsc(q.name) + '</strong>' +
            '<small>' + (r.queued ? '이미 담아 둔 방법 · ' : '') + pipeEsc(q.diff) + ' · ' + pipeEsc(q.earn) + '</small></div>' +
            '<span class="wz-lock" aria-label="잠김">🔒 지금 하는 방법을 끝내면 열려요</span></li>';
        }).join("") + '</ul></div>';
    }

    function renderWizard(it) {
      var p = pb(it.id);
      if (!p) return;
      var s1 = stepState(it, 1), s2 = stepState(it, 2), s3 = stepState(it, 3), s4 = stepState(it, 4);

      var body1 =
        guide([
          '아래 <b>초록색 큰 버튼</b>을 누르면 <b>공식 가입 페이지</b>가 새 창으로 열립니다.',
          pipeEsc(p.signupLine),
          '새 창에서 가입을 마쳤으면 이 화면으로 돌아오세요. 그다음 아래 <b>[가입 끝! 다음 단계 열기]</b> 버튼을 누르면 2단계가 열려요.'
        ]) +
        '<a class="btn primary wz-btn" href="' + pipeEsc(p.signupUrl) + '" target="_blank" rel="noopener noreferrer" data-wz-signup="' + it.id + '">공식 가입·시작 페이지 열기 ↗</a>' +
        '<p class="wz-site-line">가입할 곳: <b>' + pipeEsc(p.signupSite) + '</b> · 새 창으로 열려요</p>' +
        '<div class="wz-signup-help"><b>새 창에서 가입 끝내셨나요?</b><p>이 화면으로 돌아와서 아래 <b>[가입 끝! 다음 단계 열기]</b> 버튼을 누르세요. 다음 단계가 열려요.</p></div>' +
        checkBtn(it, 1, "✓ 가입 끝! 다음 단계 열기", "✓ 가입 끝! 다음 단계 열렸어요");

      var body2 =
        guide([
          '아래 <b>‘📋 AI에게 시킬 말 복사하기’</b> 버튼을 한 번 누르세요. (한 번에 통째로 복사돼요.)',
          '<b>‘ChatGPT 열기’</b> 또는 <b>‘Claude 열기’</b>를 누르고, 평소에 쓰던 방법으로 로그인하세요.',
          '채팅 입력칸을 길게 눌러 <b>‘붙여넣기’</b>를 누르고, 종이비행기(보내기)를 누르세요.',
          'AI가 만든 글·그림을 복사해 두고, 맨 아래 <b>‘AI로 다 만들었어요’</b> 버튼을 누르세요.'
        ]) +
        '<pre class="wz-prompt" id="wzPrompt-' + it.id + '"><code>' + pipeEsc(p.prompt) + '</code></pre>' +
        '<button type="button" class="btn primary wz-copy" data-wiz-copy="' + it.id + '">📋 AI에게 시킬 말 복사하기</button>' +
        '<div class="wz-ai-row">' +
          '<a class="btn ghost" href="https://chatgpt.com/" target="_blank" rel="noopener noreferrer">ChatGPT 열기 ↗</a>' +
          '<a class="btn ghost" href="https://claude.ai/new" target="_blank" rel="noopener noreferrer">Claude 열기 ↗</a>' +
        '</div>' +
        '<p class="wz-ai-tip">💡 <b>피클AI에 시키고 싶다면?</b> 위 버튼으로 복사한 말을 피클AI 채팅창에 그대로 붙여넣고 보내면 돼요.</p>' +
        checkBtn(it, 2, "✓ AI로 다 만들었어요", "✓ AI로 다 만들었어요 (끝났어요)");

      var body3 =
        guide([
          '아래 <b>초록색 큰 버튼</b>을 눌러 올리는 화면을 여세요.',
          pipeEsc(p.uploadLine),
          'AI가 만든 내용을 붙여넣고, 화면에서 <b>‘등록·발행·업로드·Publish’</b> 중에 있는 버튼을 누르세요.',
          '올라간 것이 눈에 보이면, 맨 아래 <b>‘올렸어요’</b> 버튼을 누르세요.'
        ]) +
        '<a class="btn primary wz-btn" href="' + pipeEsc(p.uploadUrl) + '" target="_blank" rel="noopener noreferrer">업로드/글쓰기 페이지 바로가기 ↗</a>' +
        '<p class="wz-site-line">올릴 곳: <b>' + pipeEsc(p.uploadSite) + '</b></p>' +
        checkBtn(it, 3, "✓ 올렸어요", "✓ 올렸어요 (끝났어요)");

      var body4 =
        guide([
          '사이트 위쪽에서 <b>내 이름(또는 동그란 프로필 그림)</b>을 누르세요.',
          '‘<b>정산·계좌·돈 받기·지급 정보</b>’ 중에 있는 메뉴를 찾아 누르세요.',
          pipeEsc(p.payoutLine),
          '본인 이름과 같은 통장을 적고 <b>저장</b>을 누르면 끝! 해외 사이트라면 ‘세금 서류(외국 수익용)’도 한 번 적어요.'
        ]) +
        '<a class="btn ghost wz-btn" href="guides.html#g-account-setup">통장 연결하는 방법 쉽게 보기 →</a>' +
        checkBtn(it, 4, "✓ 완료! 다음 부업 열기 🎉", "✓ 완료! 다음 부업 열기 🎉");

      var stepsHtml =
        stepHtml(it, 1, p, s1, '<div class="wz-step-body">' + body1 + '</div>', "사이트 가입하기") +
        stepHtml(it, 2, p, s2, '<div class="wz-step-body">' + body2 + '</div>', "AI로 세팅하기") +
        stepHtml(it, 3, p, s3, '<div class="wz-step-body">' + body3 + '</div>', "완성한 것 올리기") +
        stepHtml(it, 4, p, s4, '<div class="wz-step-body">' + body4 + '</div>', "돈 받을 통장 연결하기");

      var doneCount = it.done.filter(Boolean).length;
      var pctDone = Math.round(doneCount / 4 * 100);
      var progLabels = ["가입", "AI 세팅", "올리기", "통장 연결"];
      var progSteps = progLabels.map(function (lb, idx) {
        var k = idx + 1;
        var cls = (it.done[idx] || it.step > k) ? "done" : (it.step === k ? "now" : "locked");
        return '<li class="wz-ps ' + cls + '"><span>' + (cls === "done" ? "✓" : k) + '</span><small>' + lb + '</small></li>';
      }).join("");
      var progressHtml =
        '<div class="wz-progress" data-wz-progress role="progressbar" aria-valuemin="0" aria-valuemax="4" aria-valuenow="' + doneCount + '" aria-label="진행률">' +
          '<div class="wz-progress-top"><b>진행률 ' + pctDone + '%</b><span>' + doneCount + ' / 4 단계 끝냈어요</span></div>' +
          '<div class="wz-progress-bar" aria-hidden="true"><i style="width:' + pctDone + '%"></i></div>' +
          '<ol class="wz-progress-steps">' + progSteps + '</ol>' +
        '</div>';

      main.innerHTML = '<div class="wizard">' +
        '<article class="wz-card cat-' + pipeEsc(p.group) + '">' +
          '<header class="wz-head">' +
            '<div class="wz-head-top"><span class="pill group-pill">지금 하는 부업</span>' +
            '<span class="pill ghost">' + p.no + '번째 방법</span></div>' +
            '<h2>' + pipeEsc(p.name) + '</h2>' +
            '<p class="wz-desc">' + pipeEsc(p.desc) + '</p>' +
            '<div class="wz-facts">' +
              '<div class="wz-fact"><i>한 달 예상 돈</i><b>' + pipeEsc(p.earn) + '</b></div>' +
              '<div class="wz-fact"><i>첫 돈까지</i><b>' + pipeEsc(p.first) + '</b></div>' +
              '<div class="wz-fact"><i>처음 드는 돈</i><b>' + pipeEsc(p.capital) + '</b></div>' +
            '</div>' +
            progressHtml +
          '</header>' +
          '<div class="wz-steps">' + stepsHtml + '</div>' +
        '</article>' +
        waitingHtml(p) +
        '<div class="wz-switch">' +
          '<p class="wz-switch-note">새 방법을 고르면 ‘다음에 할 것’에 담겨요. 지금 하는 1개를 끝내면 이어서 열려요. 아래 버튼을 누르면 36개 전체를 필터 칩과 함께 다시 열어요.</p>' +
          '<button type="button" class="btn ghost" data-wiz-choose="1">다른 방법으로 바꾸고 싶어요? 36개 전체 보기 →</button>' +
          '<p class="wz-back-link"><button type="button" data-wiz-quit="1">지금 하는 부업 그만두기 (이 방법의 체크 내용 지우기)</button></p>' +
        '</div>' +
      '</div>';
    }

    function renderCelebrate(donePb) {
      var doneN = completedItems().length;
      var nextId = null;
      for (var i = 0; i < state.items.length; i++) {
        if (state.items[i].step < 5) { nextId = state.items[i].id; break; }
      }
      if (!nextId) {
        var cands = (donePb.next || []).filter(function (id) { return PB[id] && !pipeHas(state, id); });
        if (!cands.length) cands = ORDER.filter(function (id) { return !pipeHas(state, id); });
        nextId = cands[0] || null;
      }
      var np = nextId ? PB[nextId] : null;
      main.innerHTML = '<div class="wz-celebrate" role="status">' +
        '<span class="pill" style="background:#19c38a;color:#04231a">🎉 완성!</span>' +
        '<h3>' + doneN + '번 부업 완성! 이제 ' + (doneN + 1) + '번 부업을 채울까요?</h3>' +
        '<p>‘' + pipeEsc(donePb.name) + '’ 4단계를 모두 끝냈어요. 정말 잘했어요!<br>다음 방법도 같은 방법으로 하나씩 하면 돼요.</p>' +
        (np ? '<div class="wz-next-rec"><div class="wn-txt">' +
          '<strong>' + (doneN + 1) + '번 추천 · ' + pipeEsc(np.name) + '</strong>' +
          '<small>' + pipeEsc(np.diff) + ' · ' + pipeEsc(np.earn) + ' · 첫 돈까지 ' + pipeEsc(np.first) + '</small></div>' +
          '<button type="button" class="btn primary" data-wiz-start="' + np.id + '">' + (doneN + 1) + '번 부업 시작하기 →</button></div>' : '') +
        '<div class="wz-celebrate-alt">' +
          '<button type="button" class="btn primary" data-wiz-choose="1">36개 중에서 직접 고르기 →</button>' +
          '<button type="button" class="btn ghost" data-wiz-reopen="' + donePb.id + '">완성한 부업 다시 보기</button>' +
          '<button type="button" class="btn ghost" data-wiz-reset="1">처음부터 다시 하기</button>' +
        '</div>' +
      '</div>';
    }

    function renderAllDone() {
      var doneItems = completedItems();
      main.innerHTML = '<div class="wz-celebrate" role="status">' +
        '<span class="pill" style="background:#19c38a;color:#04231a">🎉 전부 완성!</span>' +
        '<h3>고른 부업을 모두 끝냈어요!</h3>' +
        '<p>' + doneItems.length + '개 부업을 끝냈어요. 다음 부업을 1개 더 골라 볼까요?</p>' +
        '<ul class="hp-done-list" style="margin-bottom:14px">' + doneItems.map(function (x) {
          return '<li>✓ ' + pipeEsc(PB[x.id] ? PB[x.id].name : x.id) + '</li>';
        }).join("") + '</ul>' +
        '<div class="wz-celebrate-alt"><button type="button" class="btn primary" data-wiz-choose="1">새 부업 고르기 →</button>' +
        '<button type="button" class="btn ghost" data-wiz-reset="1">처음부터 다시 하기</button></div>' +
      '</div>';
    }

    function render() {
      state = pipeLoad();
      var total = state.items.length, doneN = completedItems().length;
      if (summaryEl) {
        if (total) {
          var act = activeItem();
          summaryEl.classList.add("show");
          summaryEl.innerHTML = '<span>고른 방법 <b>' + total + '개</b></span><span>·</span><span>끝낸 방법 <b>' + doneN + '개</b></span>' +
            '<span>·</span><span>지금 하는 방법 <b>' + (act ? 1 : 0) + '개</b></span>';
        } else {
          summaryEl.classList.remove("show");
          summaryEl.innerHTML = "";
        }
      }
      if (!total) { renderChooser(); return; }
      if (picking) { renderChooser(); return; }
      if (state.celebrate && PB[state.celebrate]) { renderCelebrate(PB[state.celebrate]); return; }
      var act2 = activeItem();
      if (!act2) { renderAllDone(); return; }
      renderWizard(act2);
    }

    function handleQuery() {
      var q = null;
      try { q = new URLSearchParams(window.location.search); } catch (e) {}
      if (!q) return;
      var sid = q.get("start") || q.get("pb") || "";
      if (!sid || !PB[sid]) return;
      state = pipeLoad();
      if (!pipeHas(state, sid)) pipeAdd(state, sid, "");
      state.celebrate = "";
      pipeSave(state);
      try {
        var url = window.location.pathname;
        if (window.location.search) url += window.location.search.replace(/([?&])(start|pb)=[^&]*/g, "$1").replace(/[?&]$/, "");
        history.replaceState(null, "", url + "#wizRoot");
      } catch (e) {}
      render();
      setTimeout(function () { showToast("이 방법을 1단계부터 시작해요!"); }, 350);
    }

    app.addEventListener("click", function (e) {
      var t = e.target.closest ? e.target.closest("[data-wiz-start],[data-wz-done],[data-wiz-copy],[data-wiz-reopen],[data-wiz-quit],[data-wiz-reset],[data-wiz-choose],[data-wz-filter],[data-wiz-cancel-pick]") : null;
      if (!t) return;

      if (t.hasAttribute("data-wz-filter")) {
        var fkey = t.getAttribute("data-wz-filter") || "";
        chooserFilter = (fkey === "" || chooserFilter === fkey) ? "" : fkey;
        applyChooserFilter();
        return;
      }
      if (t.hasAttribute("data-wiz-cancel-pick")) {
        picking = false;
        chooserFilter = "";
        render();
        return;
      }
      if (t.hasAttribute("data-wiz-start")) {
        startItem(t.getAttribute("data-wiz-start"));
        return;
      }
      if (t.hasAttribute("data-wiz-choose")) {
        state = pipeLoad(); state.celebrate = ""; pipeSave(state);
        picking = true;
        chooserFilter = "";
        render();
        try {
          var wr = document.getElementById("wizRoot");
          if (wr && wr.scrollIntoView) wr.scrollIntoView({ behavior: "smooth", block: "start" });
        } catch (err) {}
        return;
      }
      if (t.hasAttribute("data-wz-done")) {
        var k = Number(t.getAttribute("data-wz-done")) || 1;
        var id = t.getAttribute("data-wz-id");
        state = pipeLoad();
        var it = findItem(id);
        if (!it) return;
        if (k >= 1 && k <= 4) {
          it.done[k - 1] = true;
          if (k === 4) {
            it.step = 5;
            state.celebrate = it.id;
          } else if (it.step <= k) {
            it.step = k + 1;
          }
        }
        pipeSave(state);
        render();
        var cel = $(".wz-celebrate");
        if (cel && cel.scrollIntoView) {
          try { cel.scrollIntoView({ behavior: "smooth", block: "center" }); } catch (err) {}
        } else {
          var now = $(".wz-step.now");
          if (now && now.scrollIntoView) {
            try { now.scrollIntoView({ behavior: "smooth", block: "center" }); } catch (err2) {}
          }
          showToast(k === 3 ? "좋아요! 마지막 단계예요. 통장을 연결해 봐요." : "잘했어요! 다음 단계가 열렸어요.");
        }
        return;
      }
      if (t.hasAttribute("data-wiz-reopen")) {
        state = pipeLoad();
        state.celebrate = "";
        pipeSave(state);
        render();
        return;
      }
      if (t.hasAttribute("data-wiz-quit")) {
        var cur = activeItem();
        if (!cur) return;
        var ok = true;
        try { ok = window.confirm("지금 하는 부업을 그만둘까요? 이 방법의 체크 내용이 지워져요."); } catch (err) { ok = true; }
        if (!ok) return;
        state = pipeLoad();
        pipeRemove(state, cur.id);
        state.celebrate = "";
        pipeSave(state);
        render();
        showToast("이 부업을 내 진행판에서 뺐어요.");
        return;
      }
      if (t.hasAttribute("data-wiz-reset")) {
        var ok2 = true;
        try { ok2 = window.confirm("처음부터 다시 할까요? 이 기기에 저장된 진행 내용이 모두 지워져요."); } catch (err) { ok2 = true; }
        if (!ok2) return;
        state = pipeBlank();
        pipeSave(state);
        render();
        showToast("처음부터 다시 시작할 수 있어요.");
        return;
      }
    });

    var exportBtn = document.getElementById("wizExport");
    if (exportBtn) exportBtn.addEventListener("click", function () {
      state = pipeLoad();
      var out = { app: "sih-wizard", version: 2, exportedAt: new Date().toISOString(), items: state.items };
      var blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
      var url = URL.createObjectURL(blob);
      var d = new Date();
      var name = "nae-bangbeop-kirok-" + d.getFullYear() + ("0" + (d.getMonth() + 1)).slice(-2) + ("0" + d.getDate()).slice(-2) + ".json";
      var a = document.createElement("a");
      a.href = url; a.download = name;
      document.body.appendChild(a); a.click(); document.body.removeChild(a);
      setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
      setStatus("내 기록을 " + name + " 파일로 내보냈어요.");
    });

    var importEl = document.getElementById("wizImport");
    if (importEl) importEl.addEventListener("change", function () {
      var f = importEl.files && importEl.files[0];
      if (!f) return;
      var reader = new FileReader();
      reader.onload = function () {
        try {
          var obj = JSON.parse(String(reader.result || ""));
          var arr = Array.isArray(obj) ? obj : (obj && Array.isArray(obj.items) ? obj.items : null);
          if (!arr) throw new Error("items 없음");
          var items = [];
          arr.forEach(function (x) {
            var s = pipeSanitizeItem(x);
            if (s && PB[s.id] && !items.some(function (y) { return y.id === s.id; })) items.push(s);
          });
          if (!items.length) throw new Error("불러올 기록 없음");
          state = pipeBlank();
          state.items = items;
          state.celebrate = "";
          pipeSave(state);
          render();
          setStatus("기록 " + items.length + "개를 불러왔어요.");
        } catch (err) {
          setStatus("불러오지 못했어요. 내보낸 기록 파일인지 확인해 주세요.", true);
        }
        importEl.value = "";
      };
      reader.readAsText(f);
    });

    var resetBtn = document.getElementById("wizReset");
    if (resetBtn) resetBtn.addEventListener("click", function () {
      state = pipeLoad();
      if (!state.items.length) { setStatus("지우고 다시 시작할 기록이 없어요."); return; }
      var ok = true;
      try { ok = window.confirm("처음부터 다시 할까요? 이 기기에 저장된 진행 내용이 모두 지워져요."); } catch (e) { ok = true; }
      if (!ok) return;
      state = pipeBlank();
      pipeSave(state);
      render();
      setStatus("모든 기록을 지웠어요. 1개부터 다시 골라 주세요.");
    });

    window.addEventListener("pageshow", function (e) { if (!e.persisted) return; render(); });
    window.addEventListener("storage", function (e) { if (e.key === PIPE_KEY) render(); });
    document.addEventListener("visibilitychange", function () { if (!document.hidden) render(); });

    render();
    handleQuery();
  }

  /* ── 8. 맨 위로 플로팅 버튼 ── */
  function initToTop() {
    var btn = $("#toTop");
    if (!btn) return;
    function sync() {
      var y = window.scrollY || window.pageYOffset || 0;
      btn.classList.toggle("show", y > 520);
    }
    window.addEventListener("scroll", sync, { passive: true });
    btn.addEventListener("click", function () {
      try { window.scrollTo({ top: 0, behavior: "smooth" }); }
      catch (e) { window.scrollTo(0, 0); }
      var main = document.getElementById("main");
      if (main) { main.setAttribute("tabindex", "-1"); main.focus({ preventScroll: true }); }
    });
    sync();
  }

  /* ── 9. 테이블 가로 스크롤 힌트 ── */
  function initTableHints() {
    var wraps = $$(".table-wrap");
    if (!wraps.length) return;
    function mark(w) {
      var ok = w.scrollWidth - w.clientWidth > 6;
      w.classList.toggle("is-scrollable", ok);
      var next = w.nextElementSibling;
      if (ok && !(next && next.classList && next.classList.contains("table-scroll-hint"))) {
        var hint = document.createElement("p");
        hint.className = "table-scroll-hint show";
        hint.textContent = "← 좌우로 밀어서 표 전체 보기 →";
        w.parentNode.insertBefore(hint, w.nextSibling);
      }
    }
    function markAll() { wraps.forEach(function (w) { if (w.offsetParent !== null) mark(w); }); }
    document.addEventListener("toggle", function (e) {
      if (e.target && e.target.tagName === "DETAILS") setTimeout(markAll, 30);
    }, true);
    var t = null;
    window.addEventListener("resize", function () {
      clearTimeout(t);
      t = setTimeout(function () {
        wraps.forEach(function (w) { w.classList.remove("is-scrollable"); var n = w.nextElementSibling; if (n && n.classList && n.classList.contains("table-scroll-hint")) n.parentNode.removeChild(n); });
        markAll();
      }, 180);
    });
    markAll();
    setTimeout(markAll, 300);
  }

  /* ── 10. 비침해적 이탈 방지 안내 토스트 (광고 아님 · 세션당 1회) ── */
  function initExitToast() {
    var el = document.getElementById("exitToast");
    if (!el) return;
    var page = (document.body && document.body.getAttribute("data-page")) || "";
    var allowed = { index: 1, playbooks: 1, pipeline: 1, affiliates: 1, calculator: 1, guides: 1 };
    if (!allowed[page]) return;

    var SESSION_KEY = "sih_exit_toast_v1";
    var MUTE_KEY = "sih_exit_toast_muted_v1";
    var shown = false;

    try { if (window.localStorage && localStorage.getItem(MUTE_KEY) === "1") return; } catch (e) {}

    function alreadySeen() {
      try { return !!(window.sessionStorage && sessionStorage.getItem(SESSION_KEY) === "1"); }
      catch (e) { return shown; }
    }
    function markSeen() {
      try { if (window.sessionStorage) sessionStorage.setItem(SESSION_KEY, "1"); } catch (e) {}
    }

    var go = document.getElementById("exitToastGo");
    if (go && page === "pipeline") {
      go.setAttribute("href", "#wizRoot");
      go.textContent = "1개 골라 시작하기 →";
    }

    function hide() {
      if (el.hidden) return;
      el.classList.remove("show");
      document.body.classList.remove("exit-toast-on");
      setTimeout(function () { el.hidden = true; }, 240);
    }
    function show() {
      if (shown || alreadySeen()) return;
      shown = true;
      markSeen();
      el.hidden = false;
      document.body.classList.add("exit-toast-on");
      requestAnimationFrame(function () {
        requestAnimationFrame(function () { el.classList.add("show"); });
      });
    }

    var closeBtn = document.getElementById("exitToastClose");
    if (closeBtn) closeBtn.addEventListener("click", hide);
    var muteBtn = document.getElementById("exitToastMute");
    if (muteBtn) muteBtn.addEventListener("click", function () {
      try { if (window.localStorage) localStorage.setItem(MUTE_KEY, "1"); } catch (e) {}
      hide();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && !el.hidden) hide();
    });

    // 1) 스크롤 65% 이상 읽었을 때
    var ticking = false;
    function onScroll() {
      if (shown) return;
      ticking = false;
      var doc = document.documentElement;
      var scrollable = doc.scrollHeight - window.innerHeight;
      if (scrollable < 240) return;
      var ratio = (window.scrollY || window.pageYOffset || 0) / scrollable;
      if (ratio >= 0.65) show();
    }
    window.addEventListener("scroll", function () {
      if (!ticking) { ticking = true; requestAnimationFrame(onScroll); }
    }, { passive: true });

    // 2) 데스크톱 상단 이탈 의도 (마우스가 뷰포트 밖으로 나갈 때)
    document.addEventListener("mouseout", function (e) {
      if (e.relatedTarget || e.toElement) return;
      if (typeof e.clientY === "number" && e.clientY <= 0) show();
    });

    onScroll();
  }

  document.addEventListener("DOMContentLoaded", function () {
    initNav();
    initPlaybooks();
    initAffiliates();
    initTabs();
    initTrafficCalc();
    initRecurringCalc();
    initGlance();
    initHomeChooser();
    initCopy();
    initChecklist();
    initPipelineToggles();
    initWizard();
    initHomeProgress();
    initToTop();
    initTableHints();
    initExitToast();
  });
})();
