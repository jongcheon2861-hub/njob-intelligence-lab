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
      sorted.forEach(function (c) { grid.appendChild(c); });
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
    initToTop();
    initTableHints();
  });
})();
