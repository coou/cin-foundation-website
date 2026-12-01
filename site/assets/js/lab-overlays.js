(function () {
  "use strict";
  var COHORT_LABELS = { main_ai_lab: "Main AI Lab", safety_lab_researcher: "Safety Lab / Researcher" };
  var PAGE_STEP = 30;
  var VALID_COHORTS = { all: true, main_ai_lab: true, safety_lab_researcher: true };
  var VALID_SORTS = { index: true, readiness: true, name: true };
  var VALID_PAPER_FILTERS = { all: true, any: true, lab: true, safety: true, sovereign: true };
  var LIVE_LAB_PAPER_ROUTES = {
    "LAB-01": "/labs/lab-papers/anthropic/",
    "LAB-02": "/labs/lab-papers/google-deepmind/",
    "LAB-03": "/labs/lab-papers/openai/",
    "LAB-04": "/labs/lab-papers/cohere/",
    "LAB-05": "/labs/lab-papers/meta-ai/",
    "LAB-06": "/labs/lab-papers/mistral-ai/",
    "LAB-07": "/labs/lab-papers/xai/",
    "LAB-08": "/labs/lab-papers/safe-superintelligence/",
    "LAB-09": "/labs/lab-papers/thinking-machines/",
    "LAB-10": "/labs/lab-papers/microsoft-ai/",
    "LAB-11": "/labs/lab-papers/amazon-agi/",
    "LAB-12": "/labs/lab-papers/apple-mlr/",
    "LAB-13": "/labs/lab-papers/nvidia-research/",
    "LAB-14": "/labs/lab-papers/deepseek/",
    "LAB-15": "/labs/lab-papers/alibaba-qwen/",
    "LAB-16": "/labs/lab-papers/moonshot-ai/",
    "LAB-17": "/labs/lab-papers/zhipu-ai/",
    "LAB-18": "/labs/lab-papers/bytedance-seed/",
    "LAB-19": "/labs/lab-papers/tencent-hunyuan/",
    "LAB-20": "/labs/lab-papers/baidu-research/",
    "LAB-21": "/labs/lab-papers/zero-one-ai/",
    "LAB-22": "/labs/lab-papers/minimax/",
    "LAB-23": "/labs/lab-papers/stepfun/",
    "LAB-24": "/labs/lab-papers/ai2/",
    "LAB-25": "/labs/lab-papers/hugging-face/",
    "LAB-26": "/labs/lab-papers/sakana-ai/",
    "LAB-27": "/labs/lab-papers/physical-intelligence/",
    "LAB-28": "/labs/lab-papers/liquid-ai/",
    "LAB-29": "/labs/lab-papers/aleph-alpha/",
    "LAB-30": "/labs/lab-papers/ai21-labs/",
    "LAB-31": "/labs/lab-papers/contextual-ai/",
    "LAB-32": "/labs/lab-papers/poolside/",
    "LAB-33": "/labs/lab-papers/magic/",
    "LAB-34": "/labs/lab-papers/reka-ai/",
    "LAB-35": "/labs/lab-papers/writer/",
    "LAB-36": "/labs/lab-papers/runway/",
    "LAB-37": "/labs/lab-papers/kyutai/",
    "LAB-38": "/labs/lab-papers/databricks-mosaic/",
    "LAB-39": "/labs/lab-papers/nous-research/",
    "LAB-40": "/labs/lab-papers/prime-intellect/",
    "LAB-41": "/labs/lab-papers/world-labs/",
    "LAB-42": "/labs/lab-papers/ami-labs/",
    "LAB-43": "/labs/lab-papers/verses-ai/"
  };
  var LIVE_SAFETY_PAPER_ROUTES = {
    "SAF-01": "/labs/safety-papers/uk-aisi/",
    "SAF-02": "/labs/safety-papers/us-aisi/",
    "SAF-03": "/labs/safety-papers/eu-ai-office/",
    "SAF-04": "/labs/safety-papers/j-aisi/",
    "SAF-05": "/labs/safety-papers/caisi/",
    "SAF-06": "/labs/safety-papers/singapore-aisi/",
    "SAF-07": "/labs/safety-papers/metr/",
    "SAF-08": "/labs/safety-papers/arc/",
    "SAF-09": "/labs/safety-papers/redwood-research/",
    "SAF-10": "/labs/safety-papers/apollo-research/",
    "SAF-11": "/labs/safety-papers/far-ai/",
    "SAF-12": "/labs/safety-papers/palisade-research/",
    "SAF-19": "/labs/safety-papers/goodfire/",
    "SAF-20": "/labs/safety-papers/transluce/",
    "SAF-21": "/labs/safety-papers/eleutherai/",
    "SAF-22": "/labs/safety-papers/krueger-lab/",
    "SAF-23": "/labs/safety-papers/truthful-ai/",
    "SAF-24": "/labs/safety-papers/conjecture/",
    "SAF-37": "/labs/safety-papers/pku-alignment/",
    "SAF-38": "/labs/safety-papers/kaist-anthropocentric/",
    "SAF-39": "/labs/safety-papers/anu-hmi/",
    "SAF-40": "/labs/safety-papers/cip/",
    "SAF-41": "/labs/safety-papers/plurality-institute/",
    "SAF-42": "/labs/safety-papers/santa-fe-institute/",
    "SAF-43": "/labs/safety-papers/levin-lab-tufts/",
    "SAF-44": "/labs/safety-papers/friston-ucl/",
    "SAF-45": "/labs/safety-papers/epoch-ai/",
    "SAF-46": "/labs/safety-papers/rand-meselson/",
    "SAF-47": "/labs/safety-papers/georgetown-cset/",
    "SAF-48": "/labs/safety-papers/future-of-life/",
    "SAF-49": "/labs/safety-papers/securedna/",
    "SAF-50": "/labs/safety-papers/dair-institute/"
  };
  var LIVE_SAFETY_SOVEREIGN_ROUTES = {
    "SAF-01": "/labs/sovereign-papers/united-kingdom/",
    "SAF-02": "/labs/sovereign-papers/united-states/",
    "SAF-03": "/labs/sovereign-papers/european-union/",
    "SAF-04": "/labs/sovereign-papers/japan/",
    "SAF-05": "/labs/sovereign-papers/canada/",
    "SAF-06": "/labs/sovereign-papers/in-aisi-network/"
  };
  var UNMAPPED_ATLAS_IDS = { "amazon-agi": true };

  function stepIndex(currIdx, len, key) {
    if (!len) return -1;
    if (key === "ArrowRight" || key === "ArrowDown") return (currIdx + 1) % len;
    if (key === "ArrowLeft" || key === "ArrowUp") return (currIdx - 1 + len) % len;
    if (key === "Home") return 0;
    if (key === "End") return len - 1;
    return -1;
  }

  function clearChildren(node) {
    while (node && node.firstChild) {
      node.removeChild(node.firstChild);
    }
  }
  function el(tag, props, children) {
    var node = document.createElement(tag);
    if (props) {
      var keys = Object.keys(props);
      for (var i = 0; i < keys.length; i++) {
        var k = keys[i];
        var v = props[k];
        if (v === undefined || v === null) continue;
        if (k === "className") {
          node.className = v;
        } else if (k === "textContent") {
          node.textContent = v;
        } else if (k === "hidden") {
          node.hidden = Boolean(v);
        } else if (k === "disabled") {
          node.disabled = Boolean(v);
        } else if (k === "value") {
          node.value = String(v);
        } else if (k === "selected") {
          node.selected = Boolean(v);
        } else {
          node.setAttribute(k, String(v));
        }
      }
    }
    if (children && children.length) {
      for (var j = 0; j < children.length; j++) {
        var child = children[j];
        if (child === undefined || child === null) continue;
        if (typeof child === "string") {
          node.appendChild(document.createTextNode(child));
        } else {
          node.appendChild(child);
        }
      }
    }
    return node;
  }
  function parseBundle() {
    var scriptNode = document.getElementById("lab-overlays-data");
    if (!scriptNode) return null;
    try {
      var rawText = scriptNode.getAttribute("data-payload") || scriptNode.textContent || "{}";
      return JSON.parse(rawText);
    } catch (err) {
      return null;
    }
  }
  function buildPipMeter(score) {
    var n = Math.max(1, Math.min(5, Number(score) || 1));
    var wrap = el("span", { className: "lo-pip-meter", role: "img", "aria-label": "Readiness " + n + " out of 5" });
    for (var i = 1; i <= 5; i++) {
      wrap.appendChild(
        el("span", { className: i <= n ? "lo-pip-cell is-filled" : "lo-pip-cell", "aria-hidden": "true" })
      );
    }
    wrap.appendChild(
      el("span", { className: "lo-pip-num", textContent: n + "/5" })
    );
    return wrap;
  }
  function extractHost(url) {
    try { var parsed = new URL(url); return parsed.hostname.replace(/^www\./, ""); } catch (err) {
      return "official website";
    }
  }
  function buildPaperActionLinks(org, verbose) {
    var out = [];
    if (!org) return out;
    if (org._paperKind === "lab" && org.technical_paper_url) {
      out.push(
        el("a", {
          className: "st-action-btn lo-paper-btn",
          href: org.technical_paper_url,
          textContent: verbose ? "Read Technical Paper ↗" : "Technical Paper ↗"
        })
      );
    }
    if (org.safety_paper_url) {
      out.push(
        el("a", {
          className: "st-action-btn lo-paper-btn",
          href: org.safety_paper_url,
          textContent: verbose ? "Read Safety Paper ↗" : "Safety Paper ↗"
        })
      );
    }
    if (org.sovereign_paper_url) {
      out.push(
        el("a", {
          className: "st-action-btn lo-paper-btn",
          href: org.sovereign_paper_url,
          textContent: verbose ? "Read Sovereign Paper ↗" : "Sovereign Paper ↗"
        })
      );
    }
    return out;
  }
  function buildAtlasHref(atlasId) {
    if (!atlasId || UNMAPPED_ATLAS_IDS[atlasId]) return "/labs/institutions/";
    return "/labs/institutions/?org=" + encodeURIComponent(atlasId);
  }
  function initLedgerDomains(domains) {
    var railNode = document.getElementById("lo-domain-rail");
    var stageNode = document.getElementById("lo-domain-stage");
    var statusNode = document.getElementById("lo-domain-status");
    if (!railNode || !stageNode || !Array.isArray(domains) || !domains.length) return;
    var activeId = domains[0].id;
    function renderDomain(focusActiveDomain) {
      var active = domains[0];
      for (var i = 0; i < domains.length; i++) {
        if (domains[i].id === activeId) { active = domains[i]; break; }
      }
      if (statusNode) {
        statusNode.textContent = active.code + " · " + active.title.toUpperCase();
      }
      var btns = railNode.querySelectorAll("button[data-domain-id]");
      for (var b = 0; b < btns.length; b++) {
        var isMatch = btns[b].getAttribute("data-domain-id") === active.id;
        btns[b].classList.toggle("is-active", isMatch);
        btns[b].setAttribute("aria-pressed", isMatch ? "true" : "false");
        btns[b].setAttribute("tabindex", isMatch ? "0" : "-1");
        if (isMatch && focusActiveDomain && typeof btns[b].focus === "function") {
          btns[b].focus();
        }
      }
      clearChildren(stageNode);
      var grid = el("div", { className: "lo-domain-cells" }, [
        el("div", { className: "lo-domain-cell lo-domain-cell--warn" }, [
          el("p", { className: "lo-kicker" }, [
            el("span", { className: "st-pip st-pip--warn", "aria-hidden": "true" }),
            " 01 · Current institutional blind spot"
          ]),
          el("p", { className: "lo-cell-copy", textContent: active.today_failure })
        ]),
        el("div", { className: "lo-domain-cell" }, [
          el("p", { className: "lo-kicker" }, [
            el("span", { className: "st-pip", "aria-hidden": "true" }),
            " 02 · Shared ledger & privacy principle"
          ]),
          el("p", { className: "lo-cell-copy", textContent: active.ledger_principle })
        ]),
        el("div", { className: "lo-domain-cell" }, [
          el("p", { className: "lo-kicker" }, [
            el("span", { className: "st-pip", "aria-hidden": "true" }),
            " 03 · How it affects one person"
          ]),
          el("p", { className: "lo-cell-copy", textContent: active.individual_effect })
        ]),
        el("div", { className: "lo-domain-cell" }, [
          el("p", { className: "lo-kicker" }, [
            el("span", { className: "st-pip st-pip--amber", "aria-hidden": "true" }),
            " 04 · How it affects labs, courts & agencies"
          ]),
          el("p", { className: "lo-cell-copy", textContent: active.institutional_effect })
        ])
      ]);
      var hardBar = el("div", { className: "lo-domain-hard" }, [
        el("span", { className: "lo-kicker", textContent: "OPEN RESEARCH EDGE · " }),
        el("span", { textContent: active.open_hard_problem })
      ]);
      stageNode.appendChild(grid);
      stageNode.appendChild(hardBar);
    }
    clearChildren(railNode);
    for (var d = 0; d < domains.length; d++) {
      (function (dom, domIdx) {
        var li = el("li");
        var isInitDom = dom.id === activeId;
        var btn = el(
          "button",
          {
            type: "button",
            className: isInitDom ? "st-matrix-btn is-active" : "st-matrix-btn",
            "data-domain-id": dom.id,
            "aria-pressed": isInitDom ? "true" : "false",
            tabindex: isInitDom ? "0" : "-1"
          },
          [
            el("span", { className: "st-matrix-idx", textContent: dom.code.replace("DOM-", "") }),
            el("span", { className: "st-matrix-copy" }, [
              el("span", { className: "st-matrix-title", textContent: dom.title }),
              el("span", { className: "st-matrix-sub", textContent: dom.code + " societal overlay" })
            ]),
            el("span", { className: "st-matrix-leader", "aria-hidden": "true", textContent: "--■" })
          ]
        );
        btn.addEventListener("click", function () { activeId = dom.id; renderDomain(false); });
        btn.addEventListener("keydown", function (ev) {
          var nextDomIdx = stepIndex(domIdx, domains.length, ev && ev.key);
          if (nextDomIdx >= 0) {
            ev.preventDefault();
            activeId = domains[nextDomIdx].id;
            renderDomain(true);
          }
        });
        li.appendChild(btn);
        railNode.appendChild(li);
      })(domains[d], d);
    }
    renderDomain(false);
  }
  function initWorkbenchAndDirectory(bundle) {
    var scenarios = Array.isArray(bundle.scenarios) ? bundle.scenarios : [];
    var orgs = Array.isArray(bundle.entities)
      ? bundle.entities
      : (Array.isArray(bundle.organizations) ? bundle.organizations : []);
    if (!scenarios.length || !orgs.length) return;
    var byId = {};
    var scenarioById = {};
    var regionsMap = {};
    for (var s = 0; s < scenarios.length; s++) {
      scenarioById[scenarios[s].id] = scenarios[s];
    }
    for (var i = 0; i < orgs.length; i++) {
      var o = orgs[i];
      o.safety_paper_url = LIVE_SAFETY_PAPER_ROUTES[o.code] || "";
      o.sovereign_paper_url = LIVE_SAFETY_SOVEREIGN_ROUTES[o.code] || "";
      if (LIVE_LAB_PAPER_ROUTES[o.code]) {
        o.technical_paper_url = LIVE_LAB_PAPER_ROUTES[o.code];
        o._paperKind = "lab";
      } else if (o.safety_paper_url) {
        o.technical_paper_url = o.safety_paper_url;
        o._paperKind = "safety";
      } else if (o.sovereign_paper_url) {
        o.technical_paper_url = o.sovereign_paper_url;
        o._paperKind = "sovereign";
      } else if (o.technical_paper_url) {
        if (o.technical_paper_url.indexOf("/safety-papers/") !== -1) {
          o.safety_paper_url = o.technical_paper_url;
          o._paperKind = "safety";
        } else if (o.technical_paper_url.indexOf("/sovereign-papers/") !== -1) {
          o.sovereign_paper_url = o.technical_paper_url;
          o._paperKind = "sovereign";
        } else {
          o._paperKind = "lab";
        }
      } else {
        o._paperKind = "";
      }
      byId[o.id] = o;
      regionsMap[o.region] = (regionsMap[o.region] || 0) + 1;
      var convJoined = Array.isArray(o.where_they_converge) ? o.where_they_converge.join(" ") : "";
      var devJoined = Array.isArray(o.where_they_deviate) ? o.where_they_deviate.join(" ") : "";
      o._searchBlob = (
        (o.code || "") + " " +
        (o.name || "") + " " +
        (o.subsector_label || "") + " " +
        (o.region || "") + " " +
        (o.key_teams_or_leads || "") + " " +
        (o.specialized_agent_id || "") + " " +
        (o.specialized_future_role || "") + " " +
        (o.current_focus || "") + " " +
        convJoined + " " +
        devJoined + " " +
        (o.engagement_brief || "") + " " +
        (o._paperKind === "lab" ? "technical paper lab paper alignment governance" : "") + " " +
        (o.safety_paper_url ? "safety paper evaluation institute dossier" : "") + " " +
        (o.sovereign_paper_url ? "sovereign paper safety institute governance" : "")
      ).toLowerCase();
      o._index = i;
    }
    var scenarioBar = document.getElementById("lo-scenario-bar");
    var scenarioBanner = document.getElementById("lo-scenario-banner");
    var wbStatus = document.getElementById("lo-wb-status");
    var selectA = document.getElementById("lo-select-a");
    var selectB = document.getElementById("lo-select-b");
    var swapBtn = document.getElementById("lo-swap-btn");
    var copyBtn = document.getElementById("lo-copy-link");
    var copyStatus = document.getElementById("lo-copy-status");
    var pairStage = document.getElementById("lo-pair-stage");
    var cohortBar = document.getElementById("lo-cohort-bar");
    var searchInput = document.getElementById("lo-search");
    var regionSelect = document.getElementById("lo-region");
    var paperSelect = document.getElementById("lo-paper-filter");
    var sortSelect = document.getElementById("lo-sort");
    var resetBtn = document.getElementById("lo-reset");
    var countNode = document.getElementById("lo-count-status");
    var rowsHost = document.getElementById("lo-rows");
    var moreWrap = document.getElementById("lo-more-wrap");
    var moreBtn = document.getElementById("lo-more-btn");
    var defaultA = byId["anthropic"] ? "anthropic" : orgs[0].id;
    var defaultB = byId["uk_aisi"] ? "uk_aisi" : (orgs.length > 40 ? orgs[40].id : orgs[0].id);
    var state = {
      scenarioId: scenarios[0].id,
      slotA: defaultA,
      slotB: defaultB,
      cohort: "all",
      region: "all",
      paperFilter: "all",
      sort: "index",
      query: "",
      limit: PAGE_STEP,
      expanded: {}
    };

    function readUrlState() {
      try {
        if (typeof window === "undefined" || !window.location) return;
        var params = new URLSearchParams(window.location.search || "");
        var qScen = params.get("scenario");
        if (qScen && scenarioById[qScen]) state.scenarioId = qScen;
        var qA = params.get("a") || params.get("org");
        if (qA && byId[qA]) state.slotA = qA;
        var qB = params.get("b") || params.get("compare");
        if (qB && byId[qB]) state.slotB = qB;
        if (state.slotA === state.slotB) {
          state.slotB = state.slotA === defaultB ? defaultA : defaultB;
        }
        var qCohort = params.get("cohort");
        if (qCohort && VALID_COHORTS[qCohort]) state.cohort = qCohort;
        var qRegion = params.get("region");
        if (qRegion && (qRegion === "all" || regionsMap[qRegion])) state.region = qRegion;
        var qPaper = params.get("paper");
        if (qPaper && VALID_PAPER_FILTERS[qPaper]) state.paperFilter = qPaper;
        var qSort = params.get("sort");
        if (qSort && VALID_SORTS[qSort]) state.sort = qSort;
        var qSearch = params.get("q");
        if (qSearch) state.query = qSearch.slice(0, 120);
      } catch (err) {
        /* ignore malformed query strings */
      }
    }

    function buildShareQuery() {
      var params = new URLSearchParams();
      if (state.scenarioId !== scenarios[0].id) params.set("scenario", state.scenarioId);
      if (state.slotA !== defaultA) params.set("a", state.slotA);
      if (state.slotB !== defaultB) params.set("b", state.slotB);
      if (state.cohort !== "all") params.set("cohort", state.cohort);
      if (state.region !== "all") params.set("region", state.region);
      if (state.paperFilter !== "all") params.set("paper", state.paperFilter);
      if (state.sort !== "index") params.set("sort", state.sort);
      var trimmed = state.query.trim();
      if (trimmed) params.set("q", trimmed);
      return params.toString();
    }

    function syncUrlState() {
      try {
        if (typeof window === "undefined" || !window.history || !window.history.replaceState || !window.location) return;
        var qs = buildShareQuery();
        var nextUrl = window.location.pathname + (qs ? "?" + qs : "") + (window.location.hash || "");
        window.history.replaceState(null, "", nextUrl);
      } catch (err) {
        /* ignore restricted history contexts */
      }
    }

    function populateSelects() {
      if (!selectA || !selectB) return;
      function fillOne(sel, activeVal) {
        clearChildren(sel);
        var labTotal = 0;
        var safTotal = 0;
        for (var m = 0; m < orgs.length; m++) { if (orgs[m].cohort === "main_ai_lab") labTotal++; else safTotal++; }
        var groupLabs = el("optgroup", {
          label: labTotal + " Main AI & GI Labs"
        });
        var groupSafety = el("optgroup", {
          label: safTotal + " Safety Labs & Researchers"
        });
        for (var k = 0; k < orgs.length; k++) {
          var item = orgs[k];
          var opt = el("option", { value: item.id, selected: item.id === activeVal, textContent: item.name + " (" + item.region + ")" });
          if (item.cohort === "main_ai_lab") {
            groupLabs.appendChild(opt);
          } else {
            groupSafety.appendChild(opt);
          }
        }
        sel.appendChild(groupLabs);
        sel.appendChild(groupSafety);
        sel.value = activeVal;
      }
      fillOne(selectA, state.slotA);
      fillOne(selectB, state.slotB);
    }
    function populateRegions() {
      if (!regionSelect) return;
      clearChildren(regionSelect);
      regionSelect.appendChild(
        el("option", { value: "all", selected: state.region === "all", textContent: "All jurisdictions (" + orgs.length + ")" })
      );
      var regionOrder = [
        "United States",
        "United Kingdom",
        "European Union",
        "Canada",
        "Asia-Pacific",
        "Global / Multilateral"
      ];
      for (var r = 0; r < regionOrder.length; r++) {
        var reg = regionOrder[r];
        if (regionsMap[reg]) {
          regionSelect.appendChild(
            el("option", { value: reg, selected: state.region === reg, textContent: reg + " (" + regionsMap[reg] + ")" })
          );
        }
      }
      regionSelect.value = state.region;
    }
    function syncFilterInputs(focusActiveCohort) {
      if (searchInput) searchInput.value = state.query;
      if (regionSelect) regionSelect.value = state.region;
      if (paperSelect) paperSelect.value = state.paperFilter;
      if (sortSelect) sortSelect.value = state.sort;
      if (cohortBar) {
        var cBtns = cohortBar.querySelectorAll("button[data-cohort]");
        for (var j = 0; j < cBtns.length; j++) {
          var on = cBtns[j].getAttribute("data-cohort") === state.cohort;
          cBtns[j].classList.toggle("is-active", on);
          cBtns[j].setAttribute("aria-pressed", on ? "true" : "false");
          cBtns[j].setAttribute("tabindex", on ? "0" : "-1");
          if (on && focusActiveCohort && typeof cBtns[j].focus === "function") {
            cBtns[j].focus();
          }
        }
      }
    }
    function renderScenarioControls(focusActiveScenario) {
      var activeScenario = scenarioById[state.scenarioId] || scenarios[0];
      if (wbStatus) {
        wbStatus.textContent = activeScenario.code + " · " + activeScenario.title.toUpperCase();
      }
      if (scenarioBar) {
        var btns = scenarioBar.querySelectorAll("button[data-scenario-id]");
        for (var i = 0; i < btns.length; i++) {
          var isOn = btns[i].getAttribute("data-scenario-id") === activeScenario.id;
          btns[i].classList.toggle("is-active", isOn);
          btns[i].setAttribute("aria-pressed", isOn ? "true" : "false");
          btns[i].setAttribute("tabindex", isOn ? "0" : "-1");
          if (isOn && focusActiveScenario && typeof btns[i].focus === "function") {
            btns[i].focus();
          }
        }
      }
      if (scenarioBanner) {
        clearChildren(scenarioBanner);
        scenarioBanner.appendChild(
          el("div", { className: "lo-scenario-meta" }, [
            el("span", { className: "st-tag" }, [
              el("span", { className: "st-pip", "aria-hidden": "true" }),
              " " + activeScenario.code + " · " + activeScenario.title
            ]),
            el("span", { className: "lo-tracks-ref", textContent: activeScenario.track_reference || activeScenario.tracks_ref || "" })
          ])
        );
        scenarioBanner.appendChild(
          el("p", { className: "lo-scenario-desc", textContent: activeScenario.summary })
        );
      }
    }
    function buildOrgColumn(org, slotTag) {
      var activeScenario = scenarioById[state.scenarioId] || scenarios[0];
      var overlay = (org.scenario_overlays && org.scenario_overlays[activeScenario.id]) || { readiness: 3, individual_impact: "", organization_impact: "" };
      var colClass = slotTag === "A" ? "lo-comp-col lo-comp-col--a" : "lo-comp-col lo-comp-col--b";
      var pipClass = org.cohort === "main_ai_lab" ? "st-pip" : "st-pip st-pip--amber";
      var scenarioStrip = el("div", { className: "lo-mini-scenarios", "data-slot-strip": slotTag });
      for (var s = 0; s < scenarios.length; s++) {
        (function (scen, scenIdx) {
          var scOv = (org.scenario_overlays && org.scenario_overlays[scen.id]) || { readiness: 3 };
          var isChipActive = scen.id === activeScenario.id;
          var chip = el(
            "button",
            {
              type: "button",
              className: isChipActive ? "lo-scen-chip is-active" : "lo-scen-chip",
              title: scen.title + " (" + scOv.readiness + "/5)",
              "aria-label": scen.title + ": readiness " + scOv.readiness + " of 5",
              "data-slot-scenario": scen.id,
              "aria-pressed": isChipActive ? "true" : "false",
              tabindex: isChipActive ? "0" : "-1"
            },
            [
              el("span", { className: "lo-scen-chip-code", textContent: scen.code }),
              el("span", { className: "lo-scen-chip-val", textContent: scOv.readiness + "/5" })
            ]
          );
          chip.addEventListener("click", function () {
            state.scenarioId = scen.id;
            renderScenarioControls(false);
            renderComparator(slotTag, scen.id);
            renderDirectory();
            syncUrlState();
          });
          chip.addEventListener("keydown", function (ev) {
            var nextScenIdx = stepIndex(scenIdx, scenarios.length, ev && ev.key);
            if (nextScenIdx >= 0) {
              ev.preventDefault();
              var nextScen = scenarios[nextScenIdx];
              state.scenarioId = nextScen.id;
              renderScenarioControls(false);
              renderComparator(slotTag, nextScen.id);
              renderDirectory();
              syncUrlState();
            }
          });
          scenarioStrip.appendChild(chip);
        })(scenarios[s], s);
      }
      var convergeList = el("ul", { className: "lo-point-list" });
      var convArr = Array.isArray(org.where_they_converge) ? org.where_they_converge : [];
      for (var c = 0; c < convArr.length; c++) {
        convergeList.appendChild(
          el("li", null, [
            el("span", { className: "st-pip", "aria-hidden": "true" }),
            el("span", { textContent: convArr[c] })
          ])
        );
      }
      var deviateList = el("ul", { className: "lo-point-list lo-point-list--warn" });
      var devArr = Array.isArray(org.where_they_deviate) ? org.where_they_deviate : [];
      for (var d = 0; d < devArr.length; d++) {
        deviateList.appendChild(
          el("li", null, [
            el("span", { className: "st-pip st-pip--warn", "aria-hidden": "true" }),
            el("span", { textContent: devArr[d] })
          ])
        );
      }
      var linksRow = el("div", { className: "lo-links-row" });
      var paperActions = buildPaperActionLinks(org, true);
      for (var pa = 0; pa < paperActions.length; pa++) {
        linksRow.appendChild(paperActions[pa]);
      }
      linksRow.appendChild(
        el("a", { className: "st-action-btn", href: org.url, target: "_blank", rel: "noopener noreferrer", textContent: extractHost(org.url) + " ↗" })
      );
      if (org.atlas_id) {
        var atlasScoreSuffix = org.atlas_alignment_score != null ? " (" + org.atlas_alignment_score + "/100)" : "";
        linksRow.appendChild(
          el("a", { className: "st-action-btn", href: buildAtlasHref(org.atlas_id), textContent: "Institutional Atlas" + atlasScoreSuffix + " ↗" })
        );
      }
      return el("article", { className: colClass }, [
        el("div", { className: "lo-col-top" }, [
          el("span", { className: "st-tag" }, [
            el("span", { className: pipClass, "aria-hidden": "true" }),
            " SLOT " + slotTag + " · " + (COHORT_LABELS[org.cohort] || org.cohort)
          ]),
          buildPipMeter(overlay.readiness)
        ]),
        el("h3", { className: "lo-org-title", textContent: org.name }),
        el("p", { className: "lo-org-meta", textContent: org.region + " · " + org.subsector_label }),
        el("p", { className: "lo-org-focus", textContent: org.current_focus || ("Key work: " + (org.key_teams_or_leads || "")) }),
        scenarioStrip,
        el("div", { className: "lo-agent-box" }, [
          el("p", { className: "lo-kicker", textContent: "What we propose (no affiliation)" }),
          el("p", { className: "lo-cell-copy", textContent: org.specialized_future_role })
        ]),
        el("div", { className: "lo-impact-pair" }, [
          el("div", { className: "lo-impact-block" }, [
            el("p", { className: "lo-kicker", textContent: activeScenario.code + " · EFFECT ON THE INDIVIDUAL" }),
            el("p", { className: "lo-cell-copy", textContent: overlay.individual_impact })
          ]),
          el("div", { className: "lo-impact-block lo-impact-block--org" }, [
            el("p", { className: "lo-kicker", textContent: activeScenario.code + " · EFFECT ON THE ORGANIZATION" }),
            el("p", { className: "lo-cell-copy", textContent: overlay.organization_impact })
          ])
        ]),
        el("div", { className: "lo-conv-dev" }, [
          el("div", { className: "lo-conv-block" }, [
            el("p", { className: "lo-kicker", textContent: "WHERE THEY CONVERGE WITH CIN" }),
            convergeList
          ]),
          el("div", { className: "lo-dev-block" }, [
            el("p", { className: "lo-kicker lo-kicker--warn", textContent: "WHERE THEY DEVIATE TODAY" }),
            deviateList
          ])
        ]),
        el("div", { className: "lo-engage-block" }, [
          el("p", { className: "lo-kicker", textContent: "OPEN RESEARCH PROPOSAL (UNREVIEWED BY ORG)" }),
          el("p", { className: "lo-cell-copy", textContent: org.engagement_brief }),
          linksRow
        ])
      ]);
    }
    function renderComparator(focusSlotTag, focusScenarioId) {
      if (!pairStage) return;
      var orgA = byId[state.slotA] || orgs[0];
      var orgB = byId[state.slotB] || orgs[1] || orgs[0];
      clearChildren(pairStage);
      pairStage.appendChild(buildOrgColumn(orgA, "A"));
      pairStage.appendChild(buildOrgColumn(orgB, "B"));
      if (focusSlotTag && focusScenarioId && pairStage.querySelectorAll) {
        var chips = pairStage.querySelectorAll('[data-slot-strip="' + focusSlotTag + '"] button[data-slot-scenario]');
        for (var k = 0; k < chips.length; k++) {
          if (chips[k].getAttribute("data-slot-scenario") === focusScenarioId && typeof chips[k].focus === "function") {
            chips[k].focus();
            break;
          }
        }
      }
    }
    function buildExpandedDrawer(org) {
      var activeScenario = scenarioById[state.scenarioId] || scenarios[0];
      var overlay = (org.scenario_overlays && org.scenario_overlays[activeScenario.id]) || { readiness: 3, individual_impact: "", organization_impact: "" };
      var convList = el("ul", { className: "lo-point-list" });
      for (var c = 0; c < (org.where_they_converge || []).length; c++) {
        convList.appendChild(
          el("li", null, [
            el("span", { className: "st-pip", "aria-hidden": "true" }),
            el("span", { textContent: org.where_they_converge[c] })
          ])
        );
      }
      var devList = el("ul", { className: "lo-point-list lo-point-list--warn" });
      for (var d = 0; d < (org.where_they_deviate || []).length; d++) {
        devList.appendChild(
          el("li", null, [
            el("span", { className: "st-pip st-pip--warn", "aria-hidden": "true" }),
            el("span", { textContent: org.where_they_deviate[d] })
          ])
        );
      }
      var drawerLinks = buildPaperActionLinks(org, true);
      drawerLinks.push(
        el("a", { className: "st-action-btn", href: org.url, target: "_blank", rel: "noopener noreferrer", textContent: extractHost(org.url) + " ↗" })
      );
      if (org.atlas_id) {
        drawerLinks.push(
          el("a", { className: "st-action-btn", href: buildAtlasHref(org.atlas_id), textContent: "Institutional Atlas ↗" })
        );
      }
      var drawer = el(
        "div",
        {
          className: "lo-drawer",
          id: "lo-drawer-" + org.id,
          role: "region",
          "aria-label": org.name + " brief"
        },
        [
          el("div", { className: "lo-drawer-grid" }, [
            el("div", { className: "lo-drawer-cell" }, [
              el("p", { className: "lo-kicker", textContent: "What we propose (no affiliation)" }),
              el("p", { className: "lo-cell-copy", textContent: org.specialized_future_role })
            ]),
            el("div", { className: "lo-drawer-cell" }, [
              el("p", { className: "lo-kicker", textContent: activeScenario.code + " · INDIVIDUAL IMPACT" }),
              el("p", { className: "lo-cell-copy", textContent: overlay.individual_impact })
            ]),
            el("div", { className: "lo-drawer-cell" }, [
              el("p", { className: "lo-kicker", textContent: activeScenario.code + " · ORGANIZATIONAL IMPACT" }),
              el("p", { className: "lo-cell-copy", textContent: overlay.organization_impact })
            ])
          ]),
          el("div", { className: "lo-drawer-split" }, [
            el("div", { className: "lo-drawer-half" }, [
              el("p", { className: "lo-kicker", textContent: "CONVERGENCE POINTS" }),
              convList
            ]),
            el("div", { className: "lo-drawer-half" }, [
              el("p", { className: "lo-kicker lo-kicker--warn", textContent: "DIVERGENCE POINTS" }),
              devList
            ])
          ]),
          el("div", { className: "lo-drawer-foot" }, [
            el("p", { className: "lo-cell-copy" }, [
              el("strong", { textContent: "Open research proposal (unreviewed by org): " }),
              org.engagement_brief
            ]),
            el("div", { className: "lo-links-row" }, drawerLinks)
          ])
        ]
      );
      drawer.addEventListener("keydown", function (ev) {
        if (ev && ev.key === "Escape") {
          ev.preventDefault();
          state.expanded[org.id] = false;
          renderDirectory(org.id);
        }
      });
      return drawer;
    }
    function matchesPaperFilter(org) {
      if (state.paperFilter === "all") return true;
      if (state.paperFilter === "any") return Boolean(org.technical_paper_url || org.safety_paper_url || org.sovereign_paper_url);
      if (state.paperFilter === "safety") return Boolean(org.safety_paper_url);
      if (state.paperFilter === "sovereign") return Boolean(org.sovereign_paper_url);
      return org._paperKind === state.paperFilter;
    }
    function renderDirectory(focusInspectId) {
      if (!rowsHost) return;
      var q = state.query.trim().toLowerCase();
      var activeScenario = scenarioById[state.scenarioId] || scenarios[0];
      var filtered = [];
      for (var i = 0; i < orgs.length; i++) {
        var o = orgs[i];
        if (state.cohort !== "all" && o.cohort !== state.cohort) continue;
        if (state.region !== "all" && o.region !== state.region) continue;
        if (!matchesPaperFilter(o)) continue;
        if (q && o._searchBlob.indexOf(q) === -1) continue;
        filtered.push(o);
      }
      filtered.sort(function (a, b) {
        if (state.sort === "readiness") {
          var ra = (a.scenario_overlays && a.scenario_overlays[activeScenario.id] && a.scenario_overlays[activeScenario.id].readiness) || 0;
          var rb = (b.scenario_overlays && b.scenario_overlays[activeScenario.id] && b.scenario_overlays[activeScenario.id].readiness) || 0;
          if (rb !== ra) return rb - ra;
          return a._index - b._index;
        }
        if (state.sort === "name") {
          return a.name.localeCompare(b.name);
        }
        return a._index - b._index;
      });
      var shownCount = Math.min(filtered.length, state.limit);
      if (countNode) {
        countNode.textContent =
          "Showing " +
          shownCount +
          " of " +
          filtered.length +
          " matched organizations (active overlay: " +
          activeScenario.code +
          ")";
      }
      clearChildren(rowsHost);
      var focusTarget = null;
      if (!filtered.length) {
        rowsHost.appendChild(
          el("p", { className: "lo-empty", textContent: "No AI lab or safety group matched those filters. Reset filters to inspect all " + orgs.length + " specialized overlays." })
        );
      } else {
        for (var r = 0; r < shownCount; r++) {
          (function (org) {
            var isOpen = Boolean(state.expanded[org.id]);
            var ov = (org.scenario_overlays && org.scenario_overlays[activeScenario.id]) || { readiness: 3 };
            var pipCls = org.cohort === "main_ai_lab" ? "st-pip" : "st-pip st-pip--amber";
            var scenarioTotal = scenarios.length || 6;
            var noteTotal =
              ((org.where_they_converge && org.where_they_converge.length) || 0) +
              ((org.where_they_deviate && org.where_they_deviate.length) || 0);
            var inspectBtn = el("button", {
              type: "button",
              className: "st-action-btn",
              "data-inspect-id": org.id,
              "aria-expanded": isOpen ? "true" : "false",
              "aria-controls": "lo-drawer-" + org.id,
              textContent: isOpen ? "Close brief −" : ("Inspect brief + (" + scenarioTotal + " scenarios · " + noteTotal + " notes)")
            });
            if (focusInspectId && org.id === focusInspectId) {
              focusTarget = inspectBtn;
            }
            var pinABtn = el("button", { type: "button", className: "st-action-btn", textContent: "Slot A" });
            var pinBBtn = el("button", { type: "button", className: "st-action-btn", textContent: "Slot B" });
            inspectBtn.addEventListener("click", function () { state.expanded[org.id] = !state.expanded[org.id]; renderDirectory(org.id); });
            pinABtn.addEventListener("click", function () {
              state.slotA = org.id;
              if (selectA) selectA.value = org.id;
              renderComparator();
              syncUrlState();
              var wb = document.getElementById("lo-workbench");
              if (wb && wb.scrollIntoView) wb.scrollIntoView({ behavior: "smooth", block: "start" });
            });
            pinBBtn.addEventListener("click", function () {
              state.slotB = org.id;
              if (selectB) selectB.value = org.id;
              renderComparator();
              syncUrlState();
              var wb = document.getElementById("lo-workbench");
              if (wb && wb.scrollIntoView) wb.scrollIntoView({ behavior: "smooth", block: "start" });
            });
            var rowActions = buildPaperActionLinks(org, false);
            rowActions.push(inspectBtn, pinABtn, pinBBtn);
            var rowWrap = el("div", { className: isOpen ? "lo-dir-item is-open" : "lo-dir-item" });
            var rowLine = el("div", { className: "lo-dir-row" }, [
              el("div", { className: "lo-dir-code" }, [
                el("span", { className: pipCls, "aria-hidden": "true" }),
                " " + (org.cohort === "main_ai_lab" ? "AI Lab" : "Safety")
              ]),
              el("div", { className: "lo-dir-main" }, [
                el("h3", { className: "lo-dir-name", textContent: org.name }),
                el("p", { className: "lo-dir-sub", textContent: org.region + " · " + org.subsector_label + (org.key_teams_or_leads ? " · " + org.key_teams_or_leads : "") }),
                el("p", { className: "lo-dir-role", textContent: org.current_focus || org.specialized_future_role || "" })
              ]),
              el("div", { className: "lo-dir-readiness" }, [
                el("span", { className: "lo-readiness-tag", textContent: activeScenario.code }),
                buildPipMeter(ov.readiness)
              ]),
              el("div", { className: "lo-dir-actions" }, rowActions)
            ]);
            rowWrap.appendChild(rowLine);
            if (isOpen) {
              rowWrap.appendChild(buildExpandedDrawer(org));
            }
            rowsHost.appendChild(rowWrap);
          })(filtered[r]);
        }
      }
      if (moreWrap && moreBtn) {
        var remaining = filtered.length - shownCount;
        if (remaining > 0) { moreWrap.hidden = false; moreBtn.textContent = "Show " + Math.min(PAGE_STEP, remaining) + " more (" + remaining + " remaining)"; } else {
          moreWrap.hidden = true;
        }
      }
      if (focusTarget && typeof focusTarget.focus === "function") {
        focusTarget.focus();
      }
    }

    readUrlState();
    if (scenarioBar) {
      clearChildren(scenarioBar);
      for (var idx = 0; idx < scenarios.length; idx++) {
        (function (scen, scenIdx) {
          var isInitActive = scen.id === state.scenarioId;
          var li = el("li");
          var btn = el(
            "button",
            {
              type: "button",
              className: isInitActive ? "st-station-btn is-active" : "st-station-btn",
              "data-scenario-id": scen.id,
              "aria-pressed": isInitActive ? "true" : "false",
              tabindex: isInitActive ? "0" : "-1"
            },
            [
              el("span", { className: "st-pip", "aria-hidden": "true" }),
              " " + scen.title
            ]
          );
          btn.addEventListener("click", function () {
            state.scenarioId = scen.id;
            renderScenarioControls(false);
            renderComparator();
            renderDirectory();
            syncUrlState();
          });
          btn.addEventListener("keydown", function (ev) {
            var nextIdx = stepIndex(scenIdx, scenarios.length, ev && ev.key);
            if (nextIdx >= 0) {
              ev.preventDefault();
              state.scenarioId = scenarios[nextIdx].id;
              renderScenarioControls(true);
              renderComparator();
              renderDirectory();
              syncUrlState();
            }
          });
          li.appendChild(btn);
          scenarioBar.appendChild(li);
        })(scenarios[idx], idx);
      }
    }
    populateSelects();
    populateRegions();
    syncFilterInputs(false);
    renderScenarioControls(false);
    renderComparator();
    renderDirectory();
    syncUrlState();

    if (selectA) {
      selectA.addEventListener("change", function () { state.slotA = selectA.value; renderComparator(); syncUrlState(); });
    }
    if (selectB) {
      selectB.addEventListener("change", function () { state.slotB = selectB.value; renderComparator(); syncUrlState(); });
    }
    if (swapBtn) {
      swapBtn.addEventListener("click", function () {
        var tmp = state.slotA;
        state.slotA = state.slotB;
        state.slotB = tmp;
        if (selectA) selectA.value = state.slotA;
        if (selectB) selectB.value = state.slotB;
        renderComparator();
        syncUrlState();
      });
    }
    if (copyBtn) {
      copyBtn.addEventListener("click", function () {
        syncUrlState();
        var href = (typeof window !== "undefined" && window.location && window.location.href) ? window.location.href : "";
        if (typeof navigator !== "undefined" && navigator.clipboard && navigator.clipboard.writeText && href) {
          navigator.clipboard.writeText(href).then(function () {
            if (copyStatus) copyStatus.textContent = "Link copied";
          }, function () {
            if (copyStatus) copyStatus.textContent = "Share URL updated in address bar";
          });
        } else if (copyStatus) {
          copyStatus.textContent = "Share URL updated in address bar";
        }
      });
    }
    if (cohortBar) {
      var cBtns = cohortBar.querySelectorAll("button[data-cohort]");
      for (var c = 0; c < cBtns.length; c++) {
        (function (btn, cIdx) {
          btn.addEventListener("click", function () {
            state.cohort = btn.getAttribute("data-cohort") || "all";
            state.limit = PAGE_STEP;
            syncFilterInputs(false);
            renderDirectory();
            syncUrlState();
          });
          btn.addEventListener("keydown", function (ev) {
            var nextC = stepIndex(cIdx, cBtns.length, ev && ev.key);
            if (nextC >= 0) {
              ev.preventDefault();
              state.cohort = cBtns[nextC].getAttribute("data-cohort") || "all";
              state.limit = PAGE_STEP;
              syncFilterInputs(true);
              renderDirectory();
              syncUrlState();
            }
          });
        })(cBtns[c], c);
      }
    }
    if (searchInput) {
      searchInput.addEventListener("input", function () { state.query = searchInput.value || ""; state.limit = PAGE_STEP; renderDirectory(); syncUrlState(); });
    }
    if (regionSelect) {
      regionSelect.addEventListener("change", function () { state.region = regionSelect.value || "all"; state.limit = PAGE_STEP; renderDirectory(); syncUrlState(); });
    }
    if (paperSelect) {
      paperSelect.addEventListener("change", function () { state.paperFilter = paperSelect.value || "all"; state.limit = PAGE_STEP; renderDirectory(); syncUrlState(); });
    }
    if (sortSelect) {
      sortSelect.addEventListener("change", function () { state.sort = sortSelect.value || "index"; renderDirectory(); syncUrlState(); });
    }
    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        state.cohort = "all";
        state.region = "all";
        state.paperFilter = "all";
        state.sort = "index";
        state.query = "";
        state.limit = PAGE_STEP;
        syncFilterInputs(false);
        renderDirectory();
        syncUrlState();
      });
    }
    if (moreBtn) {
      moreBtn.addEventListener("click", function () { state.limit += PAGE_STEP; renderDirectory(); });
    }
  }
  function boot() { var bundle = parseBundle(); if (!bundle) return; initLedgerDomains(bundle.ledger_societal_domains || bundle.ledger_domains); initWorkbenchAndDirectory(bundle); }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
