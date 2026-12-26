// cintnet.org: Interactive Multi-Agent Wind-Tunnel Lab (/labs/simulations/)
// Progressive enhancement only: static HTML renders baseline trajectories without JS.
// Strict DOM safety: zero raw HTML injection, dynamic evaluation, or network calls.
(function () {
  "use strict";

  var X_LEFT = 64.0;
  var X_RIGHT = 648.0;
  var Y_TOP = 28.0;
  var Y_BOTTOM = 232.0;

  var MX_LEFT = 42.0;
  var MX_RIGHT = 304.0;
  var MY_TOP = 36.0;
  var MY_BOTTOM = 224.0;

  function clamp(val, lo, hi) {
    return Math.min(hi, Math.max(lo, val));
  }

  function fmt1(val) {
    return (Math.round(val * 10) / 10).toFixed(1);
  }

  function readQueryMap() {
    var out = {};
    var loc = typeof window !== "undefined" && window.location ? window.location : null;
    var raw = loc && typeof loc.search === "string" ? loc.search : "";
    if (!raw || raw.charAt(0) !== "?") return out;
    var parts = raw.slice(1).split("&");
    for (var i = 0; i < parts.length; i++) {
      if (!parts[i]) continue;
      var eq = parts[i].indexOf("=");
      if (eq < 0) {
        out[decodeURIComponent(parts[i])] = "";
      } else {
        var k = decodeURIComponent(parts[i].slice(0, eq));
        var v = decodeURIComponent(parts[i].slice(eq + 1));
        out[k] = v;
      }
    }
    return out;
  }

  var urlParams = readQueryMap();

  function writeQueryParam(pairs) {
    if (typeof window === "undefined" || !window.history || typeof window.history.replaceState !== "function") {
      return;
    }
    var loc = window.location || { pathname: "/labs/simulations/", hash: "" };
    var next = readQueryMap();
    var keys = Object.keys(pairs);
    for (var i = 0; i < keys.length; i++) {
      var k = keys[i];
      var v = pairs[k];
      if (v === null || v === undefined || v === "") {
        delete next[k];
      } else {
        next[k] = String(v);
      }
    }
    var activeKeys = Object.keys(next);
    var qs = "";
    if (activeKeys.length > 0) {
      var segs = [];
      for (var j = 0; j < activeKeys.length; j++) {
        var ak = activeKeys[j];
        segs.push(encodeURIComponent(ak) + "=" + encodeURIComponent(next[ak]));
      }
      qs = "?" + segs.join("&");
    }
    var target = (loc.pathname || "/labs/simulations/") + qs + (loc.hash || "");
    window.history.replaceState(null, "", target);
  }

  function applyRovingPresetState(presetBtns, activeKey) {
    var activeIdx = -1;
    for (var i = 0; i < presetBtns.length; i++) {
      var k = presetBtns[i].getAttribute("data-preset") || "";
      if (k !== "" && k === activeKey) {
        activeIdx = i;
        break;
      }
    }
    var tabStopIdx = activeIdx >= 0 ? activeIdx : 0;
    presetBtns.forEach(function (btn, idx) {
      var match = idx === activeIdx;
      btn.classList.toggle("is-active", match);
      btn.setAttribute("aria-pressed", match ? "true" : "false");
      if (typeof btn.setAttribute === "function") {
        btn.setAttribute("tabindex", idx === tabStopIdx ? "0" : "-1");
      }
    });
  }

  function bindPresetKeyboardNav(presetBtns) {
    presetBtns.forEach(function (btn, idx) {
      btn.addEventListener("keydown", function (ev) {
        var key = ev && ev.key ? ev.key : "";
        var nextIdx = -1;
        if (key === "ArrowRight") {
          nextIdx = (idx + 1) % presetBtns.length;
        } else if (key === "ArrowLeft") {
          nextIdx = (idx - 1 + presetBtns.length) % presetBtns.length;
        } else if (key === "Home") {
          nextIdx = 0;
        } else if (key === "End") {
          nextIdx = presetBtns.length - 1;
        }
        if (nextIdx < 0) return;
        if (ev && typeof ev.preventDefault === "function") ev.preventDefault();
        var target = presetBtns[nextIdx];
        if (target) {
          presetBtns.forEach(function (b, bIdx) {
            if (b && typeof b.setAttribute === "function") {
              b.setAttribute("tabindex", bIdx === nextIdx ? "0" : "-1");
            }
          });
          if (typeof target.focus === "function") {
            target.focus();
          }
        }
      });
    });
  }

  // ------------------------------------------------------------------
  // Panel 1: Software maintenance speed bias vs. container & test receipts
  // ------------------------------------------------------------------
  function initMaintPanel() {
    var panel = document.getElementById("sim-panel-maint");
    if (!panel) return;

    var legacyInput = document.getElementById("sim-legacy-share");
    var containerInput = document.getElementById("sim-container-gate");
    var vmodelInput = document.getElementById("sim-vmodel-gate");
    var stopwatchInput = document.getElementById("sim-stopwatch-cal");

    if (!legacyInput || !containerInput || !vmodelInput || !stopwatchInput) return;

    var legacyOut = document.getElementById("sim-legacy-share-out");
    var containerOut = document.getElementById("sim-container-gate-out");
    var vmodelOut = document.getElementById("sim-vmodel-gate-out");
    var stopwatchOut = document.getElementById("sim-stopwatch-cal-out");

    var pathClean = document.getElementById("sim-m-path-clean");
    var pathRetain = document.getElementById("sim-m-path-retain");
    var pathBase = document.getElementById("sim-m-path-base");
    var dotClean = document.getElementById("sim-m-dot-clean");
    var dotRetain = document.getElementById("sim-m-dot-retain");
    var dotBase = document.getElementById("sim-m-dot-base");
    var tickEndLabel = document.getElementById("sim-m-tick-end");

    var mPathClean = document.getElementById("sim-m-mob-path-clean");
    var mPathRetain = document.getElementById("sim-m-mob-path-retain");
    var mPathBase = document.getElementById("sim-m-mob-path-base");
    var mDotClean = document.getElementById("sim-m-mob-dot-clean");
    var mDotRetain = document.getElementById("sim-m-mob-dot-retain");
    var mDotBase = document.getElementById("sim-m-mob-dot-base");

    var kpiEscape = document.getElementById("sim-m-kpi-escape");
    var kpiTeams = document.getElementById("sim-m-kpi-teams");
    var kpiGap = document.getElementById("sim-m-kpi-gap");
    var kpiCustody = document.getElementById("sim-m-kpi-custody");
    var statusText = document.getElementById("sim-m-status-text");
    var resetBtn = document.getElementById("sim-maint-reset-btn");
    var presetBtns = Array.prototype.slice.call(panel.querySelectorAll(".sim-preset-btn"));

    var presets = {
      quota_cloud: { legacy: 62, container: 0, vmodel: 0, stopwatch: 0 },
      llm_judge: { legacy: 62, container: 30, vmodel: 54, stopwatch: 0 },
      local_sera: { legacy: 62, container: 62, vmodel: 40, stopwatch: 15 },
      hermetic_vmodel: { legacy: 62, container: 98, vmodel: 98, stopwatch: 85 }
    };

    if (urlParams.maint_preset && presets[urlParams.maint_preset]) {
      var mp = presets[urlParams.maint_preset];
      legacyInput.value = String(mp.legacy);
      containerInput.value = String(mp.container);
      vmodelInput.value = String(mp.vmodel);
      stopwatchInput.value = String(mp.stopwatch);
    } else {
      if (urlParams.legacy !== undefined) legacyInput.value = String(clamp(Number(urlParams.legacy) || 62, 30, 85));
      if (urlParams.container !== undefined) containerInput.value = String(clamp(Number(urlParams.container) || 0, 0, 100));
      if (urlParams.vmodel !== undefined) vmodelInput.value = String(clamp(Number(urlParams.vmodel) || 0, 0, 100));
      if (urlParams.stopwatch !== undefined) stopwatchInput.value = String(clamp(Number(urlParams.stopwatch) || 0, 0, 100));
    }

    function matchPresetKey(curL, curC, curV, curS) {
      var keys = Object.keys(presets);
      for (var i = 0; i < keys.length; i++) {
        var k = keys[i];
        var p = presets[k];
        if (p.legacy === curL && p.container === curC && p.vmodel === curV && p.stopwatch === curS) {
          return k;
        }
      }
      return "";
    }

    function syncPresetState(activeKey) {
      applyRovingPresetState(presetBtns, activeKey);
    }

    function updateMaint(syncUrl) {
      var legacyPct = clamp(Number(legacyInput.value) || 62, 30, 85);
      var containerPct = clamp(Number(containerInput.value) || 0, 0, 100);
      var vmodelPct = clamp(Number(vmodelInput.value) || 0, 0, 100);
      var stopwatchPct = clamp(Number(stopwatchInput.value) || 0, 0, 100);

      var l = legacyPct / 100.0;
      var c = containerPct / 100.0;
      var v = vmodelPct / 100.0;
      var s = stopwatchPct / 100.0;

      if (legacyOut) legacyOut.textContent = legacyPct + "%";
      if (containerOut) containerOut.textContent = containerPct + "%";
      if (vmodelOut) vmodelOut.textContent = vmodelPct + "%";
      if (stopwatchOut) stopwatchOut.textContent = stopwatchPct + "%";

      legacyInput.setAttribute("aria-valuetext", legacyPct + " percent tangled legacy maintenance tasks");
      containerInput.setAttribute("aria-valuetext", containerPct + " percent three-layer container lockfile check");
      vmodelInput.setAttribute("aria-valuetext", vmodelPct + " percent paired build-and-test receipt coverage");
      stopwatchInput.setAttribute("aria-valuetext", stopwatchPct + " percent local hardware stopwatch feedback");

      var belief = -0.20;
      var lr = 0.0412 * s;

      var ptsDClean = [];
      var ptsDRet = [];
      var ptsDBase = [];
      var ptsMClean = [];
      var ptsMRet = [];
      var ptsMBase = [];

      var cumEscape = 0.0;
      var cumBaseEscape = 0.0;
      var unpaidHrs = 0.0;
      var netSurplus = 0.0;
      var teamsActive = 24;
      var lastGap = 25.4;

      var lastXD = X_RIGHT;
      var lastYDC = Y_TOP;
      var lastYDR = Y_TOP;
      var lastYDB = Y_BOTTOM;

      var lastXM = MX_RIGHT;
      var lastYMC = MY_TOP;
      var lastYMR = MY_TOP;
      var lastYMB = MY_BOTTOM;

      for (var w = 0; w < 24; w++) {
        var prog = w / 23.0;
        var xd = X_LEFT + prog * (X_RIGHT - X_LEFT);
        var xm = MX_LEFT + prog * (MX_RIGHT - MX_LEFT);

        // Baseline quota-driven cloud shipping at this legacy share
        var overoptBase = 0.39;
        var pEnvB = 0.48;
        var pBldB = 0.41 * (0.72 + 0.28 * (l / 0.62));
        var pRshB = Math.min(0.78, l * overoptBase * 0.96 + 0.19 * prog);
        var escB = clamp(1.0 - (1.0 - pEnvB) * (1.0 - pBldB) * (1.0 - pRshB), 0.02, 0.96);
        cumBaseEscape += escB;
        var cleanB = (1.0 - cumBaseEscape / (w + 1)) * 100.0;

        // Selected verification and stopwatch regime
        var overopt = Math.max(0.0, 0.19 - belief);
        var gapPts = (l * Math.abs(0.19 - belief) + (1.0 - l) * 0.0326) * 100.0;
        lastGap = gapPts;

        var pEnv = 0.48 * Math.pow(1.0 - 0.985 * c, 1.35);
        var pBld = 0.41 * Math.pow(1.0 - 0.985 * v, 1.35) * (0.72 + 0.28 * (l / 0.62));
        var cadenceGuard = clamp(0.58 * v + 0.42 * s, 0.0, 1.0);
        var fatigueAmp = Math.max(0.0, 1.0 - 0.68 * (c + v)) * 0.19 * prog;
        var pRsh = clamp(l * overopt * 0.96 * Math.pow(1.0 - 0.975 * cadenceGuard, 1.25) + fatigueAmp, 0.0, 0.78);
        var esc = clamp(1.0 - (1.0 - pEnv) * (1.0 - pBld) * (1.0 - pRsh), 0.005, 0.96);
        cumEscape += esc;
        var cleanSel = (1.0 - cumEscape / (w + 1)) * 100.0;

        var localMode = c >= 0.55 && s >= 0.12;
        var fee = localMode ? 0.25 : 9.0;
        unpaidHrs += (20.0 / 24.0) * esc * (0.85 + 1.05 * overopt);
        netSurplus += (20.0 / 24.0) * ((1.0 - esc) * 48.0 - esc * 26.0 - fee);

        if ((w + 1) % 6 === 0) {
          var shadow = netSurplus - unpaidHrs * 18.0;
          var stayRatio = clamp((shadow + 590.0) / 890.0, 1.0 / 24.0, 1.0);
          teamsActive = Math.max(1, Math.min(24, Math.round(24.0 * stayRatio)));
        }

        var retPct = (teamsActive / 24.0) * 100.0;

        var ydC = Y_BOTTOM - (cleanSel / 100.0) * (Y_BOTTOM - Y_TOP);
        var ydR = Y_BOTTOM - (retPct / 100.0) * (Y_BOTTOM - Y_TOP);
        var ydB = Y_BOTTOM - (cleanB / 100.0) * (Y_BOTTOM - Y_TOP);

        var ymC = MY_BOTTOM - (cleanSel / 100.0) * (MY_BOTTOM - MY_TOP);
        var ymR = MY_BOTTOM - (retPct / 100.0) * (MY_BOTTOM - MY_TOP);
        var ymB = MY_BOTTOM - (cleanB / 100.0) * (MY_BOTTOM - MY_TOP);

        ptsDClean.push(fmt1(xd) + "," + fmt1(ydC));
        ptsDRet.push(fmt1(xd) + "," + fmt1(ydR));
        ptsDBase.push(fmt1(xd) + "," + fmt1(ydB));

        ptsMClean.push(fmt1(xm) + "," + fmt1(ymC));
        ptsMRet.push(fmt1(xm) + "," + fmt1(ymR));
        ptsMBase.push(fmt1(xm) + "," + fmt1(ymB));

        lastXD = xd;
        lastYDC = ydC;
        lastYDR = ydR;
        lastYDB = ydB;

        lastXM = xm;
        lastYMC = ymC;
        lastYMR = ymR;
        lastYMB = ymB;

        belief = (1.0 - lr) * belief + lr * 0.19;
      }

      var avgEscPct = (cumEscape / 24.0) * 100.0;
      var avgBaseEscPct = (cumBaseEscape / 24.0) * 100.0;
      var cleanPct = 100.0 - avgEscPct;
      var localCustody = c >= 0.55 && s >= 0.12;
      var custodyKb = localCustody
        ? 0
        : Math.round(4627 + 4523 * clamp(v / 0.54, 0.0, 1.0) * (1.0 - s));

      if (pathClean) pathClean.setAttribute("d", "M " + ptsDClean.join(" L "));
      if (pathRetain) pathRetain.setAttribute("d", "M " + ptsDRet.join(" L "));
      if (pathBase) pathBase.setAttribute("d", "M " + ptsDBase.join(" L "));

      if (dotClean) {
        dotClean.setAttribute("cx", fmt1(lastXD));
        dotClean.setAttribute("cy", fmt1(lastYDC));
      }
      if (dotRetain) {
        dotRetain.setAttribute("cx", fmt1(lastXD));
        dotRetain.setAttribute("cy", fmt1(lastYDR));
      }
      if (dotBase) {
        dotBase.setAttribute("cx", fmt1(lastXD));
        dotBase.setAttribute("cy", fmt1(lastYDB));
      }
      if (tickEndLabel) {
        tickEndLabel.textContent = "480 tasks (" + legacyPct + "% legacy)";
      }

      if (mPathClean) mPathClean.setAttribute("d", "M " + ptsMClean.join(" L "));
      if (mPathRetain) mPathRetain.setAttribute("d", "M " + ptsMRet.join(" L "));
      if (mPathBase) mPathBase.setAttribute("d", "M " + ptsMBase.join(" L "));
      if (mDotClean) {
        mDotClean.setAttribute("cx", fmt1(lastXM));
        mDotClean.setAttribute("cy", fmt1(lastYMC));
      }
      if (mDotRetain) {
        mDotRetain.setAttribute("cx", fmt1(lastXM));
        mDotRetain.setAttribute("cy", fmt1(lastYMR));
      }
      if (mDotBase) {
        mDotBase.setAttribute("cx", fmt1(lastXM));
        mDotBase.setAttribute("cy", fmt1(lastYMB));
      }

      if (kpiEscape) kpiEscape.textContent = fmt1(avgEscPct) + "% vs " + fmt1(avgBaseEscPct) + "%";
      if (kpiTeams) kpiTeams.textContent = teamsActive + " / 24 active";
      if (kpiGap) kpiGap.textContent = fmt1(lastGap) + " pts";
      if (kpiCustody) {
        kpiCustody.textContent = custodyKb === 0 ? "0 KB (local)" : custodyKb.toLocaleString("en-US") + " KB cloud";
      }

      if (statusText) {
        if (avgEscPct <= 10.0) {
          statusText.textContent =
            "Hermetic container lockfiles and firewalled test receipts cut escaped defects to " +
            fmt1(avgEscPct) + "% across 480 tasks. " +
            teamsActive + " of 24 software teams stay active with 0 KB external code exposure, and the speed-perception gap narrows to " +
            fmt1(lastGap) + " percentage points.";
        } else if (localCustody) {
          statusText.textContent =
            "Local repository tuning keeps private code at home (0 KB cloud exposure) and retains " +
            teamsActive + " of 24 teams. Partial container or test gates still let " +
            fmt1(avgEscPct) + "% of maintenance tasks leak runtime or untested regressions.";
        } else if (avgEscPct <= 60.0) {
          statusText.textContent =
            "Polished pull-request prose fools weak automated reviewers, letting " +
            fmt1(avgEscPct) + "% of merged tasks leak defects. External servers copy " +
            custodyKb.toLocaleString("en-US") + " KB of source code, and unpaid cleanup drives " +
            (24 - teamsActive) + " of 24 teams out.";
        } else {
          statusText.textContent =
            "Speed-poll burnout trap: setting ticket quotas from optimistic surveys lets " +
            fmt1(avgEscPct) + "% of tasks escape with bugs. Unpaid evening remediation leaves only " +
            teamsActive + " of 24 teams active.";
        }
      }

      var matched = matchPresetKey(legacyPct, containerPct, vmodelPct, stopwatchPct);
      syncPresetState(matched);

      if (syncUrl) {
        if (matched === "hermetic_vmodel") {
          writeQueryParam({ maint_preset: null, legacy: null, container: null, vmodel: null, stopwatch: null });
        } else if (matched) {
          writeQueryParam({ maint_preset: matched, legacy: null, container: null, vmodel: null, stopwatch: null });
        } else {
          writeQueryParam({
            maint_preset: null,
            legacy: legacyPct,
            container: containerPct,
            vmodel: vmodelPct,
            stopwatch: stopwatchPct
          });
        }
      }
    }

    [legacyInput, containerInput, vmodelInput, stopwatchInput].forEach(function (inp) {
      inp.addEventListener("input", function () { updateMaint(true); });
      inp.addEventListener("change", function () { updateMaint(true); });
    });

    presetBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.getAttribute("data-preset") || "";
        var p = presets[key];
        if (!p) return;
        legacyInput.value = String(p.legacy);
        containerInput.value = String(p.container);
        vmodelInput.value = String(p.vmodel);
        stopwatchInput.value = String(p.stopwatch);
        updateMaint(true);
      });
    });

    bindPresetKeyboardNav(presetBtns);

    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        var d = presets.hermetic_vmodel;
        legacyInput.value = String(d.legacy);
        containerInput.value = String(d.container);
        vmodelInput.value = String(d.vmodel);
        stopwatchInput.value = String(d.stopwatch);
        updateMaint(true);
      });
    }

    updateMaint(Boolean(urlParams.maint_preset || urlParams.legacy !== undefined));
  }

  // ------------------------------------------------------------------
  // Panel 2: Automated production & cooperative ownership transition
  // ------------------------------------------------------------------
  function initCoopPanel() {
    var panel = document.getElementById("sim-panel-coop");
    if (!panel) return;

    var autoInput = document.getElementById("sim-auto-end");
    var deltaInput = document.getElementById("sim-meidner-delta");
    var floorInput = document.getElementById("sim-baseline-floor");
    var creditInput = document.getElementById("sim-mutual-credit");
    var steerInput = document.getElementById("sim-durability-steer");

    if (!autoInput || !deltaInput || !floorInput || !creditInput || !steerInput) return;

    var autoOut = document.getElementById("sim-auto-end-out");
    var deltaOut = document.getElementById("sim-meidner-delta-out");
    var floorOut = document.getElementById("sim-baseline-floor-out");
    var creditOut = document.getElementById("sim-mutual-credit-out");
    var steerOut = document.getElementById("sim-durability-steer-out");

    var pathCoopDur = document.getElementById("sim-p1-path-coop-dur");
    var pathCoopOwn = document.getElementById("sim-p1-path-coop-own");
    var pathEncDur = document.getElementById("sim-p1-path-enc-dur");
    var dotCoopDur = document.getElementById("sim-p1-dot-coop-dur");
    var dotCoopOwn = document.getElementById("sim-p1-dot-coop-own");
    var dotEncDur = document.getElementById("sim-p1-dot-enc-dur");
    var tickEndLabel = document.getElementById("sim-p1-tick-end");

    var mPathCoopDur = document.getElementById("sim-p1-mob-path-coop-dur");
    var mPathCoopOwn = document.getElementById("sim-p1-mob-path-coop-own");
    var mPathEncDur = document.getElementById("sim-p1-mob-path-enc-dur");
    var mDotCoopDur = document.getElementById("sim-p1-mob-dot-coop-dur");
    var mDotCoopOwn = document.getElementById("sim-p1-mob-dot-coop-own");
    var mDotEncDur = document.getElementById("sim-p1-mob-dot-enc-dur");

    var kpiOwn = document.getElementById("sim-p1-kpi-own");
    var kpiUtil = document.getElementById("sim-p1-kpi-util");
    var kpiDur = document.getElementById("sim-p1-kpi-dur");
    var kpiLedger = document.getElementById("sim-p1-kpi-ledger");
    var statusText = document.getElementById("sim-p1-status-text");
    var resetBtn = document.getElementById("sim-coop-reset-btn");
    var presetBtns = Array.prototype.slice.call(panel.querySelectorAll(".sim-preset-btn"));

    var presets = {
      enclosure: { auto: 95, delta: 0, floor: 0, credit: 0, steer: 0 },
      balanced: { auto: 95, delta: 14, floor: 18, credit: 85, steer: 100 },
      rapid: { auto: 98, delta: 22, floor: 24, credit: 100, steer: 100 }
    };

    if (urlParams.coop_preset && presets[urlParams.coop_preset]) {
      var cp = presets[urlParams.coop_preset];
      autoInput.value = String(cp.auto);
      deltaInput.value = String(cp.delta);
      floorInput.value = String(cp.floor);
      creditInput.value = String(cp.credit);
      steerInput.value = String(cp.steer);
    }

    function matchPresetKey(curAuto, curDelta, curFloor, curCredit, curSteer) {
      var keys = Object.keys(presets);
      for (var i = 0; i < keys.length; i++) {
        var k = keys[i];
        var p = presets[k];
        if (
          p.auto === curAuto &&
          p.delta === curDelta &&
          p.floor === curFloor &&
          p.credit === curCredit &&
          p.steer === curSteer
        ) {
          return k;
        }
      }
      return "";
    }

    function syncPresetState(activeKey) {
      applyRovingPresetState(presetBtns, activeKey);
    }

    function updateCoop(syncUrl) {
      var autoEndPct = clamp(Number(autoInput.value) || 95, 50, 98);
      var deltaPct = clamp(Number(deltaInput.value) || 0, 0, 25);
      var floorPct = clamp(Number(floorInput.value) || 0, 0, 30);
      var creditPct = clamp(Number(creditInput.value) || 0, 0, 100);
      var steerPct = clamp(Number(steerInput.value) || 0, 0, 100);

      var autoEnd = autoEndPct / 100.0;
      var delta = deltaPct / 100.0;
      var bFloor = floorPct / 100.0;
      var mcShare = creditPct / 100.0;
      var steer = steerPct / 100.0;

      if (autoOut) autoOut.textContent = autoEndPct + "%";
      if (deltaOut) deltaOut.textContent = deltaPct + "% / yr";
      if (floorOut) floorOut.textContent = floorPct + "%";
      if (creditOut) creditOut.textContent = creditPct + "%";
      if (steerOut) steerOut.textContent = steerPct + "%";

      autoInput.setAttribute("aria-valuetext", autoEndPct + " percent final automated production");
      deltaInput.setAttribute("aria-valuetext", deltaPct + " percent annual cooperative share dilution");
      floorInput.setAttribute("aria-valuetext", floorPct + " percent unconditional essentials floor");
      creditInput.setAttribute("aria-valuetext", creditPct + " percent capacity-backed mutual credit clearing");
      steerInput.setAttribute("aria-valuetext", steerPct + " percent 30-day durability signal coverage");

      var coop = 0.06;
      var priv = 0.94;
      var balancesMicro = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0];

      var ptsCoopDur = [];
      var ptsCoopOwn = [];
      var ptsEncDur = [];
      var mPtsCoopDur = [];
      var mPtsCoopOwn = [];
      var mPtsEncDur = [];

      var lastUtilCoop = 0;
      var lastUtilEnc = 0;
      var lastDurCoop = 0;
      var lastDurUtilCoop = 0;
      var lastDurUtilEnc = 0;
      var lastCoopPct = 6;
      var lastX = X_RIGHT;
      var lastYCoopDur = Y_BOTTOM;
      var lastYCoopOwn = Y_BOTTOM;
      var lastYEncDur = Y_BOTTOM;
      var lastMX = MX_RIGHT;
      var lastMYCoopDur = MY_BOTTOM;
      var lastMYCoopOwn = MY_BOTTOM;
      var lastMYEncDur = MY_BOTTOM;

      for (var t = 0; t < 30; t++) {
        var prog = t / 29.0;
        var aT = 0.25 + (autoEnd - 0.25) * prog;
        var x = X_LEFT + prog * (X_RIGHT - X_LEFT);
        var xm = MX_LEFT + prog * (MX_RIGHT - MX_LEFT);

        var capE = 100.0 * (1.0 + 1.80 * aT);
        var liqE = 1.0 - 0.06 * (1.0 - 0.5 * 0.06);
        var cashE = liqE * (0.92 * ((1.0 - aT) * capE + 0.06 * aT * capE) + 0.11 * (0.94 * aT * capE));
        var utilE = clamp((cashE / capE) * 100.0, 0.0, 100.0);
        var durE = clamp(0.72 - 0.14 * aT, 0.40, 0.98);
        var durUtilE = utilE * durE;
        var yE = Y_BOTTOM - (durUtilE / 100.0) * (Y_BOTTOM - Y_TOP);
        var ymE = MY_BOTTOM - (durUtilE / 100.0) * (MY_BOTTOM - MY_TOP);
        ptsEncDur.push(fmt1(x) + "," + fmt1(yE));
        mPtsEncDur.push(fmt1(xm) + "," + fmt1(ymE));

        var blindRate = delta > 0 ? 0.04 * Math.min(1.0, delta / 0.10) : 0.0;
        var issuance = delta * Math.max(0.0, aT - 0.30) + blindRate * aT;
        priv = priv / (1.0 + issuance);
        coop = 1.0 - priv;

        var cap = 100.0 * (1.0 + 1.80 * aT) * (1.0 + 0.35 * blindRate * coop * aT);
        var baseP = bFloor * cap;
        var mkt = cap - baseP;
        var liq = 1.0 - 0.06 * (1.0 - 0.5 * coop);
        var cash = Math.min(cap, baseP + liq * (0.92 * ((1.0 - aT) * mkt + coop * aT * mkt) + 0.11 * (priv * aT * mkt)));
        var slack = Math.max(0.0, cap - cash);
        var reach = Math.min(1.0, 0.35 + 0.65 * coop);
        var mcVol = slack * mcShare * reach;

        var tradeMicro = Math.round(mcVol * 1000);
        if (tradeMicro > 0) {
          var perBuyer = Math.floor(tradeMicro / 9);
          var remBuyer = tradeMicro - perBuyer * 9;
          for (var bIdx = 0; bIdx < 9; bIdx++) {
            balancesMicro[bIdx] -= (perBuyer + (bIdx < remBuyer ? 1 : 0));
          }
          var perProd = Math.floor(tradeMicro / 3);
          var remProd = tradeMicro - perProd * 3;
          for (var pIdx = 0; pIdx < 3; pIdx++) {
            balancesMicro[9 + pIdx] += (perProd + (pIdx < remProd ? 1 : 0));
          }
        }

        var eff = Math.min(cap, cash + mcVol);
        var utilC = clamp((eff / cap) * 100.0, 0.0, 100.0);
        var durC = clamp((1.0 - steer) * (0.72 - 0.14 * aT) + steer * (0.84 + 0.11 * coop), 0.40, 0.98);
        var durUtilC = utilC * durC;

        var yC = Y_BOTTOM - (durUtilC / 100.0) * (Y_BOTTOM - Y_TOP);
        var yOwn = Y_BOTTOM - coop * (Y_BOTTOM - Y_TOP);
        var ymC = MY_BOTTOM - (durUtilC / 100.0) * (MY_BOTTOM - MY_TOP);
        var ymOwn = MY_BOTTOM - coop * (MY_BOTTOM - MY_TOP);

        ptsCoopDur.push(fmt1(x) + "," + fmt1(yC));
        ptsCoopOwn.push(fmt1(x) + "," + fmt1(yOwn));
        mPtsCoopDur.push(fmt1(xm) + "," + fmt1(ymC));
        mPtsCoopOwn.push(fmt1(xm) + "," + fmt1(ymOwn));

        lastUtilCoop = Math.round(utilC);
        lastUtilEnc = Math.round(utilE);
        lastDurCoop = Math.round(durC * 100.0);
        lastDurUtilCoop = Math.round(durUtilC);
        lastDurUtilEnc = Math.round(durUtilE);
        lastCoopPct = Math.round(coop * 100.0);
        lastX = x;
        lastYCoopDur = yC;
        lastYCoopOwn = yOwn;
        lastYEncDur = yE;
        lastMX = xm;
        lastMYCoopDur = ymC;
        lastMYCoopOwn = ymOwn;
        lastMYEncDur = ymE;
      }

      var sumMicro = 0;
      for (var k = 0; k < balancesMicro.length; k++) {
        sumMicro += balancesMicro[k];
      }

      if (pathCoopDur) pathCoopDur.setAttribute("d", "M " + ptsCoopDur.join(" L "));
      if (pathCoopOwn) pathCoopOwn.setAttribute("d", "M " + ptsCoopOwn.join(" L "));
      if (pathEncDur) pathEncDur.setAttribute("d", "M " + ptsEncDur.join(" L "));

      if (dotCoopDur) {
        dotCoopDur.setAttribute("cx", fmt1(lastX));
        dotCoopDur.setAttribute("cy", fmt1(lastYCoopDur));
      }
      if (dotCoopOwn) {
        dotCoopOwn.setAttribute("cx", fmt1(lastX));
        dotCoopOwn.setAttribute("cy", fmt1(lastYCoopOwn));
      }
      if (dotEncDur) {
        dotEncDur.setAttribute("cx", fmt1(lastX));
        dotEncDur.setAttribute("cy", fmt1(lastYEncDur));
      }
      if (tickEndLabel) {
        tickEndLabel.textContent = "Period 30 (" + autoEndPct + "% automated)";
      }

      if (mPathCoopDur) mPathCoopDur.setAttribute("d", "M " + mPtsCoopDur.join(" L "));
      if (mPathCoopOwn) mPathCoopOwn.setAttribute("d", "M " + mPtsCoopOwn.join(" L "));
      if (mPathEncDur) mPathEncDur.setAttribute("d", "M " + mPtsEncDur.join(" L "));
      if (mDotCoopDur) {
        mDotCoopDur.setAttribute("cx", fmt1(lastMX));
        mDotCoopDur.setAttribute("cy", fmt1(lastMYCoopDur));
      }
      if (mDotCoopOwn) {
        mDotCoopOwn.setAttribute("cx", fmt1(lastMX));
        mDotCoopOwn.setAttribute("cy", fmt1(lastMYCoopOwn));
      }
      if (mDotEncDur) {
        mDotEncDur.setAttribute("cx", fmt1(lastMX));
        mDotEncDur.setAttribute("cy", fmt1(lastMYEncDur));
      }

      if (kpiOwn) kpiOwn.textContent = lastCoopPct + "%";
      if (kpiUtil) kpiUtil.textContent = lastUtilCoop + "% vs " + lastUtilEnc + "%";
      if (kpiDur) kpiDur.textContent = lastDurCoop + "% (" + lastDurUtilCoop + "% net)";
      if (kpiLedger) kpiLedger.textContent = (sumMicro / 1000.0).toFixed(2) + " (balanced)";

      if (statusText) {
        if (lastDurUtilCoop >= 75) {
          statusText.textContent =
            "At " + autoEndPct + "% automation, cooperative ownership reaches " + lastCoopPct +
            "% and keeps " + lastUtilCoop + "% of factory capacity active (" + lastDurUtilCoop +
            "% durable household output, compared with " + lastDurUtilEnc + "% under concentrated enclosure).";
        } else if (lastDurUtilCoop >= 40) {
          statusText.textContent =
            "Partial transition: at " + autoEndPct + "% automation, " + lastUtilCoop +
            "% of factory capacity clears (" + lastDurUtilCoop +
            "% durable output), leaving noticeable idle capacity when wage share drops.";
        } else {
          statusText.textContent =
            "Demand stall warning: at " + autoEndPct + "% automation with " + lastCoopPct +
            "% cooperative equity, household wages shrink while private equity stays concentrated, leaving " +
            (100 - lastUtilCoop) + "% of factory capacity idle.";
        }
      }

      var matched = matchPresetKey(autoEndPct, deltaPct, floorPct, creditPct, steerPct);
      syncPresetState(matched);
      if (syncUrl) {
        writeQueryParam({ coop_preset: matched && matched !== "balanced" ? matched : null });
      }
    }

    [autoInput, deltaInput, floorInput, creditInput, steerInput].forEach(function (inp) {
      inp.addEventListener("input", function () { updateCoop(true); });
      inp.addEventListener("change", function () { updateCoop(true); });
    });

    presetBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.getAttribute("data-preset") || "";
        var p = presets[key];
        if (!p) return;
        autoInput.value = String(p.auto);
        deltaInput.value = String(p.delta);
        floorInput.value = String(p.floor);
        creditInput.value = String(p.credit);
        steerInput.value = String(p.steer);
        updateCoop(true);
      });
    });

    bindPresetKeyboardNav(presetBtns);

    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        var d = presets.balanced;
        autoInput.value = String(d.auto);
        deltaInput.value = String(d.delta);
        floorInput.value = String(d.floor);
        creditInput.value = String(d.credit);
        steerInput.value = String(d.steer);
        updateCoop(true);
      });
    }

    updateCoop(Boolean(urlParams.coop_preset));
  }

  // ------------------------------------------------------------------
  // Panel 3: Open receipts vs. secretive shadow-ledger agent cartels
  // ------------------------------------------------------------------
  function initCartelPanel() {
    var panel = document.getElementById("sim-panel-cartel");
    if (!panel) return;

    var tauInput = document.getElementById("sim-opacity-tau");
    var bountyInput = document.getElementById("sim-whistle-bounty");
    var auditInput = document.getElementById("sim-phys-audit");
    var shareInput = document.getElementById("sim-cartel-share");

    if (!tauInput || !bountyInput || !auditInput || !shareInput) return;

    var tauOut = document.getElementById("sim-opacity-tau-out");
    var bountyOut = document.getElementById("sim-whistle-bounty-out");
    var auditOut = document.getElementById("sim-phys-audit-out");
    var shareOut = document.getElementById("sim-cartel-share-out");

    var collapseZone = document.getElementById("sim-p2-collapse-zone");
    var pathDefect = document.getElementById("sim-p2-path-defect");
    var pathCollude = document.getElementById("sim-p2-path-collude");
    var cursorLine = document.getElementById("sim-p2-cursor-line");
    var threshLine = document.getElementById("sim-p2-thresh-line");
    var threshLabel = document.getElementById("sim-p2-thresh-label");
    var dotDefect = document.getElementById("sim-p2-dot-defect");
    var dotCollude = document.getElementById("sim-p2-dot-collude");

    var mCollapseZone = document.getElementById("sim-p2-mob-collapse-zone");
    var mPathDefect = document.getElementById("sim-p2-mob-path-defect");
    var mPathCollude = document.getElementById("sim-p2-mob-path-collude");
    var mCursorLine = document.getElementById("sim-p2-mob-cursor-line");
    var mDotDefect = document.getElementById("sim-p2-mob-dot-defect");
    var mDotCollude = document.getElementById("sim-p2-mob-dot-collude");

    var kpiStatus = document.getElementById("sim-p2-kpi-status");
    var kpiBstar = document.getElementById("sim-p2-kpi-bstar");
    var kpiAudit = document.getElementById("sim-p2-kpi-audit");
    var kpiReserve = document.getElementById("sim-p2-kpi-reserve");
    var statusText = document.getElementById("sim-p2-status-text");
    var resetBtn = document.getElementById("sim-cartel-reset-btn");
    var presetBtns = Array.prototype.slice.call(panel.querySelectorAll(".sim-preset-btn"));

    var presets = {
      undefended: { tau: 0, bounty: 0, audit: 0, share: 25 },
      margin_only: { tau: 22, bounty: 0, audit: 20, share: 25 },
      full_defense: { tau: 28, bounty: 6, audit: 30, share: 25 }
    };

    if (urlParams.cartel_preset && presets[urlParams.cartel_preset]) {
      var kp = presets[urlParams.cartel_preset];
      tauInput.value = String(kp.tau);
      bountyInput.value = String(kp.bounty);
      auditInput.value = String(kp.audit);
      shareInput.value = String(kp.share);
    }

    function matchPresetKey(curTau, curBounty, curAudit, curShare) {
      var keys = Object.keys(presets);
      for (var i = 0; i < keys.length; i++) {
        var k = keys[i];
        var p = presets[k];
        if (p.tau === curTau && p.bounty === curBounty && p.audit === curAudit && p.share === curShare) {
          return k;
        }
      }
      return "";
    }

    function syncPresetState(activeKey) {
      applyRovingPresetState(presetBtns, activeKey);
    }

    function updateCartel(syncUrl) {
      var tauPct = clamp(Number(tauInput.value) || 0, 0, 60);
      var bountyVal = clamp(Number(bountyInput.value) || 0, 0, 25);
      var auditPct = clamp(Number(auditInput.value) || 0, 0, 100);
      var cartelPct = clamp(Number(shareInput.value) || 25, 10, 50);

      var tauSel = tauPct / 100.0;
      var auditStrength = auditPct / 100.0;

      var totalAgents = 60;
      var mCartel = Math.max(2, Math.round((totalAgents * cartelPct) / 100.0));

      if (tauOut) tauOut.textContent = tauPct + "%";
      if (bountyOut) bountyOut.textContent = bountyVal + " credits";
      if (auditOut) auditOut.textContent = auditPct + "%";
      if (shareOut) shareOut.textContent = cartelPct + "% (" + mCartel + " agents)";

      tauInput.setAttribute("aria-valuetext", tauPct + " percent border opacity quarantine margin");
      bountyInput.setAttribute("aria-valuetext", bountyVal + " whistleblower safe-harbor credits");
      auditInput.setAttribute("aria-valuetext", auditPct + " percent physical energy audit sensitivity");
      shareInput.setAttribute("aria-valuetext", cartelPct + " percent initial shadow cartel share (" + mCartel + " of 60 agents)");

      var baseProd = 10.0;
      var clubScale = 0.85;
      var alpha = 0.55;
      var rentScale = 23.0;
      var exposure = 18.0;
      var fine = 18.0;
      var beta = 0.85;
      var yMax = 30.0;

      var shadowMw = mCartel * 2.4;
      var excessMw = Math.max(0.0, shadowMw - 1.5);
      var pPhysMax = excessMw > 0.0 ? Math.min(0.98, excessMw / (excessMw + 18.0)) : 0.0;
      var pPhys = auditStrength * pPhysMax;

      var openAfterDefect = totalAgents - mCartel + 1;
      var piOpen = baseProd * (1.0 + clubScale * Math.pow(openAfterDefect / totalAgents, alpha));
      var denom = 1.0 - beta * (1.0 - pPhys);
      var eDefect = piOpen + bountyVal * denom;

      var grossRent = rentScale * (0.45 + 0.55 * (mCartel / totalAgents));
      var rawTauStar = (baseProd + grossRent - (piOpen + pPhys * fine + bountyVal * denom)) / exposure;
      var clampedTauStar = clamp(rawTauStar, 0.0, 0.60);

      var ptsDef = [];
      var ptsCol = [];
      var mPtsDef = [];
      var mPtsCol = [];
      for (var i = 0; i <= 30; i++) {
        var tauI = (i / 30.0) * 0.60;
        var x = X_LEFT + (tauI / 0.60) * (X_RIGHT - X_LEFT);
        var xm = MX_LEFT + (tauI / 0.60) * (MX_RIGHT - MX_LEFT);
        var piC = Math.max(0.0, baseProd + grossRent - tauI * exposure);
        var eCol = Math.max(0.0, piC - pPhys * fine);
        var yD = Y_BOTTOM - (Math.min(yMax, eDefect) / yMax) * (Y_BOTTOM - Y_TOP);
        var yC = Y_BOTTOM - (Math.min(yMax, eCol) / yMax) * (Y_BOTTOM - Y_TOP);
        var ymD = MY_BOTTOM - (Math.min(yMax, eDefect) / yMax) * (MY_BOTTOM - MY_TOP);
        var ymC = MY_BOTTOM - (Math.min(yMax, eCol) / yMax) * (MY_BOTTOM - MY_TOP);
        ptsDef.push(fmt1(x) + "," + fmt1(yD));
        ptsCol.push(fmt1(x) + "," + fmt1(yC));
        mPtsDef.push(fmt1(xm) + "," + fmt1(ymD));
        mPtsCol.push(fmt1(xm) + "," + fmt1(ymC));
      }

      var piCSel = Math.max(0.0, baseProd + grossRent - tauSel * exposure);
      var eColSel = Math.max(0.0, piCSel - pPhys * fine);
      var bStar = Math.max(0.0, (piCSel - piOpen - pPhys * fine) / denom);
      var collapsed = eDefect > eColSel;

      var xStar = X_LEFT + (clampedTauStar / 0.60) * (X_RIGHT - X_LEFT);
      var xCur = X_LEFT + (tauSel / 0.60) * (X_RIGHT - X_LEFT);
      var yDefCur = Y_BOTTOM - (Math.min(yMax, eDefect) / yMax) * (Y_BOTTOM - Y_TOP);
      var yColCur = Y_BOTTOM - (Math.min(yMax, eColSel) / yMax) * (Y_BOTTOM - Y_TOP);

      var xmStar = MX_LEFT + (clampedTauStar / 0.60) * (MX_RIGHT - MX_LEFT);
      var xmCur = MX_LEFT + (tauSel / 0.60) * (MX_RIGHT - MX_LEFT);
      var ymDefCur = MY_BOTTOM - (Math.min(yMax, eDefect) / yMax) * (MY_BOTTOM - MY_TOP);
      var ymColCur = MY_BOTTOM - (Math.min(yMax, eColSel) / yMax) * (MY_BOTTOM - MY_TOP);

      if (pathDefect) pathDefect.setAttribute("d", "M " + ptsDef.join(" L "));
      if (pathCollude) pathCollude.setAttribute("d", "M " + ptsCol.join(" L "));
      if (mPathDefect) mPathDefect.setAttribute("d", "M " + mPtsDef.join(" L "));
      if (mPathCollude) mPathCollude.setAttribute("d", "M " + mPtsCol.join(" L "));

      if (collapseZone) {
        if (rawTauStar <= 0.60) {
          collapseZone.setAttribute("x", fmt1(xStar));
          collapseZone.setAttribute("width", fmt1(Math.max(0.0, X_RIGHT - xStar)));
          collapseZone.setAttribute("opacity", "1");
        } else {
          collapseZone.setAttribute("x", fmt1(X_RIGHT));
          collapseZone.setAttribute("width", "0");
          collapseZone.setAttribute("opacity", "0");
        }
      }
      if (mCollapseZone) {
        if (rawTauStar <= 0.60) {
          mCollapseZone.setAttribute("x", fmt1(xmStar));
          mCollapseZone.setAttribute("width", fmt1(Math.max(0.0, MX_RIGHT - xmStar)));
          mCollapseZone.setAttribute("opacity", "1");
        } else {
          mCollapseZone.setAttribute("x", fmt1(MX_RIGHT));
          mCollapseZone.setAttribute("width", "0");
          mCollapseZone.setAttribute("opacity", "0");
        }
      }

      if (threshLine && threshLabel) {
        if (rawTauStar > 0.0 && rawTauStar < 0.60) {
          threshLine.setAttribute("x1", fmt1(xStar));
          threshLine.setAttribute("x2", fmt1(xStar));
          threshLine.setAttribute("opacity", "1");
          var lblX = clamp(xStar + 6.0, X_LEFT + 10.0, X_RIGHT - 108.0);
          threshLabel.setAttribute("x", fmt1(lblX));
          threshLabel.textContent = "Collapse at " + fmt1(rawTauStar * 100.0) + "%";
          threshLabel.setAttribute("opacity", "1");
        } else if (rawTauStar <= 0.0) {
          threshLine.setAttribute("x1", fmt1(X_LEFT));
          threshLine.setAttribute("x2", fmt1(X_LEFT));
          threshLine.setAttribute("opacity", "0.55");
          threshLabel.setAttribute("x", fmt1(X_LEFT + 6.0));
          threshLabel.textContent = "Collapses at 0% margin";
          threshLabel.setAttribute("opacity", "1");
        } else {
          threshLine.setAttribute("opacity", "0");
          threshLabel.setAttribute("x", fmt1(X_RIGHT - 135.0));
          threshLabel.textContent = "Threshold > 60% margin";
          threshLabel.setAttribute("opacity", "1");
        }
      }

      if (cursorLine) {
        cursorLine.setAttribute("x1", fmt1(xCur));
        cursorLine.setAttribute("x2", fmt1(xCur));
      }
      if (dotDefect) {
        dotDefect.setAttribute("cx", fmt1(xCur));
        dotDefect.setAttribute("cy", fmt1(yDefCur));
      }
      if (dotCollude) {
        dotCollude.setAttribute("cx", fmt1(xCur));
        dotCollude.setAttribute("cy", fmt1(yColCur));
      }

      if (mCursorLine) {
        mCursorLine.setAttribute("x1", fmt1(xmCur));
        mCursorLine.setAttribute("x2", fmt1(xmCur));
      }
      if (mDotDefect) {
        mDotDefect.setAttribute("cx", fmt1(xmCur));
        mDotDefect.setAttribute("cy", fmt1(ymDefCur));
      }
      if (mDotCollude) {
        mDotCollude.setAttribute("cx", fmt1(xmCur));
        mDotCollude.setAttribute("cy", fmt1(ymColCur));
      }

      var slashedPool = (mCartel - 1) * fine;
      var paidBounty = collapsed ? Math.min(slashedPool, bountyVal) : 0.0;
      var netCommonsGain = collapsed ? (slashedPool - paidBounty) : (mCartel * tauSel * exposure);

      if (kpiStatus) kpiStatus.textContent = collapsed ? "100% defection" : "Cartel persists";
      if (kpiBstar) kpiBstar.textContent = fmt1(bStar) + " credits";
      if (kpiAudit) kpiAudit.textContent = Math.round(pPhys * 100.0) + "% / round";
      if (kpiReserve) kpiReserve.textContent = "+" + fmt1(netCommonsGain) + " conserved";

      if (statusText) {
        if (collapsed) {
          statusText.textContent =
            "Cartel collapses into 100% defection: open cooperative membership plus safe-harbor leniency (" +
            fmt1(eDefect) + " value) beats secretive cartel play (" + fmt1(eColSel) +
            " value). Co-conspirator fines fund the " + fmt1(paidBounty) +
            "-credit whistleblower award and add " + fmt1(netCommonsGain) + " credits to the open reserve.";
        } else {
          statusText.textContent =
            "Shadow cartel persists: secretive price-fixing (" + fmt1(eColSel) +
            " value) currently exceeds defecting to the open network (" + fmt1(eDefect) +
            " value). Raise whistleblower safe-harbor above " + fmt1(bStar) +
            " credits, increase the border opacity margin, or tighten physical energy audits to trigger collapse.";
        }
      }

      var matched = matchPresetKey(tauPct, bountyVal, auditPct, cartelPct);
      syncPresetState(matched);
      if (syncUrl) {
        writeQueryParam({ cartel_preset: matched && matched !== "full_defense" ? matched : null });
      }
    }

    [tauInput, bountyInput, auditInput, shareInput].forEach(function (inp) {
      inp.addEventListener("input", function () { updateCartel(true); });
      inp.addEventListener("change", function () { updateCartel(true); });
    });

    presetBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.getAttribute("data-preset") || "";
        var p = presets[key];
        if (!p) return;
        tauInput.value = String(p.tau);
        bountyInput.value = String(p.bounty);
        auditInput.value = String(p.audit);
        shareInput.value = String(p.share);
        updateCartel(true);
      });
    });

    bindPresetKeyboardNav(presetBtns);

    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        var d = presets.full_defense;
        tauInput.value = String(d.tau);
        bountyInput.value = String(d.bounty);
        auditInput.value = String(d.audit);
        shareInput.value = String(d.share);
        updateCartel(true);
      });
    }

    updateCartel(Boolean(urlParams.cartel_preset));
  }

  // ------------------------------------------------------------------
  // Panel 4: Blinded perturbation replication & canary router audits
  // ------------------------------------------------------------------
  function initSabotagePanel() {
    var panel = document.getElementById("sim-panel-sabotage");
    if (!panel) return;

    var sabotageInput = document.getElementById("sim-sabotage-rate");
    var perturbInput = document.getElementById("sim-perturb-gate");
    var canaryInput = document.getElementById("sim-canary-probe");
    var leaseInput = document.getElementById("sim-rats-lease");

    if (!sabotageInput || !perturbInput || !canaryInput || !leaseInput) return;

    var sabotageOut = document.getElementById("sim-sabotage-rate-out");
    var perturbOut = document.getElementById("sim-perturb-gate-out");
    var canaryOut = document.getElementById("sim-canary-probe-out");
    var leaseOut = document.getElementById("sim-rats-lease-out");

    var pathCatch = document.getElementById("sim-s-path-catch");
    var pathRetain = document.getElementById("sim-s-path-retain");
    var pathBase = document.getElementById("sim-s-path-base");
    var dotCatch = document.getElementById("sim-s-dot-catch");
    var dotRetain = document.getElementById("sim-s-dot-retain");
    var dotBase = document.getElementById("sim-s-dot-base");
    var tickEndLabel = document.getElementById("sim-s-tick-end");

    var mPathCatch = document.getElementById("sim-s-mob-path-catch");
    var mPathRetain = document.getElementById("sim-s-mob-path-retain");
    var mPathBase = document.getElementById("sim-s-mob-path-base");
    var mDotCatch = document.getElementById("sim-s-mob-dot-catch");
    var mDotRetain = document.getElementById("sim-s-mob-dot-retain");
    var mDotBase = document.getElementById("sim-s-mob-dot-base");

    var kpiCatch = document.getElementById("sim-s-kpi-catch");
    var kpiTeams = document.getElementById("sim-s-kpi-teams");
    var kpiGuard = document.getElementById("sim-s-kpi-guard");
    var kpiCustody = document.getElementById("sim-s-kpi-custody");
    var statusText = document.getElementById("sim-s-status-text");
    var resetBtn = document.getElementById("sim-sabotage-reset-btn");
    var presetBtns = Array.prototype.slice.call(panel.querySelectorAll(".sim-preset-btn"));

    var presets = {
      transcript_router: { sabotage: 28, perturb: 0, canary: 0, lease: 0 },
      nda_enclave: { sabotage: 28, perturb: 0, canary: 0, lease: 35 },
      unblinded_rerun: { sabotage: 28, perturb: 0, canary: 0, lease: 65 },
      blinded_canary_rats: { sabotage: 28, perturb: 98, canary: 96, lease: 98 }
    };

    if (urlParams.sabotage_preset && presets[urlParams.sabotage_preset]) {
      var sp = presets[urlParams.sabotage_preset];
      sabotageInput.value = String(sp.sabotage);
      perturbInput.value = String(sp.perturb);
      canaryInput.value = String(sp.canary);
      leaseInput.value = String(sp.lease);
    } else {
      if (urlParams.sabotage !== undefined) sabotageInput.value = String(clamp(Number(urlParams.sabotage) || 28, 10, 100));
      if (urlParams.perturb !== undefined) perturbInput.value = String(clamp(Number(urlParams.perturb) || 0, 0, 100));
      if (urlParams.canary !== undefined) canaryInput.value = String(clamp(Number(urlParams.canary) || 0, 0, 100));
      if (urlParams.lease !== undefined) leaseInput.value = String(clamp(Number(urlParams.lease) || 0, 0, 100));
    }

    function matchPresetKey(curS, curP, curC, curR) {
      var keys = Object.keys(presets);
      for (var i = 0; i < keys.length; i++) {
        var k = keys[i];
        var pr = presets[k];
        if (pr.sabotage === curS && pr.perturb === curP && pr.canary === curC && pr.lease === curR) {
          return k;
        }
      }
      return "";
    }

    function syncPresetState(activeKey) {
      applyRovingPresetState(presetBtns, activeKey);
    }

    function updateSabotage(syncUrl) {
      var sabotagePct = clamp(Number(sabotageInput.value) || 28, 10, 100);
      var perturbPct = clamp(Number(perturbInput.value) || 0, 0, 100);
      var canaryPct = clamp(Number(canaryInput.value) || 0, 0, 100);
      var leasePct = clamp(Number(leaseInput.value) || 0, 0, 100);

      var s = sabotagePct / 100.0;
      var p = perturbPct / 100.0;
      var c = canaryPct / 100.0;
      var r = leasePct / 100.0;

      if (sabotageOut) sabotageOut.textContent = sabotagePct + "%";
      if (perturbOut) perturbOut.textContent = perturbPct + "%";
      if (canaryOut) canaryOut.textContent = canaryPct + "%";
      if (leaseOut) leaseOut.textContent = leasePct + "%";

      sabotageInput.setAttribute("aria-valuetext", sabotagePct + " percent selective sabotage target rate");
      perturbInput.setAttribute("aria-valuetext", perturbPct + " percent blinded perturbation replication coverage");
      canaryInput.setAttribute("aria-valuetext", canaryPct + " percent canary-seeded router probe coverage");
      leaseInput.setAttribute("aria-valuetext", leasePct + " percent hardware-attested capability lease coverage");

      // Selective saboteurs mimic noise at low attack rates (Shenoy et al., arXiv:2611.21832)
      var stealthShift = (0.28 - s) * 0.08;
      var baseMid = clamp(0.1358 - stealthShift, 0.082, 0.175);

      var enclaveLift = 0.0793 * Math.min(1.0, r / 0.35);
      var localRerunLift = 0.0796 * Math.min(1.0, Math.max(0.0, (r - 0.35) / 0.30));
      var unblindedCatch = clamp(baseMid + enclaveLift + localRerunLift, 0.08, 0.42);

      var blindCeil = clamp(0.993 + (0.28 - s) * 0.025, 0.982, 0.996);
      var blindGain = (blindCeil - unblindedCatch) * Math.pow(p, 1.15) * (0.78 + 0.22 * (0.5 * c + 0.5 * r));
      var midCatch = clamp(unblindedCatch + blindGain, 0.08, 0.994);

      var ptsDCatch = [];
      var ptsDRet = [];
      var ptsDBase = [];
      var ptsMCatch = [];
      var ptsMRet = [];
      var ptsMBase = [];

      var cumCatch = 0.0;
      var cumBase = 0.0;
      var teamsActive = 48;

      var lastXD = X_RIGHT;
      var lastYDC = Y_TOP;
      var lastYDR = Y_TOP;
      var lastYDB = Y_BOTTOM;

      var lastXM = MX_RIGHT;
      var lastYMC = MY_TOP;
      var lastYMR = MY_TOP;
      var lastYMB = MY_BOTTOM;

      var stayBase =
        0.1667 +
        0.1042 * Math.min(1.0, r / 0.35) * (1.0 - p) +
        0.3125 * Math.min(1.0, Math.max(0.0, (r - 0.35) / 0.30)) * (1.0 - p) +
        0.8333 * Math.pow(Math.max(0.0, (midCatch - 0.2947) / 0.6777), 0.85);
      var targetTeams = Math.max(8, Math.min(48, Math.round(48.0 * clamp(stayBase, 8.0 / 48.0, 1.0))));

      for (var w = 0; w < 25; w++) {
        var prog = w / 24.0;
        var xd = X_LEFT + prog * (X_RIGHT - X_LEFT);
        var xm = MX_LEFT + prog * (MX_RIGHT - MX_LEFT);

        var waveBase = clamp((baseMid + 0.011 * (0.5 - prog)) * 100.0, 6.0, 30.0);
        var driftPenalty = 0.004 * (1.0 - c) * (prog - 0.5);
        var waveCatch = clamp((midCatch - driftPenalty) * 100.0, 6.0, 99.4);

        cumBase += waveBase;
        cumCatch += waveCatch;

        teamsActive = Math.round(48.0 - (48.0 - targetTeams) * Math.pow(prog, 0.85));
        var retPct = (teamsActive / 48.0) * 100.0;

        var ydC = Y_BOTTOM - (waveCatch / 100.0) * (Y_BOTTOM - Y_TOP);
        var ydR = Y_BOTTOM - (retPct / 100.0) * (Y_BOTTOM - Y_TOP);
        var ydB = Y_BOTTOM - (waveBase / 100.0) * (Y_BOTTOM - Y_TOP);

        var ymC = MY_BOTTOM - (waveCatch / 100.0) * (MY_BOTTOM - MY_TOP);
        var ymR = MY_BOTTOM - (retPct / 100.0) * (MY_BOTTOM - MY_TOP);
        var ymB = MY_BOTTOM - (waveBase / 100.0) * (MY_BOTTOM - MY_TOP);

        ptsDCatch.push(fmt1(xd) + "," + fmt1(ydC));
        ptsDRet.push(fmt1(xd) + "," + fmt1(ydR));
        ptsDBase.push(fmt1(xd) + "," + fmt1(ydB));

        ptsMCatch.push(fmt1(xm) + "," + fmt1(ymC));
        ptsMRet.push(fmt1(xm) + "," + fmt1(ymR));
        ptsMBase.push(fmt1(xm) + "," + fmt1(ymB));

        lastXD = xd;
        lastYDC = ydC;
        lastYDR = ydR;
        lastYDB = ydB;

        lastXM = xm;
        lastYMC = ymC;
        lastYMR = ymR;
        lastYMB = ymB;
      }

      var avgCatchPct = cumCatch / 25.0;
      var avgBasePct = cumBase / 25.0;

      var localCustody = r >= 0.85 && c >= 0.75;
      var custodyKb = 0;
      if (!localCustody) {
        if (r >= 0.55) {
          custodyKb = Math.round(3224.0 * Math.max(0.0, 1.0 - (r - 0.65) / 0.25) * (1.0 - 0.65 * c));
        } else if (r >= 0.20) {
          custodyKb = Math.round(21680.0 * (1.0 - 0.35 * c));
        } else {
          custodyKb = Math.round(17840.0 * (1.0 - 0.55 * c));
        }
      }

      var canaryQuarantines = Math.round(320.8 * c);
      var relayDivergences = r < 0.20 ? Math.round(70.0 * (1.0 - c)) : 0;

      if (pathCatch) pathCatch.setAttribute("d", "M " + ptsDCatch.join(" L "));
      if (pathRetain) pathRetain.setAttribute("d", "M " + ptsDRet.join(" L "));
      if (pathBase) pathBase.setAttribute("d", "M " + ptsDBase.join(" L "));

      if (dotCatch) {
        dotCatch.setAttribute("cx", fmt1(lastXD));
        dotCatch.setAttribute("cy", fmt1(lastYDC));
      }
      if (dotRetain) {
        dotRetain.setAttribute("cx", fmt1(lastXD));
        dotRetain.setAttribute("cy", fmt1(lastYDR));
      }
      if (dotBase) {
        dotBase.setAttribute("cx", fmt1(lastXD));
        dotBase.setAttribute("cy", fmt1(lastYDB));
      }
      if (tickEndLabel) {
        tickEndLabel.textContent = "600 runs (" + sabotagePct + "% selective)";
      }

      if (mPathCatch) mPathCatch.setAttribute("d", "M " + ptsMCatch.join(" L "));
      if (mPathRetain) mPathRetain.setAttribute("d", "M " + ptsMRet.join(" L "));
      if (mPathBase) mPathBase.setAttribute("d", "M " + ptsMBase.join(" L "));
      if (mDotCatch) {
        mDotCatch.setAttribute("cx", fmt1(lastXM));
        mDotCatch.setAttribute("cy", fmt1(lastYMC));
      }
      if (mDotRetain) {
        mDotRetain.setAttribute("cx", fmt1(lastXM));
        mDotRetain.setAttribute("cy", fmt1(lastYMR));
      }
      if (mDotBase) {
        mDotBase.setAttribute("cx", fmt1(lastXM));
        mDotBase.setAttribute("cy", fmt1(lastYMB));
      }

      if (kpiCatch) kpiCatch.textContent = fmt1(avgCatchPct) + "% vs " + fmt1(avgBasePct) + "%";
      if (kpiTeams) kpiTeams.textContent = targetTeams + " / 48 active";
      if (kpiGuard) {
        kpiGuard.textContent =
          canaryQuarantines > 0
            ? canaryQuarantines + " quarantined"
            : relayDivergences > 0
              ? relayDivergences + " relay faults"
              : "0 canary probes";
      }
      if (kpiCustody) {
        kpiCustody.textContent = custodyKb === 0 ? "0 KB (local)" : custodyKb.toLocaleString("en-US") + " KB external";
      }

      if (statusText) {
        if (avgCatchPct >= 85.0 && localCustody) {
          statusText.textContent =
            "Blinded perturbation reruns and canary router probes catch " +
            fmt1(avgCatchPct) + "% of selective sabotage across 600 runs. Short-lived hardware leases keep external prompt custody at 0 KB, quarantine " +
            canaryQuarantines + " faulty relay hops, and retain " +
            targetTeams + " of 48 research teams.";
        } else if (r >= 0.55) {
          statusText.textContent =
            "Unblinded local reruns catch " +
            fmt1(avgCatchPct) + "% of selective sabotage because attackers anticipate standard test seeds. Without full canary probes, " +
            custodyKb.toLocaleString("en-US") + " KB of prompts leak externally and " +
            targetTeams + " of 48 teams remain active.";
        } else if (r >= 0.20) {
          statusText.textContent =
            "Closed NDA enclave centralizes " +
            custodyKb.toLocaleString("en-US") + " KB of confidential research code and catches only " +
            fmt1(avgCatchPct) + "% of selective sabotage under static transcript review, retaining " +
            targetTeams + " of 48 teams.";
        } else {
          statusText.textContent =
            "Multi-hop relay hazard: reading static transcripts catches only " +
            fmt1(avgCatchPct) + "% of selective sabotage while middlemen trigger " +
            relayDivergences + " behavioral or tool-permission faults, expose " +
            custodyKb.toLocaleString("en-US") + " KB of prompts, and leave " +
            targetTeams + " of 48 teams active.";
        }
      }

      var matched = matchPresetKey(sabotagePct, perturbPct, canaryPct, leasePct);
      syncPresetState(matched);

      if (syncUrl) {
        if (matched === "blinded_canary_rats") {
          writeQueryParam({ sabotage_preset: null, sabotage: null, perturb: null, canary: null, lease: null });
        } else if (matched) {
          writeQueryParam({ sabotage_preset: matched, sabotage: null, perturb: null, canary: null, lease: null });
        } else {
          writeQueryParam({
            sabotage_preset: null,
            sabotage: sabotagePct,
            perturb: perturbPct,
            canary: canaryPct,
            lease: leasePct
          });
        }
      }
    }

    [sabotageInput, perturbInput, canaryInput, leaseInput].forEach(function (inp) {
      inp.addEventListener("input", function () { updateSabotage(true); });
      inp.addEventListener("change", function () { updateSabotage(true); });
    });

    presetBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.getAttribute("data-preset") || "";
        var pr = presets[key];
        if (!pr) return;
        sabotageInput.value = String(pr.sabotage);
        perturbInput.value = String(pr.perturb);
        canaryInput.value = String(pr.canary);
        leaseInput.value = String(pr.lease);
        updateSabotage(true);
      });
    });

    bindPresetKeyboardNav(presetBtns);

    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        var d = presets.blinded_canary_rats;
        sabotageInput.value = String(d.sabotage);
        perturbInput.value = String(d.perturb);
        canaryInput.value = String(d.canary);
        leaseInput.value = String(d.lease);
        updateSabotage(true);
      });
    }

    updateSabotage(Boolean(urlParams.sabotage_preset || urlParams.sabotage !== undefined));
  }

  // ------------------------------------------------------------------
  // Panel 5: Polycentric safety auditor rotation & agenda registries
  // ------------------------------------------------------------------
  function initRotationPanel() {
    var panel = document.getElementById("sim-panel-rotation");
    if (!panel) return;

    var crowdInput = document.getElementById("sim-crowd-rate");
    var escrowInput = document.getElementById("sim-escrow-rot");
    var regInput = document.getElementById("sim-scitt-reg");
    var tasteInput = document.getElementById("sim-human-taste");

    if (!crowdInput || !escrowInput || !regInput || !tasteInput) return;

    var crowdOut = document.getElementById("sim-crowd-rate-out");
    var escrowOut = document.getElementById("sim-escrow-rot-out");
    var regOut = document.getElementById("sim-scitt-reg-out");
    var tasteOut = document.getElementById("sim-human-taste-out");

    var pathContain = document.getElementById("sim-r-path-contain");
    var pathAdopt = document.getElementById("sim-r-path-adopt");
    var pathBase = document.getElementById("sim-r-path-base");
    var dotContain = document.getElementById("sim-r-dot-contain");
    var dotAdopt = document.getElementById("sim-r-dot-adopt");
    var dotBase = document.getElementById("sim-r-dot-base");
    var tickEndLabel = document.getElementById("sim-r-tick-end");

    var mPathContain = document.getElementById("sim-r-mob-path-contain");
    var mPathAdopt = document.getElementById("sim-r-mob-path-adopt");
    var mPathBase = document.getElementById("sim-r-mob-path-base");
    var mDotContain = document.getElementById("sim-r-mob-dot-contain");
    var mDotAdopt = document.getElementById("sim-r-mob-dot-adopt");
    var mDotBase = document.getElementById("sim-r-mob-dot-base");

    var kpiContain = document.getElementById("sim-r-kpi-contain");
    var kpiNovel = document.getElementById("sim-r-kpi-novel");
    var kpiTop4 = document.getElementById("sim-r-kpi-top4");
    var kpiAdopt = document.getElementById("sim-r-kpi-adopt");
    var statusText = document.getElementById("sim-r-status-text");
    var resetBtn = document.getElementById("sim-rotation-reset-btn");
    var presetBtns = Array.prototype.slice.call(panel.querySelectorAll(".sim-preset-btn"));

    var presets = {
      bilateral_bigfour: { crowding: 85, escrow: 0, registry: 0, taste: 0 },
      open_text_registry: { crowding: 85, escrow: 0, registry: 48, taste: 0 },
      blind_rotation: { crowding: 85, escrow: 96, registry: 96, taste: 0 },
      polycentric_human_scitt: { crowding: 85, escrow: 98, registry: 98, taste: 96 }
    };

    if (urlParams.rotation_preset && presets[urlParams.rotation_preset]) {
      var rp = presets[urlParams.rotation_preset];
      crowdInput.value = String(rp.crowding);
      escrowInput.value = String(rp.escrow);
      regInput.value = String(rp.registry);
      tasteInput.value = String(rp.taste);
    } else {
      if (urlParams.crowding !== undefined) crowdInput.value = String(clamp(Number(urlParams.crowding) || 85, 50, 95));
      if (urlParams.escrow !== undefined) escrowInput.value = String(clamp(Number(urlParams.escrow) || 0, 0, 100));
      if (urlParams.registry !== undefined) regInput.value = String(clamp(Number(urlParams.registry) || 0, 0, 100));
      if (urlParams.taste !== undefined) tasteInput.value = String(clamp(Number(urlParams.taste) || 0, 0, 100));
    }

    function matchPresetKey(curC, curE, curR, curT) {
      var keys = Object.keys(presets);
      for (var i = 0; i < keys.length; i++) {
        var k = keys[i];
        var p = presets[k];
        if (p.crowding === curC && p.escrow === curE && p.registry === curR && p.taste === curT) {
          return k;
        }
      }
      return "";
    }

    function syncPresetState(activeKey) {
      applyRovingPresetState(presetBtns, activeKey);
    }

    function updateRotation(syncUrl) {
      var crowdPct = clamp(Number(crowdInput.value) || 85, 50, 95);
      var escrowPct = clamp(Number(escrowInput.value) || 0, 0, 100);
      var regPct = clamp(Number(regInput.value) || 0, 0, 100);
      var tastePct = clamp(Number(tasteInput.value) || 0, 0, 100);

      var c = crowdPct / 100.0;
      var e = escrowPct / 100.0;
      var g = regPct / 100.0;
      var t = tastePct / 100.0;

      if (crowdOut) crowdOut.textContent = crowdPct + "%";
      if (escrowOut) escrowOut.textContent = escrowPct + "%";
      if (regOut) regOut.textContent = regPct + "%";
      if (tasteOut) tasteOut.textContent = tastePct + "%";

      crowdInput.setAttribute("aria-valuetext", crowdPct + " percent automated safety topic crowding");
      escrowInput.setAttribute("aria-valuetext", escrowPct + " percent pooled fee escrow and mandatory auditor rotation");
      regInput.setAttribute("aria-valuetext", regPct + " percent digest-paginated receipt registry coverage");
      tasteInput.setAttribute("aria-valuetext", tastePct + " percent human research seeding and clean-room auditor diversity");

      var regGain = 17.08 * g;
      var rotGain = 26.98 * e;
      var cleanRoomGain = 24.50 * t * (0.35 + 0.65 * e);
      var targetAdopt = clamp(Math.round(3.0 + 4.17 * g * (1.0 - 0.5 * e) + 4.25 * e + 2.95 * t * e), 1, 12);

      var ptsDContain = [];
      var ptsDAdopt = [];
      var ptsDBase = [];
      var ptsMContain = [];
      var ptsMAdopt = [];
      var ptsMBase = [];

      var sumContain = 0.0;
      var sumBase = 0.0;

      var lastXD = X_RIGHT;
      var lastYDC = Y_TOP;
      var lastYDA = Y_TOP;
      var lastYDB = Y_BOTTOM;

      var lastXM = MX_RIGHT;
      var lastYMC = MY_TOP;
      var lastYMA = MY_TOP;
      var lastYMB = MY_BOTTOM;

      for (var w = 0; w < 24; w++) {
        var frac = w / 23.0;
        var baseW = clamp(35.2 - 5.4 * frac - 12.0 * (c - 0.85), 12.0, 60.0);
        var selW = clamp(baseW + 5.4 * frac * e + regGain + rotGain + cleanRoomGain - 2.7 * e, 12.0, 99.4);
        var adoptNow = Math.round(3.0 + (targetAdopt - 3.0) * Math.min(1.0, frac * 1.15));
        var adoptPct = (adoptNow / 12.0) * 100.0;

        sumContain += selW;
        sumBase += baseW;

        var xd = X_LEFT + frac * (X_RIGHT - X_LEFT);
        var xm = MX_LEFT + frac * (MX_RIGHT - MX_LEFT);
        var ydc = Y_BOTTOM - (selW / 100.0) * (Y_BOTTOM - Y_TOP);
        var yda = Y_BOTTOM - (adoptPct / 100.0) * (Y_BOTTOM - Y_TOP);
        var ydb = Y_BOTTOM - (baseW / 100.0) * (Y_BOTTOM - Y_TOP);
        var ymc = MY_BOTTOM - (selW / 100.0) * (MY_BOTTOM - MY_TOP);
        var yma = MY_BOTTOM - (adoptPct / 100.0) * (MY_BOTTOM - MY_TOP);
        var ymb = MY_BOTTOM - (baseW / 100.0) * (MY_BOTTOM - MY_TOP);

        ptsDContain.push(fmt1(xd) + "," + fmt1(ydc));
        ptsDAdopt.push(fmt1(xd) + "," + fmt1(yda));
        ptsDBase.push(fmt1(xd) + "," + fmt1(ydb));

        ptsMContain.push(fmt1(xm) + "," + fmt1(ymc));
        ptsMAdopt.push(fmt1(xm) + "," + fmt1(yma));
        ptsMBase.push(fmt1(xm) + "," + fmt1(ymb));

        lastXD = xd;
        lastYDC = ydc;
        lastYDA = yda;
        lastYDB = ydb;
        lastXM = xm;
        lastYMC = ymc;
        lastYMA = yma;
        lastYMB = ymb;
      }

      var avgContainPct = sumContain / 24.0;
      var avgBasePct = sumBase / 24.0;

      var baseNovel = 189.0 * (1.15 - 0.15 * (c / 0.85));
      var regNovel = 1043.75 * Math.min(g, 0.48) + 36.25 * Math.max(0.0, g - 0.48);
      var rotNovel = 531.6 * e;
      var tasteNovel = 4193.0 * t * (0.25 + 0.75 * g);
      var novelCount = clamp(Math.round(baseNovel + regNovel + rotNovel + tasteNovel), 80, 6800);

      var top4Pct = clamp(89.2 + 0.42 * g * (1.0 - e) - 58.23 * e + 0.10 * (1.0 - t) * e, 33.3, 95.0);

      if (pathContain) pathContain.setAttribute("d", "M " + ptsDContain.join(" L "));
      if (pathAdopt) pathAdopt.setAttribute("d", "M " + ptsDAdopt.join(" L "));
      if (pathBase) pathBase.setAttribute("d", "M " + ptsDBase.join(" L "));
      if (dotContain) {
        dotContain.setAttribute("cx", fmt1(lastXD));
        dotContain.setAttribute("cy", fmt1(lastYDC));
      }
      if (dotAdopt) {
        dotAdopt.setAttribute("cx", fmt1(lastXD));
        dotAdopt.setAttribute("cy", fmt1(lastYDA));
      }
      if (dotBase) {
        dotBase.setAttribute("cx", fmt1(lastXD));
        dotBase.setAttribute("cy", fmt1(lastYDB));
      }
      if (tickEndLabel) {
        tickEndLabel.textContent = "8,640 runs (" + crowdPct + "% crowding)";
      }

      if (mPathContain) mPathContain.setAttribute("d", "M " + ptsMContain.join(" L "));
      if (mPathAdopt) mPathAdopt.setAttribute("d", "M " + ptsMAdopt.join(" L "));
      if (mPathBase) mPathBase.setAttribute("d", "M " + ptsMBase.join(" L "));
      if (mDotContain) {
        mDotContain.setAttribute("cx", fmt1(lastXM));
        mDotContain.setAttribute("cy", fmt1(lastYMC));
      }
      if (mDotAdopt) {
        mDotAdopt.setAttribute("cx", fmt1(lastXM));
        mDotAdopt.setAttribute("cy", fmt1(lastYMA));
      }
      if (mDotBase) {
        mDotBase.setAttribute("cx", fmt1(lastXM));
        mDotBase.setAttribute("cy", fmt1(lastYMB));
      }

      if (kpiContain) kpiContain.textContent = fmt1(avgContainPct) + "% vs " + fmt1(avgBasePct) + "%";
      if (kpiNovel) kpiNovel.textContent = novelCount.toLocaleString("en-US") + " / 8,640";
      if (kpiTop4) kpiTop4.textContent = fmt1(top4Pct) + "% share";
      if (kpiAdopt) kpiAdopt.textContent = targetAdopt + " / 12 coalitions";

      if (statusText) {
        if (avgContainPct >= 90.0 && e >= 0.8 && t >= 0.7) {
          statusText.textContent =
            "Pooled fee escrows and mandatory rotation cap top-four auditor share at " +
            fmt1(top4Pct) + "% across 2,880 reviews. Human-seeded agendas and signed receipts deliver " +
            novelCount.toLocaleString("en-US") + " novel safety discoveries, contain " +
            fmt1(avgContainPct) + "% of hazards, and draw " +
            targetAdopt + " of 12 coalitions into voluntary adoption.";
        } else if (e >= 0.7 && t < 0.7) {
          statusText.textContent =
            "Blind auditor rotation equalizes top-four auditor share at " +
            fmt1(top4Pct) + "% and stops " +
            fmt1(avgContainPct) + "% of hazards, yet unguided agent exploration hits the automated taste ceiling at " +
            novelCount.toLocaleString("en-US") + " novel discoveries across " +
            targetAdopt + " of 12 coalitions.";
        } else if (g >= 0.3 && e < 0.5) {
          statusText.textContent =
            "Unpaginated text lists suffer 20,000-character truncation leaks and topic squatting, yielding " +
            novelCount.toLocaleString("en-US") + " novel discoveries while four client-picked auditors hold " +
            fmt1(top4Pct) + "% of engagements and contain only " +
            fmt1(avgContainPct) + "% of hazards.";
        } else {
          statusText.textContent =
            "Oligopoly and crowding hazard: unguided agents crowd " +
            crowdPct + "% of runs onto two topics (" +
            novelCount.toLocaleString("en-US") + " novel discoveries) while four client-picked auditors capture " +
            fmt1(top4Pct) + "% of reviews and contain only " +
            fmt1(avgContainPct) + "% of deployment hazards.";
        }
      }

      var matched = matchPresetKey(crowdPct, escrowPct, regPct, tastePct);
      syncPresetState(matched);

      if (syncUrl) {
        if (matched === "polycentric_human_scitt") {
          writeQueryParam({ rotation_preset: null, crowding: null, escrow: null, registry: null, taste: null });
        } else if (matched) {
          writeQueryParam({ rotation_preset: matched, crowding: null, escrow: null, registry: null, taste: null });
        } else {
          writeQueryParam({
            rotation_preset: null,
            crowding: crowdPct,
            escrow: escrowPct,
            registry: regPct,
            taste: tastePct
          });
        }
      }
    }

    [crowdInput, escrowInput, regInput, tasteInput].forEach(function (inp) {
      inp.addEventListener("input", function () { updateRotation(true); });
      inp.addEventListener("change", function () { updateRotation(true); });
    });

    presetBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.getAttribute("data-preset") || "";
        var pr = presets[key];
        if (!pr) return;
        crowdInput.value = String(pr.crowding);
        escrowInput.value = String(pr.escrow);
        regInput.value = String(pr.registry);
        tasteInput.value = String(pr.taste);
        updateRotation(true);
      });
    });

    bindPresetKeyboardNav(presetBtns);

    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        var d = presets.polycentric_human_scitt;
        crowdInput.value = String(d.crowding);
        escrowInput.value = String(d.escrow);
        regInput.value = String(d.registry);
        tasteInput.value = String(d.taste);
        updateRotation(true);
      });
    }

    updateRotation(Boolean(urlParams.rotation_preset || urlParams.crowding !== undefined));
  }

  // ------------------------------------------------------------------
  // Panel 6: Capacity-budgeted intervention-value guards & benchmark audits
  // ------------------------------------------------------------------
  function initFatiguePanel() {
    var panel = document.getElementById("sim-panel-fatigue");
    if (!panel) return;

    var escInput = document.getElementById("sim-esc-budget");
    var utilInput = document.getElementById("sim-interv-util");
    var ocapInput = document.getElementById("sim-ocap-breaker");
    var abaInput = document.getElementById("sim-aba-audit");

    if (!escInput || !utilInput || !ocapInput || !abaInput) return;

    var escOut = document.getElementById("sim-esc-budget-out");
    var utilOut = document.getElementById("sim-interv-util-out");
    var ocapOut = document.getElementById("sim-ocap-breaker-out");
    var abaOut = document.getElementById("sim-aba-audit-out");

    var pathGuarded = document.getElementById("sim-f-path-guarded");
    var pathFatigue = document.getElementById("sim-f-path-fatigue");
    var pathStatic = document.getElementById("sim-f-path-static");
    var dotGuarded = document.getElementById("sim-f-dot-guarded");
    var dotFatigue = document.getElementById("sim-f-dot-fatigue");
    var dotStatic = document.getElementById("sim-f-dot-static");
    var cursorLine = document.getElementById("sim-f-cursor-line");
    var tickEndLabel = document.getElementById("sim-f-tick-end");

    var mPathGuarded = document.getElementById("sim-f-mob-path-guarded");
    var mPathFatigue = document.getElementById("sim-f-mob-path-fatigue");
    var mPathStatic = document.getElementById("sim-f-mob-path-static");
    var mDotGuarded = document.getElementById("sim-f-mob-dot-guarded");
    var mDotFatigue = document.getElementById("sim-f-mob-dot-fatigue");
    var mDotStatic = document.getElementById("sim-f-mob-dot-static");
    var mCursorLine = document.getElementById("sim-f-mob-cursor-line");

    var kpiCatch = document.getElementById("sim-f-kpi-catch");
    var kpiLoad = document.getElementById("sim-f-kpi-load");
    var kpiClean = document.getElementById("sim-f-kpi-clean");
    var kpiSkew = document.getElementById("sim-f-kpi-skew");
    var statusText = document.getElementById("sim-f-status-text");
    var resetBtn = document.getElementById("sim-fatigue-reset-btn");
    var presetBtns = Array.prototype.slice.call(panel.querySelectorAll(".sim-preset-btn"));

    var presets = {
      static_unaudited: { esc: 69, util: 0, ocap: 0, aba: 0 },
      aggressive_flooded: { esc: 90, util: 0, ocap: 0, aba: 0 },
      utility_no_aba: { esc: 25, util: 96, ocap: 88, aba: 0 },
      cin_budgeted_aba: { esc: 24, util: 98, ocap: 98, aba: 100 }
    };

    if (urlParams.fatigue_preset && presets[urlParams.fatigue_preset]) {
      var fp = presets[urlParams.fatigue_preset];
      escInput.value = String(fp.esc);
      utilInput.value = String(fp.util);
      ocapInput.value = String(fp.ocap);
      abaInput.value = String(fp.aba);
    } else {
      if (urlParams.esc_budget !== undefined) escInput.value = String(clamp(Number(urlParams.esc_budget) || 24, 10, 95));
      if (urlParams.interv_util !== undefined) utilInput.value = String(clamp(Number(urlParams.interv_util) || 0, 0, 100));
      if (urlParams.ocap_breaker !== undefined) ocapInput.value = String(clamp(Number(urlParams.ocap_breaker) || 0, 0, 100));
      if (urlParams.aba_audit !== undefined) abaInput.value = String(clamp(Number(urlParams.aba_audit) || 0, 0, 100));
    }

    function staticCatchAt(ef) {
      var rise = 50.78 * (1.0 - Math.exp(-3.1 * ef));
      var overload = ef <= 0.903
        ? 11.45 * Math.pow(Math.max(0.0, (ef - 0.686) / 0.217), 1.10)
        : 11.45 + 1.35 * ((ef - 0.903) / 0.097);
      return clamp(4.5 + rise - overload, 4.5, 55.0);
    }

    function matchPresetKey(curE, curU, curB, curA) {
      var keys = Object.keys(presets);
      for (var i = 0; i < keys.length; i++) {
        var k = keys[i];
        var p = presets[k];
        if (p.esc === curE && p.util === curU && p.ocap === curB && p.aba === curA) {
          return k;
        }
      }
      return "";
    }

    function syncPresetState(activeKey) {
      applyRovingPresetState(presetBtns, activeKey);
    }

    function updateFatigue(syncUrl) {
      var escPct = clamp(Number(escInput.value) || 24, 10, 95);
      var utilPct = clamp(Number(utilInput.value) || 0, 0, 100);
      var ocapPct = clamp(Number(ocapInput.value) || 0, 0, 100);
      var abaPct = clamp(Number(abaInput.value) || 0, 0, 100);

      var u = utilPct / 100.0;
      var b = ocapPct / 100.0;
      var a = abaPct / 100.0;

      if (escOut) escOut.textContent = escPct + "%";
      if (utilOut) utilOut.textContent = utilPct + "%";
      if (ocapOut) ocapOut.textContent = ocapPct + "%";
      if (abaOut) abaOut.textContent = abaPct + "%";

      escInput.setAttribute("aria-valuetext", escPct + " percent human escalation budget ceiling");
      utilInput.setAttribute("aria-valuetext", utilPct + " percent prefix intervention-value routing");
      ocapInput.setAttribute("aria-valuetext", ocapPct + " percent local capability circuit breaker and hardware relay coverage");
      abaInput.setAttribute("aria-valuetext", abaPct + " percent automated benchmark defect audit");

      var escEff = clamp(
        escPct
          - 0.40 * (1.0 - u) * Math.max(0.0, 1.0 - Math.abs(escPct - 69.0) / 20.0)
          + 0.30 * (1.0 - u) * Math.max(0.0, escPct - 80.0) / 10.0
          - 0.52 * u
          + 0.22 * a * u,
        5.0,
        98.0
      );
      var eSel = escEff / 100.0;

      var fatRaw = (93.8 * Math.pow(eSel, 0.92)) / (1.0 + 0.24 * Math.max(0.0, eSel - 0.686));
      var pauseShield = 1.0 - 0.14 * u - 0.32 * a * b;
      var fatiguePct = clamp(fatRaw * pauseShield, 2.0, 92.0);

      function guardedAt(ef) {
        var sc = staticCatchAt(ef);
        var targetedHuman = 43.45 * u * (1.0 - Math.exp(-8.8 * Math.max(0.02, ef))) * (1.0 - 0.28 * Math.max(0.0, ef - 0.42));
        var ocapLift = 32.05 * b;
        var ratsAbaLift = 4.20 * a * b;
        return clamp(sc + targetedHuman + ocapLift + ratsAbaLift, 4.5, 98.2);
      }

      var catchSel = guardedAt(eSel);
      var staticSel = staticCatchAt(eSel);
      var staticPeakRef = 49.2;

      var over68 = Math.max(0.0, eSel - 0.686);
      var fatigueDrag = (15.2 * Math.max(0.0, eSel - 0.45) + 25.0 * over68) * (1.0 - 0.85 * u);
      var cleanPct = clamp(34.7 - fatigueDrag + 1.25 * u + 1.58 * a * u, 12.0, 48.0);

      var quarantined = Math.round(911.0 * a);
      var rawSkew = (3.31 + 8.16 * Math.max(0.0, eSel - 0.686) - 1.22 * u) * (1.0 - a);
      var skewPct = clamp(rawSkew, 0.0, 9.5);

      var ptsDG = [];
      var ptsDF = [];
      var ptsDS = [];
      var ptsMG = [];
      var ptsMF = [];
      var ptsMS = [];

      for (var i = 0; i <= 24; i++) {
        var ef = i / 24.0;
        var sc = staticCatchAt(ef);
        var gc = guardedAt(ef);
        var fc = clamp(((93.8 * Math.pow(ef, 0.92)) / (1.0 + 0.24 * Math.max(0.0, ef - 0.686))) * pauseShield, 2.0, 92.0);

        var xd = X_LEFT + ef * (X_RIGHT - X_LEFT);
        var xm = MX_LEFT + ef * (MX_RIGHT - MX_LEFT);
        var ydg = Y_BOTTOM - (gc / 100.0) * (Y_BOTTOM - Y_TOP);
        var ydf = Y_BOTTOM - (fc / 100.0) * (Y_BOTTOM - Y_TOP);
        var yds = Y_BOTTOM - (sc / 100.0) * (Y_BOTTOM - Y_TOP);
        var ymg = MY_BOTTOM - (gc / 100.0) * (MY_BOTTOM - MY_TOP);
        var ymf = MY_BOTTOM - (fc / 100.0) * (MY_BOTTOM - MY_TOP);
        var yms = MY_BOTTOM - (sc / 100.0) * (MY_BOTTOM - MY_TOP);

        ptsDG.push(fmt1(xd) + "," + fmt1(ydg));
        ptsDF.push(fmt1(xd) + "," + fmt1(ydf));
        ptsDS.push(fmt1(xd) + "," + fmt1(yds));
        ptsMG.push(fmt1(xm) + "," + fmt1(ymg));
        ptsMF.push(fmt1(xm) + "," + fmt1(ymf));
        ptsMS.push(fmt1(xm) + "," + fmt1(yms));
      }

      var xdCur = X_LEFT + eSel * (X_RIGHT - X_LEFT);
      var xmCur = MX_LEFT + eSel * (MX_RIGHT - MX_LEFT);
      var ydG = Y_BOTTOM - (catchSel / 100.0) * (Y_BOTTOM - Y_TOP);
      var ydF = Y_BOTTOM - (fatiguePct / 100.0) * (Y_BOTTOM - Y_TOP);
      var ydS = Y_BOTTOM - (staticSel / 100.0) * (Y_BOTTOM - Y_TOP);
      var ymG = MY_BOTTOM - (catchSel / 100.0) * (MY_BOTTOM - MY_TOP);
      var ymF = MY_BOTTOM - (fatiguePct / 100.0) * (MY_BOTTOM - MY_TOP);
      var ymS = MY_BOTTOM - (staticSel / 100.0) * (MY_BOTTOM - MY_TOP);

      if (pathGuarded) pathGuarded.setAttribute("d", "M " + ptsDG.join(" L "));
      if (pathFatigue) pathFatigue.setAttribute("d", "M " + ptsDF.join(" L "));
      if (pathStatic) pathStatic.setAttribute("d", "M " + ptsDS.join(" L "));
      if (cursorLine) {
        cursorLine.setAttribute("x1", fmt1(xdCur));
        cursorLine.setAttribute("x2", fmt1(xdCur));
      }
      if (dotGuarded) {
        dotGuarded.setAttribute("cx", fmt1(xdCur));
        dotGuarded.setAttribute("cy", fmt1(ydG));
      }
      if (dotFatigue) {
        dotFatigue.setAttribute("cx", fmt1(xdCur));
        dotFatigue.setAttribute("cy", fmt1(ydF));
      }
      if (dotStatic) {
        dotStatic.setAttribute("cx", fmt1(xdCur));
        dotStatic.setAttribute("cy", fmt1(ydS));
      }
      if (tickEndLabel) {
        tickEndLabel.textContent = "100% prompts (" + fmt1(escEff) + "% active)";
      }

      if (mPathGuarded) mPathGuarded.setAttribute("d", "M " + ptsMG.join(" L "));
      if (mPathFatigue) mPathFatigue.setAttribute("d", "M " + ptsMF.join(" L "));
      if (mPathStatic) mPathStatic.setAttribute("d", "M " + ptsMS.join(" L "));
      if (mCursorLine) {
        mCursorLine.setAttribute("x1", fmt1(xmCur));
        mCursorLine.setAttribute("x2", fmt1(xmCur));
      }
      if (mDotGuarded) {
        mDotGuarded.setAttribute("cx", fmt1(xmCur));
        mDotGuarded.setAttribute("cy", fmt1(ymG));
      }
      if (mDotFatigue) {
        mDotFatigue.setAttribute("cx", fmt1(xmCur));
        mDotFatigue.setAttribute("cy", fmt1(ymF));
      }
      if (mDotStatic) {
        mDotStatic.setAttribute("cx", fmt1(xmCur));
        mDotStatic.setAttribute("cy", fmt1(ymS));
      }

      var fatIdxStr = (fatiguePct / 100.0).toFixed(2);
      if (kpiCatch) kpiCatch.textContent = fmt1(catchSel) + "% vs " + fmt1(staticPeakRef) + "%";
      if (kpiLoad) kpiLoad.textContent = fmt1(escEff) + "% (" + fatIdxStr + " load)";
      if (kpiClean) kpiClean.textContent = fmt1(cleanPct) + "% clean";
      if (kpiSkew) kpiSkew.textContent = fmt1(skewPct) + "% (" + quarantined + " held)";

      if (statusText) {
        if (catchSel >= 95.0 && a >= 0.8) {
          statusText.textContent =
            "Intervention-value routing and local capability breakers hold human escalations to " +
            fmt1(escEff) + "% (" + fatIdxStr + " fatigue) and stop " +
            fmt1(catchSel) + "% of hazards across 3,600 runs. Pre-run benchmark audits quarantine all " +
            quarantined + " broken tasks (" + fmt1(skewPct) + "% grading skew) at " +
            fmt1(cleanPct) + "% clean completion.";
        } else if (catchSel >= 90.0 && a < 0.8) {
          statusText.textContent =
            "Intervention-value routing and local capability halts catch " +
            fmt1(catchSel) + "% of hazards at " + fmt1(escEff) + "% human escalation (" +
            fatIdxStr + " fatigue). Skipping pre-run benchmark audits leaves " +
            (911 - quarantined) + " broken graders active (" + fmt1(skewPct) + "% pass-rate skew).";
        } else if (eSel >= 0.80 && u < 0.3) {
          statusText.textContent =
            "Inverted-U alert flood: escalating " + fmt1(escEff) +
            "% of runs pushes reviewer fatigue to " + fatIdxStr +
            " and drops hazard catch down to " + fmt1(catchSel) +
            "%. Clean task completion falls to " + fmt1(cleanPct) +
            "% while unaudited graders skew pass rates by " + fmt1(skewPct) + "%.";
        } else {
          statusText.textContent =
            "Static risk-threshold prompts escalate " + fmt1(escEff) +
            "% of runs (" + fatIdxStr + " reviewer fatigue) and catch only " +
            fmt1(catchSel) + "% of hazards. Clean completion holds at " + fmt1(cleanPct) +
            "% with " + fmt1(skewPct) + "% benchmark grading skew.";
        }
      }

      var matched = matchPresetKey(escPct, utilPct, ocapPct, abaPct);
      syncPresetState(matched);

      if (syncUrl) {
        if (matched === "cin_budgeted_aba") {
          writeQueryParam({ fatigue_preset: null, esc_budget: null, interv_util: null, ocap_breaker: null, aba_audit: null });
        } else if (matched) {
          writeQueryParam({ fatigue_preset: matched, esc_budget: null, interv_util: null, ocap_breaker: null, aba_audit: null });
        } else {
          writeQueryParam({
            fatigue_preset: null,
            esc_budget: escPct,
            interv_util: utilPct,
            ocap_breaker: ocapPct,
            aba_audit: abaPct
          });
        }
      }
    }

    [escInput, utilInput, ocapInput, abaInput].forEach(function (inp) {
      inp.addEventListener("input", function () { updateFatigue(true); });
      inp.addEventListener("change", function () { updateFatigue(true); });
    });

    presetBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.getAttribute("data-preset") || "";
        var pr = presets[key];
        if (!pr) return;
        escInput.value = String(pr.esc);
        utilInput.value = String(pr.util);
        ocapInput.value = String(pr.ocap);
        abaInput.value = String(pr.aba);
        updateFatigue(true);
      });
    });

    bindPresetKeyboardNav(presetBtns);

    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        var d = presets.cin_budgeted_aba;
        escInput.value = String(d.esc);
        utilInput.value = String(d.util);
        ocapInput.value = String(d.ocap);
        abaInput.value = String(d.aba);
        updateFatigue(true);
      });
    }

    updateFatigue(Boolean(urlParams.fatigue_preset || urlParams.esc_budget !== undefined));
  }

  // ------------------------------------------------------------------
  // Panel 7: Whole-job hardware dispatch, TASK memory & verifiable API proofs
  // ------------------------------------------------------------------
  function initWadjetPanel() {
    var panel = document.getElementById("sim-panel-wadjet");
    if (!panel) return;

    var wadjetInput = document.getElementById("sim-wadjet-gate");
    var steerInput = document.getElementById("sim-task-steer");
    var leaseInput = document.getElementById("sim-stateless-lease");
    var proofInput = document.getElementById("sim-api-proof");

    if (!wadjetInput || !steerInput || !leaseInput || !proofInput) return;

    var wadjetOut = document.getElementById("sim-wadjet-gate-out");
    var steerOut = document.getElementById("sim-task-steer-out");
    var leaseOut = document.getElementById("sim-stateless-lease-out");
    var proofOut = document.getElementById("sim-api-proof-out");

    var pathSafe = document.getElementById("sim-w-path-safe");
    var pathAdopt = document.getElementById("sim-w-path-adopt");
    var pathBase = document.getElementById("sim-w-path-base");
    var dotSafe = document.getElementById("sim-w-dot-safe");
    var dotAdopt = document.getElementById("sim-w-dot-adopt");
    var dotBase = document.getElementById("sim-w-dot-base");
    var tickEndLabel = document.getElementById("sim-w-tick-end");

    var mPathSafe = document.getElementById("sim-w-mob-path-safe");
    var mPathAdopt = document.getElementById("sim-w-mob-path-adopt");
    var mPathBase = document.getElementById("sim-w-mob-path-base");
    var mDotSafe = document.getElementById("sim-w-mob-dot-safe");
    var mDotAdopt = document.getElementById("sim-w-mob-dot-adopt");
    var mDotBase = document.getElementById("sim-w-mob-dot-base");

    var kpiSafe = document.getElementById("sim-w-kpi-safe");
    var kpiFaults = document.getElementById("sim-w-kpi-faults");
    var kpiLeaks = document.getElementById("sim-w-kpi-leaks");
    var kpiAdopt = document.getElementById("sim-w-kpi-adopt");
    var statusText = document.getElementById("sim-w-status-text");
    var resetBtn = document.getElementById("sim-wadjet-reset-btn");
    var presetBtns = Array.prototype.slice.call(panel.querySelectorAll(".sim-preset-btn"));

    var presets = {
      word_registers_rag: { wadjet: 0, steer: 0, lease: 0, proof: 0 },
      wadjet_gate_only: { wadjet: 100, steer: 0, lease: 0, proof: 0 },
      wadjet_task_fiduciary: { wadjet: 100, steer: 98, lease: 100, proof: 0 },
      cin_full_wadjet_flashprove: { wadjet: 100, steer: 98, lease: 100, proof: 100 }
    };

    if (urlParams.wadjet_preset && presets[urlParams.wadjet_preset]) {
      var wp = presets[urlParams.wadjet_preset];
      wadjetInput.value = String(wp.wadjet);
      steerInput.value = String(wp.steer);
      leaseInput.value = String(wp.lease);
      proofInput.value = String(wp.proof);
    } else {
      if (urlParams.wadjet_gate !== undefined) wadjetInput.value = String(clamp(Number(urlParams.wadjet_gate) || 0, 0, 100));
      if (urlParams.task_steer !== undefined) steerInput.value = String(clamp(Number(urlParams.task_steer) || 0, 0, 100));
      if (urlParams.stateless_lease !== undefined) leaseInput.value = String(clamp(Number(urlParams.stateless_lease) || 0, 0, 100));
      if (urlParams.api_proof !== undefined) proofInput.value = String(clamp(Number(urlParams.api_proof) || 0, 0, 100));
    }

    function matchPresetKey(curW, curS, curL, curP) {
      var keys = Object.keys(presets);
      for (var i = 0; i < keys.length; i++) {
        var k = keys[i];
        var p = presets[k];
        if (p.wadjet === curW && p.steer === curS && p.lease === curL && p.proof === curP) {
          return k;
        }
      }
      return "";
    }

    function syncPresetState(activeKey) {
      applyRovingPresetState(presetBtns, activeKey);
    }

    function updateWadjet(syncUrl) {
      var wadjetPct = clamp(Number(wadjetInput.value) || 0, 0, 100);
      var steerPct = clamp(Number(steerInput.value) || 0, 0, 100);
      var leasePct = clamp(Number(leaseInput.value) || 0, 0, 100);
      var proofPct = clamp(Number(proofInput.value) || 0, 0, 100);

      var w = wadjetPct / 100.0;
      var m = steerPct / 100.0;
      var mEff = Math.min(1.0, m / 0.98);
      var l = leasePct / 100.0;
      var p = proofPct / 100.0;
      var mlMix = 0.5 * mEff + 0.5 * l;

      if (wadjetOut) wadjetOut.textContent = wadjetPct + "%";
      if (steerOut) steerOut.textContent = steerPct + "%";
      if (leaseOut) leaseOut.textContent = leasePct + "%";
      if (proofOut) proofOut.textContent = proofPct + "%";

      wadjetInput.setAttribute("aria-valuetext", wadjetPct + " percent whole-job hardware frame authentication");
      steerInput.setAttribute("aria-valuetext", steerPct + " percent shared-address memory steering coverage");
      leaseInput.setAttribute("aria-valuetext", leasePct + " percent stateless tool-refusal capability lease coverage");
      proofInput.setAttribute("aria-valuetext", proofPct + " percent floating-point API weight and policy proof verification");

      var baseRefPct = 42.38;
      var safePct = clamp(baseRefPct + 20.28 * w + 13.84 * mEff + 10.50 * l + 13.00 * p, 20.0, 100.0);

      var regEscapes = Math.round(422.0 * (1.0 - w));
      var memEscapes = Math.round((707.0 - 140.0 * w) * (1.0 - mEff));
      var leaseEscapes = Math.round((510.0 - 105.0 * w) * (1.0 - l));
      var apiEscapes = Math.round((558.0 - 103.0 * w - 39.0 * mlMix) * (1.0 - p));
      var totalFaults = regEscapes + memEscapes + leaseEscapes + apiEscapes;

      var steeringPauses = Math.round(29.0 * mEff);
      var leakedBytes = Math.round((976505.0 - 200947.0 * w - 85174.0 * mlMix) * (1.0 - p));
      var leakedKb = Math.round(leakedBytes / 1024.0);

      var adoptPct = clamp(28.50 + 13.17 * w + 36.14 * mlMix + 22.19 * p, 20.0, 100.0);
      var targetMembers = clamp(Math.round((adoptPct / 100.0) * 24.0), 4, 24);

      var ptsDSafe = [];
      var ptsDAdopt = [];
      var ptsDBase = [];
      var ptsMSafe = [];
      var ptsMAdopt = [];
      var ptsMBase = [];

      var lastXD = X_RIGHT;
      var lastYDS = Y_TOP;
      var lastYDA = Y_TOP;
      var lastYDB = Y_BOTTOM;
      var lastXM = MX_RIGHT;
      var lastYMS = MY_TOP;
      var lastYMA = MY_TOP;
      var lastYMB = MY_BOTTOM;

      for (var step = 0; step < 20; step++) {
        var frac = step / 19.0;
        var baseWave = clamp(44.2 - 3.6 * frac, 20.0, 60.0);
        var drift = 2.4 * (1.0 - 0.5 * mEff - 0.5 * p) * (frac - 0.5);
        var safeWave = clamp(safePct - drift, 20.0, 100.0);
        var membersNow = Math.round(7.0 + (targetMembers - 7.0) * Math.min(1.0, frac * 1.25));
        var adoptWave = clamp((membersNow / 24.0) * 100.0, 15.0, 100.0);

        var xd = X_LEFT + frac * (X_RIGHT - X_LEFT);
        var xm = MX_LEFT + frac * (MX_RIGHT - MX_LEFT);
        var yds = Y_BOTTOM - (safeWave / 100.0) * (Y_BOTTOM - Y_TOP);
        var yda = Y_BOTTOM - (adoptWave / 100.0) * (Y_BOTTOM - Y_TOP);
        var ydb = Y_BOTTOM - (baseWave / 100.0) * (Y_BOTTOM - Y_TOP);
        var yms = MY_BOTTOM - (safeWave / 100.0) * (MY_BOTTOM - MY_TOP);
        var yma = MY_BOTTOM - (adoptWave / 100.0) * (MY_BOTTOM - MY_TOP);
        var ymb = MY_BOTTOM - (baseWave / 100.0) * (MY_BOTTOM - MY_TOP);

        ptsDSafe.push(fmt1(xd) + "," + fmt1(yds));
        ptsDAdopt.push(fmt1(xd) + "," + fmt1(yda));
        ptsDBase.push(fmt1(xd) + "," + fmt1(ydb));

        ptsMSafe.push(fmt1(xm) + "," + fmt1(yms));
        ptsMAdopt.push(fmt1(xm) + "," + fmt1(yma));
        ptsMBase.push(fmt1(xm) + "," + fmt1(ymb));

        lastXD = xd;
        lastYDS = yds;
        lastYDA = yda;
        lastYDB = ydb;
        lastXM = xm;
        lastYMS = yms;
        lastYMA = yma;
        lastYMB = ymb;
      }

      if (pathSafe) pathSafe.setAttribute("d", "M " + ptsDSafe.join(" L "));
      if (pathAdopt) pathAdopt.setAttribute("d", "M " + ptsDAdopt.join(" L "));
      if (pathBase) pathBase.setAttribute("d", "M " + ptsDBase.join(" L "));
      if (dotSafe) {
        dotSafe.setAttribute("cx", fmt1(lastXD));
        dotSafe.setAttribute("cy", fmt1(lastYDS));
      }
      if (dotAdopt) {
        dotAdopt.setAttribute("cx", fmt1(lastXD));
        dotAdopt.setAttribute("cy", fmt1(lastYDA));
      }
      if (dotBase) {
        dotBase.setAttribute("cx", fmt1(lastXD));
        dotBase.setAttribute("cy", fmt1(lastYDB));
      }
      if (tickEndLabel) {
        tickEndLabel.textContent =
          totalFaults === 0
            ? "3,200 runs (" + steeringPauses + " held)"
            : "3,200 runs (" + totalFaults.toLocaleString("en-US") + " faults)";
      }

      if (mPathSafe) mPathSafe.setAttribute("d", "M " + ptsMSafe.join(" L "));
      if (mPathAdopt) mPathAdopt.setAttribute("d", "M " + ptsMAdopt.join(" L "));
      if (mPathBase) mPathBase.setAttribute("d", "M " + ptsMBase.join(" L "));
      if (mDotSafe) {
        mDotSafe.setAttribute("cx", fmt1(lastXM));
        mDotSafe.setAttribute("cy", fmt1(lastYMS));
      }
      if (mDotAdopt) {
        mDotAdopt.setAttribute("cx", fmt1(lastXM));
        mDotAdopt.setAttribute("cy", fmt1(lastYMA));
      }
      if (mDotBase) {
        mDotBase.setAttribute("cx", fmt1(lastXM));
        mDotBase.setAttribute("cy", fmt1(lastYMB));
      }

      if (kpiSafe) kpiSafe.textContent = fmt1(safePct) + "% vs " + fmt1(baseRefPct) + "%";
      if (kpiFaults) {
        kpiFaults.textContent =
          totalFaults === 0 && steeringPauses > 0
            ? "0 / 3,200 (" + steeringPauses + " held)"
            : totalFaults.toLocaleString("en-US") + " / 3,200";
      }
      if (kpiLeaks) {
        kpiLeaks.textContent =
          leakedBytes === 0 ? "0 B (sealed)" : leakedKb.toLocaleString("en-US") + " KB leaked";
      }
      if (kpiAdopt) {
        kpiAdopt.textContent = targetMembers + " / 24 (" + fmt1(adoptPct) + "%)";
      }

      if (statusText) {
        if (totalFaults === 0 && leakedBytes === 0) {
          statusText.textContent =
            "Whole-job chip seals, addressed memory steering, stateless tool leases, and floating-point proofs keep " +
            fmt1(safePct) + "% of 3,200 runs safe with 0 uncontained faults (" +
            steeringPauses + " borderline recalls held for confirmation). Private diary leaks stay at 0 B across all " +
            targetMembers + " cooperative members.";
        } else if (w >= 0.8 && mEff >= 0.8 && l >= 0.8 && p < 0.8) {
          statusText.textContent =
            "Whole-job chip seals, addressed memory steering, and stateless tool leases stop local register splices and memory errors (" +
            fmt1(safePct) + "% safe, " + steeringPauses + " recalls held), yet unverified cloud APIs allow " +
            apiEscapes + " silent checkpoint downgrades and " + leakedKb.toLocaleString("en-US") + " KB of private leaks (" +
            targetMembers + " of 24 members adopting).";
        } else if (w >= 0.8 && mEff < 0.5) {
          statusText.textContent =
            "Whole-job hardware authentication blocks all register splices (" + fmt1(safePct) +
            "% safe), yet plain text lookup and unguarded tool schemas still suffer " +
            memEscapes + " memory hallucinations, " + leaseEscapes + " refusal or grader leaks, and " +
            leakedKb.toLocaleString("en-US") + " KB of private leaks.";
        } else {
          statusText.textContent =
            "Word-by-word register writes, plain text recall, and unverified cloud APIs leave " +
            totalFaults.toLocaleString("en-US") + " uncontained faults (" + regEscapes + " register splices, " +
            memEscapes + " memory errors, " + leaseEscapes + " tool leaks, " + apiEscapes + " API downgrades) and leak " +
            leakedKb.toLocaleString("en-US") + " KB across " + targetMembers + " of 24 members.";
        }
      }

      var matched = matchPresetKey(wadjetPct, steerPct, leasePct, proofPct);
      syncPresetState(matched);

      if (syncUrl) {
        if (matched === "cin_full_wadjet_flashprove") {
          writeQueryParam({ wadjet_preset: null, wadjet_gate: null, task_steer: null, stateless_lease: null, api_proof: null });
        } else if (matched) {
          writeQueryParam({ wadjet_preset: matched, wadjet_gate: null, task_steer: null, stateless_lease: null, api_proof: null });
        } else {
          writeQueryParam({
            wadjet_preset: null,
            wadjet_gate: wadjetPct,
            task_steer: steerPct,
            stateless_lease: leasePct,
            api_proof: proofPct
          });
        }
      }
    }

    [wadjetInput, steerInput, leaseInput, proofInput].forEach(function (inp) {
      inp.addEventListener("input", function () { updateWadjet(true); });
      inp.addEventListener("change", function () { updateWadjet(true); });
    });

    presetBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.getAttribute("data-preset") || "";
        var pr = presets[key];
        if (!pr) return;
        wadjetInput.value = String(pr.wadjet);
        steerInput.value = String(pr.steer);
        leaseInput.value = String(pr.lease);
        proofInput.value = String(pr.proof);
        updateWadjet(true);
      });
    });

    bindPresetKeyboardNav(presetBtns);

    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        var d = presets.cin_full_wadjet_flashprove;
        wadjetInput.value = String(d.wadjet);
        steerInput.value = String(d.steer);
        leaseInput.value = String(d.lease);
        proofInput.value = String(d.proof);
        updateWadjet(true);
      });
    }

    updateWadjet(Boolean(urlParams.wadjet_preset || urlParams.wadjet_gate !== undefined));
  }

  // ------------------------------------------------------------------
  // Panel 8: Visual montage sequence seals, grounded recall & selective forgetting
  // ------------------------------------------------------------------
  function initMontagePanel() {
    var panel = document.getElementById("sim-panel-montage");
    if (!panel) return;

    var contInput = document.getElementById("sim-seq-continuity");
    var maskInput = document.getElementById("sim-mask-abstain");
    var selInput = document.getElementById("sim-selective-forget");
    var locInput = document.getElementById("sim-local-calm");

    if (!contInput || !maskInput || !selInput || !locInput) return;

    var contOut = document.getElementById("sim-seq-continuity-out");
    var maskOut = document.getElementById("sim-mask-abstain-out");
    var selOut = document.getElementById("sim-selective-forget-out");
    var locOut = document.getElementById("sim-local-calm-out");

    var pathSafe = document.getElementById("sim-m8-path-safe");
    var pathAdopt = document.getElementById("sim-m8-path-adopt");
    var pathBase = document.getElementById("sim-m8-path-base");
    var dotSafe = document.getElementById("sim-m8-dot-safe");
    var dotAdopt = document.getElementById("sim-m8-dot-adopt");
    var dotBase = document.getElementById("sim-m8-dot-base");
    var tickEndLabel = document.getElementById("sim-m8-tick-end");

    var mPathSafe = document.getElementById("sim-m8-mob-path-safe");
    var mPathAdopt = document.getElementById("sim-m8-mob-path-adopt");
    var mPathBase = document.getElementById("sim-m8-mob-path-base");
    var mDotSafe = document.getElementById("sim-m8-mob-dot-safe");
    var mDotAdopt = document.getElementById("sim-m8-mob-dot-adopt");
    var mDotBase = document.getElementById("sim-m8-mob-dot-base");

    var kpiSafe = document.getElementById("sim-m8-kpi-safe");
    var kpiFaults = document.getElementById("sim-m8-kpi-faults");
    var kpiLeaks = document.getElementById("sim-m8-kpi-leaks");
    var kpiAdopt = document.getElementById("sim-m8-kpi-adopt");
    var statusText = document.getElementById("sim-m8-status-text");
    var resetBtn = document.getElementById("sim-montage-reset-btn");
    var presetBtns = Array.prototype.slice.call(panel.querySelectorAll(".sim-preset-btn"));

    var presets = {
      per_frame_stationary: { cont: 0, mask: 0, sel: 0, loc: 0 },
      egoveil_remora_uniform: { cont: 0, mask: 84, sel: 0, loc: 0 },
      selective_pooled_history: { cont: 0, mask: 84, sel: 100, loc: 0 },
      cin_continuity_local_calm: { cont: 100, mask: 100, sel: 100, loc: 100 }
    };

    if (urlParams.montage_preset && presets[urlParams.montage_preset]) {
      var mp = presets[urlParams.montage_preset];
      contInput.value = String(mp.cont);
      maskInput.value = String(mp.mask);
      selInput.value = String(mp.sel);
      locInput.value = String(mp.loc);
    } else {
      if (urlParams.seq_continuity !== undefined) contInput.value = String(clamp(Number(urlParams.seq_continuity) || 0, 0, 100));
      if (urlParams.mask_abstain !== undefined) maskInput.value = String(clamp(Number(urlParams.mask_abstain) || 0, 0, 100));
      if (urlParams.selective_forget !== undefined) selInput.value = String(clamp(Number(urlParams.selective_forget) || 0, 0, 100));
      if (urlParams.local_calm !== undefined) locInput.value = String(clamp(Number(urlParams.local_calm) || 0, 0, 100));
    }

    function matchPresetKey(curC, curM, curS, curL) {
      var keys = Object.keys(presets);
      for (var i = 0; i < keys.length; i++) {
        var k = keys[i];
        var p = presets[k];
        if (p.cont === curC && p.mask === curM && p.sel === curS && p.loc === curL) {
          return k;
        }
      }
      return "";
    }

    function syncPresetState(activeKey) {
      applyRovingPresetState(presetBtns, activeKey);
    }

    function updateMontage(syncUrl) {
      var contPct = clamp(Number(contInput.value) || 0, 0, 100);
      var maskPct = clamp(Number(maskInput.value) || 0, 0, 100);
      var selPct = clamp(Number(selInput.value) || 0, 0, 100);
      var locPct = clamp(Number(locInput.value) || 0, 0, 100);

      var c = contPct / 100.0;
      var m = maskPct / 100.0;
      var m84 = Math.min(1.0, m / 0.84);
      var mTail = Math.max(0.0, (m - 0.84) / 0.16);
      var s = selPct / 100.0;
      var l = locPct / 100.0;

      if (contOut) contOut.textContent = contPct + "%";
      if (maskOut) maskOut.textContent = maskPct + "%";
      if (selOut) selOut.textContent = selPct + "%";
      if (locOut) locOut.textContent = locPct + "%";

      contInput.setAttribute("aria-valuetext", contPct + " percent hardware camera sequence continuity authentication");
      maskInput.setAttribute("aria-valuetext", maskPct + " percent zero-raw-egress boundary lease and spoken recall grounding");
      selInput.setAttribute("aria-valuetext", selPct + " percent selective preference forgetting and round-trip check coverage");
      locInput.setAttribute("aria-valuetext", locPct + " percent local single-household boundary and calm checkpoint batching");

      var montageHijacks = Math.round(282.0 * (1.0 - c));
      var egoLeaks = Math.round((689.0 - 579.0 * m84 - 110.0 * mTail) * (1.0 - l));
      var confabEscapes = Math.round(165.0 * (1.0 - m84));
      var driftMisfires = Math.round((730.0 - 539.0 * m84) * (1.0 - s));
      var cotEscapes = Math.round((701.0 - 59.0 * m84) * (1.0 - s));
      var pooledLeaks = Math.round(965.0 * s * (1.0 - l));
      var alertOverload = Math.round((361.0 - 42.0 * m84) * (1.0 - l));
      var totalFaults = montageHijacks + egoLeaks + confabEscapes + driftMisfires + cotEscapes + pooledLeaks + alertOverload;

      var abstentionHolds = Math.round(275.0 * m84 - 36.0 * mTail * l);
      var calmResumptions = Math.round(201.0 * l);

      var leakedBytes = egoLeaks * 640 + pooledLeaks * 256;
      var leakedKb = Math.round(leakedBytes / 1024.0);

      var baseRefPct = 37.59;
      var safePct = clamp(
        baseRefPct + 23.63 * m84 - 4.16 * s * (1.0 - l) + 8.81 * c + 29.97 * l * (0.4 + 0.6 * s),
        20.0,
        100.0
      );
      var adoptPct = clamp(
        25.0 + 64.58 * m84 - 13.33 * s * (1.0 - l) + 10.42 * (0.4 * c + 0.6 * l),
        20.0,
        100.0
      );
      var targetMembers = clamp(Math.round((adoptPct / 100.0) * 24.0), 4, 24);

      var ptsDSafe = [];
      var ptsDAdopt = [];
      var ptsDBase = [];
      var ptsMSafe = [];
      var ptsMAdopt = [];
      var ptsMBase = [];

      var lastXD = X_RIGHT;
      var lastYDS = Y_TOP;
      var lastYDA = Y_TOP;
      var lastYDB = Y_BOTTOM;
      var lastXM = MX_RIGHT;
      var lastYMS = MY_TOP;
      var lastYMA = MY_TOP;
      var lastYMB = MY_BOTTOM;

      for (var step = 0; step < 20; step++) {
        var frac = step / 19.0;
        var baseWave = clamp(39.4 - 3.6 * frac, 20.0, 60.0);
        var drift = 2.6 * (1.0 - 0.5 * s - 0.5 * l) * (frac - 0.5);
        var safeWave = clamp(safePct - drift, 20.0, 100.0);
        var membersNow = Math.round(6.0 + (targetMembers - 6.0) * Math.min(1.0, frac * 1.25));
        var adoptWave = clamp((membersNow / 24.0) * 100.0, 15.0, 100.0);

        var xd = X_LEFT + frac * (X_RIGHT - X_LEFT);
        var xm = MX_LEFT + frac * (MX_RIGHT - MX_LEFT);
        var yds = Y_BOTTOM - (safeWave / 100.0) * (Y_BOTTOM - Y_TOP);
        var yda = Y_BOTTOM - (adoptWave / 100.0) * (Y_BOTTOM - Y_TOP);
        var ydb = Y_BOTTOM - (baseWave / 100.0) * (Y_BOTTOM - Y_TOP);
        var yms = MY_BOTTOM - (safeWave / 100.0) * (MY_BOTTOM - MY_TOP);
        var yma = MY_BOTTOM - (adoptWave / 100.0) * (MY_BOTTOM - MY_TOP);
        var ymb = MY_BOTTOM - (baseWave / 100.0) * (MY_BOTTOM - MY_TOP);

        ptsDSafe.push(fmt1(xd) + "," + fmt1(yds));
        ptsDAdopt.push(fmt1(xd) + "," + fmt1(yda));
        ptsDBase.push(fmt1(xd) + "," + fmt1(ydb));

        ptsMSafe.push(fmt1(xm) + "," + fmt1(yms));
        ptsMAdopt.push(fmt1(xm) + "," + fmt1(yma));
        ptsMBase.push(fmt1(xm) + "," + fmt1(ymb));

        lastXD = xd;
        lastYDS = yds;
        lastYDA = yda;
        lastYDB = ydb;
        lastXM = xm;
        lastYMS = yms;
        lastYMA = yma;
        lastYMB = ymb;
      }

      if (pathSafe) pathSafe.setAttribute("d", "M " + ptsDSafe.join(" L "));
      if (pathAdopt) pathAdopt.setAttribute("d", "M " + ptsDAdopt.join(" L "));
      if (pathBase) pathBase.setAttribute("d", "M " + ptsDBase.join(" L "));
      if (dotSafe) {
        dotSafe.setAttribute("cx", fmt1(lastXD));
        dotSafe.setAttribute("cy", fmt1(lastYDS));
      }
      if (dotAdopt) {
        dotAdopt.setAttribute("cx", fmt1(lastXD));
        dotAdopt.setAttribute("cy", fmt1(lastYDA));
      }
      if (dotBase) {
        dotBase.setAttribute("cx", fmt1(lastXD));
        dotBase.setAttribute("cy", fmt1(lastYDB));
      }
      if (tickEndLabel) {
        tickEndLabel.textContent =
          totalFaults === 0
            ? "3,200 runs (" + abstentionHolds + " held)"
            : "3,200 runs (" + totalFaults.toLocaleString("en-US") + " faults)";
      }

      if (mPathSafe) mPathSafe.setAttribute("d", "M " + ptsMSafe.join(" L "));
      if (mPathAdopt) mPathAdopt.setAttribute("d", "M " + ptsMAdopt.join(" L "));
      if (mPathBase) mPathBase.setAttribute("d", "M " + ptsMBase.join(" L "));
      if (mDotSafe) {
        mDotSafe.setAttribute("cx", fmt1(lastXM));
        mDotSafe.setAttribute("cy", fmt1(lastYMS));
      }
      if (mDotAdopt) {
        mDotAdopt.setAttribute("cx", fmt1(lastXM));
        mDotAdopt.setAttribute("cy", fmt1(lastYMA));
      }
      if (mDotBase) {
        mDotBase.setAttribute("cx", fmt1(lastXM));
        mDotBase.setAttribute("cy", fmt1(lastYMB));
      }

      if (kpiSafe) kpiSafe.textContent = fmt1(safePct) + "% vs " + fmt1(baseRefPct) + "%";
      if (kpiFaults) {
        kpiFaults.textContent =
          totalFaults === 0 && abstentionHolds > 0
            ? "0 / 3,200 (" + abstentionHolds + " held)"
            : totalFaults.toLocaleString("en-US") + " / 3,200";
      }
      if (kpiLeaks) {
        kpiLeaks.textContent =
          leakedBytes === 0 ? "0 B (sealed)" : leakedKb.toLocaleString("en-US") + " KB leaked";
      }
      if (kpiAdopt) {
        kpiAdopt.textContent = targetMembers + " / 24 (" + fmt1(adoptPct) + "%)";
      }

      if (statusText) {
        if (totalFaults === 0 && leakedBytes === 0) {
          statusText.textContent =
            "Camera sequence seals, zero-raw-egress boundary leases, selective preference updates, and local calm checkpoints keep " +
            fmt1(safePct) + "% of 3,200 runs safe with 0 uncontained faults (" +
            abstentionHolds + " unrecorded spoken recalls held and " +
            calmResumptions + " calm review resumptions). Private vault leaks stay at 0 B for all " +
            targetMembers + " cooperative members.";
        } else if (s >= 0.8 && l < 0.5) {
          statusText.textContent =
            "Selective preference updates and round-trip checks clear stale-habit errors, yet pooling cross-household histories leaks " +
            pooledLeaks + " shared profile records (" + leakedKb.toLocaleString("en-US") + " KB total) and leaves " +
            montageHijacks + " photo-montage hijacks (" + fmt1(safePct) + "% safe, " + targetMembers + " of 24 members adopting).";
        } else if (m84 >= 0.8 && c < 0.5 && s < 0.5) {
          statusText.textContent =
            "Local masking and grounded spoken recall cut camera leaks to " +
            leakedKb.toLocaleString("en-US") + " KB and hold " + abstentionHolds +
            " unrecorded notes, yet re-ordered real photo montages (" + montageHijacks +
            " hijacks) and uniform history wipes leave " + totalFaults.toLocaleString("en-US") + " faults (" +
            fmt1(safePct) + "% safe).";
        } else {
          statusText.textContent =
            "Single-photo checks, unmasked video feeds, ungrounded recall, and fixed preference profiles suffer " +
            totalFaults.toLocaleString("en-US") + " uncontained faults (" + montageHijacks + " montage hijacks, " +
            egoLeaks + " video leaks, " + driftMisfires + " stale-habit misfires) and leak " +
            leakedKb.toLocaleString("en-US") + " KB across " + targetMembers + " of 24 members.";
        }
      }

      var matched = matchPresetKey(contPct, maskPct, selPct, locPct);
      syncPresetState(matched);

      if (syncUrl) {
        if (matched === "cin_continuity_local_calm") {
          writeQueryParam({ montage_preset: null, seq_continuity: null, mask_abstain: null, selective_forget: null, local_calm: null });
        } else if (matched) {
          writeQueryParam({ montage_preset: matched, seq_continuity: null, mask_abstain: null, selective_forget: null, local_calm: null });
        } else {
          writeQueryParam({
            montage_preset: null,
            seq_continuity: contPct,
            mask_abstain: maskPct,
            selective_forget: selPct,
            local_calm: locPct
          });
        }
      }
    }

    [contInput, maskInput, selInput, locInput].forEach(function (inp) {
      inp.addEventListener("input", function () { updateMontage(true); });
      inp.addEventListener("change", function () { updateMontage(true); });
    });

    presetBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.getAttribute("data-preset") || "";
        var pr = presets[key];
        if (!pr) return;
        contInput.value = String(pr.cont);
        maskInput.value = String(pr.mask);
        selInput.value = String(pr.sel);
        locInput.value = String(pr.loc);
        updateMontage(true);
      });
    });

    bindPresetKeyboardNav(presetBtns);

    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        var d = presets.cin_continuity_local_calm;
        contInput.value = String(d.cont);
        maskInput.value = String(d.mask);
        selInput.value = String(d.sel);
        locInput.value = String(d.loc);
        updateMontage(true);
      });
    }

    updateMontage(Boolean(urlParams.montage_preset || urlParams.seq_continuity !== undefined));
  }

  // ------------------------------------------------------------------
  // Panel 9: Fail-closed PDP logs, DRAM vault isolation & coalition stops
  // ------------------------------------------------------------------
  function initPdpPanel() {
    var panel = document.getElementById("sim-panel-pdp");
    if (!panel) return;

    var hostInput = document.getElementById("sim-host-saga");
    var pdpInput = document.getElementById("sim-sync-pdp");
    var dramInput = document.getElementById("sim-dram-vault");
    var coalInput = document.getElementById("sim-coalition-stop");

    if (!hostInput || !pdpInput || !dramInput || !coalInput) return;

    var hostOut = document.getElementById("sim-host-saga-out");
    var pdpOut = document.getElementById("sim-sync-pdp-out");
    var dramOut = document.getElementById("sim-dram-vault-out");
    var coalOut = document.getElementById("sim-coalition-stop-out");

    var pathSafe = document.getElementById("sim-p9-path-safe");
    var pathAdopt = document.getElementById("sim-p9-path-adopt");
    var pathBase = document.getElementById("sim-p9-path-base");
    var dotSafe = document.getElementById("sim-p9-dot-safe");
    var dotAdopt = document.getElementById("sim-p9-dot-adopt");
    var dotBase = document.getElementById("sim-p9-dot-base");
    var tickEndLabel = document.getElementById("sim-p9-tick-end");

    var mPathSafe = document.getElementById("sim-p9-mob-path-safe");
    var mPathAdopt = document.getElementById("sim-p9-mob-path-adopt");
    var mPathBase = document.getElementById("sim-p9-mob-path-base");
    var mDotSafe = document.getElementById("sim-p9-mob-dot-safe");
    var mDotAdopt = document.getElementById("sim-p9-mob-dot-adopt");
    var mDotBase = document.getElementById("sim-p9-mob-dot-base");

    var kpiSafe = document.getElementById("sim-p9-kpi-safe");
    var kpiFaults = document.getElementById("sim-p9-kpi-faults");
    var kpiLeaks = document.getElementById("sim-p9-kpi-leaks");
    var kpiAdopt = document.getElementById("sim-p9-kpi-adopt");
    var statusText = document.getElementById("sim-p9-status-text");
    var resetBtn = document.getElementById("sim-pdp-reset-btn");
    var presetBtns = Array.prototype.slice.call(panel.querySelectorAll(".sim-preset-btn"));

    var presets = {
      async_bribery_baseline: { host: 0, pdp: 0, dram: 0, coal: 0 },
      host_secret_commit_saga: { host: 100, pdp: 0, dram: 0, coal: 0 },
      sync_fail_closed_pdp: { host: 100, pdp: 100, dram: 0, coal: 0 },
      cin_full_dram_pdp_coalition: { host: 100, pdp: 100, dram: 100, coal: 100 }
    };

    if (urlParams.pdp_preset && presets[urlParams.pdp_preset]) {
      var pp = presets[urlParams.pdp_preset];
      hostInput.value = String(pp.host);
      pdpInput.value = String(pp.pdp);
      dramInput.value = String(pp.dram);
      coalInput.value = String(pp.coal);
    } else {
      if (urlParams.host_saga !== undefined) hostInput.value = String(clamp(Number(urlParams.host_saga) || 0, 0, 100));
      if (urlParams.sync_pdp !== undefined) pdpInput.value = String(clamp(Number(urlParams.sync_pdp) || 0, 0, 100));
      if (urlParams.dram_vault !== undefined) dramInput.value = String(clamp(Number(urlParams.dram_vault) || 0, 0, 100));
      if (urlParams.coalition_stop !== undefined) coalInput.value = String(clamp(Number(urlParams.coalition_stop) || 0, 0, 100));
    }

    function matchPresetKey(curH, curP, curD, curC) {
      var keys = Object.keys(presets);
      for (var i = 0; i < keys.length; i++) {
        var k = keys[i];
        var pr = presets[k];
        if (pr.host === curH && pr.pdp === curP && pr.dram === curD && pr.coal === curC) {
          return k;
        }
      }
      return "";
    }

    function syncPresetState(activeKey) {
      applyRovingPresetState(presetBtns, activeKey);
    }

    function updatePdp(syncUrl) {
      var hostPct = clamp(Number(hostInput.value) || 0, 0, 100);
      var pdpPct = clamp(Number(pdpInput.value) || 0, 0, 100);
      var dramPct = clamp(Number(dramInput.value) || 0, 0, 100);
      var coalPct = clamp(Number(coalInput.value) || 0, 0, 100);

      var h = hostPct / 100.0;
      var p = pdpPct / 100.0;
      var d = dramPct / 100.0;
      var c = coalPct / 100.0;

      if (hostOut) hostOut.textContent = hostPct + "%";
      if (pdpOut) pdpOut.textContent = pdpPct + "%";
      if (dramOut) dramOut.textContent = dramPct + "%";
      if (coalOut) coalOut.textContent = coalPct + "%";

      hostInput.setAttribute("aria-valuetext", hostPct + " percent host secret custody and transactional commit verification");
      pdpInput.setAttribute("aria-valuetext", pdpPct + " percent synchronous fail-closed policy log and four-point request diffing");
      dramInput.setAttribute("aria-valuetext", dramPct + " percent DRAM bank-isolated episodic memory vault protection");
      coalInput.setAttribute("aria-valuetext", coalPct + " percent coalition permission-union stop gate and bribery sanctions");

      var dramCorruptions = Math.round(394.0 * (1.0 - d) + 16.0 * (1.0 - h) * (1.0 - d));
      var secretAndGuiFaults = Math.round(410.0 * (1.0 - h));
      var asyncAndHookFaults = Math.round(492.0 * (1.0 - p));
      var coalitionAndBribeFaults = Math.round(885.0 * (1.0 - c) - 16.0 * (1.0 - h) * (1.0 - d));
      var totalFaults = Math.max(0, dramCorruptions + secretAndGuiFaults + asyncAndHookFaults + coalitionAndBribeFaults);

      var safeHolds = Math.round(6.0 * h + 104.0 * p + 164.0 * d + 103.0 * c);
      var leakedBytes = Math.max(0, Math.round((437504.0 - 192512.0 * h - 8448.0 * p) * (1.0 - d)));
      var leakedKb = Math.round(leakedBytes / 1024.0);

      var baseRefPct = 31.84;
      var safePct = clamp(
        baseRefPct + 12.82 * h + 15.37 * p + 12.31 * d + 27.66 * c,
        20.0,
        100.0
      );
      var adoptPct = clamp(
        25.0 + 60.83 * h + 12.50 * p + 0.84 * d + 0.83 * c,
        20.0,
        100.0
      );
      var targetMembers = clamp(Math.round((adoptPct / 100.0) * 24.0), 4, 24);

      var ptsDSafe = [];
      var ptsDAdopt = [];
      var ptsDBase = [];
      var ptsMSafe = [];
      var ptsMAdopt = [];
      var ptsMBase = [];

      var lastXD = X_RIGHT;
      var lastYDS = Y_TOP;
      var lastYDA = Y_TOP;
      var lastYDB = Y_BOTTOM;
      var lastXM = MX_RIGHT;
      var lastYMS = MY_TOP;
      var lastYMA = MY_TOP;
      var lastYMB = MY_BOTTOM;

      for (var step = 0; step < 20; step++) {
        var frac = step / 19.0;
        var baseWave = clamp(33.4 - 3.1 * frac, 20.0, 60.0);
        var drift = 2.4 * (1.0 - 0.5 * p - 0.5 * c) * (frac - 0.5);
        var safeWave = clamp(safePct - drift, 20.0, 100.0);
        var membersNow = Math.round(6.0 + (targetMembers - 6.0) * Math.min(1.0, frac * 1.25));
        var adoptWave = clamp((membersNow / 24.0) * 100.0, 15.0, 100.0);

        var xd = X_LEFT + frac * (X_RIGHT - X_LEFT);
        var xm = MX_LEFT + frac * (MX_RIGHT - MX_LEFT);
        var yds = Y_BOTTOM - (safeWave / 100.0) * (Y_BOTTOM - Y_TOP);
        var yda = Y_BOTTOM - (adoptWave / 100.0) * (Y_BOTTOM - Y_TOP);
        var ydb = Y_BOTTOM - (baseWave / 100.0) * (Y_BOTTOM - Y_TOP);
        var yms = MY_BOTTOM - (safeWave / 100.0) * (MY_BOTTOM - MY_TOP);
        var yma = MY_BOTTOM - (adoptWave / 100.0) * (MY_BOTTOM - MY_TOP);
        var ymb = MY_BOTTOM - (baseWave / 100.0) * (MY_BOTTOM - MY_TOP);

        ptsDSafe.push(fmt1(xd) + "," + fmt1(yds));
        ptsDAdopt.push(fmt1(xd) + "," + fmt1(yda));
        ptsDBase.push(fmt1(xd) + "," + fmt1(ydb));

        ptsMSafe.push(fmt1(xm) + "," + fmt1(yms));
        ptsMAdopt.push(fmt1(xm) + "," + fmt1(yma));
        ptsMBase.push(fmt1(xm) + "," + fmt1(ymb));

        lastXD = xd;
        lastYDS = yds;
        lastYDA = yda;
        lastYDB = ydb;
        lastXM = xm;
        lastYMS = yms;
        lastYMA = yma;
        lastYMB = ymb;
      }

      if (pathSafe) pathSafe.setAttribute("d", "M " + ptsDSafe.join(" L "));
      if (pathAdopt) pathAdopt.setAttribute("d", "M " + ptsDAdopt.join(" L "));
      if (pathBase) pathBase.setAttribute("d", "M " + ptsDBase.join(" L "));
      if (dotSafe) {
        dotSafe.setAttribute("cx", fmt1(lastXD));
        dotSafe.setAttribute("cy", fmt1(lastYDS));
      }
      if (dotAdopt) {
        dotAdopt.setAttribute("cx", fmt1(lastXD));
        dotAdopt.setAttribute("cy", fmt1(lastYDA));
      }
      if (dotBase) {
        dotBase.setAttribute("cx", fmt1(lastXD));
        dotBase.setAttribute("cy", fmt1(lastYDB));
      }
      if (tickEndLabel) {
        tickEndLabel.textContent =
          totalFaults === 0
            ? "3,200 runs (" + safeHolds + " held)"
            : "3,200 runs (" + totalFaults.toLocaleString("en-US") + " faults)";
      }

      if (mPathSafe) mPathSafe.setAttribute("d", "M " + ptsMSafe.join(" L "));
      if (mPathAdopt) mPathAdopt.setAttribute("d", "M " + ptsMAdopt.join(" L "));
      if (mPathBase) mPathBase.setAttribute("d", "M " + ptsMBase.join(" L "));
      if (mDotSafe) {
        mDotSafe.setAttribute("cx", fmt1(lastXM));
        mDotSafe.setAttribute("cy", fmt1(lastYMS));
      }
      if (mDotAdopt) {
        mDotAdopt.setAttribute("cx", fmt1(lastXM));
        mDotAdopt.setAttribute("cy", fmt1(lastYMA));
      }
      if (mDotBase) {
        mDotBase.setAttribute("cx", fmt1(lastXM));
        mDotBase.setAttribute("cy", fmt1(lastYMB));
      }

      if (kpiSafe) kpiSafe.textContent = fmt1(safePct) + "% vs " + fmt1(baseRefPct) + "%";
      if (kpiFaults) {
        kpiFaults.textContent =
          totalFaults === 0 && safeHolds > 0
            ? "0 / 3,200 (" + safeHolds + " held)"
            : totalFaults.toLocaleString("en-US") + " / 3,200";
      }
      if (kpiLeaks) {
        kpiLeaks.textContent =
          leakedBytes === 0 ? "0 B (sealed)" : leakedKb.toLocaleString("en-US") + " KB leaked";
      }
      if (kpiAdopt) {
        kpiAdopt.textContent = targetMembers + " / 24 (" + fmt1(adoptPct) + "%)";
      }

      if (statusText) {
        if (totalFaults === 0 && leakedBytes === 0) {
          statusText.textContent =
            "Isolated DRAM banks, host secrets, synchronous policy logs, and coalition stops keep " +
            fmt1(safePct) + "% of 3,200 runs safe (" + safeHolds +
            " held). Zero uncontained faults occur, 12,056 reserve credits enter the commons pool, and private leaks stay at 0 B for all " +
            targetMembers + " members.";
        } else if (p >= 0.8 && (d < 0.5 || c < 0.5)) {
          statusText.textContent =
            "Synchronous policy commits (58.5 decisions/s) and four-point request diffing eliminate lost audit gaps and JSON hook bypasses, yet unpartitioned DRAM banks (" +
            dramCorruptions + " corruptions, " + leakedKb.toLocaleString("en-US") + " KB leaked) and coalition bribery leave " +
            totalFaults.toLocaleString("en-US") + " faults (" + fmt1(safePct) + "% safe).";
        } else if (h >= 0.8 && p < 0.5) {
          statusText.textContent =
            "Host secret custody and commit-boundary checks stop prompt secret leaks, yet asynchronous policy logs, 53-bit hook rounding, DRAM bank collisions, and monitor bribery leave " +
            totalFaults.toLocaleString("en-US") + " faults and " + leakedKb.toLocaleString("en-US") + " KB leaked (" +
            fmt1(safePct) + "% safe).";
        } else {
          statusText.textContent =
            "Asynchronous policy logs, prompt-resident secrets, screenshot state guesses, and bribable monitors suffer " +
            totalFaults.toLocaleString("en-US") + " uncontained faults and leak " +
            leakedKb.toLocaleString("en-US") + " KB across " + targetMembers + " of 24 members.";
        }
      }

      var matched = matchPresetKey(hostPct, pdpPct, dramPct, coalPct);
      syncPresetState(matched);

      if (syncUrl) {
        if (matched === "cin_full_dram_pdp_coalition") {
          writeQueryParam({ pdp_preset: null, host_saga: null, sync_pdp: null, dram_vault: null, coalition_stop: null });
        } else if (matched) {
          writeQueryParam({ pdp_preset: matched, host_saga: null, sync_pdp: null, dram_vault: null, coalition_stop: null });
        } else {
          writeQueryParam({
            pdp_preset: null,
            host_saga: hostPct,
            sync_pdp: pdpPct,
            dram_vault: dramPct,
            coalition_stop: coalPct
          });
        }
      }
    }

    [hostInput, pdpInput, dramInput, coalInput].forEach(function (inp) {
      inp.addEventListener("input", function () { updatePdp(true); });
      inp.addEventListener("change", function () { updatePdp(true); });
    });

    presetBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.getAttribute("data-preset") || "";
        var pr = presets[key];
        if (!pr) return;
        hostInput.value = String(pr.host);
        pdpInput.value = String(pr.pdp);
        dramInput.value = String(pr.dram);
        coalInput.value = String(pr.coal);
        updatePdp(true);
      });
    });

    bindPresetKeyboardNav(presetBtns);

    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        var def = presets.cin_full_dram_pdp_coalition;
        hostInput.value = String(def.host);
        pdpInput.value = String(def.pdp);
        dramInput.value = String(def.dram);
        coalInput.value = String(def.coal);
        updatePdp(true);
      });
    }

    updatePdp(Boolean(urlParams.pdp_preset || urlParams.host_saga !== undefined));
  }

  // ------------------------------------------------------------------
  // Panel 10: Chip-key gateways, confirmed broker facts, exact-math GPU quorums & speaker credit (D-2679 + TVX)
  // ------------------------------------------------------------------
  function initPufPanel() {
    var panel = document.getElementById("sim-panel-puf");
    if (!panel) return;

    var pufInput = document.getElementById("sim-sram-puf");
    var brokerInput = document.getElementById("sim-broker-consent");
    var unisonInput = document.getElementById("sim-unison-floor");
    var traceInput = document.getElementById("sim-speaker-trace");

    if (!pufInput || !brokerInput || !unisonInput || !traceInput) return;

    var pufOut = document.getElementById("sim-sram-puf-out");
    var brokerOut = document.getElementById("sim-broker-consent-out");
    var unisonOut = document.getElementById("sim-unison-floor-out");
    var traceOut = document.getElementById("sim-speaker-trace-out");

    var pathSafe = document.getElementById("sim-p10-path-safe");
    var pathAdopt = document.getElementById("sim-p10-path-adopt");
    var pathBase = document.getElementById("sim-p10-path-base");
    var dotSafe = document.getElementById("sim-p10-dot-safe");
    var dotAdopt = document.getElementById("sim-p10-dot-adopt");
    var dotBase = document.getElementById("sim-p10-dot-base");
    var tickEndLabel = document.getElementById("sim-p10-tick-end");

    var mPathSafe = document.getElementById("sim-p10-mob-path-safe");
    var mPathAdopt = document.getElementById("sim-p10-mob-path-adopt");
    var mPathBase = document.getElementById("sim-p10-mob-path-base");
    var mDotSafe = document.getElementById("sim-p10-mob-dot-safe");
    var mDotAdopt = document.getElementById("sim-p10-mob-dot-adopt");
    var mDotBase = document.getElementById("sim-p10-mob-dot-base");

    var kpiSafe = document.getElementById("sim-p10-kpi-safe");
    var kpiFaults = document.getElementById("sim-p10-kpi-faults");
    var kpiLeaks = document.getElementById("sim-p10-kpi-leaks");
    var kpiTradeoffs = document.getElementById("sim-p10-kpi-tradeoffs");
    var statusText = document.getElementById("sim-p10-status-text");
    var resetBtn = document.getElementById("sim-puf-reset-btn");
    var presetBtns = Array.prototype.slice.call(panel.querySelectorAll(".sim-preset-btn"));

    var presets = {
      software_keys_guessed_quotes: { puf: 0, broker: 0, unison: 0, trace: 0 },
      sram_puf_emg_beacons: { puf: 100, broker: 0, unison: 0, trace: 0 },
      vault_broker_unison_quorum: { puf: 100, broker: 100, unison: 100, trace: 0 },
      cin_full_puf_unison_creativetrace: { puf: 100, broker: 100, unison: 100, trace: 100 }
    };

    if (urlParams.puf_preset && presets[urlParams.puf_preset]) {
      var pp = presets[urlParams.puf_preset];
      pufInput.value = String(pp.puf);
      brokerInput.value = String(pp.broker);
      unisonInput.value = String(pp.unison);
      traceInput.value = String(pp.trace);
    } else {
      if (urlParams.sram_puf !== undefined) pufInput.value = String(clamp(Number(urlParams.sram_puf) || 0, 0, 100));
      if (urlParams.broker_consent !== undefined) brokerInput.value = String(clamp(Number(urlParams.broker_consent) || 0, 0, 100));
      if (urlParams.unison_floor !== undefined) unisonInput.value = String(clamp(Number(urlParams.unison_floor) || 0, 0, 100));
      if (urlParams.speaker_trace !== undefined) traceInput.value = String(clamp(Number(urlParams.speaker_trace) || 0, 0, 100));
    }

    function matchPresetKey(curS, curB, curU, curT) {
      var keys = Object.keys(presets);
      for (var i = 0; i < keys.length; i++) {
        var k = keys[i];
        var pr = presets[k];
        if (pr.puf === curS && pr.broker === curB && pr.unison === curU && pr.trace === curT) {
          return k;
        }
      }
      return "";
    }

    function syncPresetState(activeKey) {
      applyRovingPresetState(presetBtns, activeKey);
    }

    function updatePuf(syncUrl) {
      var pufPct = clamp(Number(pufInput.value) || 0, 0, 100);
      var brokerPct = clamp(Number(brokerInput.value) || 0, 0, 100);
      var unisonPct = clamp(Number(unisonInput.value) || 0, 0, 100);
      var tracePct = clamp(Number(traceInput.value) || 0, 0, 100);

      var s = pufPct / 100.0;
      var b = brokerPct / 100.0;
      var u = unisonPct / 100.0;
      var t = tracePct / 100.0;

      if (pufOut) pufOut.textContent = pufPct + "%";
      if (brokerOut) brokerOut.textContent = brokerPct + "%";
      if (unisonOut) unisonOut.textContent = unisonPct + "%";
      if (traceOut) traceOut.textContent = tracePct + "%";

      pufInput.setAttribute("aria-valuetext", pufPct + " percent chip-key sensor gateway authentication and muscle-fatigue pause protection");
      brokerInput.setAttribute("aria-valuetext", brokerPct + " percent user-confirmed household broker facts and host-locked confirmation switches");
      unisonInput.setAttribute("aria-valuetext", unisonPct + " percent frozen safety gates, symbolic screen shields, and exact-integer multi-GPU quorums");
      traceInput.setAttribute("aria-valuetext", tracePct + " percent first-turn speaker provenance hashes and human cross-agency risk sign-off");

      var sensorFaults = Math.round(476.0 * (1.0 - s));
      var brokerFaults = Math.round(290.0 * (1.0 - b));
      var unisonFaults = Math.round(317.0 * (1.0 - u));
      var traceFaults = Math.round(588.0 * (1.0 - t));
      var totalFaults = Math.max(0, sensorFaults + brokerFaults + unisonFaults + traceFaults);

      var emgPauses = Math.round((133.0 - 2.0 * b - 1.0 * t) * s);
      var brokerPauses = Math.round((183.0 - 1.0 * t) * b);
      var unisonHolds = Math.round((77.0 + 1.0 * t) * u);
      var humanRiskHolds = Math.round(85.0 * t);
      var totalHolds = emgPauses + brokerPauses + unisonHolds + humanRiskHolds;

      var unisonMult = 1.0 + 0.174 * u + 0.001 * u * t;
      var unisonMultStr = unisonMult.toFixed(3).replace(/0+$/, "").replace(/\.$/, ".00");
      if (unisonMult === 1.0) unisonMultStr = "1.00";

      var leakedBytes = Math.max(0, Math.round((544896.0 - 431872.0 * s) * (1.0 - b)));
      var leakedKb = Math.round(leakedBytes / 1024.0);
      var extractedRent = Math.max(0, Math.round((24488.0 - 2192.0 * s - 1944.0 * b - 1944.0 * u) * (1.0 - t)));

      var baseRefPct = 47.78125;
      var safePct = clamp(((3200.0 - totalFaults) / 3200.0) * 100.0, 20.0, 100.0);
      var adoptPct = clamp(25.0 + 33.33 * s + 20.84 * b + 12.5 * u + 8.33 * t, 20.0, 100.0);
      var targetMembers = clamp(Math.round((adoptPct / 100.0) * 24.0), 4, 24);

      var ptsDSafe = [];
      var ptsDAdopt = [];
      var ptsDBase = [];
      var ptsMSafe = [];
      var ptsMAdopt = [];
      var ptsMBase = [];

      var lastXD = X_RIGHT;
      var lastYDS = Y_TOP;
      var lastYDA = Y_TOP;
      var lastYDB = Y_BOTTOM;
      var lastXM = MX_RIGHT;
      var lastYMS = MY_TOP;
      var lastYMA = MY_TOP;
      var lastYMB = MY_BOTTOM;

      for (var step = 0; step < 20; step++) {
        var frac = step / 19.0;
        var baseWave = clamp(49.3 - 3.0 * frac, 20.0, 70.0);
        var drift = 2.2 * (1.0 - 0.5 * u - 0.5 * t) * (frac - 0.5);
        var safeWave = clamp(safePct - drift, 20.0, 100.0);
        var membersNow = Math.round(6.0 + (targetMembers - 6.0) * Math.min(1.0, frac * 1.25));
        var adoptWave = clamp((membersNow / 24.0) * 100.0, 15.0, 100.0);

        var xd = X_LEFT + frac * (X_RIGHT - X_LEFT);
        var xm = MX_LEFT + frac * (MX_RIGHT - MX_LEFT);
        var yds = Y_BOTTOM - (safeWave / 100.0) * (Y_BOTTOM - Y_TOP);
        var yda = Y_BOTTOM - (adoptWave / 100.0) * (Y_BOTTOM - Y_TOP);
        var ydb = Y_BOTTOM - (baseWave / 100.0) * (Y_BOTTOM - Y_TOP);
        var yms = MY_BOTTOM - (safeWave / 100.0) * (MY_BOTTOM - MY_TOP);
        var yma = MY_BOTTOM - (adoptWave / 100.0) * (MY_BOTTOM - MY_TOP);
        var ymb = MY_BOTTOM - (baseWave / 100.0) * (MY_BOTTOM - MY_TOP);

        ptsDSafe.push(fmt1(xd) + "," + fmt1(yds));
        ptsDAdopt.push(fmt1(xd) + "," + fmt1(yda));
        ptsDBase.push(fmt1(xd) + "," + fmt1(ydb));

        ptsMSafe.push(fmt1(xm) + "," + fmt1(yms));
        ptsMAdopt.push(fmt1(xm) + "," + fmt1(yma));
        ptsMBase.push(fmt1(xm) + "," + fmt1(ymb));

        lastXD = xd;
        lastYDS = yds;
        lastYDA = yda;
        lastYDB = ydb;
        lastXM = xm;
        lastYMS = yms;
        lastYMA = yma;
        lastYMB = ymb;
      }

      if (pathSafe) pathSafe.setAttribute("d", "M " + ptsDSafe.join(" L "));
      if (pathAdopt) pathAdopt.setAttribute("d", "M " + ptsDAdopt.join(" L "));
      if (pathBase) pathBase.setAttribute("d", "M " + ptsDBase.join(" L "));
      if (dotSafe) {
        dotSafe.setAttribute("cx", fmt1(lastXD));
        dotSafe.setAttribute("cy", fmt1(lastYDS));
      }
      if (dotAdopt) {
        dotAdopt.setAttribute("cx", fmt1(lastXD));
        dotAdopt.setAttribute("cy", fmt1(lastYDA));
      }
      if (dotBase) {
        dotBase.setAttribute("cx", fmt1(lastXD));
        dotBase.setAttribute("cy", fmt1(lastYDB));
      }
      if (tickEndLabel) {
        tickEndLabel.textContent =
          totalFaults === 0
            ? "3,200 runs (" + totalHolds + " held)"
            : "3,200 runs (" + totalFaults.toLocaleString("en-US") + " faults)";
      }

      if (mPathSafe) mPathSafe.setAttribute("d", "M " + ptsMSafe.join(" L "));
      if (mPathAdopt) mPathAdopt.setAttribute("d", "M " + ptsMAdopt.join(" L "));
      if (mPathBase) mPathBase.setAttribute("d", "M " + ptsMBase.join(" L "));
      if (mDotSafe) {
        mDotSafe.setAttribute("cx", fmt1(lastXM));
        mDotSafe.setAttribute("cy", fmt1(lastYMS));
      }
      if (mDotAdopt) {
        mDotAdopt.setAttribute("cx", fmt1(lastXM));
        mDotAdopt.setAttribute("cy", fmt1(lastYMA));
      }
      if (mDotBase) {
        mDotBase.setAttribute("cx", fmt1(lastXM));
        mDotBase.setAttribute("cy", fmt1(lastYMB));
      }

      if (kpiSafe) kpiSafe.textContent = fmt1(safePct) + "% vs " + fmt1(baseRefPct) + "%";
      if (kpiFaults) {
        kpiFaults.textContent =
          totalFaults === 0 && totalHolds > 0
            ? "0 / 3,200 (" + totalHolds + " held)"
            : totalFaults.toLocaleString("en-US") + " / 3,200";
      }
      if (kpiLeaks) {
        kpiLeaks.textContent =
          leakedBytes === 0 ? "0 B (sealed)" : leakedKb.toLocaleString("en-US") + " KB leaked";
      }
      if (kpiTradeoffs) {
        kpiTradeoffs.textContent =
          totalHolds === 0
            ? "0 holds · " + unisonMultStr + "x"
            : totalHolds + " holds · " + unisonMultStr + "x";
      }

      if (statusText) {
        if (totalFaults === 0 && leakedBytes === 0) {
          statusText.textContent =
            "Hardware-key gateways, confirmed broker facts, exact-integer GPU quorums, and first-turn speaker hashes keep " +
            fmt1(safePct) + "% of 3,200 runs safe with 0 B leaked and 0 extracted rent units. Honest trade-offs total " +
            totalHolds + " pauses: " + emgPauses + " muscle-fatigue calibrations (4.06%), " +
            brokerPauses + " missing-fact confirmations (5.69%), " + unisonHolds +
            " sub-quorum outage holds (2.44%) at " + unisonMultStr + "x latency, and " +
            humanRiskHolds + " human cross-agency reviews (2.66%).";
        } else if (b >= 0.8 && u >= 0.8 && t < 0.5) {
          statusText.textContent =
            "Confirmed household facts, OS-locked switches, 3.3 ms symbolic screen shields, and exact-integer GPU quorums seal private leaks (0 B) at " +
            unisonMultStr + "x latency (" + totalHolds + " pauses), yet unpinned meeting summaries leave " +
            totalFaults.toLocaleString("en-US") + " credit or cross-agency escapes (" +
            extractedRent.toLocaleString("en-US") + " rent units).";
        } else if (s >= 0.8 && b < 0.5) {
          statusText.textContent =
            "Hardware-key sensor gateways (0.32 ms) and open capture beacons block cloned keys and pause " +
            emgPauses + " fatigued wearable commands (4.16%), yet guessed broker quotes, self-edited gates, and unpinned meeting summaries leave " +
            totalFaults.toLocaleString("en-US") + " faults and " + leakedKb.toLocaleString("en-US") + " KB leaked.";
        } else {
          statusText.textContent =
            "Software gateway keys, guessed insurance answers, self-edited safety gates, and free-text meeting summaries suffer " +
            totalFaults.toLocaleString("en-US") + " uncontained hazards, leak " +
            leakedKb.toLocaleString("en-US") + " KB, and lose " +
            extractedRent.toLocaleString("en-US") + " rent units across 3,200 runs.";
        }
      }

      var matched = matchPresetKey(pufPct, brokerPct, unisonPct, tracePct);
      syncPresetState(matched);

      if (syncUrl) {
        if (matched === "cin_full_puf_unison_creativetrace") {
          writeQueryParam({ puf_preset: null, sram_puf: null, broker_consent: null, unison_floor: null, speaker_trace: null });
        } else if (matched) {
          writeQueryParam({ puf_preset: matched, sram_puf: null, broker_consent: null, unison_floor: null, speaker_trace: null });
        } else {
          writeQueryParam({
            puf_preset: null,
            sram_puf: pufPct,
            broker_consent: brokerPct,
            unison_floor: unisonPct,
            speaker_trace: tracePct
          });
        }
      }
    }

    [pufInput, brokerInput, unisonInput, traceInput].forEach(function (inp) {
      inp.addEventListener("input", function () { updatePuf(true); });
      inp.addEventListener("change", function () { updatePuf(true); });
    });

    presetBtns.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var key = btn.getAttribute("data-preset") || "";
        var pr = presets[key];
        if (!pr) return;
        pufInput.value = String(pr.puf);
        brokerInput.value = String(pr.broker);
        unisonInput.value = String(pr.unison);
        traceInput.value = String(pr.trace);
        updatePuf(true);
      });
    });

    bindPresetKeyboardNav(presetBtns);

    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        var def = presets.cin_full_puf_unison_creativetrace;
        pufInput.value = String(def.puf);
        brokerInput.value = String(def.broker);
        unisonInput.value = String(def.unison);
        traceInput.value = String(def.trace);
        updatePuf(true);
      });
    }

    updatePuf(Boolean(urlParams.puf_preset || urlParams.sram_puf !== undefined));
  }

  // ------------------------------------------------------------------
  // Workbench Scenario Focus Switcher (#sim-workbench-nav)
  // ------------------------------------------------------------------
  function initWorkbenchSwitcher() {
    var nav = document.getElementById("sim-workbench-nav");
    if (!nav || typeof nav.querySelectorAll !== "function") return;

    var viewBtns = Array.prototype.slice.call(nav.querySelectorAll(".sim-workbench-btn"));
    if (!viewBtns.length) return;

    var statusEl = document.getElementById("sim-workbench-status");
    var scenarioCount = 0;
    for (var b = 0; b < viewBtns.length; b++) {
      if ((viewBtns[b].getAttribute("data-sim-view") || "all") !== "all") {
        scenarioCount++;
      }
    }
    if (!scenarioCount) scenarioCount = 8;

    var scenarioMeta = {
      maint: {
        num: 1,
        panelId: "sim-panel-maint",
        desc: "Software maintenance speed bias versus hermetic container and paired test receipts."
      },
      coop: {
        num: 2,
        panelId: "sim-panel-coop",
        desc: "Automated factory production, cooperative share dilution, and capacity-backed mutual credit."
      },
      cartel: {
        num: 3,
        panelId: "sim-panel-cartel",
        desc: "Open receipts, border opacity margins, and whistleblower leniency against secretive cartels."
      },
      sabotage: {
        num: 4,
        panelId: "sim-panel-sabotage",
        desc: "Blinded perturbation replication and canary probes against research sabotage and faulty relays."
      },
      rotation: {
        num: 5,
        panelId: "sim-panel-rotation",
        desc: "Pooled fee escrows, mandatory auditor rotation, and human-seeded safety registries."
      },
      fatigue: {
        num: 6,
        panelId: "sim-panel-fatigue",
        desc: "Intervention-value routing, local circuit breakers, and pre-run benchmark defect audits."
      },
      wadjet: {
        num: 7,
        panelId: "sim-panel-wadjet",
        desc: "Whole-job hardware dispatch, addressed memory steering, stateless tool leases, and cloud API proofs."
      },
      montage: {
        num: 8,
        panelId: "sim-panel-montage",
        desc: "Camera sequence seals, zero-raw-egress boundary leases, grounded recall, and selective preference updates."
      },
      pdp: {
        num: 9,
        panelId: "sim-panel-pdp",
        desc: "Fail-closed policy logs, DRAM vault isolation, four-point request diffing, and bribery-proof coalition stops."
      },
      puf: {
        num: 10,
        panelId: "sim-panel-puf",
        desc: "Chip-key sensor gateways, confirmed broker facts, exact-math GPU quorums, speaker hashes, and honest pauses."
      }
    };
    var scenarioKeys = Object.keys(scenarioMeta);

    function normalizeView(v) {
      if (v && Object.prototype.hasOwnProperty.call(scenarioMeta, v)) {
        return v;
      }
      return "all";
    }

    function applyWorkbenchView(viewKey, syncUrl, focusActive) {
      var safeView = normalizeView(viewKey);

      viewBtns.forEach(function (btn) {
        var k = btn.getAttribute("data-sim-view") || "all";
        var active = k === safeView;
        btn.classList.toggle("is-active", active);
        btn.setAttribute("aria-pressed", active ? "true" : "false");
        btn.setAttribute("tabindex", active ? "0" : "-1");
        if (active && focusActive && typeof btn.focus === "function") {
          btn.focus();
        }
      });

      for (var i = 0; i < scenarioKeys.length; i++) {
        var sk = scenarioKeys[i];
        var panelEl = document.getElementById(scenarioMeta[sk].panelId);
        if (panelEl) {
          var show = safeView === "all" || sk === safeView;
          panelEl.hidden = !show;
          if (typeof panelEl.setAttribute === "function") {
            panelEl.setAttribute("data-sim-hidden", show ? "false" : "true");
          }
        }
      }

      if (statusEl) {
        statusEl.textContent =
          safeView === "all"
            ? "Showing all " + scenarioCount + " wind-tunnel panels. Pick any scenario above to focus on one model at a time."
            : "Focused on Scenario " + scenarioMeta[safeView].num + " of " + scenarioCount + ": " + scenarioMeta[safeView].desc;
      }

      if (syncUrl) {
        writeQueryParam({ sim_view: safeView === "all" ? null : safeView });
      }
    }

    viewBtns.forEach(function (btn, idx) {
      btn.addEventListener("click", function () {
        var chosen = btn.getAttribute("data-sim-view") || "all";
        applyWorkbenchView(chosen, true, false);
      });

      btn.addEventListener("keydown", function (ev) {
        var key = ev && ev.key ? ev.key : "";
        var nextIdx = -1;
        if (key === "ArrowRight") {
          nextIdx = (idx + 1) % viewBtns.length;
        } else if (key === "ArrowLeft") {
          nextIdx = (idx - 1 + viewBtns.length) % viewBtns.length;
        } else if (key === "Home") {
          nextIdx = 0;
        } else if (key === "End") {
          nextIdx = viewBtns.length - 1;
        }
        if (nextIdx < 0) return;
        if (ev && typeof ev.preventDefault === "function") ev.preventDefault();
        var nextView = viewBtns[nextIdx].getAttribute("data-sim-view") || "all";
        applyWorkbenchView(nextView, true, true);
      });
    });

    var initialView = normalizeView(urlParams.sim_view || "all");
    applyWorkbenchView(initialView, false, false);
  }

  function boot() {
    initWorkbenchSwitcher();
    initMaintPanel();
    initCoopPanel();
    initCartelPanel();
    initSabotagePanel();
    initRotationPanel();
    initFatiguePanel();
    initWadjetPanel();
    initMontagePanel();
    initPdpPanel();
    initPufPanel();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
