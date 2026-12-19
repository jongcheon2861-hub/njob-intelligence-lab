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
      if (net >= goal) note.textContent = "목표 " + fmtWon(goal) + " 달성 (" + pct.toFixed(0) + "%)";
      else {
        var needMore = goal - net;
        note.textContent = "목표 " + fmtWon(goal) + "까지 " + fmtWon(needMore) + " 부족 (" + pct.toFixed(1) + "% 달성)";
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
      needDetailEl.textContent = "객단가·수수료율·클릭률·전환율을 확인하세요";
    }

    // 구성 막대
    var maxV = Math.max(gross, Math.abs(net), 1);
    var rows = [
      ["세전 수수료", gross, ""],
      ["출금·환전", gross - afterWithdraw, "dim"],
      ["플랫폼 비용", cost, "dim"],
      ["세금", taxAmt, "dim"],
      ["실수령액", Math.max(net, 0), ""]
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
    $("#outRNote").textContent = "월 신규 " + newCust + "명 · 구독료 " + fmtWon(price) + " · 커미션 " + comm + "% · 이탈 " + churn + "%/월" + (limit ? " · " + limit + "개월 한도" : " · 평생");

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
      $("#outRSteadyNet").textContent = "이탈 0% 기준";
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
        ? ("필터 결과 " + shown + "개 / 전체 " + rows.length + "개")
        : ("전체 " + rows.length + "개 모델");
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

  /* ── 6. 복붙 템플릿 복사 버튼 ── */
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
    } catch (e) {}
  }

  function initCopy() {
    $$("[data-copy]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var box = btn.closest(".tpl-box");
        if (!box) return;
        var pre = $(".tpl-pre", box);
        var text = pre ? (pre.innerText || pre.textContent || "") : "";
        function done() {
          btn.textContent = "복사됨 ✓";
          btn.classList.add("copied");
          setTimeout(function () {
            btn.textContent = "복사";
            btn.classList.remove("copied");
          }, 1600);
        }
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(done, function () { fallbackCopy(text, done); });
        } else {
          fallbackCopy(text, done);
        }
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
    var greset = $("#pbGlobalReset");
    if (greset) {
      greset.addEventListener("click", function () {
        boxes.forEach(function (b) { b.checked = false; delete map[b.getAttribute("data-cl")]; });
        saveCl(map);
        paintAll();
      });
    }
  }

  /* ── 7b. 내 파이프라인 빌더 (localStorage sih_pipeline_v1) ── */
  var PIPE_KEY = "sih_pipeline_v1";
  var PIPE_GOAL_DEFAULT = 3000000;

  function pipeBlank() { return { v: 1, goal: PIPE_GOAL_DEFAULT, items: [] }; }
  function pipeLoad() {
    try {
      var raw = window.localStorage.getItem(PIPE_KEY);
      var s = raw ? JSON.parse(raw) : null;
      if (s && typeof s === "object" && !Array.isArray(s)) {
        if (!Array.isArray(s.items)) s.items = [];
        s.items = s.items.filter(function (x) { return x && typeof x.id === "string"; });
        s.goal = (typeof s.goal === "number" && isFinite(s.goal) && s.goal >= 0) ? s.goal : PIPE_GOAL_DEFAULT;
        return s;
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
    s.items.push({ id: id, track: track || "", step: 1, income: 0, memo: "", addedAt: new Date().toISOString() });
    return true;
  }
  function pipeRemove(s, id) {
    var before = s.items.length;
    s.items = s.items.filter(function (x) { return x.id !== id; });
    return s.items.length !== before;
  }
  function pipeFmt(n) {
    n = Math.round(Number(n) || 0);
    return n.toLocaleString("ko-KR");
  }
  function pipeEsc(s) {
    return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function pipeClMap() {
    try { return JSON.parse(window.localStorage.getItem("sih_checklist_v1") || "{}") || {}; }
    catch (e) { return {}; }
  }
  function pipeClDone(map, id) {
    var pre = "pb|" + id + "|", n = 0;
    for (var k in map) if (Object.prototype.hasOwnProperty.call(map, k) && k.indexOf(pre) === 0 && map[k]) n++;
    return n;
  }
  function pipeSanitizeItem(x) {
    if (!x || typeof x.id !== "string") return null;
    var step = Math.round(Number(x.step));
    if (!isFinite(step) || step < 1) step = 1;
    if (step > 5) step = 5;
    var income = Math.round(Number(x.income));
    if (!isFinite(income) || income < 0) income = 0;
    return {
      id: x.id, track: typeof x.track === "string" ? x.track : "",
      step: step, income: income,
      memo: typeof x.memo === "string" ? x.memo.slice(0, 200) : "",
      addedAt: typeof x.addedAt === "string" ? x.addedAt : new Date().toISOString()
    };
  }

  /* 사이트 전역: ‘+ 내 파이프라인에 추가 / ✓ 담담’ 토글 */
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
      if (txt) txt.textContent = on ? (short ? "담김" : "내 파이프라인에 담김") : (short ? "담기" : "내 파이프라인에 추가");
      var title = b.getAttribute("data-title") || "";
      b.setAttribute("aria-label", (on ? "내 파이프라인에서 빼기: " : "내 파이프라인에 추가: ") + title);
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
        if (pipeHas(state, id)) pipeRemove(state, id);
        else pipeAdd(state, id, b.getAttribute("data-track") || "");
        pipeSave(state);
        paintAll();
      });
      b.addEventListener("keydown", function (e) { e.stopPropagation(); });
    });
    paintAll();
    window.addEventListener("pageshow", paintAll);
    window.addEventListener("storage", function (e) { if (e.key === PIPE_KEY) paintAll(); });
  }

  /* 파이프라인 빌더 페이지 (pipeline.html) */
  function initPipelineBuilder() {
    var app = document.getElementById("pipeApp");
    if (!app) return;
    var dataEl = document.getElementById("pipeData");
    if (!dataEl) return;
    var data;
    try { data = JSON.parse(dataEl.textContent); } catch (e) { return; }
    var PB = data.playbooks || {}, TRACKS = data.tracks || [], STEPS = data.steps || [];
    var TRACK_BY_KEY = {};
    TRACKS.forEach(function (t) { TRACK_BY_KEY[t.key] = t; });

    var state = pipeLoad();
    var statusEl = document.getElementById("pipeStatus");
    var goalEl = document.getElementById("pipeGoal");
    var boardEl = document.getElementById("pipeBoard");
    var stageBar = document.getElementById("stageBar");
    var trackGrid = document.getElementById("trackGrid");
    var slotGrid = document.getElementById("slotGrid");

    function pbTitle(id) { return (PB[id] && PB[id].title) || id; }
    function pbHref(id) { return (PB[id] && PB[id].href) || ("playbooks.html#pb-" + id); }
    function pbGroup(id) { return (PB[id] && PB[id].group) || "platform"; }
    function trackOf(item) {
      if (item.track && TRACK_BY_KEY[item.track]) return item.track;
      for (var i = 0; i < TRACKS.length; i++) {
        var t = TRACKS[i], ids = [t.primary].concat(t.picks.map(function (p) { return p.id; }));
        if (ids.indexOf(item.id) !== -1) return t.key;
      }
      return "";
    }
    function trackItems(key) {
      return state.items.filter(function (x) { return trackOf(x) === key; });
    }
    function trackStatus() {
      return TRACKS.map(function (t) {
        var its = trackItems(t.key);
        if (!its.length) return "empty";
        var best = 0;
        its.forEach(function (x) { if (x.step > best) best = x.step; });
        return best >= 4 ? "done" : "active";
      });
    }
    function currentStageIndex(status) {
      for (var i = 0; i < status.length; i++) if (status[i] !== "done") return i;
      return -1;
    }
    function setStatus(msg, warn) {
      if (!statusEl) return;
      if (!msg) { statusEl.classList.remove("show", "warn"); statusEl.textContent = ""; return; }
      statusEl.textContent = msg;
      statusEl.classList.add("show");
      statusEl.classList.toggle("warn", !!warn);
    }

    function renderSummary() {
      var n = state.items.length;
      var steps = 0, income = 0, reached = 0;
      state.items.forEach(function (x) {
        steps += Math.max(1, Math.min(5, Number(x.step) || 1));
        if ((Number(x.step) || 1) >= 4) reached++;
        income += Number(x.income) || 0;
      });
      var goal = state.goal > 0 ? state.goal : 0;
      var pctRaw = goal > 0 ? Math.round(income / goal * 100) : 0;
      var pctBar = Math.max(0, Math.min(100, pctRaw));
      var byId = function (i) { return document.getElementById(i); };
      if (byId("kpiCount")) byId("kpiCount").innerHTML = n + '<em>개</em>';
      if (byId("kpiCountSub")) byId("kpiCountSub").textContent = n ? (reached + "개 첫 수익 달성") : "아직 없음 — 아래에서 시작";
      if (byId("kpiSteps")) byId("kpiSteps").innerHTML = steps + '<em> / ' + (n * 5) + '</em>';
      if (byId("kpiIncome")) byId("kpiIncome").innerHTML = pipeFmt(income) + '<em>원</em>';
      if (byId("kpiIncomeSub")) byId("kpiIncomeSub").textContent = "목표의 " + pctRaw + "%";
      if (byId("kpiPct")) byId("kpiPct").textContent = pctRaw + "%";
      if (byId("kpiBar")) byId("kpiBar").style.width = pctBar + "%";
      var trackEl = byId("kpiTrack");
      if (trackEl) trackEl.setAttribute("aria-valuenow", String(pctBar));
      if (byId("kpiRemain")) byId("kpiRemain").textContent = goal > 0
        ? (income >= goal ? "목표 달성! 🎉" : "남은 목표 " + pipeFmt(goal - income) + "원")
        : "목표 금액을 입력하세요";
      if (goalEl && document.activeElement !== goalEl) goalEl.value = state.goal || 0;
    }

    function renderStages() {
      var status = trackStatus();
      var cur = currentStageIndex(status);
      var html = "";
      TRACKS.forEach(function (t, i) {
        var st = status[i];
        var cls;
        if (st === "done") cls = "done";
        else if (i === cur) cls = (st === "active" ? "active" : "next");
        else cls = (st === "active" ? "queued" : "upcoming");
        var stTxt = cls === "done" ? "완료 · 첫 수익 달성" : cls === "active" ? "진행 중 (4단계 첫 수익 전)"
          : cls === "next" ? "지금 채울 단계" : cls === "queued" ? ("Stage " + i + " 완료 후 진행") : "다음 단계";
        html += '<li class="stage-node ' + cls + '" id="stage-node-' + t.key + '">' +
          '<span class="sn-num" aria-hidden="true">' + (cls === "done" ? "✓" : t.stage) + '</span>' +
          '<div class="sn-body"><span class="sn-label">STAGE ' + t.stage + '</span><strong>' +
          pipeEsc(t.short) + '</strong><small>' + stTxt + '</small></div></li>';
      });
      stageBar.innerHTML = html;
      return { status: status, cur: cur };
    }

    function addButton(id, trackKey, label) {
      if (pipeHas(state, id)) return '<button class="pipe-toggle sm is-on" type="button" disabled>✓ 담김</button>';
      return '<button class="pipe-toggle sm" type="button" data-pipe-add="' + id + '" data-track="' + trackKey + '">+ ' + pipeEsc(label || "추가") + '</button>';
    }

    function renderTracks(info) {
      var html = "";
      TRACKS.forEach(function (t, i) {
        var st = info.status[i];
        var cls;
        if (st === "done") cls = "done";
        else if (i === info.cur) cls = (st === "active" ? "active" : "next");
        else cls = (st === "active" ? "queued" : "upcoming");
        var stTxt = cls === "done" ? "✓ 완료" : cls === "active" ? "진행 중" : cls === "next" ? "지금 시작할 단계"
          : cls === "queued" ? ("대기 중 · Stage " + i + " 완료 후") : "다음 단계";
        var g = pbGroup(t.primary);
        var picks = t.picks.map(function (pk) {
          return '<li><span class="tp-role">' + pipeEsc(pk.role) + '</span>' +
            '<div class="tp-txt"><strong>' + pipeEsc(pbTitle(pk.id)) + '</strong><small>' + pipeEsc(pk.why) + '</small></div>' +
            addButton(pk.id, t.key, "추가") + '</li>';
        }).join("");
        var foot;
        if (pipeHas(state, t.primary)) {
          foot = '<a class="btn small ghost" href="#pipe-item-' + t.primary + '" data-goto-card="' + t.primary + '">내 보드에서 보기 ↓</a>' +
            '<a class="text-link" href="' + pbHref(t.primary) + '">플레이북 보기 →</a>';
        } else {
          foot = '<button class="btn small primary" type="button" data-pipe-add="' + t.primary + '" data-track="' + t.key + '">이 트랙으로 시작하기 +</button>' +
            '<a class="text-link" href="' + pbHref(t.primary) + '">플레이북 보기 →</a>';
        }
        html += '<article class="track-card cat-' + g + ' ' + cls + '" id="track-' + t.key + '" data-track="' + t.key + '">' +
          '<div class="track-top"><span class="track-badge">STAGE ' + t.stage + '</span><span class="track-state">' + stTxt + '</span></div>' +
          '<h3>' + pipeEsc(t.title) + '</h3>' +
          '<p class="track-desc">' + pipeEsc(t.desc) + '</p>' +
          '<ul class="track-picks">' + picks + '</ul>' +
          '<div class="track-foot">' + foot + '</div></article>';
      });
      trackGrid.innerHTML = html;
    }

    function renderBoard() {
      if (!state.items.length) {
        boardEl.innerHTML = '<div class="pipe-empty"><strong>아직 담긴 파이프라인이 없습니다</strong>' +
          '위의 <b>‘1단계부터 하나만 골라 시작하기’</b>로 Stage 1 추천 트랙을 열거나, <b>‘추천 4단계 로드맵 깔기’</b>로 4개 Stage를 한 번에 펼쳐 보세요.</div>';
        return;
      }
      var clMap = pipeClMap();
      var html = "";
      state.items.forEach(function (it) {
        var p = PB[it.id];
        if (!p) return;
        var tkey = trackOf(it), t = TRACK_BY_KEY[tkey];
        var step = Math.max(1, Math.min(5, Number(it.step) || 1));
        var st = STEPS[step - 1] || {};
        var stepsHtml = "";
        for (var i = 1; i <= 5; i++) {
          var sd = STEPS[i - 1] || {};
          var c = i < step ? "done" : (i === step ? "now" : "");
          stepsHtml += '<button type="button" class="pstep ' + c + '" data-step-to="' + i + '" data-id="' + it.id + '"' +
            (i === step ? ' aria-current="step"' : '') + ' aria-label="' + i + '단계 ' + pipeEsc(sd.label || "") + '로 이동">' +
            '<span class="pstep-no" aria-hidden="true">' + pipeEsc(sd.no || i) + '</span><span class="pstep-lbl">' + pipeEsc(sd.label || "") + '</span></button>';
        }
        var stepHref = st.href || p.href;
        var stepCta = st.cta || "플레이북 보기";
        var done = pipeClDone(clMap, it.id), total = p.clTotal || 0;
        var pct = total ? Math.round(done / total * 100) : 0;
        var stageTag = t ? ('<span class="pipe-stage-tag">STAGE ' + t.stage + ' · ' + pipeEsc(t.short) + '</span>')
          : '<span class="pipe-stage-tag free">자유 추가</span>';
        html += '<article class="pipe-card cat-' + p.group + '" id="pipe-item-' + it.id + '" data-id="' + it.id + '">' +
          '<header class="pipe-card-head"><div class="pipe-card-top">' + stageTag +
            '<span class="pill group-pill">' + pipeEsc(p.groupLabel) + '</span><span class="pill ghost">#' + p.no + '</span>' +
            '<button class="pipe-del" type="button" data-pipe-del="' + it.id + '" aria-label="' + pipeEsc(p.title) + ' 파이프라인에서 빼기">빼기 ×</button></div>' +
            '<h3><a href="' + p.href + '">' + pipeEsc(p.title) + '</a></h3>' +
            '<p class="pipe-card-meta">' + pipeEsc(p.earn) + ' · 초기 ' + pipeEsc(p.capital) + ' · 첫 수익 ' + pipeEsc(p.first) + '</p></header>' +
          '<div class="pipe-steps" role="group" aria-label="5단계 진행 상태 (현재 ' + step + '단계)">' + stepsHtml + '</div>' +
          '<div class="pipe-focus"><div class="pipe-focus-head"><span class="pf-badge">지금 할 1단계 · ' + step + '/5</span><strong>' +
            pipeEsc(STEPS[step - 1] ? STEPS[step - 1].label : "") + '</strong></div>' +
            '<p>' + pipeEsc(st.action || "") + '</p>' +
            '<div class="pipe-focus-cta"><a class="btn small ghost" href="' + stepHref + '">' + pipeEsc(stepCta) + ' →</a>' +
            (step < 5
              ? '<button class="btn small primary" type="button" data-step-next="' + it.id + '">이 단계 완료 → 다음 단계로</button>'
              : '<button class="btn small primary" type="button" disabled>✓ 루틴/자동화 단계 완료</button>') +
            '</div></div>' +
          '<div class="pipe-cl" data-cl-box="' + it.id + '"><div class="pipe-cl-head"><span>플레이북 체크리스트 진행률</span><b class="cl-pct">' + pct + '%</b><small class="cl-count">' + done + ' / ' + total + '</small></div>' +
            '<span class="pg-bar" aria-hidden="true"><i class="cl-bar" style="width:' + pct + '%"></i></span>' +
            '<a class="text-link" href="' + p.href + '">체크리스트 채우러 가기 →</a></div>' +
          '<div class="pipe-fields">' +
            '<label class="pipe-field"><span>현재 월 수익 (원)</span><input type="number" inputmode="numeric" min="0" step="10000" value="' + (Number(it.income) || 0) + '" data-pipe-income="' + it.id + '" placeholder="0"></label>' +
            '<label class="pipe-field"><span>메모</span><input type="text" maxlength="200" value="' + pipeEsc(it.memo || "") + '" data-pipe-memo="' + it.id + '" placeholder="계정·다음 할 일·느낀 점"></label>' +
          '</div></article>';
      });
      boardEl.innerHTML = html;
    }

    function trackRecCard(t, flag, mode) {
      var g = pbGroup(t.primary);
      var pk0 = t.picks[0] || { role: "주력", why: "" };
      var prim = PB[t.primary] || { earn: "" };
      var alts = t.picks.slice(1).map(function (pk) {
        if (pipeHas(state, pk.id)) return '<button class="slot-alt-btn" type="button" disabled>✓ ' + pipeEsc(pbTitle(pk.id)) + '</button>';
        return '<button class="slot-alt-btn" type="button" data-pipe-add="' + pk.id + '" data-track="' + t.key + '">+ ' + pipeEsc(pbTitle(pk.id)) + '</button>';
      }).join("");
      var mainBtn;
      if (pipeHas(state, t.primary)) {
        mainBtn = '<div class="slot-added"><span class="pill">✓ 내 파이프라인에 담김</span>' +
          '<a class="text-link" href="#pipe-item-' + t.primary + '" data-goto-card="' + t.primary + '">보드에서 보기 ↓</a></div>';
      } else {
        mainBtn = '<button class="pipe-toggle" type="button" data-pipe-add="' + t.primary + '" data-track="' + t.key + '"><span class="pt-ico" aria-hidden="true">+</span><span class="pt-txt">내 파이프라인에 추가</span></button>';
      }
      return '<article class="slot-card cat-' + g + ' ' + (mode === "next" ? "is-next" : "is-later") + '">' +
        '<span class="slot-flag">' + pipeEsc(flag) + '</span>' +
        '<h3>' + pipeEsc(t.short) + '<small>STAGE ' + t.stage + '</small></h3>' +
        '<p>' + pipeEsc(t.desc) + '</p>' +
        '<div class="slot-main"><div class="slot-main-txt"><span class="pill group-pill">' + pipeEsc(pk0.role) + ' 추천</span><strong>' +
        pipeEsc(pbTitle(t.primary)) + '</strong><small>' + pipeEsc(pk0.why) + (prim.earn ? ' · ' + pipeEsc(prim.earn) : '') + '</small></div>' + mainBtn + '</div>' +
        (alts ? '<div class="slot-alts"><span>다른 선택</span>' + alts + '</div>' : '') +
        '</article>';
    }

    function renderRecs(info) {
      var status = info.status, cur = info.cur;
      var html = "";
      if (!state.items.length) {
        html += trackRecCard(TRACKS[0], "지금 채울 슬롯 · STAGE 1 먼저", "next");
        if (TRACKS[1]) html += trackRecCard(TRACKS[1], "다음 슬롯 · STAGE 1을 채우면 열림", "later");
        slotGrid.innerHTML = html;
        return;
      }
      if (cur === -1) {
        var used = {};
        state.items.forEach(function (x) { used[x.id] = 1; });
        var groups = {};
        state.items.forEach(function (x) { if (PB[x.id]) groups[PB[x.id].group] = 1; });
        var cands = [];
        Object.keys(PB).forEach(function (id) {
          if (used[id]) return;
          cands.push({ id: id, score: groups[PB[id].group] ? 0 : 1, no: PB[id].no });
        });
        cands.sort(function (a, b) { return (b.score - a.score) || (a.no - b.no); });
        cands = cands.slice(0, 3);
        var rows = cands.map(function (c) {
          var p = PB[c.id];
          return '<div class="slot-main-txt"><strong>' + pipeEsc(p.title) + '</strong><small>' + pipeEsc(p.groupLabel) + ' · ' + pipeEsc(p.earn) + '</small>' +
            '<span style="margin-top:4px">' + addButton(c.id, "", "내 파이프라인에 추가") + '</span></div>';
        }).join("");
        slotGrid.innerHTML = '<article class="slot-card is-next"><span class="slot-flag">모든 Stage 완료 · 새 분야 확장 추천</span>' +
          '<h3>4개 Stage를 모두 채웠습니다</h3><p>아직 담지 않은 분야에서 다음 파이프라인을 하나 더 넓혀 보세요.</p>' +
          '<div class="slot-main">' + rows + '</div></article>';
        return;
      }
      if (status[cur] === "active") {
        var activeItems = trackItems(TRACKS[cur].key).slice().sort(function (a, b) { return b.step - a.step; });
        var top = activeItems[0];
        if (top) {
          var tp = PB[top.id], sd = STEPS[top.step - 1] || {};
          html += '<article class="slot-card is-next cat-' + tp.group + '">' +
            '<span class="slot-flag">지금 진행 중 · STAGE ' + TRACKS[cur].stage + '</span>' +
            '<h3>' + pipeEsc(TRACKS[cur].short) + '<small>STEP ' + top.step + '/5</small></h3>' +
            '<p>이어서 <strong>' + pipeEsc(tp.title) + '</strong>의 <strong>' + pipeEsc(sd.label) + '</strong> 단계를 끝내면 다음 Stage 슬롯이 활성화됩니다.</p>' +
            '<div class="slot-main"><div class="slot-main-txt"><strong>지금 할 1단계 · ' + pipeEsc(sd.label) + '</strong><small>' + pipeEsc(sd.action) + '</small></div>' +
            '<a class="btn small primary slot-go" href="#pipe-item-' + top.id + '" data-goto-card="' + top.id + '">이어서 진행하기 ↓</a></div></article>';
        }
        var later = [];
        for (var i = cur + 1; i < TRACKS.length; i++) later.push(TRACKS[i]);
        if (later[0]) html += trackRecCard(later[0], "다음 슬롯 · STAGE " + TRACKS[cur].stage + " 완료 후 열림", "later");
        if (later[1]) html += trackRecCard(later[1], "그다음 슬롯 · STAGE " + TRACKS[cur].stage + " 이후", "later");
        slotGrid.innerHTML = html;
        return;
      }
      html += trackRecCard(TRACKS[cur], "지금 채울 슬롯 · STAGE " + TRACKS[cur].stage, "next");
      var later2 = [];
      for (var j = cur + 1; j < TRACKS.length; j++) later2.push(TRACKS[j]);
      if (later2[0]) html += trackRecCard(later2[0], "다음 슬롯 · STAGE " + TRACKS[cur].stage + " 완료 후 열림", "later");
      slotGrid.innerHTML = html;
    }

    function refresh() {
      state = pipeLoad();
      renderSummary();
      var info = renderStages();
      renderTracks(info);
      renderBoard();
      renderRecs(info);
    }

    function refreshChecklist() {
      var clMap = pipeClMap();
      state.items.forEach(function (it) {
        var box = document.querySelector('[data-cl-box="' + it.id + '"]');
        var p = PB[it.id];
        if (!box || !p) return;
        var done = pipeClDone(clMap, it.id), total = p.clTotal || 0;
        var pct = total ? Math.round(done / total * 100) : 0;
        var pctEl = box.querySelector(".cl-pct"), cntEl = box.querySelector(".cl-count"), barEl = box.querySelector(".cl-bar");
        if (pctEl) pctEl.textContent = pct + "%";
        if (cntEl) cntEl.textContent = done + " / " + total;
        if (barEl) barEl.style.width = pct + "%";
      });
    }

    app.addEventListener("click", function (e) {
      var t = e.target;
      if (!t || !t.closest) return;
      var add = t.closest("[data-pipe-add]");
      if (add) {
        var aid = add.getAttribute("data-pipe-add");
        state = pipeLoad();
        if (!pipeHas(state, aid)) {
          pipeAdd(state, aid, add.getAttribute("data-track") || "");
          pipeSave(state);
          setStatus("‘" + pbTitle(aid) + "’을(를) 내 파이프라인에 담았습니다. 보드에서 ‘지금 할 1단계’부터 시작하세요.");
          refresh();
        }
        return;
      }
      var del = t.closest("[data-pipe-del]");
      if (del) {
        var did = del.getAttribute("data-pipe-del");
        state = pipeLoad();
        if (pipeRemove(state, did)) {
          pipeSave(state);
          setStatus("‘" + pbTitle(did) + "’을(를) 내 파이프라인에서 뺐습니다.");
          refresh();
        }
        return;
      }
      var stepTo = t.closest("[data-step-to]");
      if (stepTo) {
        var sid = stepTo.getAttribute("data-id");
        var to = parseInt(stepTo.getAttribute("data-step-to"), 10) || 1;
        state = pipeLoad();
        state.items.forEach(function (x) { if (x.id === sid) x.step = Math.max(1, Math.min(5, to)); });
        pipeSave(state);
        refresh();
        return;
      }
      var next = t.closest("[data-step-next]");
      if (next) {
        var nid = next.getAttribute("data-step-next");
        state = pipeLoad();
        var moved = false, newStep = 1;
        state.items.forEach(function (x) { if (x.id === nid && x.step < 5) { x.step += 1; moved = true; newStep = x.step; } });
        if (moved) {
          pipeSave(state);
          var sd = STEPS[newStep - 1];
          setStatus("‘" + pbTitle(nid) + "’ " + newStep + "단계 · " + (sd ? sd.label : "") + "로 넘어갔습니다. 지금은 이 단계 하나만 하면 됩니다.");
          refresh();
        }
        return;
      }
      var go = t.closest("[data-goto-card]");
      if (go) {
        e.preventDefault();
        var gid = go.getAttribute("data-goto-card");
        var card = document.getElementById("pipe-item-" + gid);
        if (card) {
          card.scrollIntoView({ behavior: "smooth", block: "center" });
          card.classList.add("is-flash");
          setTimeout(function () { card.classList.remove("is-flash"); }, 1500);
        }
        return;
      }
    });

    app.addEventListener("input", function (e) {
      var t = e.target;
      if (!t || !t.matches) return;
      if (t.matches("[data-pipe-income]")) {
        var id = t.getAttribute("data-pipe-income");
        var v = Math.max(0, Math.round(Number(t.value) || 0));
        state = pipeLoad();
        state.items.forEach(function (x) { if (x.id === id) x.income = v; });
        pipeSave(state);
        renderSummary();
        return;
      }
      if (t.matches("[data-pipe-memo]")) {
        var mid = t.getAttribute("data-pipe-memo");
        state = pipeLoad();
        state.items.forEach(function (x) { if (x.id === mid) x.memo = t.value.slice(0, 200); });
        pipeSave(state);
      }
    });

    if (goalEl) {
      goalEl.addEventListener("input", function () {
        state = pipeLoad();
        state.goal = Math.max(0, Math.round(Number(goalEl.value) || 0));
        pipeSave(state);
        renderSummary();
      });
      goalEl.addEventListener("blur", function () {
        state = pipeLoad();
        goalEl.value = state.goal || 0;
        renderSummary();
      });
    }

    var applyBtn = document.getElementById("pipeApplySet");
    if (applyBtn) applyBtn.addEventListener("click", function () {
      state = pipeLoad();
      var added = 0;
      TRACKS.forEach(function (t) { if (pipeAdd(state, t.primary, t.key)) added++; });
      pipeSave(state);
      refresh();
      if (added) setStatus("추천 4단계 로드맵을 깔았습니다 (새로 " + added + "개). Stage 1의 ‘지금 할 1단계’부터 순서대로 진행하세요.");
      else setStatus("추천 4단계 로드맵이 이미 모두 담겨 있습니다.");
      var sec = document.getElementById("my-pipelines");
      if (sec) sec.scrollIntoView({ behavior: "smooth", block: "start" });
    });

    var startBtn = document.getElementById("pipeStartStage1");
    if (startBtn) startBtn.addEventListener("click", function () {
      state = pipeLoad();
      var info = renderStages();
      var cur = info.cur;
      if (cur === -1) {
        var slotSec = document.getElementById("next-slot");
        if (slotSec) slotSec.scrollIntoView({ behavior: "smooth", block: "start" });
        setStatus("4개 Stage를 모두 채웠습니다. 아래 추천 슬롯에서 새 분야 파이프라인을 골라 보세요.");
        return;
      }
      var targetKey = TRACKS[cur].key;
      var target = null, msg = "";
      if (info.status[cur] === "active") {
        var its = trackItems(targetKey).slice().sort(function (a, b) { return b.step - a.step; });
        if (its[0]) {
          target = document.getElementById("pipe-item-" + its[0].id);
          msg = "Stage " + TRACKS[cur].stage + " 진행 중인 ‘" + pbTitle(its[0].id) + "’ 카드의 ‘지금 할 1단계’를 이어서 하세요.";
        }
      }
      if (!target) {
        target = document.getElementById("track-" + targetKey);
        msg = "Stage " + TRACKS[cur].stage + " 추천 트랙을 열었습니다. 플레이북 1개만 골라 ‘+ 추가’를 누르면 내 보드에 담깁니다.";
      }
      if (target) {
        target.scrollIntoView({ behavior: "smooth", block: "center" });
        target.classList.add("is-flash");
        setTimeout(function () { target.classList.remove("is-flash"); }, 1600);
        var firstBtn = target.querySelector("[data-pipe-add]");
        if (firstBtn) setTimeout(function () { try { firstBtn.focus({ preventScroll: true }); } catch (err) {} }, 350);
      }
      setStatus(msg);
    });

    var exportBtn = document.getElementById("pipeExport");
    if (exportBtn) exportBtn.addEventListener("click", function () {
      state = pipeLoad();
      var out = { app: "sih-pipeline", version: 1, exportedAt: new Date().toISOString(), goal: state.goal, items: state.items };
      var blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
      var url = URL.createObjectURL(blob);
      var d = new Date();
      var name = "sih-pipeline-" + d.getFullYear() + ("0" + (d.getMonth() + 1)).slice(-2) + ("0" + d.getDate()).slice(-2) + ".json";
      var a = document.createElement("a");
      a.href = url; a.download = name;
      document.body.appendChild(a); a.click(); document.body.removeChild(a);
      setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
      setStatus("내 파이프라인을 " + name + " 파일로 내보냈습니다.");
    });

    var importEl = document.getElementById("pipeImport");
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
          if (!items.length) throw new Error("가져올 파이프라인 없음");
          var next = pipeBlank();
          next.items = items;
          if (!Array.isArray(obj) && typeof obj.goal === "number" && isFinite(obj.goal) && obj.goal >= 0) next.goal = obj.goal;
          state = next;
          pipeSave(state);
          refresh();
          setStatus("파이프라인 " + items.length + "개를 가져왔습니다 (기존 데이터 대체).");
        } catch (err) {
          setStatus("가져오기 실패: 올바른 파이프라인 JSON 파일이 아닙니다.", true);
        }
        importEl.value = "";
      };
      reader.readAsText(f);
    });

    var resetBtn = document.getElementById("pipeReset");
    if (resetBtn) resetBtn.addEventListener("click", function () {
      state = pipeLoad();
      if (!state.items.length) { setStatus("초기화할 파이프라인이 없습니다."); return; }
      var ok = false;
      try { ok = window.confirm("내 파이프라인 " + state.items.length + "개와 목표 금액을 모두 초기화할까요? 이 기기의 저장 데이터가 삭제됩니다."); }
      catch (e) { ok = true; }
      if (!ok) return;
      state = pipeBlank();
      pipeSave(state);
      refresh();
      setStatus("모든 파이프라인 데이터를 초기화했습니다.");
    });

    window.addEventListener("storage", function (e) { if (e.key === "sih_checklist_v1") refreshChecklist(); });
    window.addEventListener("focus", refreshChecklist);
    document.addEventListener("visibilitychange", function () { if (!document.hidden) refreshChecklist(); });
    window.addEventListener("pageshow", function () { refresh(); });

    refresh();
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
      go.setAttribute("href", "#roadmap");
      go.textContent = "1단계부터 하나만 골라 시작하기 →";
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
    initCopy();
    initChecklist();
    initPipelineToggles();
    initPipelineBuilder();
    initToTop();
    initTableHints();
    initExitToast();
  });
})();
