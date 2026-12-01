/* Collective Intelligence Network — Shared Horizon Coalition Plan & World-Meter Workbench
 * Progressive enhancement for /labs/shared-horizon/.
 * Strict DOM attribute, textContent, and style updates only; zero unsafe markup injection or network calls.
 */
(function () {
  "use strict";

  var ROLE_HEX_TO_ATLAS = {
    "citizen": "general_public",
    "official": "public_official",
    "researcher": "alignment_safety",
    "lab": "frontier_lab",
    "builder": "builder",
    "civil-society": "civil_society"
  };

  var ROLE_LABELS = {
    "general_public": "01 · Citizen",
    "public_official": "02 · Public Official",
    "alignment_safety": "03 · Safety Researcher",
    "frontier_lab": "04 · Frontier Lab",
    "builder": "05 · Independent Builder",
    "civil_society": "06 · Civil Society & Co-ops"
  };

  var ROLE_ORDER = [
    "general_public",
    "public_official",
    "alignment_safety",
    "frontier_lab",
    "builder",
    "civil_society"
  ];

  var BASELINE_METERS = {
    oversight: 0,
    trust: 0,
    concentration: 6,
    pace: 3
  };

  var METER_RANGES = {
    oversight: { min: -4, max: 16, label: "Human Oversight" },
    trust: { min: -4, max: 16, label: "Public Trust" },
    concentration: { min: -6, max: 10, label: "Compute Concentration" },
    pace: { min: -4, max: 8, label: "Capability Pace" }
  };

  var SAMPLE_FALLBACK_MOVES = [
    {
      id: "sample.general_public.non-profiling-feed-and-provenance",
      r: "general_public",
      t: "Ask for a non-profiling feed and verify media provenance",
      d: "Switch your social apps to a chronological feed under digital services rules. Check Content Credentials on shared images before passing them along, and join a local civic deliberation this week.",
      st: [
        "Switch social and video apps to chronological non-profiling feeds in settings.",
        "Inspect Content Credentials on shared images and clips before forwarding them.",
        "Join one local neighbourhood, cooperative, or civic assembly meeting this month."
      ],
      e: { oversight: 1, trust: 2, concentration: 0, pace: 0 },
      src: "C2PA v2.1 & EU DSA Art. 38",
      u: ""
    },
    {
      id: "sample.public_official.procurement-agent-identity",
      r: "public_official",
      t: "Require accountable agent identity and audit trails in procurement",
      d: "Add clear procurement language when buying automated systems. Require vendors to bind each agent to a named human principal and log every action that crosses a system boundary.",
      st: [
        "Require public software tenders to bind every automated agent to a named human principal.",
        "Mandate signed boundary logs and open state-machine receipts on agency systems.",
        "Publish plain-language appeal paths so residents can contest automated decisions."
      ],
      e: { oversight: 2, trust: 1, concentration: 0, pace: 0 },
      src: "NIST AI RMF 1.0 & OMB M-24-10",
      u: ""
    },
    {
      id: "sample.alignment_safety.untrusted-monitor-control",
      r: "alignment_safety",
      t: "Run untrusted-monitor control evaluations before deployment",
      d: "Test whether a smaller trusted monitor catches covert actions or preference leakage in a frontier agent before deployment.",
      st: [
        "Run adversarial AI Control trials where a smaller trusted monitor inspects proposed tool calls.",
        "Keep grading rubrics and decoy checks inside an isolated evaluation harness.",
        "Publish negative findings and oversight limits openly before deployment."
      ],
      e: { oversight: 2, trust: 0, concentration: 0, pace: -1 },
      src: "Greenblatt et al. (arXiv:2312.06942) & UK AISI Inspect",
      u: ""
    },
    {
      id: "sample.frontier_lab.pre-deployment-thresholds",
      r: "frontier_lab",
      t: "Publish pre-deployment capability thresholds and agent identity bindings",
      d: "Commit to publishing red-line capability thresholds ahead of release. Grant independent evaluators sandbox access, and attach cryptographic workload identity to external agent calls.",
      st: [
        "Publish red-line capability thresholds and pause triggers before training runs finish.",
        "Provide independent safety researchers clean-room sandbox access without veto clauses.",
        "Attach expiring workload credentials and audit post-training runs for hidden triggers."
      ],
      e: { oversight: 2, trust: 2, concentration: 0, pace: 0 },
      src: "Frontier AI Safety Commitments (2024)",
      u: ""
    },
    {
      id: "sample.builder.capability-sandboxes-and-receipts",
      r: "builder",
      t: "Run local assistants in capability sandboxes with exportable receipts",
      d: "Confine tool-calling agents to explicit folder and network leases, and export signed action logs users can inspect.",
      st: [
        "Lock allowed write targets from static tool schemas before reading untrusted pages.",
        "Strip fallback hints from host permission denials and enforce process SQL ceilings.",
        "Export signed local action receipts that households and auditors can verify offline."
      ],
      e: { oversight: 2, trust: 0, concentration: -1, pace: 0 },
      src: "WASI Capabilities, in-toto & CapLite (arXiv:2611.17115)",
      u: ""
    },
    {
      id: "sample.civil_society.workplace-guardrails-and-data-trusts",
      r: "civil_society",
      t: "Negotiate workplace AI guardrails and pool cooperative data trusts",
      d: "Use collective bargaining and cooperative governance so unions, newsrooms, and co-ops audit workplace algorithms and govern member datasets together.",
      st: [
        "Bargain for worker sign-off and open audit logs before workplace automation goes live.",
        "Lock cooperative purchasing signatures to exact supplier, item digest, and spending cap.",
        "Pool member datasets inside democratically governed cooperatives with clean exit rights."
      ],
      e: { oversight: 1, trust: 2, concentration: -1, pace: 0 },
      src: "ILO (2023), ICA & You et al. (arXiv:2611.25821)",
      u: ""
    }
  ];

  function clearChildren(el) {
    while (el && el.firstChild) {
      el.removeChild(el.firstChild);
    }
  }

  function clamp(val, lo, hi) {
    if (val < lo) return lo;
    if (val > hi) return hi;
    return val;
  }

  function formatSigned(n) {
    return (n > 0 ? "+" : "") + String(n);
  }

  function formatEffectsBadge(eff) {
    if (!eff || typeof eff !== "object") return "Balanced safeguard";
    var labels = {
      oversight: "Oversight",
      trust: "Public Trust",
      concentration: "Concentration",
      pace: "Pace"
    };
    var parts = [];
    ["oversight", "trust", "concentration", "pace"].forEach(function (k) {
      var v = typeof eff[k] === "number" ? eff[k] : 0;
      if (v !== 0) {
        parts.push(labels[k] + " " + formatSigned(v));
      }
    });
    return parts.length ? parts.join(" · ") : "Balanced safeguard";
  }

  function initWorkbench() {
    var bench = document.getElementById("sh-workbench-section");
    if (!bench) return;

    var liveExplorer = document.getElementById("sh-live-explorer");
    var deckPreview = document.getElementById("sh-deck-preview");
    var explorerGrid = document.getElementById("sh-explorer-grid");

    var catalogById = {};
    var catalogByTitle = {};
    var firstCardByRole = {};

    var seedUrls = {};
    try {
      var rawSeeds = bench.getAttribute("data-seed-urls") || "{}";
      var parsedSeeds = JSON.parse(rawSeeds);
      if (parsedSeeds && typeof parsedSeeds === "object") {
        seedUrls = parsedSeeds;
      }
    } catch (errSeed) {
      seedUrls = {};
    }

    if (deckPreview) {
      var sampleEls = Array.prototype.slice.call(
        deckPreview.querySelectorAll(".sh-sample-card[data-item-id]")
      );
      sampleEls.forEach(function (el) {
        var sid = el.getAttribute("data-item-id") || "";
        var surl = el.getAttribute("data-source-url") || "";
        if (sid && surl) {
          seedUrls[sid] = surl;
        }
      });
    }

    SAMPLE_FALLBACK_MOVES.forEach(function (m) {
      var clone = {
        id: m.id,
        r: m.r,
        t: m.t,
        d: m.d,
        st: Array.isArray(m.st) ? m.st.slice() : [],
        e: m.e || {},
        src: m.src || "Primary source",
        u: seedUrls[m.id] || m.u || ""
      };
      catalogById[clone.id] = clone;
      catalogByTitle[clone.t.toLowerCase()] = clone;
      if (!firstCardByRole[clone.r]) firstCardByRole[clone.r] = clone;
    });

    if (liveExplorer) {
      try {
        var parsed = JSON.parse(liveExplorer.getAttribute("data-atlas-catalog") || "{}");
        if (parsed && Array.isArray(parsed.items)) {
          parsed.items.forEach(function (it, idx) {
            if (!it || it.k !== "card") return;
            var id = it.kid || it.id || ("atlas.card." + String(idx));
            var steps = Array.isArray(it.st) && it.st.length
              ? it.st
              : (it.s ? [it.s] : []);
            var norm = {
              id: id,
              r: it.r || "general_public",
              t: it.t || "Verified move",
              d: it.d || "",
              st: steps,
              e: it.e || {},
              src: it.src || "Primary source",
              u: it.u || ""
            };
            catalogById[id] = norm;
            catalogByTitle[norm.t.toLowerCase()] = norm;
          });
        }
      } catch (err) {
        // Keep static fallback moves if inline catalog cannot parse.
      }
    }

    var selectedIds = [];
    var selectedMap = {};

    var presetBtns = Array.prototype.slice.call(
      bench.querySelectorAll("[data-bench-preset]")
    );
    var clearBtn = document.getElementById("sh-bench-clear");
    var copyBtn = document.getElementById("sh-bench-copy");
    var copyStatus = document.getElementById("sh-bench-copy-status");
    var verdictEl = document.getElementById("sh-bench-verdict");
    var countEl = document.getElementById("sh-bench-count");
    var planListEl = document.getElementById("sh-bench-plan-list");
    var roleChips = Array.prototype.slice.call(
      bench.querySelectorAll("[data-bench-role-chip]")
    );

    var meterEls = {};
    ["oversight", "trust", "concentration", "pace"].forEach(function (k) {
      meterEls[k] = {
        bar: document.getElementById("sh-meter-bar-" + k),
        fill: document.getElementById("sh-meter-fill-" + k),
        val: document.getElementById("sh-meter-val-" + k)
      };
    });

    function isSelected(id) {
      return Boolean(selectedMap[id]);
    }

    function addMove(move) {
      if (!move || !move.id || selectedMap[move.id]) return;
      selectedMap[move.id] = move;
      selectedIds.push(move.id);
    }

    function removeMove(id) {
      if (!selectedMap[id]) return;
      delete selectedMap[id];
      selectedIds = selectedIds.filter(function (x) { return x !== id; });
    }

    function toggleMove(move) {
      if (!move || !move.id) return;
      if (isSelected(move.id)) {
        removeMove(move.id);
      } else {
        addMove(move);
      }
      syncAllCardButtons();
      renderWorkbench("");
    }

    function applyPreset(presetName) {
      selectedIds = [];
      selectedMap = {};
      if (presetName === "solo") {
        addMove(firstCardByRole.general_public);
      } else if (presetName === "pair") {
        addMove(firstCardByRole.builder);
        addMove(firstCardByRole.alignment_safety);
      } else if (presetName === "full") {
        ROLE_ORDER.forEach(function (rk) {
          addMove(firstCardByRole[rk]);
        });
      }
      presetBtns.forEach(function (btn) {
        var match = btn.getAttribute("data-bench-preset") === presetName;
        btn.classList.toggle("is-active", match);
        btn.setAttribute("aria-pressed", match ? "true" : "false");
      });
      syncAllCardButtons();
      renderWorkbench("");
    }

    function clearPresetHighlight() {
      presetBtns.forEach(function (btn) {
        btn.classList.remove("is-active");
        btn.setAttribute("aria-pressed", "false");
      });
    }

    function computeTotals() {
      var totals = {
        oversight: BASELINE_METERS.oversight,
        trust: BASELINE_METERS.trust,
        concentration: BASELINE_METERS.concentration,
        pace: BASELINE_METERS.pace
      };
      var activeRoles = {};
      selectedIds.forEach(function (id) {
        var m = selectedMap[id];
        if (!m) return;
        activeRoles[m.r] = (activeRoles[m.r] || 0) + 1;
        var eff = m.e || {};
        ["oversight", "trust", "concentration", "pace"].forEach(function (k) {
          if (typeof eff[k] === "number") {
            totals[k] += eff[k];
          }
        });
      });
      return {
        totals: totals,
        activeRoles: activeRoles,
        roleCount: Object.keys(activeRoles).length
      };
    }

    function buildDiagnostic(summary) {
      var moveCount = selectedIds.length;
      var roleCount = summary.roleCount;
      var t = summary.totals;
      if (moveCount === 0) {
        return "Baseline drift (0 moves active across 0 roles): without coordinated moves, compute concentration (+6) and uninspected deployment pace (+3) outrun public oversight (0). Add moves from the cards above or select a preset.";
      }
      var missing = [];
      ROLE_ORDER.forEach(function (rk) {
        if (!summary.activeRoles[rk]) {
          missing.push((ROLE_LABELS[rk] || rk).replace(/^0\d\s·\s/, ""));
        }
      });
      if (roleCount === 1) {
        return "Isolated effort (" + String(moveCount) + " move" + (moveCount === 1 ? "" : "s") + ", 1 role): local habits protect one household or team, while missing roles (" + missing.slice(0, 3).join(", ") + " and others) leave cloud concentration (" + formatSigned(t.concentration) + ") intact.";
      }
      if (roleCount <= 3) {
        return "Partial alliance (" + String(moveCount) + " moves across " + String(roleCount) + " roles): oversight rises to " + formatSigned(t.oversight) + ", yet gaps in " + missing.join(", ") + " leave procurement, workplace, or independent audit loops incomplete.";
      }
      if (roleCount < 6 || t.oversight < 8 || t.concentration > 4) {
        var gapNote = missing.length ? " Bring in " + missing.join(" and ") + " to close the remaining boundary gap." : " Add one more high-oversight or anti-concentration move to cross the Shared Horizon threshold.";
        return "Broadening coalition (" + String(moveCount) + " moves across " + String(roleCount) + " of 6 roles): oversight reaches " + formatSigned(t.oversight) + " and public trust reaches " + formatSigned(t.trust) + "." + gapNote;
      }
      return "Shared Horizon threshold reached (" + String(moveCount) + " moves across all 6 roles): household vaults, public procurement, control audits, lab firewalls, local sandboxes, and cooperative rules interlock (Oversight " + formatSigned(t.oversight) + ", Public Trust " + formatSigned(t.trust) + ", Concentration " + formatSigned(t.concentration) + ").";
    }

    function renderWorkbench(statusOverride) {
      var summary = computeTotals();
      var t = summary.totals;

      ["oversight", "trust", "concentration", "pace"].forEach(function (k) {
        var cfg = METER_RANGES[k];
        var mEl = meterEls[k];
        if (!mEl || !cfg) return;
        var clamped = clamp(t[k], cfg.min, cfg.max);
        var pct = Math.round(((clamped - cfg.min) / (cfg.max - cfg.min)) * 100);
        var textVal = formatSigned(t[k]);
        if (mEl.val) {
          mEl.val.textContent = textVal;
        }
        if (mEl.fill) {
          mEl.fill.style.width = String(pct) + "%";
        }
        if (mEl.bar) {
          mEl.bar.setAttribute("aria-valuenow", String(clamped));
          mEl.bar.setAttribute("aria-valuetext", cfg.label + ": " + textVal);
        }
      });

      roleChips.forEach(function (chip) {
        var rk = chip.getAttribute("data-bench-role-chip") || "";
        var cnt = summary.activeRoles[rk] || 0;
        chip.classList.toggle("is-covered", cnt > 0);
        var badge = chip.querySelector(".sh-role-chip-count");
        if (badge) {
          badge.textContent = cnt > 0 ? ("(" + String(cnt) + ")") : "(0)";
        }
      });

      if (countEl) {
        countEl.textContent = String(selectedIds.length) + " move" + (selectedIds.length === 1 ? "" : "s") + " · " + String(summary.roleCount) + " of 6 roles active";
      }

      if (verdictEl) {
        verdictEl.textContent = buildDiagnostic(summary);
      }

      if (planListEl) {
        clearChildren(planListEl);
        if (!selectedIds.length) {
          var emptyLi = document.createElement("li");
          emptyLi.className = "sh-plan-empty";
          emptyLi.textContent = "No moves committed yet. Use '+ Add to coalition plan' on any action card above, or click a preset button to inspect concrete steps.";
          planListEl.appendChild(emptyLi);
        } else {
          selectedIds.forEach(function (id) {
            var move = selectedMap[id];
            if (!move) return;
            var li = document.createElement("li");
            li.className = "sh-plan-item";

            var top = document.createElement("div");
            top.className = "sh-plan-item-head";

            var roleSpan = document.createElement("span");
            roleSpan.className = "sh-role-tag";
            roleSpan.textContent = ROLE_LABELS[move.r] || move.r;
            top.appendChild(roleSpan);

            var effSpan = document.createElement("span");
            effSpan.className = "sh-plan-eff";
            effSpan.textContent = formatEffectsBadge(move.e);
            top.appendChild(effSpan);

            var rmBtn = document.createElement("button");
            rmBtn.setAttribute("type", "button");
            rmBtn.className = "filter-pill sh-plan-remove";
            rmBtn.setAttribute("aria-label", "Remove move from coalition plan: " + move.t);
            rmBtn.textContent = "Remove";
            rmBtn.addEventListener("click", function () {
              clearPresetHighlight();
              removeMove(move.id);
              syncAllCardButtons();
              renderWorkbench("");
            });
            top.appendChild(rmBtn);
            li.appendChild(top);

            var titleEl = document.createElement("h4");
            titleEl.className = "sh-plan-title";
            titleEl.textContent = move.t;
            li.appendChild(titleEl);

            if (Array.isArray(move.st) && move.st.length) {
              var stepsOl = document.createElement("ol");
              stepsOl.className = "sh-plan-steps";
              move.st.forEach(function (stepText) {
                var sLi = document.createElement("li");
                sLi.textContent = stepText;
                stepsOl.appendChild(sLi);
              });
              li.appendChild(stepsOl);
            }

            var srcLine = document.createElement("p");
            srcLine.className = "sh-plan-source";
            var srcStrong = document.createElement("strong");
            srcStrong.textContent = "Verified source: ";
            srcLine.appendChild(srcStrong);
            if (move.u && /^https:/i.test(move.u)) {
              var link = document.createElement("a");
              link.href = move.u;
              link.rel = "noopener";
              link.textContent = move.src || move.u;
              srcLine.appendChild(link);
            } else {
              srcLine.appendChild(document.createTextNode(move.src || "Primary source"));
            }
            li.appendChild(srcLine);

            planListEl.appendChild(li);
          });
        }
      }

      if (copyStatus && typeof statusOverride === "string") {
        copyStatus.textContent = statusOverride;
      }
    }

    function resolveMoveForCardEl(cardEl, idx) {
      var explicitId = cardEl.getAttribute("data-item-id");
      if (explicitId && catalogById[explicitId]) {
        return catalogById[explicitId];
      }
      var heading = cardEl.querySelector("h3, h4");
      var titleText = heading ? (heading.textContent || "").trim() : "";
      if (titleText && catalogByTitle[titleText.toLowerCase()]) {
        return catalogByTitle[titleText.toLowerCase()];
      }
      var rawRole = cardEl.getAttribute("data-role") || "general_public";
      var atlasRole = ROLE_HEX_TO_ATLAS[rawRole] || rawRole;
      var bodyEl = cardEl.querySelector(".sh-move-body");
      var stepEl = cardEl.querySelector(".sh-atlas-step");
      var srcLink = cardEl.querySelector(".sh-source a");
      var fallbackId = "dom.card." + atlasRole + "." + String(idx) + "." + titleText.slice(0, 28).toLowerCase().replace(/[^a-z0-9]+/g, "-");
      if (!catalogById[fallbackId]) {
        catalogById[fallbackId] = {
          id: fallbackId,
          r: atlasRole,
          t: titleText || "Verified move",
          d: bodyEl ? (bodyEl.textContent || "").trim() : "",
          st: stepEl ? [(stepEl.textContent || "").replace(/^First step:\s*/i, "").trim()] : [],
          e: { oversight: 1, trust: 1, concentration: 0, pace: 0 },
          src: srcLink ? (srcLink.textContent || "").trim() : "Primary source",
          u: srcLink ? (srcLink.getAttribute("href") || "") : ""
        };
      }
      return catalogById[fallbackId];
    }

    function decorateCardContainer(container) {
      if (!container) return;
      var cards = Array.prototype.slice.call(
        container.querySelectorAll(".sh-sample-card, .sh-atlas-item[data-kind='card']")
      );
      cards.forEach(function (cardEl, idx) {
        var move = resolveMoveForCardEl(cardEl, idx);
        if (!move) return;
        cardEl.setAttribute("data-bench-move-id", move.id);
        var existing = cardEl.querySelector(".sh-bench-toggle-btn");
        if (!existing) {
          var wrap = document.createElement("div");
          wrap.className = "sh-card-bench-row";
          var btn = document.createElement("button");
          btn.setAttribute("type", "button");
          btn.className = "filter-pill sh-bench-toggle-btn";
          btn.setAttribute("data-move-id", move.id);
          btn.addEventListener("click", function () {
            clearPresetHighlight();
            toggleMove(move);
          });
          wrap.appendChild(btn);
          cardEl.appendChild(wrap);
          existing = btn;
        }
        var active = isSelected(move.id);
        existing.classList.toggle("is-active", active);
        existing.setAttribute("aria-pressed", active ? "true" : "false");
        existing.textContent = active ? "In coalition plan" : "+ Add to coalition plan";
        cardEl.classList.toggle("is-in-bench", active);
      });
    }

    function syncAllCardButtons() {
      decorateCardContainer(deckPreview);
      decorateCardContainer(explorerGrid);
    }

    function buildPlainTextPlan() {
      var summary = computeTotals();
      var lines = [
        "SHARED HORIZON — PERSONAL & COALITION ACTION PLAN",
        "Roles covered: " + String(summary.roleCount) + " of 6 | Moves committed: " + String(selectedIds.length),
        "World meters: Human Oversight " + formatSigned(summary.totals.oversight) +
          " | Public Trust " + formatSigned(summary.totals.trust) +
          " | Compute Concentration " + formatSigned(summary.totals.concentration) +
          " | Capability Pace " + formatSigned(summary.totals.pace),
        ""
      ];
      selectedIds.forEach(function (id, i) {
        var m = selectedMap[id];
        if (!m) return;
        lines.push(String(i + 1) + ". [" + (ROLE_LABELS[m.r] || m.r) + "] " + m.t);
        lines.push("   Effects: " + formatEffectsBadge(m.e));
        if (Array.isArray(m.st)) {
          m.st.forEach(function (s, sIdx) {
            lines.push("   Step " + String(sIdx + 1) + ": " + s);
          });
        }
        lines.push("   Source: " + (m.src || "Primary source") + (m.u ? " (" + m.u + ")" : ""));
        lines.push("");
      });
      return lines.join("\n");
    }

    presetBtns.forEach(function (btn, idx) {
      btn.addEventListener("click", function () {
        applyPreset(btn.getAttribute("data-bench-preset") || "full");
      });
      btn.addEventListener("keydown", function (ev) {
        var nextIdx = -1;
        if (ev.key === "ArrowRight") nextIdx = (idx + 1) % presetBtns.length;
        else if (ev.key === "ArrowLeft") nextIdx = (idx - 1 + presetBtns.length) % presetBtns.length;
        else if (ev.key === "Home") nextIdx = 0;
        else if (ev.key === "End") nextIdx = presetBtns.length - 1;
        if (nextIdx !== -1 && presetBtns[nextIdx]) {
          ev.preventDefault();
          presetBtns[nextIdx].focus();
        }
      });
    });

    if (clearBtn) {
      clearBtn.addEventListener("click", function () {
        clearPresetHighlight();
        selectedIds = [];
        selectedMap = {};
        syncAllCardButtons();
        renderWorkbench("Cleared coalition plan.");
      });
    }

    if (copyBtn) {
      copyBtn.addEventListener("click", function () {
        if (!selectedIds.length) {
          renderWorkbench("Add at least one move before copying an action plan.");
          return;
        }
        var text = buildPlainTextPlan();
        if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
          navigator.clipboard.writeText(text).then(function () {
            renderWorkbench("Copied " + String(selectedIds.length) + "-move plain-text action plan to your clipboard.");
          }).catch(function () {
            renderWorkbench("Action plan ready above (" + String(selectedIds.length) + " moves); select and copy directly.");
          });
        } else {
          renderWorkbench("Action plan ready above (" + String(selectedIds.length) + " moves); select and copy directly.");
        }
      });
    }

    if (explorerGrid && typeof MutationObserver === "function") {
      var isDecorating = false;
      var observer = new MutationObserver(function () {
        if (isDecorating) return;
        isDecorating = true;
        decorateCardContainer(explorerGrid);
        isDecorating = false;
      });
      observer.observe(explorerGrid, { childList: true });
    }

    // Start with the full 6-role coalition preset so visitors immediately see cross-role interlocking effects.
    applyPreset("full");
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initWorkbench);
  } else {
    initWorkbench();
  }
})();
