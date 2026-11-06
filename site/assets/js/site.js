// cintnet.org — progressive enhancement only. The site works fully without this file.
(function () {
  "use strict";
  var root = document.documentElement;
  root.classList.add("js");

  var header = document.querySelector(".site-header");
  if (header) {
    var onScroll = function () { header.classList.toggle("scrolled", window.scrollY > 8); };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  var items = Array.prototype.slice.call(document.querySelectorAll(".reveal"));
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduce || !("IntersectionObserver" in window)) {
    items.forEach(function (el) { el.classList.add("is-visible"); });
  } else {
    // Stagger siblings in a grid by 80ms each.
    items.forEach(function (el) {
      var parent = el.parentElement;
      if (!parent) return;
      var siblings = Array.prototype.filter.call(parent.children, function (c) { return c.classList.contains("reveal"); });
      var i = siblings.indexOf(el);
      if (i > 0) el.style.transitionDelay = Math.min(i, 5) * 80 + "ms";
    });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("is-visible"); io.unobserve(e.target); }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });
    items.forEach(function (el) { io.observe(el); });
  }

  // Close the mobile menu after choosing a link.
  var mobile = document.querySelector(".mobile-nav");
  if (mobile) {
    mobile.addEventListener("click", function (e) {
      if (e.target && e.target.tagName === "A") mobile.removeAttribute("open");
    });
  }

  // Progressive enhancement: Trust Arithmetic slider (#ex-trust-arithmetic)
  var trustFig = document.getElementById("ex-trust-arithmetic");
  if (trustFig) {
    var markerLine = document.getElementById("ex-trust-marker-line");
    var dotRecord = document.getElementById("ex-trust-dot-record");
    var dotPairs = document.getElementById("ex-trust-dot-pairs");
    var readN = document.getElementById("ex-trust-readout-n");
    var readRecord = document.getElementById("ex-trust-readout-record");
    var readPairs = document.getElementById("ex-trust-readout-pairs");

    var controls = document.createElement("div");
    controls.className = "ex-controls";

    var label = document.createElement("label");
    label.setAttribute("for", "ex-trust-slider");
    label.textContent = "Group size (n):";

    var slider = document.createElement("input");
    slider.setAttribute("type", "range");
    slider.setAttribute("id", "ex-trust-slider");
    slider.setAttribute("min", "2");
    slider.setAttribute("max", "20");
    slider.setAttribute("step", "1");
    slider.setAttribute("value", "10");
    slider.setAttribute("aria-label", "Group size from 2 to 20 people");

    var statusOut = document.createElement("span");
    statusOut.setAttribute("id", "ex-trust-slider-val");
    statusOut.setAttribute("aria-live", "polite");
    statusOut.textContent = "10 people · 45 pairs";

    controls.appendChild(label);
    controls.appendChild(slider);
    controls.appendChild(statusOut);

    var caption = trustFig.querySelector("figcaption");
    if (caption) {
      trustFig.insertBefore(controls, caption);
    } else {
      trustFig.appendChild(controls);
    }

    var updateTrust = function () {
      var n = parseInt(slider.value, 10) || 10;
      var pairs = (n * (n - 1)) / 2;
      var pRecord = Math.pow(0.97, n);
      var pPairs = Math.pow(0.90, pairs);
      var x = 80 + (n - 2) * 30;
      var yRecord = (270 - 200 * pRecord).toFixed(1);
      var yPairs = (270 - 200 * pPairs).toFixed(1);
      var pairLabel = n + " people \u00b7 " + pairs + (pairs === 1 ? " pair" : " pairs");

      if (markerLine) {
        markerLine.setAttribute("x1", String(x));
        markerLine.setAttribute("x2", String(x));
      }
      if (dotRecord) {
        dotRecord.setAttribute("cx", String(x));
        dotRecord.setAttribute("cy", String(yRecord));
      }
      if (dotPairs) {
        dotPairs.setAttribute("cx", String(x));
        dotPairs.setAttribute("cy", String(yPairs));
      }
      if (readN) readN.textContent = pairLabel;
      if (readRecord) readRecord.textContent = "Shared record: " + (pRecord * 100).toFixed(1) + "%";
      if (readPairs) {
        var pairPct = pPairs * 100;
        readPairs.textContent = "Pair-by-pair: " + (pairPct < 0.05 ? "<0.1%" : pairPct.toFixed(1) + "%");
      }
      statusOut.textContent = pairLabel;
    };

    slider.addEventListener("input", updateTrust);
    slider.addEventListener("change", updateTrust);
  }

  // Progressive enhancement: Action Receipt revoke toggle (#ex-action-receipt)
  var revokeBtn = document.getElementById("ex-revoke-btn");
  var receiptStatus = document.getElementById("ex-receipt-status");
  if (revokeBtn && receiptStatus) {
    var revoked = false;
    revokeBtn.setAttribute("aria-pressed", "false");
    receiptStatus.setAttribute("aria-live", "polite");
    var btnText = revokeBtn.querySelector("text");
    var toggleRevoke = function () {
      revoked = !revoked;
      revokeBtn.setAttribute("aria-pressed", revoked ? "true" : "false");
      receiptStatus.textContent = revoked ? "Status: Lease revoked" : "Status: Active lease";
      if (btnText) btnText.textContent = revoked ? "Restore" : "Revoke";
    };
    revokeBtn.addEventListener("click", toggleRevoke);
    revokeBtn.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        toggleRevoke();
      }
    });
  }

  // Progressive enhancement: Shared Horizon hexagon role focus (#ex-horizon-hexagon)
  var hexFig = document.getElementById("ex-horizon-hexagon");
  if (hexFig) {
    var nodes = Array.prototype.slice.call(hexFig.querySelectorAll(".sh-node"));
    var chords = Array.prototype.slice.call(hexFig.querySelectorAll(".sh-chord"));
    var spokes = Array.prototype.slice.call(hexFig.querySelectorAll(".sh-spoke"));
    var hexCaption = hexFig.querySelector("figcaption");
    if (hexCaption) hexCaption.setAttribute("aria-live", "polite");
    nodes.forEach(function (n) { n.setAttribute("aria-pressed", "false"); });
    var defaultCap = hexCaption ? hexCaption.textContent : "";
    var activeRole = null;

    var setRole = function (role, node) {
      if (activeRole === role) {
        activeRole = null;
        nodes.forEach(function (n) {
          n.classList.remove("is-active");
          n.classList.remove("is-dimmed");
          n.setAttribute("aria-pressed", "false");
        });
        chords.forEach(function (c) { c.classList.remove("is-active"); });
        spokes.forEach(function (s) { s.classList.remove("is-active"); });
        if (hexCaption) hexCaption.textContent = defaultCap;
        return;
      }
      activeRole = role;
      nodes.forEach(function (n) {
        var r = n.getAttribute("data-role");
        n.classList.toggle("is-active", r === role);
        n.classList.toggle("is-dimmed", r !== role);
        n.setAttribute("aria-pressed", r === role ? "true" : "false");
      });
      chords.forEach(function (c) {
        var roles = (c.getAttribute("data-roles") || "").split(" ");
        c.classList.toggle("is-active", roles.indexOf(role) !== -1);
      });
      spokes.forEach(function (s) {
        s.classList.toggle("is-active", s.getAttribute("data-role") === role);
      });
      if (hexCaption && node) {
        var t = node.getAttribute("data-title") || "";
        var s = node.getAttribute("data-summary") || "";
        if (t && s) hexCaption.textContent = t + " \u2014 " + s;
      }
    };

    nodes.forEach(function (node) {
      var role = node.getAttribute("data-role");
      node.addEventListener("click", function () { setRole(role, node); });
      node.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          setRole(role, node);
        }
      });
    });
  }
})();
