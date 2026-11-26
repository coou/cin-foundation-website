(function () {
  "use strict";

  var VALID_BRANCHES = { cin: true, unfused: true, compare: true };
  var root = document.getElementById("sc-branch-root");
  if (!root) return;

  var buttons = Array.prototype.slice.call(root.querySelectorAll("[data-branch-btn]"));
  var panels = Array.prototype.slice.call(root.querySelectorAll("[data-branch-panel]"));
  var jumpButtons = Array.prototype.slice.call(root.querySelectorAll("[data-switch-to]"));

  function syncUrlState(branchId) {
    if (!window.history || typeof window.history.replaceState !== "function") return;
    try {
      var params = new URLSearchParams(window.location.search);
      if (branchId && branchId !== "cin") {
        params.set("branch", branchId);
      } else {
        params.delete("branch");
      }
      var qs = params.toString();
      var hash = window.location.hash;
      if (hash === "#timeline-unfused" || hash === "#timeline-compare" || hash === "#timeline-cin") {
        hash = "";
      }
      var nextUrl = window.location.pathname + (qs ? "?" + qs : "") + hash;
      window.history.replaceState(null, "", nextUrl);
    } catch (_err) {
      /* Ignore restricted file:// or sandboxed history contexts */
    }
  }

  function setBranch(branchId, shouldScroll, updateUrl, focusActiveTab) {
    var safeBranch = VALID_BRANCHES[branchId] ? branchId : "cin";

    buttons.forEach(function (btn) {
      var active = btn.getAttribute("data-branch-btn") === safeBranch;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-selected", active ? "true" : "false");
      btn.setAttribute("tabindex", active ? "0" : "-1");
      if (active && focusActiveTab && typeof btn.focus === "function") {
        btn.focus();
      }
    });

    panels.forEach(function (panel) {
      var id = panel.getAttribute("data-branch-panel");
      var visible = safeBranch === "compare" || id === safeBranch;
      panel.hidden = !visible;
    });

    root.setAttribute("data-active-branch", safeBranch);

    if (updateUrl) {
      syncUrlState(safeBranch);
    }

    if (shouldScroll) {
      var hinge = document.getElementById("the-hinge");
      if (hinge && typeof hinge.scrollIntoView === "function") {
        var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
        hinge.scrollIntoView({ behavior: reduced ? "auto" : "smooth", block: "start" });
      }
    }
  }

  buttons.forEach(function (btn, idx) {
    btn.addEventListener("click", function () {
      setBranch(btn.getAttribute("data-branch-btn"), false, true, false);
    });

    btn.addEventListener("keydown", function (ev) {
      var nextIdx = -1;
      if (ev.key === "ArrowRight") nextIdx = (idx + 1) % buttons.length;
      else if (ev.key === "ArrowLeft") nextIdx = (idx - 1 + buttons.length) % buttons.length;
      else if (ev.key === "Home") nextIdx = 0;
      else if (ev.key === "End") nextIdx = buttons.length - 1;
      if (nextIdx >= 0) {
        ev.preventDefault();
        setBranch(buttons[nextIdx].getAttribute("data-branch-btn"), false, true, true);
      }
    });
  });

  jumpButtons.forEach(function (btn) {
    btn.addEventListener("click", function () {
      setBranch(btn.getAttribute("data-switch-to"), true, true, true);
    });
  });

  var initial = "cin";
  try {
    var queryBranch = new URLSearchParams(window.location.search).get("branch");
    if (queryBranch && VALID_BRANCHES[queryBranch]) {
      initial = queryBranch;
    } else if (window.location.hash === "#timeline-unfused") {
      initial = "unfused";
    } else if (window.location.hash === "#timeline-compare") {
      initial = "compare";
    }
  } catch (_err2) {
    if (window.location.hash === "#timeline-unfused") initial = "unfused";
    else if (window.location.hash === "#timeline-compare") initial = "compare";
  }
  setBranch(initial, false, false, false);
})();
