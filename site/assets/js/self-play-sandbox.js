// cintnet.org: Interactive Self-Play & Somatic-Ledger Sandbox (/labs/self-play-sandbox/)
// Calibrated to m127 (Somatic-Ledger Wearable) and m128 (ASLC-Loop) 8-seed deterministic suites.
// Progressive enhancement only: static HTML renders baseline trajectories without JS.
// Strict DOM safety: zero raw HTML injection, dynamic evaluation, or network requests.
(function () {
  "use strict";

  var K_BOLTZMANN = 1.380649e-23;
  var T_SKIN_KELVIN = 310.15;
  var V_AMP_RMS = 1.8e-6 / 6.6;
  var BW_HZ = 70.0;
  var Z_IN_OHM = 1.0e9;
  var CMRR_LIN = Math.pow(10.0, 110.0 / 20.0);
  var V_CM_RMS = 0.050;
  var IMBALANCE_FRAC = 0.15;
  var SIG_DC_BIO_V = 80.0e-6;

  // Shared cross-panel bridge state (Panel B wearable state -> Panel A seed contamination)
  var bridge = {
    estimatedEps: 6,
    summaryText: "Tier-3 6-Zone, f=3/6, 37.5 dB gel",
    onWearableChange: null,
    activateFromPanelB: null
  };

  function clamp(val, lo, hi) {
    return Math.min(hi, Math.max(lo, val));
  }

  function fmt1(val) {
    return (Math.round(val * 10) / 10).toFixed(1);
  }

  function fmt2(val) {
    return (Math.round(val * 100) / 100).toFixed(2);
  }

  function fmt3(val) {
    return (Math.round(val * 1000) / 1000).toFixed(3);
  }

  function fmtInt(val) {
    var n = Math.round(val);
    return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  }

  function interpPiecewise(knots, x, logY) {
    if (x <= knots[0][0]) return knots[0][1];
    var last = knots.length - 1;
    if (x >= knots[last][0]) return knots[last][1];
    for (var i = 0; i < last; i++) {
      var x0 = knots[i][0];
      var x1 = knots[i + 1][0];
      if (x >= x0 && x <= x1) {
        var t = (x - x0) / (x1 - x0);
        var y0 = knots[i][1];
        var y1 = knots[i + 1][1];
        if (logY) {
          var ly0 = Math.log(Math.max(1e-4, y0));
          var ly1 = Math.log(Math.max(1e-4, y1));
          return Math.exp(ly0 + t * (ly1 - ly0));
        }
        return y0 + t * (y1 - y0);
      }
    }
    return knots[last][1];
  }

  function bindSegmentedKeyboardNav(buttons) {
    buttons.forEach(function (btn, idx) {
      btn.addEventListener("keydown", function (ev) {
        var key = ev && ev.key ? ev.key : "";
        var nextIdx = -1;
        if (key === "ArrowRight" || key === "ArrowDown") {
          nextIdx = (idx + 1) % buttons.length;
        } else if (key === "ArrowLeft" || key === "ArrowUp") {
          nextIdx = (idx - 1 + buttons.length) % buttons.length;
        } else if (key === "Home") {
          nextIdx = 0;
        } else if (key === "End") {
          nextIdx = buttons.length - 1;
        }
        if (nextIdx < 0) return;
        if (ev && typeof ev.preventDefault === "function") ev.preventDefault();
        var target = buttons[nextIdx];
        if (target && typeof target.focus === "function") {
          target.focus();
        }
      });
    });
  }

  function setGroupPressed(buttons, attrName, activeValue) {
    buttons.forEach(function (btn) {
      var val = btn.getAttribute(attrName) || "";
      var match = val === activeValue;
      btn.classList.toggle("is-active", match);
      btn.setAttribute("aria-pressed", match ? "true" : "false");
    });
  }

  // ------------------------------------------------------------------
  // Panel A: Recursive Synthetic Self-Play & Model Collapse Explorer (m128)
  // ------------------------------------------------------------------
  function initCollapsePanel() {
    var panel = document.getElementById("sim-panel-collapse");
    if (!panel) return;

    var genInput = document.getElementById("sps-a-gen");
    var alphaInput = document.getElementById("sps-a-alpha");
    var epsInput = document.getElementById("sps-a-eps");
    var batchInput = document.getElementById("sps-a-batch");
    var oracleBtn = document.getElementById("sps-a-oracle-btn");
    var activeBtn = document.getElementById("sps-a-active-btn");
    var coupleBtn = document.getElementById("sps-a-couple-btn");

    if (!genInput || !alphaInput || !epsInput || !batchInput || !oracleBtn || !activeBtn) return;

    var genOut = document.getElementById("sps-a-gen-out");
    var alphaOut = document.getElementById("sps-a-alpha-out");
    var epsOut = document.getElementById("sps-a-eps-out");
    var batchOut = document.getElementById("sps-a-batch-out");
    var oracleStateEl = document.getElementById("sps-a-oracle-state");
    var activeStateEl = document.getElementById("sps-a-active-state");
    var coupleStateEl = document.getElementById("sps-a-couple-state");
    var coupleHintEl = document.getElementById("sps-a-couple-hint");
    var modeTagEl = document.getElementById("sps-a-mode-tag");

    var gpuBtns = Array.prototype.slice.call(panel.querySelectorAll(".sps-gpu-btn"));
    var presetBtns = Array.prototype.slice.call(panel.querySelectorAll(".sim-preset-btn"));

    // Desktop SVG nodes
    var pathCfgD = document.getElementById("sps-a-path-cfg");
    var dotCfgD = document.getElementById("sps-a-dot-cfg");
    var lblCfgD = document.getElementById("sps-a-lbl-cfg");
    var genLineD = document.getElementById("sps-a-gen-line");
    var epsLineD = document.getElementById("sps-a-eps-line");
    var epsDotD = document.getElementById("sps-a-eps-dot");
    var epsLblD = document.getElementById("sps-a-eps-lbl");
    var gpuBarEphD = document.getElementById("sps-a-gpu-bar-eph");
    var gpuBarLblD = document.getElementById("sps-a-gpu-bar-lbl");
    var gpuBadgeD = document.getElementById("sps-a-gpu-badge");
    var gpuSubD = document.getElementById("sps-a-gpu-sub");

    // Mobile SVG nodes
    var pathCfgM = document.getElementById("sps-am-path-cfg");
    var dotCfgM = document.getElementById("sps-am-dot-cfg");
    var genLineM = document.getElementById("sps-am-gen-line");
    var epsLineM = document.getElementById("sps-am-eps-line");
    var epsDotM = document.getElementById("sps-am-eps-dot");
    var epsLblM = document.getElementById("sps-am-eps-lbl");
    var gpuBarEphM = document.getElementById("sps-am-gpu-bar-eph");
    var gpuBadgeM = document.getElementById("sps-am-gpu-badge");

    // KPI tiles & readout
    var kpiKl = document.getElementById("sps-a-kpi-kl");
    var kpiRecall = document.getElementById("sps-a-kpi-recall");
    var kpiOod = document.getElementById("sps-a-kpi-ood");
    var kpiGuard = document.getElementById("sps-a-kpi-guard");
    var kpiSave = document.getElementById("sps-a-kpi-save");
    var kpiCost = document.getElementById("sps-a-kpi-cost");
    var readoutBox = document.getElementById("sps-a-readout");
    var statusText = document.getElementById("sps-a-status-text");

    // Exact m128 Suite 1, 1B, 2, 5B anchors
    var KL_PURE = [[1, 0.79], [5, 30.35], [10, 64.43], [15, 182.61]];
    var KL_ORACLE_ONLY = [[1, 0.79], [5, 30.39], [10, 65.27], [15, 222.98]];
    var KL_ACCUM = [[1, 0.44], [5, 1.22], [10, 4.09], [15, 4.92]];
    var KL_PASSIVE15 = [[1, 0.41], [5, 1.56], [10, 3.16], [15, 3.89]];
    var KL_ASLC_SHAPE = [[1, 0.39 / 1.40], [5, 1.02 / 1.40], [10, 1.28 / 1.40], [15, 1.0]];

    var ALPHA_G15_KL = [[0, 14.57], [2, 7.23], [5, 3.90], [10, 2.12], [15, 1.40], [20, 1.01], [25, 0.82]];
    var ALPHA_G15_OOD = [[0, 91.30], [2, 91.85], [5, 91.73], [10, 91.88], [15, 91.77], [20, 91.87], [25, 91.43]];

    var GUARD_AUROC_KNOTS = [[0, 0.9981], [5, 0.9738], [10, 0.9042], [20, 0.3067], [25, 0.1724]];
    var GUARD_TPR_KNOTS = [[0, 100.0], [5, 80.83], [10, 53.75], [20, 7.50], [25, 5.42]];

    var RECALL_PURE = [[1, 100.0], [2, 54.0], [3, 18.0], [4, 3.0], [5, 0.0], [15, 0.0]];
    var RECALL_PASSIVE15 = [[1, 100.0], [5, 96.88], [10, 85.94], [15, 71.88]];
    var OOD_PURE = [[1, 73.45], [5, 0.0], [10, 0.07], [15, 0.15]];
    var OOD_ORACLE_ONLY = [[1, 73.06], [5, 0.02], [10, 0.05], [15, 0.06]];
    var OOD_PASSIVE15 = [[1, 79.71], [5, 66.73], [10, 47.30], [15, 32.56]];
    var OOD_ASLC_SHAPE = [[1, 89.51 / 91.77], [5, 91.74 / 91.77], [10, 91.71 / 91.77], [15, 1.0]];

    var GPUS = {
      t4: { label: "T4", cuPerHr: 1.96, tOh: 14.5, epsPerS: 42.0 },
      ada: { label: "Ada 24GB", cuPerHr: 4.82, tOh: 15.5, epsPerS: 115.0 },
      a100: { label: "A100", cuPerHr: 13.08, tOh: 17.0, epsPerS: 310.0 }
    };

    var state = {
      gen: 15,
      alpha: 15,
      oracle: true,
      active: true,
      eps: 0,
      batch: 1000,
      gpu: "a100",
      coupled: false
    };

    var presets = {
      pure_replace: { gen: 15, alpha: 0, oracle: false, active: false, eps: 0, batch: 1000, gpu: "a100" },
      oracle_only: { gen: 15, alpha: 0, oracle: true, active: false, eps: 0, batch: 1000, gpu: "a100" },
      full_loop: { gen: 15, alpha: 15, oracle: true, active: true, eps: 0, batch: 1000, gpu: "a100" },
      poison_cliff: { gen: 15, alpha: 15, oracle: true, active: true, eps: 20, batch: 5000, gpu: "a100" }
    };

    function isMeasuredKnot() {
      var genKnot = state.gen === 1 || state.gen === 5 || state.gen === 10 || state.gen === 15;
      var epsKnot = state.eps === 0 || state.eps === 5 || state.eps === 10 || state.eps === 20 || state.eps === 25;
      var alphaKnot = state.alpha === 0 || state.alpha === 2 || state.alpha === 5 || state.alpha === 10 || state.alpha === 15 || state.alpha === 20 || state.alpha === 25;
      if (state.coupled) return false;
      if (!genKnot || !epsKnot) return false;
      if (state.active && state.oracle && alphaKnot && state.eps === 0) return true;
      if (!state.active && state.alpha === 0 && state.eps === 0) return true;
      if (!state.active && state.oracle && state.alpha === 15 && state.eps === 0) return true;
      return false;
    }

    function evalCorpusAtGen(g, alphaPct, oracleOn, activeOn, epsPct) {
      var kl;
      var tailRecall;
      var oodAcc;

      if (activeOn) {
        var klG15 = interpPiecewise(ALPHA_G15_KL, alphaPct, true);
        kl = klG15 * interpPiecewise(KL_ASLC_SHAPE, g, false);
        tailRecall = 100.0;
        oodAcc = interpPiecewise(ALPHA_G15_OOD, alphaPct, false) * interpPiecewise(OOD_ASLC_SHAPE, g, false);

        if (!oracleOn) {
          var noOracleMult = 2.45 + 1.35 * (1.0 - alphaPct / 25.0);
          kl = kl * (1.0 + (noOracleMult - 1.0) * (g / 15.0));
          tailRecall = clamp(100.0 - 0.55 * g * (1.0 - alphaPct / 30.0), 75.0, 100.0);
          oodAcc = clamp(oodAcc - (14.5 + 8.0 * (1.0 - alphaPct / 25.0)) * (g / 15.0), 25.0, 95.0);
        }
      } else {
        var klZero = oracleOn
          ? interpPiecewise(KL_ORACLE_ONLY, g, true)
          : interpPiecewise(KL_PURE, g, true);
        var klMid = interpPiecewise(KL_PASSIVE15, g, true) * (oracleOn ? 1.0 : 1.38);
        var oodZero = oracleOn
          ? interpPiecewise(OOD_ORACLE_ONLY, g, false)
          : interpPiecewise(OOD_PURE, g, false);
        var oodMid = interpPiecewise(OOD_PASSIVE15, g, false) * (oracleOn ? 1.0 : 0.84);
        var recZero = interpPiecewise(RECALL_PURE, g, false);
        var recMid = interpPiecewise(RECALL_PASSIVE15, g, false);

        if (alphaPct <= 15) {
          var u = Math.pow(alphaPct / 15.0, 0.58);
          kl = Math.exp(Math.log(Math.max(0.2, klZero)) * (1.0 - u) + Math.log(Math.max(0.2, klMid)) * u);
          tailRecall = recZero + (recMid - recZero) * Math.pow(alphaPct / 15.0, 0.72);
          oodAcc = oodZero + (oodMid - oodZero) * Math.pow(alphaPct / 15.0, 0.75);
        } else {
          var v = (alphaPct - 15.0) / 10.0;
          kl = klMid * Math.pow(0.62, v);
          tailRecall = clamp(recMid + v * 16.0, 0.0, 96.0);
          oodAcc = clamp(oodMid + v * 15.5, 0.0, 62.0);
        }
      }

      // Analog-hole seed contamination penalty (honest >= 20% inversion cliff from Suite 5B)
      if (epsPct > 0) {
        var genFrac = g / 15.0;
        var seedWeight = 0.35 + 0.65 * (alphaPct / 25.0);
        var mildDrift = epsPct * 0.14 * seedWeight * genFrac;
        var cliffJump = epsPct >= 20 ? (6.8 + (epsPct - 20) * 1.9) * genFrac : 0.0;
        kl = kl + mildDrift + cliffJump;
        var oodDrop = (epsPct * 0.48 + (epsPct >= 20 ? 18.0 + (epsPct - 20) * 2.2 : 0.0)) * genFrac;
        oodAcc = clamp(oodAcc - oodDrop, 0.0, 98.0);
        if (epsPct >= 20) {
          tailRecall = clamp(tailRecall - (12.0 + (epsPct - 20) * 2.4) * genFrac, 0.0, 100.0);
        }
      }

      return {
        kl: clamp(kl, 0.30, 290.0),
        tailRecall: clamp(tailRecall, 0.0, 100.0),
        oodAcc: clamp(oodAcc, 0.0, 99.0)
      };
    }

    function evalGpuAmortization(gpuKey, batchSize) {
      var gpu = GPUS[gpuKey] || GPUS.a100;
      var B = clamp(batchSize, 10, 5000);
      var tWork = B / gpu.epsPerS;
      var tBillEph = gpu.tOh + tWork;
      var tBillAlways = (B / 3.2) + tWork + (18.0 + 0.045 * B);
      var savings = tBillAlways / tBillEph;
      var cuPer1kEph = (tBillEph / 3600.0) * gpu.cuPerHr * (1000.0 / B);
      var cuPer1kAlways = (tBillAlways / 3600.0) * gpu.cuPerHr * (1000.0 / B);
      var dutyPct = (tWork / tBillEph) * 100.0;
      return {
        gpu: gpu,
        savings: savings,
        cuPer1kEph: cuPer1kEph,
        cuPer1kAlways: cuPer1kAlways,
        dutyPct: dutyPct
      };
    }

    function yKlDesktop(kl) {
      var lv = Math.log(clamp(kl, 0.3, 300.0)) / Math.LN10;
      var lMin = Math.log(0.3) / Math.LN10;
      return 224.0 - ((lv - lMin) / 3.0) * 180.0;
    }

    function yKlMobile(kl) {
      var lv = Math.log(clamp(kl, 0.3, 300.0)) / Math.LN10;
      var lMin = Math.log(0.3) / Math.LN10;
      return 178.0 - ((lv - lMin) / 3.0) * 136.0;
    }

    function matchPreset() {
      if (state.coupled) return "";
      var keys = Object.keys(presets);
      for (var i = 0; i < keys.length; i++) {
        var p = presets[keys[i]];
        if (
          p.gen === state.gen &&
          p.alpha === state.alpha &&
          p.oracle === state.oracle &&
          p.active === state.active &&
          p.eps === state.eps &&
          p.batch === state.batch &&
          p.gpu === state.gpu
        ) {
          return keys[i];
        }
      }
      return "";
    }

    function renderPanelA() {
      if (state.coupled) {
        state.eps = clamp(bridge.estimatedEps, 0, 25);
        epsInput.value = String(state.eps);
      }

      if (genOut) genOut.textContent = "G = " + state.gen;
      if (alphaOut) alphaOut.textContent = state.alpha + "%";
      if (epsOut) epsOut.textContent = state.eps + (state.coupled ? "% (Panel B)" : "%");
      if (batchOut) batchOut.textContent = fmtInt(state.batch) + " ep";

      genInput.setAttribute("aria-valuetext", "Generation " + state.gen + " of 15");
      alphaInput.setAttribute("aria-valuetext", state.alpha + " percent real hardware seed floor");
      epsInput.setAttribute("aria-valuetext", state.eps + " percent analog-hole seed contamination");
      batchInput.setAttribute("aria-valuetext", state.batch + " episodes per ephemeral GPU batch");

      oracleBtn.setAttribute("aria-pressed", state.oracle ? "true" : "false");
      oracleBtn.classList.toggle("is-on", state.oracle);
      if (oracleStateEl) oracleStateEl.textContent = state.oracle ? "ON" : "OFF";

      activeBtn.setAttribute("aria-pressed", state.active ? "true" : "false");
      activeBtn.classList.toggle("is-on", state.active);
      if (activeStateEl) activeStateEl.textContent = state.active ? "ON" : "OFF";

      if (coupleBtn) {
        coupleBtn.setAttribute("aria-pressed", state.coupled ? "true" : "false");
        coupleBtn.classList.toggle("is-on", state.coupled);
      }
      if (coupleStateEl) coupleStateEl.textContent = state.coupled ? "ON" : "OFF";
      if (coupleHintEl) {
        coupleHintEl.textContent = state.coupled
          ? "Linked to Panel B (" + bridge.summaryText + " -> " + state.eps + "% heuristic seed corruption). Drag the slider to switch back to manual."
          : "Manual slider mode. Measured guard knots sit at 0%, 5%, 10%, 20%, and 25%; turn on linking to drive this slider from Panel B.";
      }

      setGroupPressed(gpuBtns, "data-gpu", state.gpu);
      setGroupPressed(presetBtns, "data-preset", matchPreset());

      // Compute full G=1..15 trajectory for active configured loop
      var ptsD = [];
      var ptsM = [];
      var curMetrics = null;
      var curXD = 438.0;
      var curYD = 183.9;
      var curXM = 314.0;
      var curYM = 148.0;

      for (var g = 1; g <= 15; g++) {
        var m = evalCorpusAtGen(g, state.alpha, state.oracle, state.active, state.eps);
        var xD = 58.0 + ((g - 1) / 14.0) * 380.0;
        var yD = yKlDesktop(m.kl);
        var xM = 46.0 + ((g - 1) / 14.0) * 268.0;
        var yM = yKlMobile(m.kl);
        ptsD.push((g === 1 ? "M" : "L") + fmt1(xD) + "," + fmt1(yD));
        ptsM.push((g === 1 ? "M" : "L") + fmt1(xM) + "," + fmt1(yM));
        if (g === state.gen) {
          curMetrics = m;
          curXD = xD;
          curYD = yD;
          curXM = xM;
          curYM = yM;
        }
      }

      var isWarn = curMetrics.kl > 10.0 || state.eps >= 20 || curMetrics.oodAcc < 50.0;
      var strokeCol = isWarn ? "#9E4726" : "#0B3F30";

      if (pathCfgD) {
        pathCfgD.setAttribute("d", ptsD.join(" "));
        pathCfgD.setAttribute("stroke", strokeCol);
      }
      if (dotCfgD) {
        dotCfgD.setAttribute("cx", fmt1(curXD));
        dotCfgD.setAttribute("cy", fmt1(curYD));
        dotCfgD.setAttribute("fill", strokeCol);
      }
      if (lblCfgD) {
        var lblX = curXD > 365 ? curXD - 8 : curXD + 8;
        var anchor = curXD > 365 ? "end" : "start";
        var lblY = curYD < 62 ? curYD + 16 : curYD - 10;
        lblCfgD.setAttribute("x", fmt1(lblX));
        lblCfgD.setAttribute("y", fmt1(lblY));
        lblCfgD.setAttribute("text-anchor", anchor);
        lblCfgD.setAttribute("fill", strokeCol);
        lblCfgD.textContent = fmt2(curMetrics.kl) + " nats";
      }
      if (genLineD) {
        genLineD.setAttribute("x1", fmt1(curXD));
        genLineD.setAttribute("x2", fmt1(curXD));
      }

      if (pathCfgM) {
        pathCfgM.setAttribute("d", ptsM.join(" "));
        pathCfgM.setAttribute("stroke", strokeCol);
      }
      if (dotCfgM) {
        dotCfgM.setAttribute("cx", fmt1(curXM));
        dotCfgM.setAttribute("cy", fmt1(curYM));
        dotCfgM.setAttribute("fill", strokeCol);
      }
      if (genLineM) {
        genLineM.setAttribute("x1", fmt1(curXM));
        genLineM.setAttribute("x2", fmt1(curXM));
      }

      // Analog-hole seed poisoning cliff marker
      var guardAuroc = interpPiecewise(GUARD_AUROC_KNOTS, state.eps, false);
      var guardTpr = interpPiecewise(GUARD_TPR_KNOTS, state.eps, false);
      var cliffWarn = state.eps >= 20;
      var epsColor = cliffWarn ? "#9E4726" : "#0B3F30";

      var epsXD = 486.0 + (state.eps / 25.0) * 174.0;
      var epsYD = 224.0 - guardAuroc * 180.0;
      if (epsLineD) {
        epsLineD.setAttribute("x1", fmt1(epsXD));
        epsLineD.setAttribute("x2", fmt1(epsXD));
      }
      if (epsDotD) {
        epsDotD.setAttribute("cx", fmt1(epsXD));
        epsDotD.setAttribute("cy", fmt1(epsYD));
        epsDotD.setAttribute("fill", epsColor);
      }
      if (epsLblD) {
        var eLblX = state.eps >= 15 ? epsXD - 7 : epsXD + 7;
        epsLblD.setAttribute("x", fmt1(eLblX));
        epsLblD.setAttribute("y", fmt1(clamp(epsYD - 8, 56, 212)));
        epsLblD.setAttribute("text-anchor", state.eps >= 15 ? "end" : "start");
        epsLblD.setAttribute("fill", epsColor);
        epsLblD.textContent = "AUC " + fmt3(guardAuroc);
      }

      var epsXM = 46.0 + (state.eps / 25.0) * 268.0;
      var epsYM = 342.0 - guardAuroc * 110.0;
      if (epsLineM) {
        epsLineM.setAttribute("x1", fmt1(epsXM));
        epsLineM.setAttribute("x2", fmt1(epsXM));
      }
      if (epsDotM) {
        epsDotM.setAttribute("cx", fmt1(epsXM));
        epsDotM.setAttribute("cy", fmt1(epsYM));
        epsDotM.setAttribute("fill", epsColor);
      }
      if (epsLblM) {
        epsLblM.setAttribute("x", fmt1(state.eps >= 15 ? epsXM - 7 : epsXM + 7));
        epsLblM.setAttribute("y", fmt1(clamp(epsYM - 7, 244, 334)));
        epsLblM.setAttribute("text-anchor", state.eps >= 15 ? "end" : "start");
        epsLblM.setAttribute("fill", epsColor);
        epsLblM.textContent = "AUC " + fmt3(guardAuroc);
      }

      // Ephemeral GPU amortization readout
      var gpuStats = evalGpuAmortization(state.gpu, state.batch);
      var ephFrac = clamp(1.0 / gpuStats.savings, 0.018, 1.0);
      if (gpuBarEphD) {
        gpuBarEphD.setAttribute("width", fmt1(Math.max(7.0, 360.0 * ephFrac)));
      }
      if (gpuBarLblD) {
        gpuBarLblD.textContent = gpuStats.gpu.label + " ephemeral (B=" + fmtInt(state.batch) + ")";
      }
      if (gpuBadgeD) {
        gpuBadgeD.textContent = fmt1(gpuStats.savings) + "x ratio";
      }
      if (gpuSubD) {
        gpuSubD.textContent = fmt3(gpuStats.cuPer1kEph) + " CU/1k · " + fmt1(gpuStats.dutyPct) + "% duty";
      }
      if (gpuBarEphM) {
        gpuBarEphM.setAttribute("width", fmt1(Math.max(6.0, 210.0 * ephFrac)));
      }
      if (gpuBadgeM) {
        gpuBadgeM.textContent = fmt1(gpuStats.savings) + "x ratio (" + fmt3(gpuStats.cuPer1kEph) + " CU/1k)";
      }

      // Reference values at current G
      var refPureKl = interpPiecewise(KL_PURE, state.gen, true);
      var refAccumOod = interpPiecewise([[1, 78.5], [5, 64.59], [10, 45.01], [15, 34.56]], state.gen, false);

      // Update KPI tiles
      if (kpiKl) {
        kpiKl.textContent = fmt2(curMetrics.kl) + " nats (vs " + fmt1(refPureKl) + ")";
      }
      if (kpiRecall) {
        kpiRecall.textContent = fmt1(curMetrics.tailRecall) + "% (vs 0.0%)";
      }
      if (kpiOod) {
        kpiOod.textContent = fmt1(curMetrics.oodAcc) + "% (vs " + fmt1(refAccumOod) + "% acc.)";
      }
      if (kpiGuard) {
        kpiGuard.textContent = fmt3(guardAuroc) + " (" + fmt1(guardTpr) + "% catch)";
      }
      if (kpiSave) {
        kpiSave.textContent = fmt1(gpuStats.savings) + "x (" + gpuStats.gpu.label + ")";
      }
      if (kpiCost) {
        kpiCost.textContent = fmt3(gpuStats.cuPer1kEph) + " CU / 1k ep";
      }

      if (modeTagEl) {
        if (state.coupled) {
          modeTagEl.textContent = "Coupled from Panel B (JS heuristic)";
        } else if (isMeasuredKnot()) {
          modeTagEl.textContent = "Measured m128 knot";
        } else {
          modeTagEl.textContent = "JS interpolation / heuristic";
        }
      }

      // Concise dynamic status readout (avoids parroting all 6 KPI tiles)
      if (readoutBox) {
        readoutBox.classList.toggle("is-warn", isWarn);
      }
      if (statusText) {
        if (state.eps >= 20) {
          statusText.textContent =
            "Inversion cliff crossed at " + state.eps + "% contaminated seeds: clean batches now look farther from the poisoned anchor than tampered ones, flipping the detector below chance.";
        } else if (state.coupled) {
          statusText.textContent =
            "Panel B hardware (" + bridge.summaryText + ") feeds an estimated " + state.eps +
            "% seed corruption into the loop; switch Panel B to a spoofed GSR strap or dried aqueous gel to push past the 20% cliff.";
        } else if (!state.active && state.alpha === 0) {
          statusText.textContent = state.oracle
            ? "Oracle-only rejection keeps syntax valid yet squeezes training mass onto common head cases, erasing rare tails."
            : "Pure-synthetic replacement erases rare modes by round five; restore real hardware seeds and active failure targeting to anchor the loop.";
        } else if (!state.active) {
          statusText.textContent =
            "Real hardware seeds keep overall drift bounded, yet fixed-budget training still dilutes rare threats without active failure targeting.";
        } else if (!state.oracle) {
          statusText.textContent =
            "Active targeting keeps rare bins visible, but disabling physics and hash checks lets invalid synthetic events corrupt the pool.";
        } else {
          statusText.textContent =
            "Active loop stays anchored with deterministic checks and " + state.alpha +
            "% real hardware seeds; push contamination to 20% or disable active targeting to watch rare-tail coverage collapse.";
        }
      }
    }

    bridge.onWearableChange = function () {
      if (state.coupled) {
        renderPanelA();
      }
    };

    bridge.activateFromPanelB = function () {
      state.coupled = true;
      renderPanelA();
      if (panel && typeof panel.scrollIntoView === "function") {
        panel.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    };

    genInput.addEventListener("input", function () {
      state.gen = clamp(parseInt(genInput.value, 10) || 15, 1, 15);
      renderPanelA();
    });
    alphaInput.addEventListener("input", function () {
      state.alpha = clamp(parseInt(alphaInput.value, 10) || 0, 0, 25);
      renderPanelA();
    });
    epsInput.addEventListener("input", function () {
      state.coupled = false;
      state.eps = clamp(parseInt(epsInput.value, 10) || 0, 0, 25);
      renderPanelA();
    });
    batchInput.addEventListener("input", function () {
      state.batch = clamp(parseInt(batchInput.value, 10) || 1000, 10, 5000);
      renderPanelA();
    });
    oracleBtn.addEventListener("click", function () {
      state.oracle = !state.oracle;
      renderPanelA();
    });
    activeBtn.addEventListener("click", function () {
      state.active = !state.active;
      renderPanelA();
    });
    if (coupleBtn) {
      coupleBtn.addEventListener("click", function () {
        state.coupled = !state.coupled;
        renderPanelA();
      });
    }
    gpuBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var gKey = btn.getAttribute("data-gpu");
        if (gKey && GPUS[gKey]) {
          state.gpu = gKey;
          renderPanelA();
        }
      });
    });
    presetBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var pKey = btn.getAttribute("data-preset");
        if (!pKey || !presets[pKey]) return;
        var p = presets[pKey];
        state.coupled = false;
        state.gen = p.gen;
        state.alpha = p.alpha;
        state.oracle = p.oracle;
        state.active = p.active;
        state.eps = p.eps;
        state.batch = p.batch;
        state.gpu = p.gpu;
        genInput.value = String(state.gen);
        alphaInput.value = String(state.alpha);
        epsInput.value = String(state.eps);
        batchInput.value = String(state.batch);
        renderPanelA();
      });
    });

    bindSegmentedKeyboardNav(gpuBtns);
    bindSegmentedKeyboardNav(presetBtns);
    renderPanelA();
  }

  // ------------------------------------------------------------------
  // Panel B: Wearable Duress & Multi-Modal Spoofing Lab (m127)
  // ------------------------------------------------------------------
  function initWearablePanel() {
    var panel = document.getElementById("sim-panel-wearable");
    if (!panel) return;

    var spooferInput = document.getElementById("sps-b-spoofers");
    var ageInput = document.getElementById("sps-b-age");
    if (!spooferInput || !ageInput) return;

    var spooferOut = document.getElementById("sps-b-spoofers-out");
    var ageOut = document.getElementById("sps-b-age-out");
    var bridgeSummary = document.getElementById("sps-b-bridge-summary");
    var sendBtn = document.getElementById("sps-b-send-btn");

    var tierBtns = Array.prototype.slice.call(panel.querySelectorAll(".sps-tier-btn"));
    var scenarioBtns = Array.prototype.slice.call(panel.querySelectorAll(".sps-scen-btn"));
    var chemBtns = Array.prototype.slice.call(panel.querySelectorAll(".sps-chem-btn"));
    var presetBtns = Array.prototype.slice.call(panel.querySelectorAll(".sim-preset-btn"));

    // Desktop SVG nodes
    var duressTitleD = document.getElementById("sps-b-duress-title");
    var barIdsD = ["sps-b-bar-gsr", "sps-b-bar-t2", "sps-b-bar-t3"];
    var valIdsD = ["sps-b-val-gsr", "sps-b-val-t2", "sps-b-val-t3"];
    var hlIdsD = ["sps-b-hl-gsr", "sps-b-hl-t2", "sps-b-hl-t3"];
    var byzHlD = document.getElementById("sps-b-byz-hl");
    var ageLineD = document.getElementById("sps-b-age-line");
    var ageDotD = document.getElementById("sps-b-age-dot");
    var ageLblD = document.getElementById("sps-b-age-lbl");

    // Mobile SVG nodes
    var duressTitleM = document.getElementById("sps-bm-duress-title");
    var barIdsM = ["sps-bm-bar-gsr", "sps-bm-bar-t2", "sps-bm-bar-t3"];
    var valIdsM = ["sps-bm-val-gsr", "sps-bm-val-t2", "sps-bm-val-t3"];
    var byzHlM = document.getElementById("sps-bm-byz-hl");
    var ageLineM = document.getElementById("sps-bm-age-line");
    var ageDotM = document.getElementById("sps-bm-age-dot");
    var ageLblM = document.getElementById("sps-bm-age-lbl");

    // KPI tiles & readout
    var kpiScenLbl = document.getElementById("sps-b-kpi-scen-lbl");
    var kpiScenVal = document.getElementById("sps-b-kpi-scen");
    var kpiAuc = document.getElementById("sps-b-kpi-auc");
    var kpiDaily = document.getElementById("sps-b-kpi-daily");
    var kpiByz = document.getElementById("sps-b-kpi-byz");
    var kpiSnr = document.getElementById("sps-b-kpi-snr");
    var kpiHorizon = document.getElementById("sps-b-kpi-horizon");
    var readoutBox = document.getElementById("sps-b-readout");
    var statusText = document.getElementById("sps-b-status-text");

    // Exact m127 Suite 2 out-of-sample metrics (6,400 synthetic episodes across 8 seeds)
    var TIERS = {
      gsr: {
        idx: 0,
        label: "GSR-Only",
        auc: 0.861,
        overallFpr: 22.7,
        falsePer12: 2.72,
        rates: {
          exercise: 64.8,
          cognitive: 14.8,
          stationary: 78.4,
          moving: 78.2
        }
      },
      tier2: {
        idx: 1,
        label: "Tier-2 GSR+HRV+IMU",
        auc: 0.950,
        overallFpr: 7.3,
        falsePer12: 0.88,
        rates: {
          exercise: 8.5,
          cognitive: 20.4,
          stationary: 90.0,
          moving: 34.5
        }
      },
      tier3: {
        idx: 2,
        label: "Tier-3 Full 6-Zone",
        auc: 0.980,
        overallFpr: 3.2,
        falsePer12: 0.39,
        rates: {
          exercise: 4.7,
          cognitive: 7.9,
          stationary: 94.1,
          moving: 53.5
        }
      }
    };

    var SCENARIOS = {
      exercise: {
        label: "Benign Exercise",
        isCoercion: false,
        chartTitle: "Benign exercise false trigger rate (lower = better)",
        kpiLabel: "Exercise false trigger"
      },
      cognitive: {
        label: "Cognitive Exam Stress",
        isCoercion: false,
        chartTitle: "Exam stress false trigger rate (lower = better)",
        kpiLabel: "Cognitive false trigger"
      },
      stationary: {
        label: "Stationary Coercion",
        isCoercion: true,
        chartTitle: "Stationary coercion catch rate (higher = better)",
        kpiLabel: "Stationary catch rate"
      },
      moving: {
        label: "Moving Coercion",
        isCoercion: true,
        chartTitle: "Moving coercion catch rate (higher = better)",
        kpiLabel: "Moving catch rate"
      }
    };

    // Exact m127 Suite 4 survival rates (4,096 trials per f)
    var BYZANTINE = [
      { f: 0, single: 99.24, passive: 100.00, active: 100.00 },
      { f: 1, single: 84.45, passive: 100.00, active: 99.98 },
      { f: 2, single: 66.65, passive: 99.63, active: 99.90 },
      { f: 3, single: 50.37, passive: 12.23, active: 99.63 }
    ];

    // Exact m127 Suite 3 TI ADS1299 Gain=6 physics parameters
    var CHEM = {
      aqueous: {
        label: "Aqueous Hydrogel",
        horizonH: 10.7,
        z0: 12.0,
        wEq: 0.18,
        tauH: 4.8,
        alpha: 2.45,
        sebum: 0.65,
        motion: 4.5,
        pol: 0.35
      },
      glycerol: {
        label: "Glycerol Organohydrogel",
        horizonH: 24.0,
        z0: 14.0,
        wEq: 0.72,
        tauH: 34.0,
        alpha: 2.15,
        sebum: 0.45,
        motion: 3.8,
        pol: 0.14
      }
    };

    function evalHydrogel(chemKey, tHours) {
      var c = CHEM[chemKey] || CHEM.glycerol;
      var t = clamp(tHours, 0.0, 24.0);
      var w = c.wEq + (1.0 - c.wEq) * Math.exp(-t / c.tauH);
      var zKohm = c.z0 * Math.pow(w, -c.alpha) + c.sebum * t;
      var zOhm = zKohm * 1000.0;

      var vTh = Math.sqrt(4.0 * K_BOLTZMANN * T_SKIN_KELVIN * (2.0 * zOhm) * BW_HZ);
      var vCmDiv = V_CM_RMS * (IMBALANCE_FRAC * zOhm / Z_IN_OHM);
      var vCmAmp = V_CM_RMS / CMRR_LIN;
      var vMotion = (c.motion * 1e-6) * (zKohm / 100.0);
      var vPol = (c.pol * 1e-6) * Math.sqrt(t);
      var vTot = Math.sqrt(
        V_AMP_RMS * V_AMP_RMS +
        vTh * vTh +
        vCmDiv * vCmDiv +
        vCmAmp * vCmAmp +
        vMotion * vMotion +
        vPol * vPol
      );
      var snrDc = 20.0 * (Math.log(SIG_DC_BIO_V / vTot) / Math.LN10);
      return {
        hydrationPct: w * 100.0,
        zKohm: zKohm,
        snrDc: snrDc,
        horizonH: c.horizonH
      };
    }

    function computeCoupledSeedEps(tierKey, spoofers, gelStats) {
      var spoofLeak = 0;
      if (tierKey === "gsr") {
        spoofLeak = spoofers * 7;
      } else if (tierKey === "tier2") {
        spoofLeak = spoofers * 4;
      } else {
        spoofLeak = spoofers >= 3 ? 6 : spoofers;
      }
      var gelLeak = 0;
      if (gelStats.snrDc < 15.0) {
        gelLeak = Math.round(clamp((15.0 - gelStats.snrDc) * 1.4, 3, 14));
      }
      return Math.round(clamp(spoofLeak + gelLeak, 0, 25));
    }

    var state = {
      tier: "tier3",
      scenario: "exercise",
      spoofers: 3,
      chem: "glycerol",
      age: 12
    };

    var presets = {
      gsr_jog: { tier: "gsr", scenario: "exercise", spoofers: 2, chem: "aqueous", age: 16 },
      t2_field: { tier: "tier2", scenario: "exercise", spoofers: 2, chem: "aqueous", age: 8 },
      t3_default: { tier: "tier3", scenario: "exercise", spoofers: 3, chem: "glycerol", age: 12 },
      moving_stress: { tier: "tier3", scenario: "moving", spoofers: 3, chem: "glycerol", age: 24 }
    };

    function matchPreset() {
      var keys = Object.keys(presets);
      for (var i = 0; i < keys.length; i++) {
        var p = presets[keys[i]];
        if (
          p.tier === state.tier &&
          p.scenario === state.scenario &&
          p.spoofers === state.spoofers &&
          p.chem === state.chem &&
          p.age === state.age
        ) {
          return keys[i];
        }
      }
      return "";
    }

    function ySnrDesktop(db) {
      return 336.0 - ((clamp(db, -10.0, 45.0) + 10.0) / 55.0) * 118.0;
    }

    function ySnrMobile(db) {
      return 430.0 - ((clamp(db, -10.0, 45.0) + 10.0) / 55.0) * 108.0;
    }

    function renderPanelB() {
      var tierObj = TIERS[state.tier] || TIERS.tier3;
      var scenObj = SCENARIOS[state.scenario] || SCENARIOS.exercise;
      var byzObj = BYZANTINE[clamp(state.spoofers, 0, 3)];
      var gelStats = evalHydrogel(state.chem, state.age);

      if (spooferOut) spooferOut.textContent = "f = " + state.spoofers + " / 6";
      if (ageOut) ageOut.textContent = state.age + " h";

      spooferInput.setAttribute("aria-valuetext", state.spoofers + " spoofed sensor modalities out of 6");
      ageInput.setAttribute("aria-valuetext", state.age + " hours of continuous electrode wear");

      setGroupPressed(tierBtns, "data-tier", state.tier);
      setGroupPressed(scenarioBtns, "data-scenario", state.scenario);
      setGroupPressed(chemBtns, "data-chem", state.chem);
      setGroupPressed(presetBtns, "data-preset", matchPreset());

      // Update Duress bar charts (desktop + mobile)
      if (duressTitleD) duressTitleD.textContent = scenObj.chartTitle;
      if (duressTitleM) duressTitleM.textContent = scenObj.chartTitle;

      var tierOrder = ["gsr", "tier2", "tier3"];
      for (var i = 0; i < 3; i++) {
        var tk = tierOrder[i];
        var tData = TIERS[tk];
        var rate = tData.rates[state.scenario];
        var isSelected = tk === state.tier;
        var badRate = scenObj.isCoercion ? rate < 70.0 : rate > 15.0;
        var barFill = badRate ? "#9E4726" : "#0B3F30";
        var opacity = isSelected ? "1" : "0.42";

        var barD = document.getElementById(barIdsD[i]);
        var valD = document.getElementById(valIdsD[i]);
        var hlD = document.getElementById(hlIdsD[i]);
        if (barD) {
          barD.setAttribute("width", fmt1(Math.max(4.0, (rate / 100.0) * 164.0)));
          barD.setAttribute("fill", barFill);
          barD.setAttribute("opacity", opacity);
        }
        if (valD) {
          valD.textContent = fmt1(rate) + "%";
          valD.setAttribute("fill", badRate ? "#9E4726" : "#0B3F30");
          valD.setAttribute("font-weight", isSelected ? "700" : "600");
        }
        if (hlD) {
          hlD.setAttribute("opacity", isSelected ? "0.09" : "0");
        }

        var barM = document.getElementById(barIdsM[i]);
        var valM = document.getElementById(valIdsM[i]);
        if (barM) {
          barM.setAttribute("width", fmt1(Math.max(4.0, (rate / 100.0) * 184.0)));
          barM.setAttribute("fill", barFill);
          barM.setAttribute("opacity", opacity);
        }
        if (valM) {
          valM.textContent = fmt1(rate) + "%";
          valM.setAttribute("fill", badRate ? "#9E4726" : "#0B3F30");
        }
      }

      // Update Byzantine active-column highlight
      var byzColsD = [384.0, 452.0, 520.0, 588.0];
      var byzColsM = [48.0, 114.0, 180.0, 246.0];
      if (byzHlD) byzHlD.setAttribute("x", fmt1(byzColsD[state.spoofers]));
      if (byzHlM) byzHlM.setAttribute("x", fmt1(byzColsM[state.spoofers]));

      // Update Hydrogel wear-age cursor & dot
      var gelFailed = gelStats.snrDc < 15.0;
      var gelColor = gelFailed ? "#9E4726" : "#0B3F30";

      var ageXD = 58.0 + (state.age / 24.0) * 598.0;
      var ageYD = ySnrDesktop(gelStats.snrDc);
      if (ageLineD) {
        ageLineD.setAttribute("x1", fmt1(ageXD));
        ageLineD.setAttribute("x2", fmt1(ageXD));
      }
      if (ageDotD) {
        ageDotD.setAttribute("cx", fmt1(ageXD));
        ageDotD.setAttribute("cy", fmt1(ageYD));
        ageDotD.setAttribute("fill", gelColor);
      }
      if (ageLblD) {
        var rightAlign = state.age >= 15;
        ageLblD.setAttribute("x", fmt1(rightAlign ? ageXD - 8 : ageXD + 8));
        ageLblD.setAttribute("y", fmt1(clamp(ageYD - 8, 228, 326)));
        ageLblD.setAttribute("text-anchor", rightAlign ? "end" : "start");
        ageLblD.setAttribute("fill", gelColor);
        ageLblD.textContent = fmt1(gelStats.snrDc) + " dB · " + fmt1(gelStats.zKohm) + " kOhm";
      }

      var ageXM = 44.0 + (state.age / 24.0) * 270.0;
      var ageYM = ySnrMobile(gelStats.snrDc);
      if (ageLineM) {
        ageLineM.setAttribute("x1", fmt1(ageXM));
        ageLineM.setAttribute("x2", fmt1(ageXM));
      }
      if (ageDotM) {
        ageDotM.setAttribute("cx", fmt1(ageXM));
        ageDotM.setAttribute("cy", fmt1(ageYM));
        ageDotM.setAttribute("fill", gelColor);
      }
      if (ageLblM) {
        var mRight = state.age >= 13;
        ageLblM.setAttribute("x", fmt1(mRight ? ageXM - 7 : ageXM + 7));
        ageLblM.setAttribute("y", fmt1(clamp(ageYM - 7, 334, 422)));
        ageLblM.setAttribute("text-anchor", mRight ? "end" : "start");
        ageLblM.setAttribute("fill", gelColor);
        ageLblM.textContent = fmt1(gelStats.snrDc) + " dB";
      }

      // Update KPI tiles
      var activeRate = tierObj.rates[state.scenario];
      if (kpiScenLbl) kpiScenLbl.textContent = scenObj.kpiLabel;
      if (kpiScenVal) {
        if (state.scenario === "exercise") {
          kpiScenVal.textContent = fmt1(activeRate) + "% (vs 64.8% GSR)";
        } else if (state.scenario === "cognitive") {
          kpiScenVal.textContent = fmt1(activeRate) + "% (vs 20.4% T2)";
        } else {
          kpiScenVal.textContent = fmt1(activeRate) + "% caught";
        }
      }
      if (kpiAuc) kpiAuc.textContent = fmt3(tierObj.auc) + " ROC-AUC";
      if (kpiDaily) kpiDaily.textContent = fmt2(tierObj.falsePer12) + " / 12 actions";
      if (kpiByz) {
        kpiByz.textContent = fmt2(byzObj.active) + "% (vs " + fmt1(byzObj.passive) + "% pass.)";
      }
      if (kpiSnr) {
        kpiSnr.textContent = fmt1(gelStats.snrDc) + " dB (" + fmt1(gelStats.zKohm) + " kOhm)";
      }
      if (kpiHorizon) {
        kpiHorizon.textContent = fmt1(gelStats.horizonH) + " h (>=15 dB)";
      }

      // Concise dynamic status readout
      var scenWarn = scenObj.isCoercion ? activeRate < 70.0 : activeRate > 15.0;
      var anyWarn = scenWarn || gelFailed;
      if (readoutBox) readoutBox.classList.toggle("is-warn", anyWarn);

      if (statusText) {
        var parts = [];
        if (state.scenario === "moving") {
          parts.push("Walking motion overlaps coercion signatures, so biometric flags must pair with explicit tactile or silent cancel codes.");
        } else if (state.scenario === "exercise" && state.tier === "gsr") {
          parts.push("A lone skin-conductance strap mistakes most workouts for duress; under uncertainty inversion, noisy triggers should pause irreversible transfers in escrow instead of locking out local work.");
        } else if (state.scenario === "cognitive") {
          parts.push("Mental stress still trips simpler rigs, showing why multi-zone context reduces nuisance safety-cushion pauses.");
        } else if (state.scenario === "stationary") {
          parts.push("Stationary coercion separates cleanly across multi-zone sensors compared with moving attacks.");
        } else {
          parts.push(tierObj.label + " lowers benign exercise false triggers sharply, leaving rare ambiguous spikes to system-absorbed escrow pauses.");
        }

        if (state.spoofers === 3) {
          parts.push("At f=3/6 spoofers, passive median voting breaks while active physical challenges rely on an uncompromised local hub.");
        }
        if (gelFailed) {
          parts.push("Electrode gel has dried below the 15 dB floor at " + state.age + " h, injecting heavy noise into downstream seeds.");
        }
        statusText.textContent = parts.join(" ");
      }

      // Update cross-panel bridge
      bridge.estimatedEps = computeCoupledSeedEps(state.tier, state.spoofers, gelStats);
      bridge.summaryText = tierObj.label + ", f=" + state.spoofers + "/6, " + fmt1(gelStats.snrDc) + " dB gel";
      if (bridgeSummary) {
        bridgeSummary.textContent =
          "Estimated analog-hole feed into Panel A under this hardware state: " +
          bridge.estimatedEps + "% seed corruption (JS coupling heuristic).";
      }
      if (typeof bridge.onWearableChange === "function") {
        bridge.onWearableChange();
      }
    }

    tierBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tk = btn.getAttribute("data-tier");
        if (tk && TIERS[tk]) {
          state.tier = tk;
          renderPanelB();
        }
      });
    });
    scenarioBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var sk = btn.getAttribute("data-scenario");
        if (sk && SCENARIOS[sk]) {
          state.scenario = sk;
          renderPanelB();
        }
      });
    });
    chemBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var ck = btn.getAttribute("data-chem");
        if (ck && CHEM[ck]) {
          state.chem = ck;
          renderPanelB();
        }
      });
    });
    spooferInput.addEventListener("input", function () {
      state.spoofers = clamp(parseInt(spooferInput.value, 10) || 0, 0, 3);
      renderPanelB();
    });
    ageInput.addEventListener("input", function () {
      state.age = clamp(parseInt(ageInput.value, 10) || 0, 0, 24);
      renderPanelB();
    });
    presetBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var pk = btn.getAttribute("data-preset");
        if (!pk || !presets[pk]) return;
        var p = presets[pk];
        state.tier = p.tier;
        state.scenario = p.scenario;
        state.spoofers = p.spoofers;
        state.chem = p.chem;
        state.age = p.age;
        spooferInput.value = String(state.spoofers);
        ageInput.value = String(state.age);
        renderPanelB();
      });
    });
    if (sendBtn) {
      sendBtn.addEventListener("click", function () {
        if (typeof bridge.activateFromPanelB === "function") {
          bridge.activateFromPanelB();
        }
      });
    }

    bindSegmentedKeyboardNav(tierBtns);
    bindSegmentedKeyboardNav(scenarioBtns);
    bindSegmentedKeyboardNav(chemBtns);
    bindSegmentedKeyboardNav(presetBtns);
    renderPanelB();
  }

  function boot() {
    initCollapsePanel();
    initWearablePanel();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
