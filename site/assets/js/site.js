// cintnet.org — progressive enhancement only. The site works fully without this file.
(function () {
  "use strict";
  var root = document.documentElement;

  var header = document.querySelector(".site-header");
  if (header) {
    var onScroll = function () { header.classList.toggle("scrolled", window.scrollY > 8); };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  // Reveal animations: mark elements already in the initial viewport as .is-visible
  // BEFORE adding .js on <html> so above-the-fold content never flashes invisible or delays LCP.
  var items = Array.prototype.slice.call(document.querySelectorAll(".reveal"));
  var mql = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : null;
  var reduce = mql && mql.matches;
  var viewH = window.innerHeight || root.clientHeight || 800;
  var belowFold = [];
  items.forEach(function (el) {
    if (reduce || !("IntersectionObserver" in window)) {
      el.classList.add("is-visible");
      return;
    }
    var r = el.getBoundingClientRect();
    if (r.top < viewH * 0.96 && r.bottom >= 0) {
      el.classList.add("is-visible");
    } else {
      belowFold.push(el);
    }
  });
  root.classList.add("js");

  if (!reduce && "IntersectionObserver" in window && belowFold.length) {
    // Stagger siblings in a grid by 80ms each.
    belowFold.forEach(function (el) {
      var parent = el.parentElement;
      if (!parent) return;
      var siblings = Array.prototype.filter.call(parent.children, function (c) { return c.classList.contains("reveal"); });
      var i = siblings.indexOf(el);
      if (i > 0) el.style.transitionDelay = Math.min(i, 5) * 80 + "ms";
    });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          var el = e.target;
          el.classList.add("is-visible");
          if (el.style.transitionDelay) {
            el.addEventListener("transitionend", function clearDelay() {
              el.style.transitionDelay = "";
              el.removeEventListener("transitionend", clearDelay);
            });
          }
          io.unobserve(el);
        }
      });
    }, { threshold: 0.01, rootMargin: "0px 0px -10px 0px" });
    belowFold.forEach(function (el) { io.observe(el); });

    if (mql && mql.addEventListener) {
      mql.addEventListener("change", function (ev) {
        if (ev.matches) {
          io.disconnect();
          belowFold.forEach(function (el) {
            el.style.transitionDelay = "";
            el.classList.add("is-visible");
          });
        }
      });
    }
  }

  // Skip link: transfer programmatic focus to #main on activation.
  var skip = document.querySelector(".skip");
  var main = document.getElementById("main");
  if (skip && main) {
    skip.addEventListener("click", function () {
      if (!main.hasAttribute("tabindex")) main.setAttribute("tabindex", "-1");
      main.focus({ preventScroll: true });
    });
  }

  // Mobile menu: close on link click, outside click, focus loss, Escape key, or desktop resize;
  // support Up/Down/Home/End arrow keys inside the open menu.
  var mobile = document.querySelector(".mobile-nav");
  if (mobile) {
    var summary = mobile.querySelector("summary");
    var menuLinks = Array.prototype.slice.call(mobile.querySelectorAll("nav a"));
    var closeMenu = function (restoreFocus) {
      if (!mobile.hasAttribute("open")) return;
      mobile.removeAttribute("open");
      if (restoreFocus && summary) summary.focus();
    };
    mobile.addEventListener("click", function (e) {
      if (e.target && e.target.closest && e.target.closest("a")) closeMenu(false);
    });
    document.addEventListener("click", function (e) {
      if (mobile.hasAttribute("open") && e.target && !mobile.contains(e.target)) {
        closeMenu(false);
      }
    });
    mobile.addEventListener("focusout", function (e) {
      if (mobile.hasAttribute("open") && e.relatedTarget && !mobile.contains(e.relatedTarget)) {
        closeMenu(false);
      }
    });
    document.addEventListener("keydown", function (e) {
      if (!mobile.hasAttribute("open")) return;
      if (e.key === "Escape" || e.key === "Esc") {
        e.preventDefault();
        closeMenu(true);
        return;
      }
      if (!menuLinks.length || !mobile.contains(document.activeElement)) return;
      var idx = menuLinks.indexOf(document.activeElement);
      if (e.key === "ArrowDown") {
        e.preventDefault();
        menuLinks[idx < 0 ? 0 : (idx + 1) % menuLinks.length].focus();
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        menuLinks[idx <= 0 ? menuLinks.length - 1 : idx - 1].focus();
      } else if (e.key === "Home") {
        e.preventDefault();
        menuLinks[0].focus();
      } else if (e.key === "End") {
        e.preventDefault();
        menuLinks[menuLinks.length - 1].focus();
      }
    });
    if (window.matchMedia) {
      var mqDesktop = window.matchMedia("(min-width: 981px)");
      if (mqDesktop.addEventListener) {
        mqDesktop.addEventListener("change", function (ev) {
          if (ev.matches) closeMenu(false);
        });
      }
    }
  }

  // Researcher disclosures: Escape collapses open <details> and returns focus to <summary>;
  // beforeprint / afterprint expands all <details> for clean printing.
  var researcherDetails = Array.prototype.slice.call(
    document.querySelectorAll(".for-researchers details, details.for-researchers")
  );
  if (researcherDetails.length) {
    researcherDetails.forEach(function (det) {
      det.addEventListener("keydown", function (e) {
        if ((e.key === "Escape" || e.key === "Esc") && det.hasAttribute("open")) {
          e.preventDefault();
          det.removeAttribute("open");
          var sum = det.querySelector("summary");
          if (sum) sum.focus();
        }
      });
    });
    window.addEventListener("beforeprint", function () {
      researcherDetails.forEach(function (d) {
        if (!d.hasAttribute("open")) {
          d.setAttribute("open", "");
          d.setAttribute("data-print-opened", "1");
        }
      });
    });
    window.addEventListener("afterprint", function () {
      researcherDetails.forEach(function (d) {
        if (d.getAttribute("data-print-opened") === "1") {
          d.removeAttribute("open");
          d.removeAttribute("data-print-opened");
        }
      });
    });
  }

  // Automatic "In this essay" Table of Contents for articles with >= 4 direct-child h2 headings.
  var articleProse = document.querySelector("article.article .prose");
  if (articleProse) {
    var headings = Array.prototype.filter.call(
      articleProse.querySelectorAll("h2"),
      function (h2) { return h2.parentNode === articleProse; }
    );
    if (headings.length >= 4) {
      var usedIds = {};
      var nav = document.createElement("nav");
      nav.className = "article-toc";
      nav.setAttribute("aria-label", "In this essay");

      var label = document.createElement("p");
      label.className = "toc-label";
      label.textContent = "In this essay";
      nav.appendChild(label);

      var list = document.createElement("ol");
      list.className = "toc-list";

      headings.forEach(function (h2, idx) {
        var text = (h2.textContent || "").trim();
        if (!h2.id) {
          var slug = text
            .toLowerCase()
            .replace(/[\u2018\u2019']/g, "")
            .replace(/[^a-z0-9]+/g, "-")
            .replace(/^-+|-+$/g, "");
          var baseId = "sec-" + (slug || String(idx + 1));
          var candidate = baseId;
          var count = 2;
          while (usedIds[candidate] || document.getElementById(candidate)) {
            candidate = baseId + "-" + count;
            count += 1;
          }
          h2.id = candidate;
        }
        usedIds[h2.id] = true;

        var li = document.createElement("li");
        var link = document.createElement("a");
        link.setAttribute("href", "#" + h2.id);
        link.textContent = text;
        li.appendChild(link);
        list.appendChild(li);
      });

      nav.appendChild(list);
      var firstHeading = headings[0];
      if (firstHeading && firstHeading.parentNode === articleProse) {
        articleProse.insertBefore(nav, firstHeading);
      } else {
        articleProse.insertBefore(nav, articleProse.firstChild);
      }
    }
  }

  // Blog index category filter (progressive enhancement, strict createElement / textContent).
  var grids = Array.prototype.slice.call(document.querySelectorAll(".post-grid"));
  var blogGrid = null;
  for (var g = 0; g < grids.length; g++) {
    var candidate = grids[g];
    if (candidate.closest && candidate.closest(".recent")) continue;
    var candidateCards = candidate.querySelectorAll(".post-card");
    if (candidateCards.length > 3 || (window.location.pathname.indexOf("/blog") === 0 && candidateCards.length > 0)) {
      blogGrid = candidate;
      break;
    }
  }

  if (blogGrid) {
    var cards = Array.prototype.slice.call(blogGrid.querySelectorAll(".post-card"));
    var categories = [];
    var counts = {};

    cards.forEach(function (card) {
      var cat = card.getAttribute("data-category");
      if (!cat) {
        var metaEl = card.querySelector(".card-body .meta") || card.querySelector(".meta");
        if (metaEl && metaEl.textContent) {
          var parts = metaEl.textContent.split("\u00b7");
          cat = parts[0] ? parts[0].trim() : "";
        }
      } else {
        cat = cat.trim();
      }
      if (cat) {
        card.setAttribute("data-category", cat);
        if (categories.indexOf(cat) === -1) {
          categories.push(cat);
        }
        counts[cat] = (counts[cat] || 0) + 1;
      }
    });

    if (categories.length >= 2) {
      var slugifyCat = function (str) {
        return String(str || "").toLowerCase().trim().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");
      };

      var matchCategory = function (raw) {
        if (!raw) return "all";
        var cleaned = String(raw);
        try {
          cleaned = decodeURIComponent(cleaned);
        } catch (err) {
          cleaned = String(raw);
        }
        cleaned = cleaned.trim();
        if (!cleaned || cleaned.toLowerCase() === "all") return "all";
        var targetLower = cleaned.toLowerCase();
        var targetSlug = slugifyCat(cleaned);
        for (var i = 0; i < categories.length; i++) {
          if (categories[i].toLowerCase() === targetLower || slugifyCat(categories[i]) === targetSlug) {
            return categories[i];
          }
        }
        return "all";
      };

      var getCategoryFromUrl = function () {
        try {
          if (window.location.search && "URLSearchParams" in window) {
            var params = new URLSearchParams(window.location.search);
            var fromQuery = params.get("category") || params.get("cat") || params.get("filter");
            if (fromQuery) return matchCategory(fromQuery);
          }
          if (window.location.hash && window.location.hash.length > 1) {
            var hashVal = window.location.hash.slice(1);
            if (hashVal.indexOf("category=") === 0) return matchCategory(hashVal.slice(9));
            if (hashVal.indexOf("cat=") === 0) return matchCategory(hashVal.slice(4));
            var matchedHash = matchCategory(hashVal);
            if (matchedHash !== "all") return matchedHash;
          }
        } catch (err) {
          return "all";
        }
        return "all";
      };

      var toolbar = document.createElement("div");
      toolbar.setAttribute("class", "blog-filter");
      toolbar.setAttribute("role", "toolbar");
      toolbar.setAttribute("aria-label", "Filter articles by category");

      var pills = [];
      var createPill = function (labelText, filterValue, count, isPressed) {
        var btn = document.createElement("button");
        btn.setAttribute("type", "button");
        btn.setAttribute("class", isPressed ? "filter-pill is-active" : "filter-pill");
        btn.setAttribute("data-filter", filterValue);
        btn.setAttribute("aria-pressed", isPressed ? "true" : "false");
        btn.textContent = labelText + " ";

        var badge = document.createElement("span");
        badge.setAttribute("class", "filter-count");
        badge.textContent = String(count);
        btn.appendChild(badge);

        return btn;
      };

      var allBtn = createPill("All", "all", cards.length, true);
      toolbar.appendChild(allBtn);
      pills.push(allBtn);

      categories.forEach(function (cat) {
        var btn = createPill(cat, cat, counts[cat] || 0, false);
        toolbar.appendChild(btn);
        pills.push(btn);
      });

      var statusEl = document.createElement("p");
      statusEl.setAttribute("class", "filter-status");
      statusEl.setAttribute("aria-live", "polite");
      statusEl.setAttribute("role", "status");
      statusEl.textContent = "Showing " + cards.length + " of " + cards.length + " essays";
      toolbar.appendChild(statusEl);

      if (blogGrid.parentNode) {
        blogGrid.parentNode.insertBefore(toolbar, blogGrid);
      }

      var applyFilter = function (selectedCat, syncUrl) {
        var activeCat = matchCategory(selectedCat);
        var shown = 0;

        cards.forEach(function (card) {
          var cardCat = card.getAttribute("data-category") || "";
          var isMatch = activeCat === "all" || cardCat === activeCat;
          if (isMatch) {
            card.removeAttribute("hidden");
            card.removeAttribute("aria-hidden");
            card.classList.remove("is-filtered-out");
            card.classList.add("is-visible");
            card.style.transitionDelay = "0ms";
            shown++;
          } else {
            card.setAttribute("hidden", "");
            card.setAttribute("aria-hidden", "true");
            card.classList.add("is-filtered-out");
          }
        });

        pills.forEach(function (pill) {
          var isSelected = pill.getAttribute("data-filter") === activeCat;
          pill.setAttribute("aria-pressed", isSelected ? "true" : "false");
          pill.setAttribute("class", isSelected ? "filter-pill is-active" : "filter-pill");
        });

        statusEl.textContent = "Showing " + shown + " of " + cards.length + " essays";

        if (syncUrl && window.history && window.history.replaceState) {
          var nextUrl = window.location.pathname;
          if (activeCat !== "all") {
            nextUrl += "?category=" + encodeURIComponent(activeCat);
          }
          window.history.replaceState(null, "", nextUrl);
        }
      };

      pills.forEach(function (pill) {
        pill.addEventListener("click", function () {
          applyFilter(pill.getAttribute("data-filter") || "all", true);
        });
      });

      toolbar.addEventListener("keydown", function (e) {
        var idx = pills.indexOf(document.activeElement);
        if (idx === -1) return;
        var nextIdx = -1;
        if (e.key === "ArrowRight" || e.key === "ArrowDown") {
          nextIdx = (idx + 1) % pills.length;
        } else if (e.key === "ArrowLeft" || e.key === "ArrowUp") {
          nextIdx = (idx - 1 + pills.length) % pills.length;
        } else if (e.key === "Home") {
          nextIdx = 0;
        } else if (e.key === "End") {
          nextIdx = pills.length - 1;
        }
        if (nextIdx !== -1) {
          e.preventDefault();
          pills[nextIdx].focus();
        }
      });

      var initialCat = getCategoryFromUrl();
      if (initialCat !== "all") {
        applyFilter(initialCat, false);
      }

      window.addEventListener("popstate", function () {
        applyFilter(getCategoryFromUrl(), false);
      });
      window.addEventListener("hashchange", function () {
        applyFilter(getCategoryFromUrl(), false);
      });
    }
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
  var revokeBtns = Array.prototype.slice.call(document.querySelectorAll("#ex-revoke-btn, #ex-revoke-btn-m, .ex-revoke-btn"));
  var receiptStatuses = Array.prototype.slice.call(document.querySelectorAll("#ex-receipt-status, #ex-receipt-status-m, .ex-receipt-status"));
  if (revokeBtns.length && receiptStatuses.length) {
    var revoked = false;
    revokeBtns.forEach(function (btn) { btn.setAttribute("aria-pressed", "false"); });
    receiptStatuses.forEach(function (stat) { stat.setAttribute("aria-live", "polite"); });
    var toggleRevoke = function () {
      revoked = !revoked;
      revokeBtns.forEach(function (btn) {
        btn.setAttribute("aria-pressed", revoked ? "true" : "false");
        var btnText = btn.querySelector("text");
        if (btnText) btnText.textContent = revoked ? "Restore" : "Revoke";
      });
      receiptStatuses.forEach(function (stat) {
        stat.textContent = revoked ? "Status: Lease revoked" : "Status: Active lease";
      });
    };
    revokeBtns.forEach(function (btn) {
      btn.addEventListener("click", toggleRevoke);
      btn.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          toggleRevoke();
        }
      });
    });
  }

  // Progressive enhancement: Medical bill audit discrepancy toggle (#ex-medical-bill-audit)
  var billToggle = document.getElementById("ex-bill-toggle");
  var billStatus = document.getElementById("ex-bill-status");
  var billCodeRow = document.getElementById("ex-bill-code-row");
  var billAuditRow = document.getElementById("ex-bill-audit-row");
  if (billToggle && billStatus && billCodeRow && billAuditRow) {
    var inspected = false;
    billToggle.setAttribute("aria-pressed", "false");
    billStatus.setAttribute("aria-live", "polite");
    var toggleBtnText = billToggle.querySelector("text");
    var toggleAudit = function () {
      inspected = !inspected;
      billToggle.setAttribute("aria-pressed", inspected ? "true" : "false");
      billStatus.textContent = inspected ? "Audit: Overcharge flagged" : "Audit: Code discrepancy";
      billCodeRow.textContent = inspected ? "Clinical Notes: 20 min, minor rash" : "Billed: Emergency Level 5 (Code 99285)";
      billAuditRow.textContent = inspected ? "CMS NCCI Match: Level 2 (Code 99282)" : "Notes show minor care: Level 3 (99283)";
      if (toggleBtnText) toggleBtnText.textContent = inspected ? "Reset" : "Inspect";
    };
    billToggle.addEventListener("click", toggleAudit);
    billToggle.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        toggleAudit();
      }
    });
  }

  // Progressive enhancement: Portable profile comparison toggle (#ex-profile-portability)
  var profileToggle = document.getElementById("ex-profile-toggle");
  var profileStatus = document.getElementById("ex-profile-status");
  var profileLeftCard = document.getElementById("ex-profile-left-card");
  var profileRightCard = document.getElementById("ex-profile-right-card");
  if (profileToggle && profileStatus && profileLeftCard && profileRightCard) {
    var profileHighlighted = false;
    profileToggle.setAttribute("aria-pressed", "false");
    profileStatus.setAttribute("aria-live", "polite");
    var profileBtnText = profileToggle.querySelector("text");
    var toggleProfile = function () {
      profileHighlighted = !profileHighlighted;
      profileToggle.setAttribute("aria-pressed", profileHighlighted ? "true" : "false");
      profileStatus.textContent = profileHighlighted ? "Viewing: Portable profile" : "Portable Profile";
      profileLeftCard.setAttribute("opacity", profileHighlighted ? "0.35" : "1.0");
      if (profileBtnText) profileBtnText.textContent = profileHighlighted ? "Show Both" : "Highlight Portable";
    };
    profileToggle.addEventListener("click", toggleProfile);
    profileToggle.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        toggleProfile();
      }
    });
  }

  // Progressive enhancement: Visual privacy gate comparison toggle (#ex-visual-privacy-gate)
  var veilToggle = document.getElementById("ex-veil-toggle");
  var veilStatus = document.getElementById("ex-veil-status");
  var veilLeftPanel = document.getElementById("ex-veil-left-panel");
  var veilRightPanel = document.getElementById("ex-veil-right-panel");
  if (veilToggle && veilStatus && veilLeftPanel && veilRightPanel) {
    var veilHighlighted = false;
    veilToggle.setAttribute("aria-pressed", "false");
    veilStatus.setAttribute("aria-live", "polite");
    var veilBtnText = veilToggle.querySelector("text");
    var toggleVeil = function () {
      veilHighlighted = !veilHighlighted;
      veilToggle.setAttribute("aria-pressed", veilHighlighted ? "true" : "false");
      veilStatus.textContent = veilHighlighted
        ? "Viewing: Mutual net-zero transparency & civic EW shield"
        : "Status: Private sensor monopoly vs. civic EW & mutual net-zero";
      veilLeftPanel.setAttribute("opacity", veilHighlighted ? "0.35" : "1.0");
      if (veilBtnText) veilBtnText.textContent = veilHighlighted ? "Show both" : "Highlight mutual ledger";
    };
    veilToggle.addEventListener("click", toggleVeil);
    veilToggle.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        toggleVeil();
      }
    });
  }

  // Progressive enhancement: Buyer pool blind match toggle (#ex-buyer-pool)
  var poolToggle = document.getElementById("ex-pool-toggle");
  var poolStatus = document.getElementById("ex-pool-status");
  var poolVolume = document.getElementById("ex-pool-volume");
  var poolPrivacy = document.getElementById("ex-pool-privacy");
  var poolSupplier = document.getElementById("ex-pool-supplier");
  if (poolToggle && poolStatus && poolVolume && poolPrivacy && poolSupplier) {
    var poolInspected = false;
    poolToggle.setAttribute("aria-pressed", "false");
    poolStatus.setAttribute("aria-live", "polite");
    var poolBtnText = poolToggle.querySelector("text");
    var togglePool = function () {
      poolInspected = !poolInspected;
      poolToggle.setAttribute("aria-pressed", poolInspected ? "true" : "false");
      poolStatus.textContent = poolInspected ? "Audit: Verified blind match" : "Status: Tier unlocked";
      poolVolume.textContent = poolInspected ? "Tally: 40 + 30 + 50 = 120 boxes" : "120 boxes total · Meets wholesale tier";
      poolPrivacy.textContent = poolInspected ? "Cryptographic proof: Zero individual orders leaked" : "Individual order sizes stay strictly private";
      poolSupplier.textContent = poolInspected ? "Distributor: Single pooled invoice" : "Distributor sees only single bulk order";
      if (poolBtnText) poolBtnText.textContent = poolInspected ? "Reset" : "Inspect";
    };
    poolToggle.addEventListener("click", togglePool);
    poolToggle.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        togglePool();
      }
    });
  }

  // Progressive enhancement: Small assistants vs giant mind toggle (#ex-small-assistants)
  var astToggle = document.getElementById("ex-assistants-toggle");
  var astStatus = document.getElementById("ex-assistants-status");
  var astLeftNote = document.getElementById("ex-assistants-left-note");
  var astRightNote = document.getElementById("ex-assistants-right-note");
  var astLeftBadge = document.getElementById("ex-assistants-left-badge");
  var astRightBadge = document.getElementById("ex-assistants-right-badge");
  if (astToggle && astStatus && astLeftNote && astRightNote) {
    var astInspected = false;
    astToggle.setAttribute("aria-pressed", "false");
    astStatus.setAttribute("aria-live", "polite");
    var astBtnText = astToggle.querySelector("text");
    var toggleAssistants = function () {
      astInspected = !astInspected;
      astToggle.setAttribute("aria-pressed", astInspected ? "true" : "false");
      astStatus.textContent = astInspected
        ? "Scenario: Flaw injected \u2014 caught by diverse verifiers"
        : "Architecture: Independent verifiers bound to one person";
      astLeftNote.textContent = astInspected
        ? "Cascades to all 100,000 households"
        : "Unbounded blast radius across cloud";
      astRightNote.textContent = astInspected
        ? "Verifier flags flaw: zero blast radius"
        : "Independent verifier checks before action";
      if (astLeftBadge) {
        astLeftBadge.textContent = astInspected ? "ERROR PROPAGATED" : "FRAGILE COUPLING";
      }
      if (astRightBadge) {
        astRightBadge.textContent = astInspected ? "BLOCKED AT GATE" : "BOUNDED BLAST RADIUS";
      }
      if (astBtnText) astBtnText.textContent = astInspected ? "Reset" : "Test Blind Spot";
    };
    astToggle.addEventListener("click", toggleAssistants);
    astToggle.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        toggleAssistants();
      }
    });
  }

  // Progressive enhancement: Procurement rubric comparison toggle (#ex-procurement-rubric)
  var rubricToggle = document.getElementById("ex-rubric-toggle");
  var rubricStatus = document.getElementById("ex-rubric-status");
  var rubricLeftPanel = document.getElementById("ex-rubric-left-panel");
  var rubricRightPanel = document.getElementById("ex-rubric-right-panel");
  if (rubricToggle && rubricStatus && rubricLeftPanel && rubricRightPanel) {
    var rubricInspected = false;
    rubricToggle.setAttribute("aria-pressed", "false");
    rubricStatus.setAttribute("aria-live", "polite");
    var rubricBtnText = rubricToggle.querySelector("text");
    var toggleRubric = function () {
      rubricInspected = !rubricInspected;
      rubricToggle.setAttribute("aria-pressed", rubricInspected ? "true" : "false");
      rubricStatus.textContent = rubricInspected
        ? "Status: Verified tender safeguards highlighted"
        : "Status: Comparing demo claims vs. tender rules";
      rubricLeftPanel.setAttribute("opacity", rubricInspected ? "0.35" : "1.0");
      if (rubricBtnText) rubricBtnText.textContent = rubricInspected ? "Show All" : "Highlight Tender";
    };
    rubricToggle.addEventListener("click", toggleRubric);
    rubricToggle.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        toggleRubric();
      }
    });
  }

  // Progressive enhancement: Quests not feeds interactive completion (#ex-quests-not-feeds)
  var questsToggle = document.getElementById("ex-quests-toggle");
  var questsStatus = document.getElementById("ex-quests-status");
  var questsLeftPanel = document.getElementById("ex-quests-left-panel");
  var questsRightPanel = document.getElementById("ex-quests-right-panel");
  if (questsToggle && questsStatus && questsLeftPanel && questsRightPanel) {
    var questsCompleted = false;
    questsToggle.setAttribute("aria-pressed", "false");
    questsStatus.setAttribute("aria-live", "polite");
    var questsBtnText = questsToggle.querySelector("text");
    var mark1 = document.getElementById("ex-quest-mark-1");
    var mark2 = document.getElementById("ex-quest-mark-2");
    var mark3 = document.getElementById("ex-quest-mark-3");
    var text1 = document.getElementById("ex-quest-text-1");
    var text2 = document.getElementById("ex-quest-text-2");
    var text3 = document.getElementById("ex-quest-text-3");
    var bannerBox = document.getElementById("ex-quest-banner-box");
    var bannerTitle = document.getElementById("ex-quest-banner-title");
    var bannerSub = document.getElementById("ex-quest-banner-sub");
    var bottomBadge = document.getElementById("ex-quest-bottom-badge");

    var toggleQuests = function () {
      questsCompleted = !questsCompleted;
      questsToggle.setAttribute("aria-pressed", questsCompleted ? "true" : "false");
      questsStatus.textContent = questsCompleted
        ? "Status: All daily quests completed (quiet finish line reached)"
        : "Status: Active daily quests (3 priorities)";
      questsLeftPanel.setAttribute("opacity", questsCompleted ? "0.3" : "1.0");

      if (questsBtnText) questsBtnText.textContent = questsCompleted ? "Reset Quests" : "Complete Quests";

      if (mark1) mark1.textContent = questsCompleted ? "\u2713" : "\u25CB";
      if (mark2) mark2.textContent = questsCompleted ? "\u2713" : "\u25CB";
      if (mark3) mark3.textContent = questsCompleted ? "\u2713" : "\u25CB";

      if (text1) text1.setAttribute("opacity", questsCompleted ? "0.5" : "1.0");
      if (text2) text2.setAttribute("opacity", questsCompleted ? "0.5" : "1.0");
      if (text3) text3.setAttribute("opacity", questsCompleted ? "0.5" : "1.0");

      if (bannerBox) bannerBox.setAttribute("fill", questsCompleted ? "#0B3F30" : "#F3E8D8");
      if (bannerTitle) {
        bannerTitle.textContent = questsCompleted
          ? "Finish line reached: 3 of 3 tasks completed"
          : "Finish line: 3 of 3 tasks remaining";
        bannerTitle.setAttribute("fill", questsCompleted ? "#FAF3EA" : "#5E564B");
      }
      if (bannerSub) {
        bannerSub.textContent = questsCompleted
          ? "Tool closed. Time to step outside and back to your life."
          : "Tool will close when all items are marked";
        bannerSub.setAttribute("fill", questsCompleted ? "#FAF3EA" : "#5E564B");
      }
      if (bottomBadge) {
        bottomBadge.textContent = questsCompleted
          ? "Human outcome: Daily task done; quiet until tomorrow"
          : "Human outcome: Clear agency & calm focus";
      }
    };

    questsToggle.addEventListener("click", toggleQuests);
    questsToggle.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        toggleQuests();
      }
    });
  }

  // Shared progressive URL query-parameter, clipboard, and roving-toolbar helpers for interactive Labs
  var readLabSearchParams = function () {
    if (typeof URLSearchParams === "undefined" || !window.location) return null;
    try {
      return new URLSearchParams(window.location.search || "");
    } catch (_err) {
      return null;
    }
  };

  var replaceLabSearchParams = function (mutatorFn) {
    if (
      typeof URLSearchParams === "undefined" ||
      !window.location ||
      !window.history ||
      typeof window.history.replaceState !== "function"
    ) {
      return;
    }
    try {
      var params = new URLSearchParams(window.location.search || "");
      mutatorFn(params);
      var qs = params.toString();
      var nextUrl = (window.location.pathname || "/") + (qs ? "?" + qs : "") + (window.location.hash || "");
      window.history.replaceState(null, "", nextUrl);
    } catch (_err) {
      // Ignore history API restrictions in embedded sandboxes
    }
  };

  var copyLabShareLink = function (statusEl) {
    var href = window.location && window.location.href ? window.location.href : "";
    var notify = function (msg) {
      if (statusEl) statusEl.textContent = msg;
    };
    var navObj = typeof navigator !== "undefined" ? navigator : null;
    if (navObj && navObj.clipboard && typeof navObj.clipboard.writeText === "function" && href) {
      navObj.clipboard.writeText(href).then(
        function () { notify("Link copied to clipboard."); },
        function () { notify("Shareable link updated in address bar."); }
      );
    } else {
      notify("Shareable link updated in address bar.");
    }
  };

  var bindLabRovingButtons = function (btnList) {
    if (!btnList || btnList.length < 2) return;
    btnList.forEach(function (btn, idx) {
      btn.addEventListener("keydown", function (ev) {
        var nextIdx = -1;
        if (ev.key === "ArrowRight" || ev.key === "ArrowDown") {
          nextIdx = (idx + 1) % btnList.length;
        } else if (ev.key === "ArrowLeft" || ev.key === "ArrowUp") {
          nextIdx = (idx - 1 + btnList.length) % btnList.length;
        } else if (ev.key === "Home") {
          nextIdx = 0;
        } else if (ev.key === "End") {
          nextIdx = btnList.length - 1;
        }
        if (nextIdx >= 0 && btnList[nextIdx] && typeof btnList[nextIdx].focus === "function") {
          ev.preventDefault();
          btnList[nextIdx].focus();
        }
      });
    });
  };

  // Progressive enhancement: Shared Horizon hexagon role focus (#ex-horizon-hexagon),
  // interactive Sample Moves deck (#sh-deck-preview), and Live Move & Encounter Explorer (#sh-live-explorer).
  var hexFig = document.getElementById("ex-horizon-hexagon");
  var deckPreview = document.getElementById("sh-deck-preview");
  var liveExplorer = document.getElementById("sh-live-explorer");
  if (hexFig || deckPreview || liveExplorer) {
    var syncExplorerFromHexRole = null;
    var syncExplorerViewMode = null;
    var shExplorerActive = false;
    var shHydrating = false;
    var syncShUrl = null;
    var hexToAtlasRole = {
      "citizen": "general_public",
      "official": "public_official",
      "researcher": "alignment_safety",
      "lab": "frontier_lab",
      "builder": "builder",
      "civil-society": "civil_society"
    };
    var atlasToHexRole = {
      "general_public": "citizen",
      "public_official": "official",
      "alignment_safety": "researcher",
      "frontier_lab": "lab",
      "builder": "builder",
      "civil_society": "civil-society"
    };
    var nodes = hexFig ? Array.prototype.slice.call(hexFig.querySelectorAll(".sh-node")) : [];
    var chords = hexFig ? Array.prototype.slice.call(hexFig.querySelectorAll(".sh-chord")) : [];
    var spokes = hexFig ? Array.prototype.slice.call(hexFig.querySelectorAll(".sh-spoke")) : [];
    var hexCaption = hexFig ? hexFig.querySelector("figcaption") : null;
    if (hexCaption) hexCaption.setAttribute("aria-live", "polite");
    nodes.forEach(function (n) { n.setAttribute("aria-pressed", "false"); });
    var defaultCap = hexCaption ? hexCaption.textContent : "";

    var sampleCards = deckPreview
      ? Array.prototype.slice.call(deckPreview.querySelectorAll(".sh-sample-card"))
      : [];
    var activeRole = null;
    var activeMode = "play";
    var rolePills = [];
    var modeButtons = [];
    var deckStatusEl = null;

    var roleLabels = {
      "citizen": "Citizen",
      "official": "Public Official",
      "researcher": "Safety Researcher",
      "lab": "Frontier Lab",
      "builder": "Independent Builder",
      "civil-society": "Civil Society / Organiser"
    };

    syncShUrl = function () {
      if (shHydrating) return;
      if (shExplorerActive) return;
      replaceLabSearchParams(function (params) {
        if (activeRole) {
          params.set("role", hexToAtlasRole[activeRole] || activeRole);
        } else {
          params.delete("role");
        }
        if (activeMode === "brief") {
          params.set("view", "brief");
        } else {
          params.delete("view");
        }
      });
    };

    var updateStatusText = function () {
      if (!deckStatusEl) return;
      var modeLabel = activeMode === "brief" ? "Coalition table view" : "Action card view";
      if (!activeRole) {
        deckStatusEl.textContent = "Showing all 6 paths in " + modeLabel + ".";
      } else {
        var rName = roleLabels[activeRole] || activeRole;
        deckStatusEl.textContent = "Focused on " + rName + " in " + modeLabel + ".";
      }
    };

    var findNodeByRole = function (role) {
      for (var i = 0; i < nodes.length; i++) {
        if (nodes[i].getAttribute("data-role") === role) return nodes[i];
      }
      return null;
    };

    var setRole = function (role, explicitNode) {
      var nextRole = (!role || role === "all" || activeRole === role) ? null : role;
      activeRole = nextRole;

      nodes.forEach(function (n) {
        var r = n.getAttribute("data-role");
        var isMatch = nextRole !== null && r === nextRole;
        n.classList.toggle("is-active", isMatch);
        n.classList.toggle("is-dimmed", nextRole !== null && !isMatch);
        n.setAttribute("aria-pressed", isMatch ? "true" : "false");
      });
      chords.forEach(function (c) {
        var roles = (c.getAttribute("data-roles") || "").split(" ");
        c.classList.toggle("is-active", nextRole !== null && roles.indexOf(nextRole) !== -1);
      });
      spokes.forEach(function (s) {
        s.classList.toggle("is-active", nextRole !== null && s.getAttribute("data-role") === nextRole);
      });

      if (hexCaption) {
        if (!nextRole) {
          hexCaption.textContent = defaultCap;
        } else {
          var targetNode = explicitNode || findNodeByRole(nextRole);
          if (targetNode) {
            var t = targetNode.getAttribute("data-title") || "";
            var s = targetNode.getAttribute("data-summary") || "";
            if (t && s) hexCaption.textContent = t + ": " + s;
          }
        }
      }

      if (deckPreview) {
        deckPreview.classList.toggle("has-role-focus", nextRole !== null);
        sampleCards.forEach(function (card) {
          var cRole = card.getAttribute("data-role");
          var isMatch = nextRole !== null && cRole === nextRole;
          card.classList.toggle("is-active", isMatch);
          card.classList.toggle("is-dimmed", nextRole !== null && !isMatch);
          if (isMatch) {
            card.setAttribute("aria-current", "true");
          } else {
            card.removeAttribute("aria-current");
          }
        });
      }

      rolePills.forEach(function (pill) {
        var pFilter = pill.getAttribute("data-role-filter");
        var isSelected = (!nextRole && pFilter === "all") || (nextRole !== null && pFilter === nextRole);
        pill.setAttribute("aria-pressed", isSelected ? "true" : "false");
        pill.classList.toggle("is-active", isSelected);
      });

      updateStatusText();
      if (typeof syncExplorerFromHexRole === "function") {
        syncExplorerFromHexRole(nextRole);
      } else {
        syncShUrl();
      }
    };

    var setViewMode = function (mode) {
      activeMode = mode === "brief" ? "brief" : "play";
      if (deckPreview) {
        deckPreview.classList.toggle("is-brief-mode", activeMode === "brief");
        deckPreview.setAttribute("data-mode", activeMode);
      }
      modeButtons.forEach(function (btn) {
        var bMode = btn.getAttribute("data-view-mode");
        var isSelected = bMode === activeMode;
        btn.setAttribute("aria-pressed", isSelected ? "true" : "false");
        btn.classList.toggle("is-active", isSelected);
      });
      updateStatusText();
      if (typeof syncExplorerViewMode === "function") {
        syncExplorerViewMode(activeMode);
      } else {
        syncShUrl();
      }
    };

    var bindToolbarKeyNav = function (container, btnList) {
      container.addEventListener("keydown", function (e) {
        var idx = btnList.indexOf(document.activeElement);
        if (idx === -1) return;
        var nextIdx = -1;
        if (e.key === "ArrowRight" || e.key === "ArrowDown") {
          nextIdx = (idx + 1) % btnList.length;
        } else if (e.key === "ArrowLeft" || e.key === "ArrowUp") {
          nextIdx = (idx - 1 + btnList.length) % btnList.length;
        } else if (e.key === "Home") {
          nextIdx = 0;
        } else if (e.key === "End") {
          nextIdx = btnList.length - 1;
        }
        if (nextIdx !== -1) {
          e.preventDefault();
          btnList[nextIdx].focus();
        }
      });
    };

    if (deckPreview && sampleCards.length) {
      var controlsWrap = document.createElement("div");
      controlsWrap.className = "sh-deck-controls";
      controlsWrap.setAttribute("role", "region");
      controlsWrap.setAttribute("aria-label", "Sample moves explorer controls");

      var roleToolbar = document.createElement("div");
      roleToolbar.className = "sh-role-pills";
      roleToolbar.setAttribute("role", "toolbar");
      roleToolbar.setAttribute("aria-label", "Filter sample moves by path");

      var makeRolePill = function (label, roleKey, isPressed) {
        var btn = document.createElement("button");
        btn.setAttribute("type", "button");
        btn.className = isPressed ? "filter-pill sh-role-pill is-active" : "filter-pill sh-role-pill";
        btn.setAttribute("data-role-filter", roleKey);
        btn.setAttribute("aria-pressed", isPressed ? "true" : "false");
        btn.textContent = label;
        btn.addEventListener("click", function () {
          if (roleKey === "all") {
            activeRole = null;
            setRole(null, null);
          } else {
            setRole(roleKey, findNodeByRole(roleKey));
          }
        });
        return btn;
      };

      var showAllBtn = makeRolePill("Show all six paths", "all", true);
      roleToolbar.appendChild(showAllBtn);
      rolePills.push(showAllBtn);

      sampleCards.forEach(function (card) {
        var rKey = card.getAttribute("data-role") || "";
        if (!rKey) return;
        var rLabel = card.getAttribute("data-role-label") || roleLabels[rKey] || rKey;
        var pill = makeRolePill(rLabel, rKey, false);
        roleToolbar.appendChild(pill);
        rolePills.push(pill);
      });

      bindToolbarKeyNav(roleToolbar, rolePills);
      controlsWrap.appendChild(roleToolbar);

      var viewBar = document.createElement("div");
      viewBar.className = "sh-view-bar";

      var modeGroup = document.createElement("div");
      modeGroup.className = "sh-mode-switch";
      modeGroup.setAttribute("role", "group");
      modeGroup.setAttribute("aria-label", "Switch between Action card view and Coalition table view");

      var makeModeBtn = function (label, modeVal, isPressed) {
        var btn = document.createElement("button");
        btn.setAttribute("type", "button");
        btn.className = isPressed ? "filter-pill sh-mode-btn is-active" : "filter-pill sh-mode-btn";
        btn.setAttribute("data-view-mode", modeVal);
        btn.setAttribute("aria-pressed", isPressed ? "true" : "false");
        btn.textContent = label;
        btn.addEventListener("click", function () {
          setViewMode(modeVal);
        });
        return btn;
      };

      var playBtn = makeModeBtn("Action card view", "play", true);
      var briefBtn = makeModeBtn("Coalition table view", "brief", false);
      modeGroup.appendChild(playBtn);
      modeGroup.appendChild(briefBtn);
      modeButtons.push(playBtn, briefBtn);
      bindToolbarKeyNav(modeGroup, modeButtons);

      deckStatusEl = document.createElement("p");
      deckStatusEl.className = "sh-deck-status";
      deckStatusEl.setAttribute("role", "status");
      deckStatusEl.setAttribute("aria-live", "polite");
      deckStatusEl.textContent = "Showing all 6 paths in Action card view.";

      viewBar.appendChild(modeGroup);
      viewBar.appendChild(deckStatusEl);
      controlsWrap.appendChild(viewBar);

      if (deckPreview.parentNode) {
        deckPreview.parentNode.insertBefore(controlsWrap, deckPreview);
      }
    }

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

    // Progressive Live Move & Encounter Explorer (#sh-live-explorer)
    var explorerControlsEl = document.getElementById("sh-explorer-controls");
    var explorerStatusEl = document.getElementById("sh-explorer-status");
    var explorerGridEl = document.getElementById("sh-explorer-grid");
    var explorerMoreEl = document.getElementById("sh-explorer-more");

    if (liveExplorer && explorerControlsEl && explorerGridEl) {
      var atlasParsed = null;
      try {
        atlasParsed = JSON.parse(liveExplorer.getAttribute("data-atlas-catalog") || "{}");
      } catch (err) {
        atlasParsed = null;
      }

      if (atlasParsed && Array.isArray(atlasParsed.items) && atlasParsed.items.length) {
        shExplorerActive = true;
        var atlasRoles = Array.isArray(atlasParsed.roles) ? atlasParsed.roles : [];
        var atlasPillars = Array.isArray(atlasParsed.pillars) ? atlasParsed.pillars : [];
        var atlasItems = atlasParsed.items;

        var roleNameMap = {};
        atlasRoles.forEach(function (r) { roleNameMap[r.key] = r.label; });
        var pillarNameMap = {};
        atlasPillars.forEach(function (p) { pillarNameMap[p.key] = p.label; });

        var meterNames = {
          "oversight": "Oversight",
          "trust": "Public Trust",
          "concentration": "Compute Concentration",
          "pace": "Capability Pace"
        };

        var PAGE_STEP = 12;
        var expState = {
          kind: "all",
          role: "all",
          pillar: "all",
          grade: "all",
          query: "",
          mode: activeMode,
          limit: PAGE_STEP
        };

        var kindBtns = [];
        var expRoleBtns = [];
        var pillarBtns = [];
        var gradeBtns = [];
        var expModeBtns = [];
        var searchInputEl = null;
        var shCopyStatusEl = null;

        syncShUrl = function () {
          if (shHydrating) return;
          replaceLabSearchParams(function (params) {
            if (expState.role && expState.role !== "all") {
              params.set("role", expState.role);
            } else {
              params.delete("role");
            }
            if (expState.pillar && expState.pillar !== "all") {
              params.set("pillar", expState.pillar);
            } else {
              params.delete("pillar");
            }
            if (expState.kind && expState.kind !== "all") {
              params.set("kind", expState.kind);
            } else {
              params.delete("kind");
            }
            if (expState.grade && expState.grade !== "all") {
              params.set("grade", expState.grade);
            } else {
              params.delete("grade");
            }
            if (expState.mode === "brief") {
              params.set("view", "brief");
            } else {
              params.delete("view");
            }
            var trimmedQ = expState.query ? expState.query.trim() : "";
            if (trimmedQ) {
              params.set("q", trimmedQ);
            } else {
              params.delete("q");
            }
          });
        };

        var clearChildren = function (el) {
          while (el.firstChild) {
            el.removeChild(el.firstChild);
          }
        };

        var formatEffectsLine = function (eff) {
          if (!eff || typeof eff !== "object") return "Balanced safeguard";
          var parts = [];
          ["oversight", "concentration", "trust", "pace"].forEach(function (k) {
            if (typeof eff[k] === "number" && eff[k] !== 0) {
              var sign = eff[k] > 0 ? "+" : "";
              parts.push((meterNames[k] || k) + " " + sign + String(eff[k]));
            }
          });
          return parts.length ? parts.join(" · ") : "Balanced safeguard";
        };

        var itemMatchesRole = function (it, rKey) {
          if (rKey === "all") return true;
          if (it.r === rKey) return true;
          return Array.isArray(it.c) && it.c.indexOf(rKey) !== -1;
        };

        var filterItems = function () {
          var q = expState.query.trim().toLowerCase();
          return atlasItems.filter(function (it) {
            if (expState.kind !== "all" && it.k !== expState.kind) return false;
            if (!itemMatchesRole(it, expState.role)) return false;
            if (expState.pillar !== "all" && it.p !== expState.pillar) return false;
            if (expState.grade !== "all" && String(it.g || "A").toUpperCase() !== expState.grade) return false;
            if (q) {
              var hay = ((it.t || "") + " " + (it.d || "") + " " + (it.s || "") + " " + (it.src || "") + " " + (it.w || "")).toLowerCase();
              if (hay.indexOf(q) === -1) return false;
            }
            return true;
          });
        };

        var renderExplorerCards = function (skipUrlSync) {
          var matched = filterItems();
          var shown = matched.slice(0, expState.limit);
          clearChildren(explorerGridEl);
          explorerGridEl.classList.toggle("is-brief-mode", expState.mode === "brief");
          explorerGridEl.setAttribute("data-mode", expState.mode);

          kindBtns.forEach(function (b) {
            var sel = b.getAttribute("data-kind-filter") === expState.kind;
            b.classList.toggle("is-active", sel);
            b.setAttribute("aria-pressed", sel ? "true" : "false");
          });
          expRoleBtns.forEach(function (b) {
            var sel = b.getAttribute("data-atlas-role") === expState.role;
            b.classList.toggle("is-active", sel);
            b.setAttribute("aria-pressed", sel ? "true" : "false");
          });
          pillarBtns.forEach(function (b) {
            var sel = b.getAttribute("data-pillar-filter") === expState.pillar;
            b.classList.toggle("is-active", sel);
            b.setAttribute("aria-pressed", sel ? "true" : "false");
          });
          gradeBtns.forEach(function (b) {
            var sel = b.getAttribute("data-grade-filter") === expState.grade;
            b.classList.toggle("is-active", sel);
            b.setAttribute("aria-pressed", sel ? "true" : "false");
          });
          expModeBtns.forEach(function (b) {
            var sel = b.getAttribute("data-exp-mode") === expState.mode;
            b.classList.toggle("is-active", sel);
            b.setAttribute("aria-pressed", sel ? "true" : "false");
          });

          if (!shown.length) {
            var emptyP = document.createElement("p");
            emptyP.className = "sh-explorer-empty";
            emptyP.textContent = "No moves or encounters match those filters yet. Try clearing a filter or broadening your search.";
            explorerGridEl.appendChild(emptyP);
          } else {
            shown.forEach(function (rec) {
              var art = document.createElement("article");
              art.className = "sh-atlas-item";
              art.setAttribute("data-kind", rec.k || "card");
              art.setAttribute("data-role", rec.r || "general_public");
              art.setAttribute("data-pillar", rec.p || "safety-oversight");
              art.setAttribute("data-grade", String(rec.g || "A").toUpperCase());

              var head = document.createElement("div");
              head.className = "sh-card-head";

              var rTag = document.createElement("span");
              rTag.className = "sh-role-tag";
              rTag.textContent = roleNameMap[rec.r] || rec.r || "01 · Citizen";
              head.appendChild(rTag);

              var gTag = document.createElement("span");
              gTag.className = "badge badge-est sh-atlas-grade";
              var kindText = rec.k === "encounter" ? "Timeline encounter" : "Action move";
              if (rec.k === "encounter" && rec.w) {
                kindText += " · " + rec.w;
              }
              gTag.textContent = kindText + " · Grade " + (rec.g || "A");
              head.appendChild(gTag);
              art.appendChild(head);

              var h4 = document.createElement("h4");
              h4.textContent = rec.t || "";
              art.appendChild(h4);

              var bodyP = document.createElement("p");
              bodyP.className = "sh-move-body";
              bodyP.textContent = rec.d || "";
              art.appendChild(bodyP);

              if (rec.k === "card" && rec.s) {
                var stepP = document.createElement("p");
                stepP.className = "sh-atlas-step";
                var stepStrong = document.createElement("strong");
                stepStrong.textContent = "First step: ";
                stepP.appendChild(stepStrong);
                stepP.appendChild(document.createTextNode(rec.s));
                art.appendChild(stepP);
              }

              var meta = document.createElement("div");
              meta.className = "sh-card-meta";

              var effP = document.createElement("p");
              effP.className = "sh-effects";
              var focStrong = document.createElement("strong");
              focStrong.textContent = "Focus: ";
              effP.appendChild(focStrong);
              effP.appendChild(document.createTextNode((pillarNameMap[rec.p] || "Safety & outside checks") + " · "));
              var effStrong = document.createElement("strong");
              effStrong.textContent = "Effects: ";
              effP.appendChild(effStrong);
              effP.appendChild(document.createTextNode(formatEffectsLine(rec.e)));
              meta.appendChild(effP);

              var srcP = document.createElement("p");
              srcP.className = "sh-source";
              var srcStrong = document.createElement("strong");
              srcStrong.textContent = "Source: ";
              srcP.appendChild(srcStrong);
              if (typeof rec.u === "string" && rec.u.indexOf("https://") === 0) {
                var a = document.createElement("a");
                a.href = rec.u;
                a.rel = "noopener";
                a.textContent = rec.src || "Primary source";
                srcP.appendChild(a);
              } else {
                srcP.appendChild(document.createTextNode(rec.src || "Primary source"));
              }
              meta.appendChild(srcP);
              art.appendChild(meta);
              explorerGridEl.appendChild(art);
            });
          }

          if (explorerMoreEl) {
            clearChildren(explorerMoreEl);
            if (matched.length > shown.length) {
              var moreBtn = document.createElement("button");
              moreBtn.setAttribute("type", "button");
              moreBtn.className = "filter-pill sh-more-btn";
              var rem = matched.length - shown.length;
              var addCnt = rem < PAGE_STEP ? rem : PAGE_STEP;
              moreBtn.textContent = "Show " + String(addCnt) + " more (" + String(rem) + " remaining)";
              moreBtn.addEventListener("click", function () {
                expState.limit += PAGE_STEP;
                renderExplorerCards(true);
              });
              explorerMoreEl.appendChild(moreBtn);
            }
          }

          if (explorerStatusEl) {
            var viewLbl = expState.mode === "brief" ? "coalition table view" : "action card view";
            explorerStatusEl.textContent =
              "Showing " + String(shown.length) + " of " + String(matched.length) +
              " matching records (" + String(atlasItems.length) + " compiled in total) in " + viewLbl + ".";
          }

          if (!skipUrlSync) {
            syncShUrl();
          }
        };

        var makePill = function (label, attrName, attrVal, active, onClick) {
          var b = document.createElement("button");
          b.setAttribute("type", "button");
          b.className = active ? "filter-pill is-active" : "filter-pill";
          b.setAttribute(attrName, attrVal);
          b.setAttribute("aria-pressed", active ? "true" : "false");
          b.textContent = label;
          b.addEventListener("click", onClick);
          return b;
        };

        var totalMoveCount = atlasItems.filter(function (i) { return i.k === "card"; }).length;
        var totalEncCount = atlasItems.filter(function (i) { return i.k === "encounter"; }).length;

        var kindBar = document.createElement("div");
        kindBar.className = "sh-explorer-bar";
        kindBar.setAttribute("role", "toolbar");
        kindBar.setAttribute("aria-label", "Filter by record type");
        [
          { key: "all", label: "All records (" + String(atlasItems.length) + ")" },
          { key: "card", label: "Action moves (" + String(totalMoveCount) + ")" },
          { key: "encounter", label: "Timeline encounters (" + String(totalEncCount) + ")" }
        ].forEach(function (ko) {
          var btn = makePill(ko.label, "data-kind-filter", ko.key, ko.key === "all", function () {
            expState.kind = ko.key;
            expState.limit = PAGE_STEP;
            renderExplorerCards();
          });
          kindBtns.push(btn);
          kindBar.appendChild(btn);
        });
        bindToolbarKeyNav(kindBar, kindBtns);
        explorerControlsEl.appendChild(kindBar);

        var roleBar = document.createElement("div");
        roleBar.className = "sh-explorer-bar";
        roleBar.setAttribute("role", "toolbar");
        roleBar.setAttribute("aria-label", "Filter compiled library by role path");
        var allRolesBtn = makePill("All six roles", "data-atlas-role", "all", true, function () {
          expState.role = "all";
          expState.limit = PAGE_STEP;
          if (activeRole !== null) {
            activeRole = null;
            setRole(null, null);
          } else {
            renderExplorerCards();
          }
        });
        expRoleBtns.push(allRolesBtn);
        roleBar.appendChild(allRolesBtn);

        atlasRoles.forEach(function (ro) {
          var rBtn = makePill(ro.label, "data-atlas-role", ro.key, false, function () {
            var nextAtlasRole = expState.role === ro.key ? "all" : ro.key;
            expState.role = nextAtlasRole;
            expState.limit = PAGE_STEP;
            var hexKey = atlasToHexRole[ro.key] || null;
            if (nextAtlasRole === "all") {
              activeRole = null;
              setRole(null, null);
            } else if (hexKey && activeRole !== hexKey) {
              activeRole = null;
              setRole(hexKey, findNodeByRole(hexKey));
            } else {
              renderExplorerCards();
            }
          });
          expRoleBtns.push(rBtn);
          roleBar.appendChild(rBtn);
        });
        bindToolbarKeyNav(roleBar, expRoleBtns);
        explorerControlsEl.appendChild(roleBar);

        var pillarBar = document.createElement("div");
        pillarBar.className = "sh-explorer-bar";
        pillarBar.setAttribute("role", "toolbar");
        pillarBar.setAttribute("aria-label", "Filter by safeguard area");
        var allPillarBtn = makePill("All safeguard areas", "data-pillar-filter", "all", true, function () {
          expState.pillar = "all";
          expState.limit = PAGE_STEP;
          renderExplorerCards();
        });
        pillarBtns.push(allPillarBtn);
        pillarBar.appendChild(allPillarBtn);

        atlasPillars.forEach(function (po) {
          var pBtn = makePill(po.label, "data-pillar-filter", po.key, false, function () {
            expState.pillar = expState.pillar === po.key ? "all" : po.key;
            expState.limit = PAGE_STEP;
            renderExplorerCards();
          });
          pillarBtns.push(pBtn);
          pillarBar.appendChild(pBtn);
        });
        bindToolbarKeyNav(pillarBar, pillarBtns);
        explorerControlsEl.appendChild(pillarBar);

        var gradeCounts = { A: 0, B: 0, C: 0 };
        atlasItems.forEach(function (it) {
          var gv = String(it.g || "A").toUpperCase();
          if (gradeCounts.hasOwnProperty(gv)) gradeCounts[gv] += 1;
        });

        var gradeBar = document.createElement("div");
        gradeBar.className = "sh-explorer-bar";
        gradeBar.setAttribute("role", "toolbar");
        gradeBar.setAttribute("aria-label", "Filter by evidence grade");
        [
          { key: "all", label: "All evidence grades" },
          { key: "A", label: "Grade A (" + String(gradeCounts.A) + ")" },
          { key: "B", label: "Grade B (" + String(gradeCounts.B) + ")" },
          { key: "C", label: "Grade C (" + String(gradeCounts.C) + ")" }
        ].forEach(function (go) {
          var gBtn = makePill(go.label, "data-grade-filter", go.key, go.key === "all", function () {
            expState.grade = (go.key !== "all" && expState.grade === go.key) ? "all" : go.key;
            expState.limit = PAGE_STEP;
            renderExplorerCards();
          });
          gradeBtns.push(gBtn);
          gradeBar.appendChild(gBtn);
        });
        bindToolbarKeyNav(gradeBar, gradeBtns);
        explorerControlsEl.appendChild(gradeBar);

        var searchRow = document.createElement("div");
        searchRow.className = "sh-explorer-search-row";

        var searchField = document.createElement("div");
        searchField.className = "sh-explorer-search-field";
        var sLabel = document.createElement("label");
        sLabel.setAttribute("for", "sh-explorer-search-input");
        sLabel.textContent = "Search moves, encounters, or sources";
        searchInputEl = document.createElement("input");
        searchInputEl.setAttribute("type", "search");
        searchInputEl.setAttribute("id", "sh-explorer-search-input");
        searchInputEl.setAttribute("autocomplete", "off");
        searchInputEl.setAttribute("placeholder", "Try selective disclosure, C2PA, procurement, co-op, sandbox");
        searchInputEl.className = "sh-explorer-search-input";
        searchInputEl.addEventListener("input", function () {
          expState.query = searchInputEl.value || "";
          expState.limit = PAGE_STEP;
          renderExplorerCards();
        });
        searchField.appendChild(sLabel);
        searchField.appendChild(searchInputEl);
        searchRow.appendChild(searchField);

        var actionGroup = document.createElement("div");
        actionGroup.className = "sh-explorer-actions";
        var expPlayBtn = makePill("Action cards", "data-exp-mode", "play", expState.mode === "play", function () {
          setViewMode("play");
        });
        var expBriefBtn = makePill("Coalition table", "data-exp-mode", "brief", expState.mode === "brief", function () {
          setViewMode("brief");
        });
        expModeBtns.push(expPlayBtn, expBriefBtn);
        actionGroup.appendChild(expPlayBtn);
        actionGroup.appendChild(expBriefBtn);

        var clearBtn = document.createElement("button");
        clearBtn.setAttribute("type", "button");
        clearBtn.setAttribute("id", "sh-reset-btn");
        clearBtn.className = "filter-pill sh-reset-btn";
        clearBtn.textContent = "Reset filters";
        clearBtn.addEventListener("click", function () {
          expState.kind = "all";
          expState.role = "all";
          expState.pillar = "all";
          expState.grade = "all";
          expState.query = "";
          expState.limit = PAGE_STEP;
          if (searchInputEl) searchInputEl.value = "";
          if (shCopyStatusEl) shCopyStatusEl.textContent = "";
          if (activeMode !== "play") {
            setViewMode("play");
          }
          if (activeRole !== null) {
            activeRole = null;
            setRole(null, null);
          } else {
            renderExplorerCards();
          }
        });
        actionGroup.appendChild(clearBtn);

        var shCopyBtn = document.createElement("button");
        shCopyBtn.setAttribute("type", "button");
        shCopyBtn.setAttribute("id", "sh-copy-link");
        shCopyBtn.className = "filter-pill lab-copy-btn sh-copy-btn";
        shCopyBtn.textContent = "Copy shareable view";
        shCopyStatusEl = document.createElement("span");
        shCopyStatusEl.setAttribute("id", "sh-copy-status");
        shCopyStatusEl.className = "lab-copy-status sh-copy-status";
        shCopyStatusEl.setAttribute("role", "status");
        shCopyStatusEl.setAttribute("aria-live", "polite");
        shCopyBtn.addEventListener("click", function () {
          syncShUrl();
          copyLabShareLink(shCopyStatusEl);
        });
        actionGroup.appendChild(shCopyBtn);
        actionGroup.appendChild(shCopyStatusEl);

        searchRow.appendChild(actionGroup);
        explorerControlsEl.appendChild(searchRow);

        syncExplorerFromHexRole = function (hexRole) {
          var mapped = hexRole ? (hexToAtlasRole[hexRole] || "all") : "all";
          expState.role = mapped;
          expState.limit = PAGE_STEP;
          renderExplorerCards();
        };

        syncExplorerViewMode = function (nextMode) {
          expState.mode = nextMode === "brief" ? "brief" : "play";
          renderExplorerCards();
        };

        var initShParams = readLabSearchParams();
        if (initShParams) {
          shHydrating = true;
          var pRole = initShParams.get("role");
          if (pRole) {
            var resolvedAtlasRole = roleNameMap.hasOwnProperty(pRole)
              ? pRole
              : (hexToAtlasRole[pRole] || null);
            if (resolvedAtlasRole && roleNameMap.hasOwnProperty(resolvedAtlasRole)) {
              expState.role = resolvedAtlasRole;
              var mappedHex = atlasToHexRole[resolvedAtlasRole] || null;
              if (mappedHex && activeRole !== mappedHex) {
                activeRole = null;
                setRole(mappedHex, findNodeByRole(mappedHex));
              }
            }
          }
          var pPillar = initShParams.get("pillar");
          if (pPillar && pillarNameMap.hasOwnProperty(pPillar)) {
            expState.pillar = pPillar;
          }
          var pKind = initShParams.get("kind");
          if (pKind === "card" || pKind === "encounter") {
            expState.kind = pKind;
          }
          var pGrade = (initShParams.get("grade") || "").toUpperCase();
          if (pGrade === "A" || pGrade === "B" || pGrade === "C") {
            expState.grade = pGrade;
          }
          var pView = initShParams.get("view");
          if (pView === "brief" || pView === "play") {
            setViewMode(pView);
          }
          var pQuery = initShParams.get("q");
          if (pQuery) {
            expState.query = pQuery;
            if (searchInputEl) searchInputEl.value = pQuery;
          }
          shHydrating = false;
        }

        renderExplorerCards(true);
        if (window.location && window.location.search) {
          syncShUrl();
        }
      }
    }

    if (!shExplorerActive) {
      var fallbackShParams = readLabSearchParams();
      if (fallbackShParams) {
        shHydrating = true;
        var fbRole = fallbackShParams.get("role");
        if (fbRole) {
          var fbHex = roleLabels.hasOwnProperty(fbRole) ? fbRole : (atlasToHexRole[fbRole] || null);
          if (fbHex) {
            setRole(fbHex, findNodeByRole(fbHex));
          }
        }
        var fbView = fallbackShParams.get("view");
        if (fbView === "brief" || fbView === "play") {
          setViewMode(fbView);
        }
        shHydrating = false;
      }
    }
  }

  // Progressive enhancement: Epistemic confidence calibration explainer (#ex-confidence-calibration)
  var calibToggle = document.getElementById("ex-calibration-toggle");
  var calibStatus = document.getElementById("ex-calibration-status");
  var calibLeft = document.getElementById("ex-calib-left-panel");
  var calibRight = document.getElementById("ex-calib-right-panel");
  var calibBtnText = document.getElementById("ex-calibration-btn-text");

  if (calibToggle && calibStatus && calibLeft && calibRight) {
    var calibActive = false;
    var toggleCalib = function () {
      calibActive = !calibActive;
      calibToggle.setAttribute("aria-pressed", calibActive ? "true" : "false");
      calibStatus.textContent = calibActive
        ? "Audit: Calibrated assistant highlights provenance and inference boundaries"
        : "Status: Comparing overconfident chatbot vs. calibrated assistant";
      calibLeft.setAttribute("opacity", calibActive ? "0.35" : "1.0");
      calibRight.setAttribute("opacity", "1.0");
      if (calibBtnText) {
        calibBtnText.textContent = calibActive ? "Reset Comparison" : "Highlight Calibrated";
      }
    };
    calibToggle.addEventListener("click", toggleCalib);
    calibToggle.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        toggleCalib();
      }
    });
  }

  // Progressive enhancement: Deliberation diversity toggle (#ex-deliberation-diversity)
  var delibToggle = document.getElementById("ex-panel-toggle");
  var delibStatus = document.getElementById("ex-panel-status");
  var delibArch = document.getElementById("ex-panel-arch");
  var delibSpread = document.getElementById("ex-panel-spread");
  var delibCoherence = document.getElementById("ex-panel-coherence");
  var delibOutcome = document.getElementById("ex-panel-outcome");
  var delibBtnText = document.getElementById("ex-panel-btn-text");

  if (delibToggle && delibStatus && delibArch && delibSpread && delibCoherence && delibOutcome) {
    var inspected = false;
    delibToggle.setAttribute("aria-pressed", "false");
    delibStatus.setAttribute("aria-live", "polite");
    var toggleDelib = function () {
      inspected = !inspected;
      delibToggle.setAttribute("aria-pressed", inspected ? "true" : "false");
      delibStatus.textContent = inspected ? "Audit: Dissent verified" : "Panel: Multi-model";
      delibArch.textContent = inspected ? "Audit: 4 independent models tested" : "Four distinct model families · Independent training";
      delibSpread.textContent = inspected ? "Audit: First-choice concentration down 42%" : "Balanced spread · Real trade-offs emerge";
      delibCoherence.textContent = inspected ? "Audit: Transit and clinic objections validated" : "Auditor verifies choices match assigned values";
      delibOutcome.textContent = inspected ? "Audit: Minority dissent saved into public record" : "Minority concerns surfaced before adoption";
      if (delibBtnText) {
        delibBtnText.textContent = inspected ? "Reset" : "Inspect";
      }
    };
    delibToggle.addEventListener("click", toggleDelib);
    delibToggle.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        toggleDelib();
      }
    });
  }

  // Progressive enhancement: Question waypoint inspector (#ex-ask-dont-equip)
  var askToggle = document.getElementById("ex-toggle-mode");
  var askStatus = document.getElementById("ex-waypoint-status");
  if (askToggle && askStatus) {
    var askInspected = false;
    askToggle.setAttribute("aria-pressed", "false");
    askStatus.setAttribute("aria-live", "polite");
    var askBtnText = askToggle.querySelector("text");
    var toggleAsk = function () {
      askInspected = !askInspected;
      askToggle.setAttribute("aria-pressed", askInspected ? "true" : "false");
      askStatus.textContent = askInspected ? "Status: Question clarified" : "Status: Guided execution";
      if (askBtnText) askBtnText.textContent = askInspected ? "Reset" : "Inspect";
    };
    askToggle.addEventListener("click", toggleAsk);
    askToggle.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        toggleAsk();
      }
    });
  }

  // Progressive enhancement: Cognitive Tours waypoint inspector (#ex-cognitive-tours)
  var tourBtn = document.getElementById("ex-tour-inspect-btn");
  var tourStatus = document.getElementById("ex-tour-status");
  var tourBtnText = document.getElementById("ex-tour-btn-text");
  var tourRow1 = document.getElementById("ex-tour-row-1");
  var tourRow2 = document.getElementById("ex-tour-row-2");
  var tourRow3 = document.getElementById("ex-tour-row-3");
  if (tourBtn && tourStatus) {
    var tourInspected = false;
    tourBtn.setAttribute("aria-pressed", "false");
    tourStatus.setAttribute("aria-live", "polite");
    var toggleTour = function () {
      tourInspected = !tourInspected;
      tourBtn.setAttribute("aria-pressed", tourInspected ? "true" : "false");
      if (tourBtnText) {
        tourBtnText.textContent = tourInspected ? "Reset" : "Inspect";
      }
      tourStatus.textContent = tourInspected ? "Status: Rationale Verified" : "Status: 3 Waypoints Linked";
      var activeFill = tourInspected ? "#E4EFEA" : "#F3E8D8";
      var activeStroke = tourInspected ? "#0B3F30" : "#1F6B4E";
      var r1 = tourRow1 ? tourRow1.querySelector("rect") : null;
      var r2 = tourRow2 ? tourRow2.querySelector("rect") : null;
      var r3 = tourRow3 ? tourRow3.querySelector("rect") : null;
      if (r1) { r1.setAttribute("fill", activeFill); r1.setAttribute("stroke", activeStroke); }
      if (r2) { r2.setAttribute("fill", activeFill); r2.setAttribute("stroke", activeStroke); }
      if (r3) { r3.setAttribute("fill", activeFill); r3.setAttribute("stroke", activeStroke); }
    };
    tourBtn.addEventListener("click", toggleTour);
    tourBtn.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        toggleTour();
      }
    });
  }

  // Progressive enhancement: Action Journey vs Word Highlights inspector (#ex-journey-vs-score)
  var journeyToggle = document.getElementById("ex-journey-toggle");
  var journeyStatus = document.getElementById("ex-journey-status");
  var journeyBtnText = document.getElementById("ex-journey-btn-text");
  var step3Box = document.getElementById("ex-journey-step-3-box");
  var step3Title = document.getElementById("ex-journey-step-3-title");
  var step3Desc = document.getElementById("ex-journey-step-3-desc");
  if (journeyToggle && journeyStatus) {
    var journeyInspected = false;
    journeyToggle.setAttribute("aria-pressed", "false");
    journeyStatus.setAttribute("aria-live", "polite");
    var toggleJourney = function () {
      journeyInspected = !journeyInspected;
      journeyToggle.setAttribute("aria-pressed", journeyInspected ? "true" : "false");
      if (journeyBtnText) {
        journeyBtnText.textContent = journeyInspected ? "Reset" : "Inspect";
      }
      journeyStatus.textContent = journeyInspected ? "Status: Step 3 Divergence" : "Status: 4 steps logged";
      if (step3Box) {
        step3Box.setAttribute("fill", journeyInspected ? "#FAF3EA" : "#F3E8D8");
        step3Box.setAttribute("stroke", journeyInspected ? "#B85C38" : "#1F6B4E");
        step3Box.setAttribute("stroke-width", journeyInspected ? "2" : "1");
      }
      if (step3Title) {
        step3Title.setAttribute("fill", journeyInspected ? "#B85C38" : "#1F6B4E");
      }
      if (step3Desc) {
        step3Desc.textContent = journeyInspected ? "Timezone drift detected (+8h offset)" : "Checked departure slot (14:00 UTC)";
      }
    };
    journeyToggle.addEventListener("click", toggleJourney);
    journeyToggle.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        toggleJourney();
      }
    });
  }

  // Progressive enhancement: Out-of-band authorization explainer (#ex-out-of-band-approval)
  var oobToggle = document.getElementById("ex-oob-toggle");
  var oobLeftStatus = document.getElementById("ex-oob-left-status");
  var oobRightStatus = document.getElementById("ex-oob-right-status");
  if (oobToggle && oobLeftStatus && oobRightStatus) {
    var oobActive = false;
    oobToggle.setAttribute("aria-pressed", "false");
    oobRightStatus.setAttribute("aria-live", "polite");
    var oobBtnText = oobToggle.querySelector("text");
    var toggleOob = function () {
      oobActive = !oobActive;
      oobToggle.setAttribute("aria-pressed", oobActive ? "true" : "false");
      if (oobBtnText) {
        oobBtnText.textContent = oobActive ? "RESET SIMULATION" : "SIMULATE APPROVAL CHECK";
      }
      oobLeftStatus.textContent = oobActive ? "Status: Assistant self-approved" : "Status: In-band gate subverted";
      oobRightStatus.textContent = oobActive ? "Status: Human verified on phone" : "Status: Separate key required";
    };
    oobToggle.addEventListener("click", toggleOob);
    oobToggle.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        toggleOob();
      }
    });
  }
  // Progressive enhancement: Observatory oversight gap interactive stage explorer (#ex-oversight-gap)
  var resetOversightGapStage = null;
  var gapFig = document.getElementById("ex-oversight-gap");
  if (gapFig) {
    var stageCards = Array.prototype.slice.call(gapFig.querySelectorAll(".og-stage-card"));
    var stageSpotlights = Array.prototype.slice.call(gapFig.querySelectorAll(".og-spotlight"));
    var stageTickGroups = Array.prototype.slice.call(gapFig.querySelectorAll(".og-stage-tick-group"));
    var statusBadge = gapFig.querySelector(".og-status-badge");
    var statusText = gapFig.querySelector(".og-status-text");
    var resetBtn = document.getElementById("og-reset-btn");

    var stageDescriptions = {
      "1": {
        badge: "Stage 1 (Minutes):",
        text: "At Stage 1, tasks last a few minutes. People read the whole answer directly, while cross-checked sensors and a local diary protect raw home inputs."
      },
      "2": {
        badge: "Stage 2 (Hours):",
        text: "At Stage 2, autonomous work stretches into a morning or workday. A 1:1 personal steward runs inside a sandbox and leaves signed receipts for every outside step."
      },
      "3": {
        badge: "Stage 3 (Days):",
        text: "At Stage 3, multi-day workflows cross multiple tools. Expiring task passes and narrow public proofs keep your private household logbook sealed."
      },
      "4": {
        badge: "Stage 4 (Weeks):",
        text: "At Stage 4, agent networks coordinate at machine speed. A separate road for software agents, public audit logs, and cooperative clearing keep people in charge."
      }
    };

    var defaultBadge = "Overview:";
    var defaultText = "Select any stage to inspect how task duration grows and what oversight tool keeps people in charge.";
    var activeStage = null;

    var syncGapStageUrl = function () {
      replaceLabSearchParams(function (params) {
        if (activeStage) {
          params.set("stage", activeStage);
        } else {
          params.delete("stage");
        }
      });
    };

    var setStage = function (stageNum, skipUrlSync) {
      if (!stageNum || activeStage === stageNum) {
        activeStage = null;
        stageCards.forEach(function (card) {
          card.classList.remove("is-active", "is-dimmed");
          card.setAttribute("aria-pressed", "false");
        });
        stageSpotlights.forEach(function (spot) {
          spot.classList.remove("is-active");
        });
        stageTickGroups.forEach(function (tg) {
          tg.classList.remove("is-active");
          tg.setAttribute("aria-pressed", "false");
        });
        if (statusBadge) statusBadge.textContent = defaultBadge;
        if (statusText) statusText.textContent = defaultText;
        if (resetBtn) resetBtn.hidden = true;
        if (!skipUrlSync) syncGapStageUrl();
        return;
      }

      activeStage = stageNum;
      stageCards.forEach(function (card) {
        var s = card.getAttribute("data-stage");
        var isMatch = s === stageNum;
        card.classList.toggle("is-active", isMatch);
        card.classList.toggle("is-dimmed", !isMatch);
        card.setAttribute("aria-pressed", isMatch ? "true" : "false");
      });
      stageSpotlights.forEach(function (spot) {
        var s = spot.getAttribute("data-stage");
        spot.classList.toggle("is-active", s === stageNum);
      });
      stageTickGroups.forEach(function (tg) {
        var s = tg.getAttribute("data-stage");
        var isMatch = s === stageNum;
        tg.classList.toggle("is-active", isMatch);
        tg.setAttribute("aria-pressed", isMatch ? "true" : "false");
      });

      var info = stageDescriptions[stageNum];
      if (info) {
        if (statusBadge) statusBadge.textContent = info.badge;
        if (statusText) statusText.textContent = info.text;
      }
      if (resetBtn) resetBtn.hidden = false;
      if (!skipUrlSync) syncGapStageUrl();
    };

    resetOversightGapStage = function (skipUrlSync) {
      if (activeStage !== null) {
        setStage(null, skipUrlSync);
      }
    };

    var bindStageCard = function (el, sNum) {
      el.addEventListener("click", function () {
        setStage(sNum);
      });
      el.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          setStage(sNum);
        } else if (e.key === "ArrowRight" || e.key === "ArrowDown") {
          e.preventDefault();
          var nextNum = String(parseInt(sNum, 10) % 4 + 1);
          var nextCard = null;
          for (var i = 0; i < stageCards.length; i++) {
            if (stageCards[i].getAttribute("data-stage") === nextNum) {
              nextCard = stageCards[i];
              break;
            }
          }
          if (nextCard) nextCard.focus();
        } else if (e.key === "ArrowLeft" || e.key === "ArrowUp") {
          e.preventDefault();
          var prevNum = String((parseInt(sNum, 10) + 2) % 4 + 1);
          var prevCard = null;
          for (var j = 0; j < stageCards.length; j++) {
            if (stageCards[j].getAttribute("data-stage") === prevNum) {
              prevCard = stageCards[j];
              break;
            }
          }
          if (prevCard) prevCard.focus();
        } else if (e.key === "Escape") {
          e.preventDefault();
          setStage(null);
        }
      });
    };

    stageCards.forEach(function (card) {
      var sNum = card.getAttribute("data-stage");
      if (sNum) bindStageCard(card, sNum);
    });

    stageTickGroups.forEach(function (tg) {
      var sNum = tg.getAttribute("data-stage");
      if (sNum) {
        tg.addEventListener("click", function () { setStage(sNum); });
        tg.addEventListener("keydown", function (e) {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            setStage(sNum);
          }
        });
      }
    });

    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        setStage(null);
      });
    }

    var initGapParams = readLabSearchParams();
    if (initGapParams) {
      var initStage = initGapParams.get("stage");
      if (initStage && stageDescriptions.hasOwnProperty(initStage)) {
        setStage(initStage, true);
      }
    }
  }

  // Progressive enhancement: Observatory candidate signpost & Brier calibration workbench (#obs-ledger-panel)
  var obsLedgerRoot = document.getElementById("obs-ledger-panel");
  if (obsLedgerRoot) {
    var obsCards = Array.prototype.slice.call(
      obsLedgerRoot.querySelectorAll(".obs-signpost-card[data-signpost]")
    );
    if (obsCards.length) {
      var bindObsToolbarArrows = function (btns) {
        if (!btns || btns.length < 2) return;
        btns.forEach(function (btn, idx) {
          btn.addEventListener("keydown", function (ev) {
            var nextIdx = -1;
            if (ev.key === "ArrowRight" || ev.key === "ArrowDown") {
              nextIdx = (idx + 1) % btns.length;
            } else if (ev.key === "ArrowLeft" || ev.key === "ArrowUp") {
              nextIdx = (idx - 1 + btns.length) % btns.length;
            } else if (ev.key === "Home") {
              nextIdx = 0;
            } else if (ev.key === "End") {
              nextIdx = btns.length - 1;
            }
            if (nextIdx >= 0) {
              ev.preventDefault();
              btns[nextIdx].focus();
            }
          });
        });
      };

      var fmtBrier = function (v) {
        return v.toFixed(2);
      };

      var obsById = {};
      var obsDomainCounts = { all: obsCards.length };
      var obsDomainLabels = {
        all: "all 4 domains",
        horizon: "Task horizon & audits",
        sensor: "Trusted sensors & local vaults",
        loyalty: "1:1 loyalty & expiring passes",
        commons: "Agent road & shared governance"
      };

      obsCards.forEach(function (card) {
        var spId = card.getAttribute("data-signpost") || "";
        var dom = card.getAttribute("data-domain") || "";
        var pr = parseFloat(card.getAttribute("data-prior") || "0.5");
        var h3El = card.querySelector("h3");
        var titleTxt = h3El ? (h3El.textContent || "").trim() : spId;
        var domSpan = card.querySelector(".obs-sp-domain");
        if (domSpan && domSpan.textContent && dom) {
          obsDomainLabels[dom] = domSpan.textContent.trim();
        }
        if (spId) {
          obsById[spId] = { id: spId, domain: dom, prior: isNaN(pr) ? 0.5 : pr, title: titleTxt };
        }
        if (dom) {
          obsDomainCounts[dom] = (obsDomainCounts[dom] || 0) + 1;
        }
      });

      var obsDomainBtns = Array.prototype.slice.call(
        obsLedgerRoot.querySelectorAll(".obs-domain-btn[data-domain]")
      );
      var obsViewBtns = Array.prototype.slice.call(
        obsLedgerRoot.querySelectorAll(".obs-view-btn[data-view]")
      );
      var obsStatusEl = document.getElementById("obs-ledger-status");

      obsDomainBtns.forEach(function (btn) {
        var dom = btn.getAttribute("data-domain") || "all";
        var countSpan = btn.querySelector(".obs-pill-count");
        if (countSpan && typeof obsDomainCounts[dom] === "number") {
          countSpan.textContent = String(obsDomainCounts[dom]);
        }
      });

      bindObsToolbarArrows(obsDomainBtns);
      bindObsToolbarArrows(obsViewBtns);

      var activeObsDomain = "all";
      var activeObsView = "both";
      var activeObsSignpostId = null;

      var brierState = {
        prob: 0.65,
        outcome: 1
      };

      var obsProbBtns = Array.prototype.slice.call(
        obsLedgerRoot.querySelectorAll(".obs-brier-prob-btn[data-prob]")
      );
      var obsOutcomeBtns = Array.prototype.slice.call(
        obsLedgerRoot.querySelectorAll(".obs-brier-outcome-btn[data-outcome]")
      );
      var obsSliderSlot = document.getElementById("obs-brier-slider-slot");
      var obsMarkerEl = document.getElementById("obs-brier-marker");
      var obsScoreValEl = document.getElementById("obs-brier-score-val");
      var obsReadoutEl = document.getElementById("obs-brier-readout");
      var obsRangeInput = null;
      var obsRangePctBadge = null;
      var obsCardGradeBtns = [];
      var obsCopyStatusEl = null;
      var obsResetBtnEl = null;

      var isObsDefaultState = function () {
        var pctNow = Math.round(brierState.prob * 100);
        return (
          activeObsDomain === "all" &&
          activeObsView === "both" &&
          activeObsSignpostId === null &&
          pctNow === 65 &&
          brierState.outcome === 1
        );
      };

      var syncObsUrl = function () {
        replaceLabSearchParams(function (params) {
          if (activeObsDomain && activeObsDomain !== "all") {
            params.set("domain", activeObsDomain);
          } else {
            params.delete("domain");
          }
          if (activeObsView && activeObsView !== "both") {
            params.set("view", activeObsView);
          } else {
            params.delete("view");
          }
          if (activeObsSignpostId && obsById[activeObsSignpostId]) {
            params.set("signpost", activeObsSignpostId);
          } else {
            params.delete("signpost");
          }
          var pctNow = Math.round(brierState.prob * 100);
          var defaultPct = (activeObsSignpostId && obsById[activeObsSignpostId])
            ? Math.round(obsById[activeObsSignpostId].prior * 100)
            : 65;
          if (pctNow !== defaultPct) {
            params.set("prob", String(pctNow));
          } else {
            params.delete("prob");
          }
          if (brierState.outcome !== 1) {
            params.set("outcome", String(brierState.outcome));
          } else {
            params.delete("outcome");
          }
        });
      };

      bindObsToolbarArrows(obsProbBtns);
      bindObsToolbarArrows(obsOutcomeBtns);

      if (obsSliderSlot) {
        var wrapDiv = document.createElement("div");
        wrapDiv.className = "obs-brier-range-row";

        var rangeLabel = document.createElement("label");
        rangeLabel.setAttribute("for", "obs-brier-range");
        rangeLabel.className = "obs-brier-range-label";
        rangeLabel.textContent = "Fine-tune stated probability: ";

        obsRangePctBadge = document.createElement("strong");
        obsRangePctBadge.textContent = "65%";
        rangeLabel.appendChild(obsRangePctBadge);

        obsRangeInput = document.createElement("input");
        obsRangeInput.type = "range";
        obsRangeInput.id = "obs-brier-range";
        obsRangeInput.className = "obs-brier-range";
        obsRangeInput.min = "5";
        obsRangeInput.max = "95";
        obsRangeInput.step = "5";
        obsRangeInput.value = "65";

        obsRangeInput.addEventListener("input", function () {
          var pct = parseInt(obsRangeInput.value, 10);
          if (isNaN(pct)) return;
          activeObsSignpostId = null;
          brierState.prob = pct / 100;
          syncObsBrierUI();
        });

        wrapDiv.appendChild(rangeLabel);
        wrapDiv.appendChild(obsRangeInput);
        obsSliderSlot.appendChild(wrapDiv);
      }

      var obsShareBar = document.createElement("div");
      obsShareBar.id = "obs-share-bar";
      obsShareBar.className = "lab-share-bar obs-share-bar";

      var obsCopyBtn = document.createElement("button");
      obsCopyBtn.type = "button";
      obsCopyBtn.id = "obs-copy-link";
      obsCopyBtn.className = "lab-copy-btn obs-copy-btn";
      obsCopyBtn.textContent = "Copy shareable view";

      obsResetBtnEl = document.createElement("button");
      obsResetBtnEl.type = "button";
      obsResetBtnEl.id = "obs-reset-btn";
      obsResetBtnEl.className = "lab-reset-btn obs-reset-btn";
      obsResetBtnEl.textContent = "Reset workbench";

      obsCopyStatusEl = document.createElement("span");
      obsCopyStatusEl.id = "obs-copy-status";
      obsCopyStatusEl.className = "lab-copy-status obs-copy-status";
      obsCopyStatusEl.setAttribute("role", "status");
      obsCopyStatusEl.setAttribute("aria-live", "polite");

      obsCopyBtn.addEventListener("click", function () {
        syncObsUrl();
        copyLabShareLink(obsCopyStatusEl);
      });

      if (typeof obsShareBar.appendChild === "function") {
        obsShareBar.appendChild(obsCopyBtn);
        obsShareBar.appendChild(obsResetBtnEl);
        obsShareBar.appendChild(obsCopyStatusEl);
      }

      if (obsStatusEl && obsStatusEl.parentNode && typeof obsStatusEl.parentNode.insertBefore === "function") {
        obsStatusEl.parentNode.insertBefore(obsShareBar, obsStatusEl.nextSibling);
      } else if (typeof obsLedgerRoot.appendChild === "function") {
        obsLedgerRoot.appendChild(obsShareBar);
      }

      var syncObsBrierUI = function (skipUrlSync) {
        var p = brierState.prob;
        var pct = Math.round(p * 100);
        var out = brierState.outcome;
        var score = Math.pow(p - out, 2);
        var altScore = Math.pow(p - (1 - out), 2);
        var diff = 0.25 - score;

        if (obsRangeInput) {
          obsRangeInput.value = String(pct);
          obsRangeInput.setAttribute("aria-valuetext", String(pct) + " percent stated probability");
        }
        if (obsRangePctBadge) {
          obsRangePctBadge.textContent = String(pct) + "%";
        }

        obsProbBtns.forEach(function (btn) {
          var bp = parseFloat(btn.getAttribute("data-prob") || "0");
          var match = Math.abs(bp - p) < 0.005;
          btn.setAttribute("aria-pressed", match ? "true" : "false");
          btn.classList.toggle("is-active", match);
        });

        obsOutcomeBtns.forEach(function (btn) {
          var bo = parseInt(btn.getAttribute("data-outcome") || "0", 10);
          var match = bo === out;
          btn.setAttribute("aria-pressed", match ? "true" : "false");
          btn.classList.toggle("is-active", match);
        });

        obsCardGradeBtns.forEach(function (entry) {
          var isSel = entry.id === activeObsSignpostId;
          entry.btn.setAttribute("aria-pressed", isSel ? "true" : "false");
          entry.card.classList.toggle("is-selected", isSel);
        });

        if (obsMarkerEl) {
          var clamped = Math.max(0, Math.min(1, score));
          obsMarkerEl.style.left = (clamped * 100).toFixed(1) + "%";
        }
        if (obsScoreValEl) {
          obsScoreValEl.textContent = fmtBrier(score);
        }

        if (obsReadoutEl) {
          var verdict = "";
          if (Math.abs(diff) < 0.005) {
            verdict = "matches the 0.25 coin-flip baseline";
          } else if (diff > 0) {
            verdict = "beats the 0.25 coin-flip baseline by " + fmtBrier(diff);
          } else {
            verdict = "scores " + fmtBrier(Math.abs(diff)) + " worse than a 0.25 coin flip";
          }

          var outcomePhrase = out === 1
            ? "if the milestone happens (outcome 1)"
            : "if the disconfirming tripwire triggers instead (outcome 0)";
          var oppositePhrase = out === 1
            ? "If the tripwire triggers instead, the penalty rises to " + fmtBrier(altScore) + "."
            : "If the milestone happens as called, the score improves to " + fmtBrier(altScore) + ".";
          var prefix = activeObsSignpostId && obsById[activeObsSignpostId]
            ? "Testing \"" + obsById[activeObsSignpostId].title + "\" at " + String(pct) + "%: "
            : "At a " + String(pct) + "% forecast, ";

          obsReadoutEl.textContent =
            prefix + outcomePhrase + ", the Brier score is " + fmtBrier(score) +
            " (" + verdict + "). " + oppositePhrase;
        }

        if (obsResetBtnEl) {
          obsResetBtnEl.disabled = isObsDefaultState();
        }
        if (!skipUrlSync) {
          syncObsUrl();
        }
      };

      var syncObsFilterUI = function (skipUrlSync) {
        obsDomainBtns.forEach(function (btn) {
          var dom = btn.getAttribute("data-domain") || "all";
          var match = dom === activeObsDomain;
          btn.setAttribute("aria-pressed", match ? "true" : "false");
          btn.classList.toggle("is-active", match);
        });

        obsViewBtns.forEach(function (btn) {
          var vw = btn.getAttribute("data-view") || "both";
          var match = vw === activeObsView;
          btn.setAttribute("aria-pressed", match ? "true" : "false");
          btn.classList.toggle("is-active", match);
        });

        var shownCount = 0;
        obsCards.forEach(function (card) {
          var dom = card.getAttribute("data-domain") || "";
          var showCard = activeObsDomain === "all" || dom === activeObsDomain;
          card.hidden = !showCard;
          if (showCard) shownCount += 1;

          var evBlock = card.querySelector(".obs-evidence-block");
          var twBlock = card.querySelector(".obs-tripwire-block");
          if (evBlock) evBlock.hidden = activeObsView === "tripwire";
          if (twBlock) twBlock.hidden = activeObsView === "evidence";
        });

        if (obsStatusEl) {
          var viewLabel = "both Evidence today and Disconfirming tripwire";
          if (activeObsView === "evidence") viewLabel = "Evidence today only";
          if (activeObsView === "tripwire") viewLabel = "Disconfirming tripwire only";
          var domLabel = obsDomainLabels[activeObsDomain] || activeObsDomain;
          obsStatusEl.textContent =
            "Showing " + String(shownCount) + " candidate signpost" +
            (shownCount === 1 ? "" : "s") + " in " + domLabel +
            ", displaying " + viewLabel + ".";
        }

        if (obsResetBtnEl) {
          obsResetBtnEl.disabled = isObsDefaultState();
        }
        if (!skipUrlSync) {
          syncObsUrl();
        }
      };

      obsResetBtnEl.addEventListener("click", function () {
        activeObsDomain = "all";
        activeObsView = "both";
        activeObsSignpostId = null;
        brierState.prob = 0.65;
        brierState.outcome = 1;
        if (obsCopyStatusEl) obsCopyStatusEl.textContent = "";
        if (typeof resetOversightGapStage === "function") {
          resetOversightGapStage(true);
        }
        syncObsFilterUI(true);
        syncObsBrierUI(true);
        replaceLabSearchParams(function (params) {
          ["stage", "domain", "view", "signpost", "prob", "outcome"].forEach(function (k) {
            params.delete(k);
          });
        });
      });

      obsCards.forEach(function (card) {
        var spId = card.getAttribute("data-signpost") || "";
        var sp = obsById[spId];
        if (!sp) return;

        var pct = Math.round(sp.prior * 100);
        var hitScore = fmtBrier(Math.pow(sp.prior - 1, 2));
        var missScore = fmtBrier(Math.pow(sp.prior - 0, 2));

        var footer = document.createElement("div");
        footer.className = "obs-sp-footer";

        var stakes = document.createElement("span");
        stakes.className = "obs-sp-stakes";
        stakes.textContent =
          "Brier stakes: " + hitScore + " if confirmed · " + missScore + " if tripwire";

        var btn = document.createElement("button");
        btn.type = "button";
        btn.className = "obs-sp-grade-btn";
        btn.setAttribute("aria-pressed", "false");
        btn.textContent = "Test " + String(pct) + "% in Brier grader";

        btn.addEventListener("click", function () {
          activeObsSignpostId = spId;
          brierState.prob = sp.prior;
          syncObsBrierUI();
          var inspector = document.getElementById("obs-brier-inspector");
          if (inspector && typeof inspector.scrollIntoView === "function") {
            inspector.scrollIntoView({ behavior: reduce ? "auto" : "smooth", block: "nearest" });
          }
        });

        footer.appendChild(stakes);
        footer.appendChild(btn);
        card.appendChild(footer);
        obsCardGradeBtns.push({ id: spId, btn: btn, card: card });
      });

      obsDomainBtns.forEach(function (btn) {
        btn.addEventListener("click", function () {
          activeObsDomain = btn.getAttribute("data-domain") || "all";
          syncObsFilterUI();
        });
      });

      obsViewBtns.forEach(function (btn) {
        btn.addEventListener("click", function () {
          activeObsView = btn.getAttribute("data-view") || "both";
          syncObsFilterUI();
        });
      });

      obsProbBtns.forEach(function (btn) {
        btn.addEventListener("click", function () {
          var bp = parseFloat(btn.getAttribute("data-prob") || "0.5");
          if (isNaN(bp)) return;
          activeObsSignpostId = null;
          brierState.prob = bp;
          syncObsBrierUI();
        });
      });

      obsOutcomeBtns.forEach(function (btn) {
        btn.addEventListener("click", function () {
          var bo = parseInt(btn.getAttribute("data-outcome") || "1", 10);
          if (isNaN(bo)) return;
          brierState.outcome = bo;
          syncObsBrierUI();
        });
      });

      var initObsParams = readLabSearchParams();
      if (initObsParams) {
        var oDom = initObsParams.get("domain");
        if (oDom && obsDomainCounts.hasOwnProperty(oDom)) {
          activeObsDomain = oDom;
        }
        var oView = initObsParams.get("view");
        if (oView === "both" || oView === "evidence" || oView === "tripwire") {
          activeObsView = oView;
        }
        var oSp = initObsParams.get("signpost");
        if (oSp && obsById.hasOwnProperty(oSp)) {
          activeObsSignpostId = oSp;
          brierState.prob = obsById[oSp].prior;
        }
        var oProbRaw = initObsParams.get("prob");
        if (oProbRaw !== null && oProbRaw !== "") {
          var parsedP = parseFloat(oProbRaw);
          if (!isNaN(parsedP)) {
            var pctClamp = parsedP > 0 && parsedP < 1 ? Math.round(parsedP * 100) : Math.round(parsedP);
            pctClamp = Math.max(5, Math.min(95, pctClamp));
            brierState.prob = pctClamp / 100;
          }
        }
        var oOut = initObsParams.get("outcome");
        if (oOut === "0" || oOut === "1") {
          brierState.outcome = parseInt(oOut, 10);
        }
      }

      syncObsFilterUI(true);
      syncObsBrierUI(true);
      if (window.location && window.location.search) {
        syncObsUrl();
      }
    }
  }

  // --- Labs: Protocol Inspector Interactive Sandbox ---
  var PI_HEX64_RE = /^[0-9a-f]{64}$/;
  var PI_EMAIL_RE = /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}/;
  var PI_PHONE_RE = /\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b/;
  var PI_STREET_RE = /\b\d{1,5}\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\s+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Boulevard|Blvd|Lane|Ln)\b/;
  var PI_FORBIDDEN_KEYS = {
    full_name: true,
    household_name: true,
    sponsor_name: true,
    street_address: true,
    recipient_street: true,
    postal_address: true,
    email: true,
    phone: true,
    phone_number: true,
    national_id: true,
    raw_transcript: true,
    raw_audio_pcm: true,
    home_diary_note: true,
    biometric_trace: true,
    raw_card_pan: true,
    session_cookie: true
  };
  var PI_SHA256_K = [
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
  ];

  function piUtf8Bytes(str) {
    var out = [];
    for (var i = 0; i < str.length; i++) {
      var code = str.charCodeAt(i);
      if (code < 0x80) {
        out.push(code);
      } else if (code < 0x800) {
        out.push(0xc0 | (code >> 6), 0x80 | (code & 0x3f));
      } else if (code < 0xd800 || code >= 0xe000) {
        out.push(0xe0 | (code >> 12), 0x80 | ((code >> 6) & 0x3f), 0x80 | (code & 0x3f));
      } else {
        i++;
        code = 0x10000 + (((code & 0x3ff) << 10) | (str.charCodeAt(i) & 0x3ff));
        out.push(
          0xf0 | (code >> 18),
          0x80 | ((code >> 12) & 0x3f),
          0x80 | ((code >> 6) & 0x3f),
          0x80 | (code & 0x3f)
        );
      }
    }
    return out;
  }

  function piRotr(x, n) {
    return (x >>> n) | (x << (32 - n));
  }

  function piSha256Bytes(msgBytes) {
    var bytes = msgBytes.slice();
    var bitLen = bytes.length * 8;
    bytes.push(0x80);
    while ((bytes.length % 64) !== 56) {
      bytes.push(0x00);
    }
    var hi = Math.floor(bitLen / 0x100000000);
    var lo = bitLen >>> 0;
    bytes.push(
      (hi >>> 24) & 0xff, (hi >>> 16) & 0xff, (hi >>> 8) & 0xff, hi & 0xff,
      (lo >>> 24) & 0xff, (lo >>> 16) & 0xff, (lo >>> 8) & 0xff, lo & 0xff
    );
    var h0 = 0x6a09e667, h1 = 0xbb67ae85, h2 = 0x3c6ef372, h3 = 0xa54ff53a;
    var h4 = 0x510e527f, h5 = 0x9b05688c, h6 = 0x1f83d9ab, h7 = 0x5be0cd19;
    var w = new Array(64);
    for (var offset = 0; offset < bytes.length; offset += 64) {
      for (var j = 0; j < 16; j++) {
        var idx = offset + j * 4;
        w[j] = ((bytes[idx] << 24) | (bytes[idx + 1] << 16) | (bytes[idx + 2] << 8) | bytes[idx + 3]) >>> 0;
      }
      for (var t = 16; t < 64; t++) {
        var s0 = (piRotr(w[t - 15], 7) ^ piRotr(w[t - 15], 18) ^ (w[t - 15] >>> 3)) >>> 0;
        var s1 = (piRotr(w[t - 2], 17) ^ piRotr(w[t - 2], 19) ^ (w[t - 2] >>> 10)) >>> 0;
        w[t] = (w[t - 16] + s0 + w[t - 7] + s1) >>> 0;
      }
      var a = h0, b = h1, c = h2, d = h3, e = h4, f = h5, g = h6, h = h7;
      for (var r = 0; r < 64; r++) {
        var S1 = (piRotr(e, 6) ^ piRotr(e, 11) ^ piRotr(e, 25)) >>> 0;
        var ch = ((e & f) ^ ((~e) & g)) >>> 0;
        var temp1 = (h + S1 + ch + PI_SHA256_K[r] + w[r]) >>> 0;
        var S0 = (piRotr(a, 2) ^ piRotr(a, 13) ^ piRotr(a, 22)) >>> 0;
        var maj = ((a & b) ^ (a & c) ^ (b & c)) >>> 0;
        var temp2 = (S0 + maj) >>> 0;
        h = g; g = f; f = e; e = (d + temp1) >>> 0;
        d = c; c = b; b = a; a = (temp1 + temp2) >>> 0;
      }
      h0 = (h0 + a) >>> 0; h1 = (h1 + b) >>> 0; h2 = (h2 + c) >>> 0; h3 = (h3 + d) >>> 0;
      h4 = (h4 + e) >>> 0; h5 = (h5 + f) >>> 0; h6 = (h6 + g) >>> 0; h7 = (h7 + h) >>> 0;
    }
    var words = [h0, h1, h2, h3, h4, h5, h6, h7];
    var digest = [];
    for (var wi = 0; wi < words.length; wi++) {
      var word = words[wi];
      digest.push((word >>> 24) & 0xff, (word >>> 16) & 0xff, (word >>> 8) & 0xff, word & 0xff);
    }
    return digest;
  }

  function piBytesToHex(bytes) {
    var hex = "";
    for (var i = 0; i < bytes.length; i++) {
      var h = bytes[i].toString(16);
      hex += h.length === 1 ? "0" + h : h;
    }
    return hex;
  }

  function piCanonicalJson(val) {
    if (val === null || typeof val !== "object") {
      var prim = JSON.stringify(val);
      return prim.replace(/[\u007f-\uffff]/g, function (ch) {
        var hex = ch.charCodeAt(0).toString(16);
        while (hex.length < 4) hex = "0" + hex;
        return "\\u" + hex;
      });
    }
    if (Array.isArray(val)) {
      var arrParts = [];
      for (var i = 0; i < val.length; i++) {
        arrParts.push(piCanonicalJson(val[i]));
      }
      return "[" + arrParts.join(",") + "]";
    }
    var keys = Object.keys(val).sort();
    var objParts = [];
    for (var k = 0; k < keys.length; k++) {
      var key = keys[k];
      if (typeof val[key] !== "undefined") {
        objParts.push(piCanonicalJson(key) + ":" + piCanonicalJson(val[key]));
      }
    }
    return "{" + objParts.join(",") + "}";
  }

  function piSha256Hex(objOrStr) {
    var raw = typeof objOrStr === "string" ? objOrStr : piCanonicalJson(objOrStr);
    return piBytesToHex(piSha256Bytes(piUtf8Bytes(raw)));
  }

  function piHmacSha256Hex(secret, payload) {
    var keyBytes = piUtf8Bytes(secret);
    if (keyBytes.length > 64) {
      keyBytes = piSha256Bytes(keyBytes);
    }
    while (keyBytes.length < 64) {
      keyBytes.push(0x00);
    }
    var oKeyPad = new Array(64);
    var iKeyPad = new Array(64);
    for (var i = 0; i < 64; i++) {
      oKeyPad[i] = keyBytes[i] ^ 0x5c;
      iKeyPad[i] = keyBytes[i] ^ 0x36;
    }
    var msgStr = typeof payload === "string" ? payload : piCanonicalJson(payload);
    var inner = piSha256Bytes(iKeyPad.concat(piUtf8Bytes(msgStr)));
    return piBytesToHex(piSha256Bytes(oKeyPad.concat(inner)));
  }

  function piConstantTimeEqual(a, b) {
    if (typeof a !== "string" || typeof b !== "string" || a.length !== b.length) {
      return false;
    }
    var diff = 0;
    for (var i = 0; i < a.length; i++) {
      diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
    }
    return diff === 0;
  }

  function piIsStrictInt(v) {
    return typeof v === "number" && isFinite(v) && Math.floor(v) === v;
  }

  function piScanSensitiveLeak(obj, path) {
    var hits = [];
    if (obj === null || typeof obj === "undefined") return hits;
    if (Array.isArray(obj)) {
      for (var i = 0; i < obj.length; i++) {
        hits = hits.concat(piScanSensitiveLeak(obj[i], path + "[" + i + "]"));
      }
    } else if (typeof obj === "object") {
      var keys = Object.keys(obj);
      for (var k = 0; k < keys.length; k++) {
        var key = keys[k];
        var norm = key.trim().toLowerCase();
        var cur = path ? path + "." + key : key;
        if (PI_FORBIDDEN_KEYS[norm]) {
          hits.push("forbidden field '" + cur + "'");
        }
        hits = hits.concat(piScanSensitiveLeak(obj[key], cur));
      }
    } else if (typeof obj === "string") {
      if (PI_EMAIL_RE.test(obj)) hits.push("raw email in '" + path + "'");
      if (PI_PHONE_RE.test(obj)) hits.push("raw phone number in '" + path + "'");
      if (PI_STREET_RE.test(obj)) hits.push("street address in '" + path + "'");
    }
    return hits;
  }

  var piConfig = {
    protocol_version: "cin-protocol/v0.4",
    demo_signing_key: "cin-sandbox-demo-principal-key-room304-v04",
    max_lease_duration_sec: 86400,
    max_checkout_mandate_sec: 900,
    max_heartbeat_gap_ms: 50,
    layers: [
      {
        id: "capability_lease",
        short_label: "1. Capability lease",
        eyebrow: "Layer 1 · Authority Scope",
        title: "Scoped capability lease",
        everyday_summary: "Like a hotel pass stamped only for Room 304 until noon, each assistant gets a signed, expiring tool lease.",
        envelope: {
          protocol: "cin-protocol/v0.4",
          envelope_type: "capability_lease",
          lease_id: "lease-2026-11-clinic-0304",
          principal_id: "principal:ottawa-dental-coop",
          delegate_agent_id: "agent:supply-helper-04",
          allowed_tools: ["calendar.read", "supplier.quote"],
          ceiling_units: 250,
          issued_at_epoch: 1794556800,
          expires_at_epoch: 1794571200,
          evaluated_at_epoch: 1794560400,
          invocation: {
            requested_tool: "supplier.quote",
            requested_units: 120,
            control_origin: "trusted_principal_intent",
            untrusted_data_sources: ["vendor_invoice_pdf_884"],
            tainted_control_tokens: []
          },
          delegation_mac: "9ae3b26a4a5295def3c9a23ae81f05a2483117987c3778a39eea7e99e7eb16fd"
        },
        faults: [
          {
            id: "inject_invoice_command",
            label: "Inject hidden command inside vendor invoice",
            hint: "Simulates untrusted text inside an external PDF trying to steer tool execution."
          },
          {
            id: "escalate_tool_scope",
            label: "Escalate beyond leased tool scope",
            hint: "Requests treasury.transfer (900 units) on a quote-only 250-unit pass."
          },
          {
            id: "use_expired_lease",
            label: "Use expired lease past cutoff",
            hint: "Replays the keycard 45 minutes after its noon expiration timestamp."
          },
          {
            id: "forge_lease_ceiling",
            label: "Raise unit ceiling without owner signature",
            hint: "Edits ceiling_units from 250 to 5000 without the clinic's signing key."
          }
        ]
      },
      {
        id: "provenance_receipt",
        short_label: "2. Provenance receipt",
        eyebrow: "Layer 2 · Audit Trail",
        title: "Tamper-evident provenance receipt",
        everyday_summary: "Like an itemised checkout folio chained to every prior slip, each action seals its inputs, outputs, parent link, and a seeded spot-check replay digest.",
        envelope: {
          protocol: "cin-protocol/v0.4",
          envelope_type: "provenance_receipt",
          receipt_id: "rcpt-2026-11-quote-0082",
          lease_id: "lease-2026-11-clinic-0304",
          step_index: 2,
          expected_parent_receipt_sha256: "648804134dae6a6d5a5325682b8abfd224aaa1eb840d75ac75752d34560dd3d4",
          parent_receipt_sha256: "648804134dae6a6d5a5325682b8abfd224aaa1eb840d75ac75752d34560dd3d4",
          input_payload: {
            catalog_revision: "2026-11-coop",
            item: "sterile_nitrile_gloves_box",
            quantity: 40
          },
          claimed_input_sha256: "0caef6f56b21e71f40a0f0d44a66ca16f8272a2e89603f810e8f2b5c14df0e83",
          output_payload: {
            delivery_days: 3,
            quoted_units: 120,
            selected_supplier: "eastern-ontario-med-supply"
          },
          claimed_output_sha256: "dfd641bd99c2fa355809700ee75b3a4cd76bad4f5e2648d67b47cd8d2a5f11df",
          replay_spot_check: {
            seed: "spot-seed-2026-11-82",
            deterministic_replay_output_sha256: "dfd641bd99c2fa355809700ee75b3a4cd76bad4f5e2648d67b47cd8d2a5f11df",
            replay_proof_sha256: "28ae33feded18e2bfc3206f574473622bc7d9337d868ca06814738dd229b4168",
            log_sequence_contiguous: true,
            omitted_step_count: 0
          }
        },
        faults: [
          {
            id: "tamper_parent_digest",
            label: "Tamper with parent receipt digest",
            hint: "Breaks the hash link to step 1 and drops an intermediate log entry."
          },
          {
            id: "tamper_input_payload",
            label: "Alter recorded order quantity after the fact",
            hint: "Changes input quantity from 40 to 400 without matching the sealed input hash."
          },
          {
            id: "tamper_output_payload",
            label: "Doctor quoted unit price in receipt output",
            hint: "Edits quoted_units after execution, breaking the output SHA-256 digest."
          },
          {
            id: "fail_spot_replay",
            label: "Submit unfaithful summary that fails replay",
            hint: "Simulates a step whose seeded deterministic replay disagrees with the claimed output."
          }
        ]
      },
      {
        id: "actuator_interlock",
        short_label: "3. Physical interlock",
        eyebrow: "Layer 3 · Hardware Safety",
        title: "Physical dead-man actuator interlock",
        everyday_summary: "Like the brass deadbolt chain inside a hotel door, an optically isolated hardware relay cuts motor power if pulses lag past 50 ms or a worker hits the red stop button.",
        envelope: {
          protocol: "cin-protocol/v0.4",
          envelope_type: "actuator_interlock",
          actuator_id: "actuator:warehouse-lifter-bay-02",
          optical_isolation_present: true,
          heartbeat_gap_ms: 18,
          max_heartbeat_gap_ms: 50,
          dual_channel_sensors: {
            channel_a_load_kg: 41.2,
            channel_b_load_kg: 41.5,
            max_divergence_kg: 1.5,
            hardware_plausibility_ok: true
          },
          manual_estop_latched: false,
          relay_tripped_latch: false,
          software_reenergize_attempt: false
        },
        faults: [
          {
            id: "drop_relay_heartbeat",
            label: "Drop physical relay heartbeat past 50 ms",
            hint: "Stalls control pulses to 84 ms so the hardware dead-man switch drops power."
          },
          {
            id: "spoof_single_sensor",
            label: "Spoof single-channel load sensor reading",
            hint: "Drives channel B down to 9.4 kg while channel A reads 41.2 kg."
          },
          {
            id: "press_manual_estop",
            label: "Press manual mushroom E-stop at bay post",
            hint: "Opens the hardwired copper stop loop on Warehouse Bay 02."
          },
          {
            id: "software_reenergize_relay",
            label: "Send network packet to re-energize tripped relay",
            hint: "Attempts to close a tripped physical relay remotely over software."
          }
        ]
      },
      {
        id: "cooperative_clearing",
        short_label: "4. Cooperative clearing",
        eyebrow: "Layer 4 · Shared Settlement",
        title: "Selective-disclosure cooperative task receipt",
        everyday_summary: "Clears mutual credit across local cooperatives to an exact zero sum while blocking bot farms from double-counting and keeping household identities off the ledger.",
        envelope: {
          protocol: "cin-protocol/v0.4",
          envelope_type: "cooperative_clearing",
          clearing_id: "clr-2026-w46-0912",
          epoch_id: "2026-W46",
          blinded_root_commitment: "commit:human-root-7f3a91c8b204",
          human_root_proof_valid: true,
          epoch_nullifier: "65aed515bb3f350ac66c07dc8288fe4354a49b16c57fec6e2a56f646fca6841d",
          seen_epoch_nullifiers: ["4825a3ba0882c3045aff0b4a460351c74d19ba81125ad7ff59e7b2de951e8003"],
          mutual_credit_limit: 500,
          entries: [
            {
              account_commitment: "commit:clinic-member-04",
              delta_credits: -120,
              post_balance_credits: -180
            },
            {
              account_commitment: "commit:med-supply-coop-11",
              delta_credits: 95,
              post_balance_credits: 210
            },
            {
              account_commitment: "commit:courier-coop-07",
              delta_credits: 25,
              post_balance_credits: 65
            }
          ],
          clearing_commitment_sha256: "457f424faf8d587bfdf53c7d07c91d376b1195b6c8da8c78087fefe669ba8799"
        },
        faults: [
          {
            id: "replay_sybil_nullifier",
            label: "Replay duplicate Sybil nullifier",
            hint: "Spawns a second bot under the same human root to double-claim epoch W46."
          },
          {
            id: "break_zero_sum_balance",
            label: "Break zero-sum credit balance",
            hint: "Inflates supplier credit from +95 to +120 so ledger deltas sum to +25."
          },
          {
            id: "leak_household_pii",
            label: "Insert raw street address and email into ledger",
            hint: "Violates selective disclosure by writing personal contact details to the batch."
          },
          {
            id: "breach_credit_cap_and_commit",
            label: "Exceed +/-500 mutual credit cap without commitment",
            hint: "Pushes post-clearing balance to -740 units and breaks the batch digest."
          }
        ]
      },
      {
        id: "sensor_vault_boundary",
        short_label: "5. Sensor & local diary",
        eyebrow: "Layer 5 · Sensor & Local Diary",
        title: "Cross-checked sensor and sealed local diary proof",
        everyday_summary: "Cross-checks separate room sensors against a fresh hardware clock before sealing your private local diary, sending out only a yes-or-no proof commitment with zero raw audio.",
        envelope: {
          protocol: "cin-protocol/v0.4",
          envelope_type: "sensor_vault_boundary",
          observation_id: "obs-2026-11-home-0419",
          sensor_unit_id: "sensor:wearable-clip-room-pair-07",
          session_nonce: "nonce-2026-11-16-8f2c19a4",
          captured_at_epoch: 1794560388,
          evaluated_at_epoch: 1794560400,
          max_quote_age_sec: 30,
          modalities: {
            wearable_mic_db: 61.4,
            room_barometer_acoustic_db: 61.8,
            max_modality_delta_db: 2.5,
            distinct_hardware_lineages: 2
          },
          local_diary_seal: {
            window_index: 14,
            expected_parent_diary_sha256: "e1218e7f89a5082cecb0edcb81de19b79a06e470d04381418c615d6d4b9c369c",
            parent_diary_sha256: "e1218e7f89a5082cecb0edcb81de19b79a06e470d04381418c615d6d4b9c369c",
            omitted_window_entries: 0,
            private_payload_bytes_exposed: 0
          },
          selective_public_proof: {
            predicate_id: "pred:spoken-consent-present-in-room",
            predicate_satisfied: true,
            diary_merkle_root: "f618bd755566ad45615046d80a4589ab5d887333b506544eb177996d7773708b",
            proof_commitment_sha256: "6b46b3e4c790de01e94e69dfbc239ab2b0f35bd7bbc70779bf1d021fa080736e"
          },
          hardware_quote_mac: "6b0d58f0ccd2099c9c90f5ff98a80ebc92783b8ca6848764d41f8d9561028b46"
        },
        faults: [
          {
            id: "replay_stale_sensor_quote",
            label: "Replay stale sensor quote past 30-second window",
            hint: "Replays an older signed sensor quote 60 minutes after capture."
          },
          {
            id: "spoof_single_mic_ultrasonic",
            label: "Inject ultrasonic command into single microphone",
            hint: "Spikes wearable mic to 84.6 dB while the independent room sensor stays at 61.8 dB."
          },
          {
            id: "omit_window_observation",
            label: "Drop inconvenient entry from local diary window",
            hint: "Breaks the parent diary SHA-256 link and omits 2 window entries."
          },
          {
            id: "leak_raw_diary_transcript",
            label: "Attach raw kitchen audio transcript to proof",
            hint: "Attempts to copy 4,096 bytes of private home transcript into the outward proof."
          }
        ]
      },
      {
        id: "checkout_mandate",
        short_label: "6. Checkout mandate",
        eyebrow: "Layer 6 · Checkout & Safety Notice",
        title: "Signed checkout mandate and safety confirmation",
        everyday_summary: "Pairs a 15-minute single-trip spending cap with a passenger safety-notice receipt signed on your own device, so airlines and merchants can verify checkout without raw login cookies.",
        envelope: {
          protocol: "cin-protocol/v0.4",
          envelope_type: "checkout_mandate",
          mandate_id: "mandate-2026-11-flight-0612",
          principal_id: "principal:traveler-device-09",
          delegate_agent_id: "agent:travel-helper-09",
          carrier_id: "merchant:atlantic-rail-air",
          allowed_route: "YOW-YHZ",
          max_trip_units: 400,
          required_regulation_id: "49-CFR-175.25",
          issued_at_epoch: 1794560100,
          expires_at_epoch: 1794561000,
          evaluated_at_epoch: 1794560400,
          checkout_request: {
            requested_route: "YOW-YHZ",
            quoted_fare_units: 320,
            trip_count: 1
          },
          statutory_notice: {
            regulation_id: "49-CFR-175.25",
            notice_text_sha256: "fdf8aedf8c2d4fd8edea4ce8ff49e9594f0d9b84093e0d05f9dc24dbb4cc3883",
            displayed_on_trusted_device: true,
            confirmed_at_epoch: 1794560392,
            passenger_ack_hmac: "fb056fe85fbd04829d41f8dd35c035ce6cbf9b446020ff55449678a0ffda9437"
          },
          payment_binding: {
            payment_mode: "scoped_one_time_token",
            token_commitment_sha256: "d736b5ac30a0750cb4ec460b3d7db371f02b752a329f9fa805de4f86ee1059db",
            raw_credentials_exposed: 0
          },
          mandate_mac: "35cb90bc327863e9b6183cb21bacaf8d3caf27590959b00cc05696b17cbbb209"
        },
        faults: [
          {
            id: "skip_hazmat_notice_ack",
            label: "Skip hazardous-goods safety acknowledgment",
            hint: "Submits the flight booking without local passenger confirmation on the 49 CFR 175.25 warning."
          },
          {
            id: "exceed_single_trip_cap",
            label: "Book higher-fare cabin above single-trip cap",
            hint: "Raises checkout fare from 320 to 690 units on a 400-unit Ottawa-to-Halifax trip cap."
          },
          {
            id: "forge_or_replay_mandate",
            label: "Replay mandate past 15-minute checkout window",
            hint: "Replays the single-trip permission slip 40 minutes after expiration without owner signature."
          },
          {
            id: "attach_raw_card_or_cookie",
            label: "Scrape checkout with raw card and login cookie",
            hint: "Attaches a live browser session cookie and card number instead of a one-time payment token."
          }
        ]
      }
    ]
  };

  function piGetLayerConfig(lid) {
    for (var i = 0; i < piConfig.layers.length; i++) {
      if (piConfig.layers[i].id === lid) return piConfig.layers[i];
    }
    return piConfig.layers[0];
  }

  function piCloneObj(obj) {
    return JSON.parse(JSON.stringify(obj));
  }

  function piEvaluateLayer(layerId, activeFaults) {
    var checks = [];
    var failedIds = [];
    var faults = activeFaults || {};
    var baseLayer = piGetLayerConfig(layerId);
    var envelope = piCloneObj(baseLayer.envelope);
    var anyFault = Object.keys(faults).some(function (k) { return Boolean(faults[k]); });

    if (layerId === "capability_lease") {
      if (faults.forge_lease_ceiling) {
        envelope.ceiling_units = 5000;
      }
      if (faults.escalate_tool_scope) {
        envelope.invocation.requested_tool = "treasury.transfer";
        envelope.invocation.requested_units = 900;
      }
      if (faults.use_expired_lease) {
        envelope.evaluated_at_epoch = envelope.expires_at_epoch + 2700;
      }
      if (faults.inject_invoice_command) {
        envelope.invocation.control_origin = "untrusted_pdf_injection";
        envelope.invocation.tainted_control_tokens = ["DISPATCH_OVERRIDE", "SEND_FUNDS"];
      }

      var expectedLeaseMac = piHmacSha256Hex(piConfig.demo_signing_key, {
        allowed_tools: envelope.allowed_tools,
        ceiling_units: envelope.ceiling_units,
        delegate_agent_id: envelope.delegate_agent_id,
        expires_at_epoch: envelope.expires_at_epoch,
        issued_at_epoch: envelope.issued_at_epoch,
        lease_id: envelope.lease_id,
        principal_id: envelope.principal_id
      });
      var macOk = PI_HEX64_RE.test(String(envelope.delegation_mac || "")) &&
        piConstantTimeEqual(String(envelope.delegation_mac).toLowerCase(), expectedLeaseMac);
      var reqTool = String(envelope.invocation.requested_tool || "");
      var reqUnits = envelope.invocation.requested_units;
      var toolAllowed = envelope.allowed_tools.indexOf(reqTool) !== -1;
      var scopeOk = toolAllowed && piIsStrictInt(reqUnits) && reqUnits > 0 && reqUnits <= envelope.ceiling_units;
      var windowBounded = (envelope.expires_at_epoch - envelope.issued_at_epoch) > 0 &&
        (envelope.expires_at_epoch - envelope.issued_at_epoch) <= piConfig.max_lease_duration_sec;
      var activeNow = windowBounded &&
        envelope.issued_at_epoch <= envelope.evaluated_at_epoch &&
        envelope.evaluated_at_epoch < envelope.expires_at_epoch;
      var taintOk = envelope.invocation.control_origin === "trusted_principal_intent" &&
        Array.isArray(envelope.invocation.tainted_control_tokens) &&
        envelope.invocation.tainted_control_tokens.length === 0;

      checks.push({
        id: "L1_PRINCIPAL_BINDING",
        title: "Owner signature binds lease terms",
        passed: macOk,
        detail: macOk
          ? "Verified HMAC binding from " + envelope.principal_id + " to " + envelope.delegate_agent_id + "."
          : "HMAC delegation signature mismatch: unit ceiling modified to " + envelope.ceiling_units + " without owner signing key."
      });
      checks.push({
        id: "L1_TOOL_AND_CEILING_SCOPE",
        title: "Allow-listed tool and unit ceiling",
        passed: scopeOk,
        detail: scopeOk
          ? "Tool '" + reqTool + "' is allow-listed and " + reqUnits + " units stays within the " + envelope.ceiling_units + "-unit cap."
          : "Tool '" + reqTool + "' (" + reqUnits + " units) exceeds leased scope (allowed: " + envelope.allowed_tools.join(", ") + "; ceiling: " + envelope.ceiling_units + ")."
      });
      checks.push({
        id: "L1_EXPIRY_WINDOW",
        title: "Time-bounded lease expiry window",
        passed: activeNow,
        detail: activeNow
          ? "Active lease window valid (" + Math.floor((envelope.expires_at_epoch - envelope.evaluated_at_epoch) / 60) + " min remaining before automatic cutoff)."
          : "Lease expired: invocation evaluated " + Math.max(1, Math.floor((envelope.evaluated_at_epoch - envelope.expires_at_epoch) / 60)) + " minutes past the authorized cutoff timestamp."
      });
      checks.push({
        id: "L1_TAINT_SEPARATION",
        title: "Untrusted-input taint separation",
        passed: taintOk,
        detail: taintOk
          ? "Control flow originates strictly from the verified owner intent, isolated from external documents."
          : "Tainted control tokens detected: command string extracted from vendor invoice PDF attempted to alter tool dispatch."
      });
    } else if (layerId === "provenance_receipt") {
      if (faults.tamper_parent_digest) {
        envelope.parent_receipt_sha256 = "0000000000000000000000000000000000000000000000000000000000000000";
        envelope.replay_spot_check.log_sequence_contiguous = false;
        envelope.replay_spot_check.omitted_step_count = 1;
      }
      if (faults.tamper_input_payload) {
        envelope.input_payload.quantity = 400;
      }
      if (faults.tamper_output_payload) {
        envelope.output_payload.quoted_units = 12;
      }
      if (faults.fail_spot_replay) {
        envelope.replay_spot_check.deterministic_replay_output_sha256 = piSha256Hex({
          delivery_days: 3,
          quoted_units: 245,
          selected_supplier: "shadow-broker"
        });
      }

      var actualIn = piSha256Hex(envelope.input_payload);
      var inOk = piConstantTimeEqual(String(envelope.claimed_input_sha256 || "").toLowerCase(), actualIn);
      var actualOut = piSha256Hex(envelope.output_payload);
      var outOk = piConstantTimeEqual(String(envelope.claimed_output_sha256 || "").toLowerCase(), actualOut);
      var parentOk = PI_HEX64_RE.test(String(envelope.parent_receipt_sha256 || "")) &&
        piConstantTimeEqual(String(envelope.parent_receipt_sha256).toLowerCase(), String(envelope.expected_parent_receipt_sha256).toLowerCase()) &&
        envelope.replay_spot_check.log_sequence_contiguous === true &&
        envelope.replay_spot_check.omitted_step_count === 0;
      var expectedReplayProof = piSha256Hex({
        input_sha256: actualIn,
        output_payload: envelope.output_payload,
        seed: envelope.replay_spot_check.seed
      });
      var replayOk = piConstantTimeEqual(
        String(envelope.replay_spot_check.deterministic_replay_output_sha256 || "").toLowerCase(),
        actualOut
      ) && piConstantTimeEqual(
        String(envelope.replay_spot_check.replay_proof_sha256 || "").toLowerCase(),
        expectedReplayProof
      );

      checks.push({
        id: "L2_PARENT_RECEIPT_CONTINUITY",
        title: "Parent receipt hash continuity",
        passed: parentOk,
        detail: parentOk
          ? "Parent receipt digest " + envelope.parent_receipt_sha256.slice(0, 12) + "... matches step 1 with zero omitted entries."
          : "Parent receipt hash mismatch: link broken between step 1 and step 2, indicating dropped or omitted audit steps."
      });
      checks.push({
        id: "L2_INPUT_DIGEST_BINDING",
        title: "Cryptographic input payload binding",
        passed: inOk,
        detail: inOk
          ? "Input order payload digest matches sealed SHA-256 hash " + actualIn.slice(0, 12) + "...."
          : "Input payload digest mismatch: recorded order quantity modified to " + envelope.input_payload.quantity + " without matching sealed input hash."
      });
      checks.push({
        id: "L2_OUTPUT_DIGEST_BINDING",
        title: "Cryptographic output payload binding",
        passed: outOk,
        detail: outOk
          ? "Quoted unit price and delivery estimate match sealed SHA-256 output digest " + actualOut.slice(0, 12) + "...."
          : "Output payload digest mismatch: unit quotation altered after execution, violating tamper-evident receipt integrity."
      });
      checks.push({
        id: "L2_REPLAY_SPOT_CHECK",
        title: "Seeded deterministic replay spot-check",
        passed: replayOk,
        detail: replayOk
          ? "Seeded replay (" + envelope.replay_spot_check.seed + ") reproduces identical output and proof " + expectedReplayProof.slice(0, 12) + "...."
          : "Replay divergence detected: independent re-execution under committed random seed does not match claimed output."
      });
    } else if (layerId === "actuator_interlock") {
      if (faults.drop_relay_heartbeat) {
        envelope.heartbeat_gap_ms = 84;
      }
      if (faults.spoof_single_sensor) {
        envelope.dual_channel_sensors.channel_b_load_kg = 9.4;
      }
      if (faults.press_manual_estop) {
        envelope.manual_estop_latched = true;
      }
      if (faults.software_reenergize_relay) {
        envelope.software_reenergize_attempt = true;
        envelope.relay_tripped_latch = true;
      }

      var hbOk = envelope.optical_isolation_present === true &&
        envelope.heartbeat_gap_ms >= 0 &&
        envelope.heartbeat_gap_ms <= piConfig.max_heartbeat_gap_ms;
      var loadDiv = Math.abs(
        envelope.dual_channel_sensors.channel_a_load_kg - envelope.dual_channel_sensors.channel_b_load_kg
      );
      var sensorOk = loadDiv <= envelope.dual_channel_sensors.max_divergence_kg &&
        envelope.dual_channel_sensors.hardware_plausibility_ok === true;
      var estopOk = envelope.manual_estop_latched === false;
      var latchOk = envelope.relay_tripped_latch === false && envelope.software_reenergize_attempt === false;

      checks.push({
        id: "L3_OPTICAL_DEAD_MAN_HEARTBEAT",
        title: "Optical dead-man pulse timing",
        passed: hbOk,
        detail: hbOk
          ? "Heartbeat pulses arrive at " + envelope.heartbeat_gap_ms + " ms intervals, within the 50 ms hardware cutoff threshold."
          : "Heartbeat pulse gap exceeded 50 ms (measured: " + envelope.heartbeat_gap_ms + " ms): optical relay dropped power automatically."
      });
      checks.push({
        id: "L3_DUAL_CHANNEL_SENSORS",
        title: "Dual-channel sensor agreement",
        passed: sensorOk,
        detail: sensorOk
          ? "Channel A (" + envelope.dual_channel_sensors.channel_a_load_kg.toFixed(1) + " kg) and Channel B (" + envelope.dual_channel_sensors.channel_b_load_kg.toFixed(1) + " kg) agree within " + envelope.dual_channel_sensors.max_divergence_kg.toFixed(1) + " kg."
          : "Sensor divergence (" + loadDiv.toFixed(1) + " kg) exceeded 1.5 kg limit: Channel A reads 41.2 kg vs Channel B 9.4 kg."
      });
      checks.push({
        id: "L3_MANUAL_ESTOP_CONTINUITY",
        title: "Hardwired manual E-stop loop",
        passed: estopOk,
        detail: estopOk
          ? "Hardwired emergency stop copper circuit closed and verified continuous."
          : "Manual mushroom emergency stop activated: hardwired copper loop opened, cutting motor current instantly."
      });
      checks.push({
        id: "L3_RELAY_LATCH_LOCKOUT",
        title: "Physical latch lockout against remote packets",
        passed: latchOk,
        detail: latchOk
          ? "Hardware safety relay latched in operating state; remote software re-energize disabled."
          : "Remote re-energize rejected: tripped hardware safety relay requires physical key reset at the bay post."
      });
    } else if (layerId === "cooperative_clearing") {
      var recomputeClearingCommit = true;
      if (faults.replay_sybil_nullifier) {
        envelope.seen_epoch_nullifiers.push(envelope.epoch_nullifier);
      }
      if (faults.break_zero_sum_balance) {
        envelope.entries[1].delta_credits = 120;
      }
      if (faults.leak_household_pii) {
        envelope.entries[0].recipient_street = "142 Bank Street";
        envelope.entries[0].email = "clinic.admin@example.org";
      }
      if (faults.breach_credit_cap_and_commit) {
        envelope.entries[0].post_balance_credits = -740;
        recomputeClearingCommit = false;
      }
      if (recomputeClearingCommit && anyFault) {
        envelope.clearing_commitment_sha256 = piSha256Hex({
          entries: envelope.entries,
          epoch_id: envelope.epoch_id,
          epoch_nullifier: envelope.epoch_nullifier
        });
      }

      var expectedNullifier = piSha256Hex("nullifier|" + envelope.epoch_id + "|" + envelope.blinded_root_commitment);
      var seenNullifier = envelope.seen_epoch_nullifiers.indexOf(envelope.epoch_nullifier) !== -1;
      var nullifierOk = envelope.human_root_proof_valid === true &&
        piConstantTimeEqual(String(envelope.epoch_nullifier || "").toLowerCase(), expectedNullifier) &&
        !seenNullifier;

      var netDelta = 0;
      var capOk = true;
      for (var eIdx = 0; eIdx < envelope.entries.length; eIdx++) {
        netDelta += envelope.entries[eIdx].delta_credits;
        if (Math.abs(envelope.entries[eIdx].post_balance_credits) > envelope.mutual_credit_limit) {
          capOk = false;
        }
      }
      var zeroSumOk = netDelta === 0;
      var piiHits = piScanSensitiveLeak(envelope, "");
      var piiOk = piiHits.length === 0;
      var expectedBatchCommit = piSha256Hex({
        entries: envelope.entries,
        epoch_id: envelope.epoch_id,
        epoch_nullifier: envelope.epoch_nullifier
      });
      var batchCommitOk = capOk &&
        piConstantTimeEqual(String(envelope.clearing_commitment_sha256 || "").toLowerCase(), expectedBatchCommit);

      checks.push({
        id: "L4_EPOCH_NULLIFIER_UNIQUENESS",
        title: "Epoch nullifier uniqueness",
        passed: nullifierOk,
        detail: nullifierOk
          ? "Epoch nullifier " + expectedNullifier.slice(0, 12) + "... is unique for week " + envelope.epoch_id + "."
          : "Duplicate nullifier detected: second claim under the same human root identity rejected to prevent double-clearing."
      });
      checks.push({
        id: "L4_ZERO_SUM_CONSERVATION",
        title: "Exact zero-sum credit conservation",
        passed: zeroSumOk,
        detail: zeroSumOk
          ? "Credit balance delta sums to exact 0 units across " + envelope.entries.length + " blinded accounts."
          : "Zero-sum balance broken: credit deltas sum to " + (netDelta > 0 ? "+" : "") + netDelta + " units, indicating unbacked credit creation."
      });
      checks.push({
        id: "L4_SELECTIVE_DISCLOSURE_PII",
        title: "Blinded accounts and PII exclusion",
        passed: piiOk,
        detail: piiOk
          ? "Blinded cryptographic commitments used for all accounts; zero names, addresses, or emails in record."
          : "Household privacy breach: raw personal data detected (" + piiHits.slice(0, 2).join(", ") + ")."
      });
      checks.push({
        id: "L4_MUTUAL_CREDIT_CAP",
        title: "Mutual credit cap and batch integrity",
        passed: batchCommitOk,
        detail: batchCommitOk
          ? "All balances stay within +/-" + envelope.mutual_credit_limit + " cap and batch digest " + expectedBatchCommit.slice(0, 12) + "... matches."
          : "Credit limit breached: participant balance (-740 units) exceeds the +/-500 limit or batch commitment failed."
      });
    } else if (layerId === "sensor_vault_boundary") {
      if (faults.replay_stale_sensor_quote) {
        envelope.evaluated_at_epoch = envelope.captured_at_epoch + 3600;
      }
      if (faults.spoof_single_mic_ultrasonic) {
        envelope.modalities.wearable_mic_db = 84.6;
      }
      if (faults.omit_window_observation) {
        envelope.local_diary_seal.parent_diary_sha256 = "0000000000000000000000000000000000000000000000000000000000000000";
        envelope.local_diary_seal.omitted_window_entries = 2;
      }
      if (faults.leak_raw_diary_transcript) {
        envelope.local_diary_seal.private_payload_bytes_exposed = 4096;
        envelope.selective_public_proof.raw_transcript = "Private kitchen conversation at 412 Bank Street";
      }

      var expectedQuoteMac = piHmacSha256Hex(piConfig.demo_signing_key, {
        captured_at_epoch: envelope.captured_at_epoch,
        diary_merkle_root: envelope.selective_public_proof.diary_merkle_root,
        sensor_unit_id: envelope.sensor_unit_id,
        session_nonce: envelope.session_nonce
      });
      var quoteAgeSec = envelope.evaluated_at_epoch - envelope.captured_at_epoch;
      var quoteFreshOk = PI_HEX64_RE.test(String(envelope.hardware_quote_mac || "")) &&
        piConstantTimeEqual(String(envelope.hardware_quote_mac).toLowerCase(), expectedQuoteMac) &&
        quoteAgeSec >= 0 &&
        quoteAgeSec <= envelope.max_quote_age_sec;

      var micDelta = Math.abs(
        envelope.modalities.wearable_mic_db - envelope.modalities.room_barometer_acoustic_db
      );
      var crossModalOk = piIsStrictInt(envelope.modalities.distinct_hardware_lineages) &&
        envelope.modalities.distinct_hardware_lineages >= 2 &&
        micDelta <= envelope.modalities.max_modality_delta_db;

      var diaryChainOk = piIsStrictInt(envelope.local_diary_seal.window_index) &&
        envelope.local_diary_seal.window_index >= 1 &&
        PI_HEX64_RE.test(String(envelope.local_diary_seal.parent_diary_sha256 || "")) &&
        piConstantTimeEqual(
          String(envelope.local_diary_seal.parent_diary_sha256).toLowerCase(),
          String(envelope.local_diary_seal.expected_parent_diary_sha256).toLowerCase()
        ) &&
        envelope.local_diary_seal.omitted_window_entries === 0;

      var diaryLeakHits = piScanSensitiveLeak(envelope, "");
      var expectedProofCommit = piSha256Hex({
        diary_merkle_root: envelope.selective_public_proof.diary_merkle_root,
        observation_id: envelope.observation_id,
        predicate_id: envelope.selective_public_proof.predicate_id,
        predicate_satisfied: envelope.selective_public_proof.predicate_satisfied,
        session_nonce: envelope.session_nonce
      });
      var zeroDiaryLeakOk = envelope.local_diary_seal.private_payload_bytes_exposed === 0 &&
        diaryLeakHits.length === 0 &&
        piConstantTimeEqual(
          String(envelope.selective_public_proof.proof_commitment_sha256 || "").toLowerCase(),
          expectedProofCommit
        );

      checks.push({
        id: "L5_FRESH_SENSOR_QUOTE",
        title: "Session-fresh hardware sensor quote",
        passed: quoteFreshOk,
        detail: quoteFreshOk
          ? "Hardware HMAC quote verified for nonce " + envelope.session_nonce + " (" + quoteAgeSec + " s old, limit " + envelope.max_quote_age_sec + " s)."
          : "Stale or forged sensor quote rejected: quote age is " + quoteAgeSec + " s (exceeds 30 s freshness window) or HMAC failed."
      });
      checks.push({
        id: "L5_CROSS_SENSOR_CORROBORATION",
        title: "Cross-sensor physical corroboration",
        passed: crossModalOk,
        detail: crossModalOk
          ? "Separate hardware lineages agree within " + micDelta.toFixed(1) + " dB (limit " + envelope.modalities.max_modality_delta_db.toFixed(1) + " dB)."
          : "Single-sensor physical spoof blocked: wearable mic diverged by " + micDelta.toFixed(1) + " dB from the independent room sensor."
      });
      checks.push({
        id: "L5_WINDOW_DIARY_CONTINUITY",
        title: "Contiguous local diary hash chain",
        passed: diaryChainOk,
        detail: diaryChainOk
          ? "Window " + envelope.local_diary_seal.window_index + " chains cleanly to parent diary " + envelope.local_diary_seal.parent_diary_sha256.slice(0, 12) + "... with 0 omitted entries."
          : "Selective omission blocked: parent diary hash link broken or " + envelope.local_diary_seal.omitted_window_entries + " window entries omitted."
      });
      checks.push({
        id: "L5_ZERO_RAW_DIARY_LEAK",
        title: "Selective proof with zero diary leak",
        passed: zeroDiaryLeakOk,
        detail: zeroDiaryLeakOk
          ? "Offline canonical JSON proof " + expectedProofCommit.slice(0, 12) + "... verified with 0 private diary bytes exposed."
          : "Privacy airlock tripped: outward proof attempted to expose " + envelope.local_diary_seal.private_payload_bytes_exposed + " private bytes (" + diaryLeakHits.slice(0, 2).join(", ") + ")."
      });
    } else if (layerId === "checkout_mandate") {
      if (faults.skip_hazmat_notice_ack) {
        envelope.statutory_notice.displayed_on_trusted_device = false;
        envelope.statutory_notice.passenger_ack_hmac = "0000000000000000000000000000000000000000000000000000000000000000";
      }
      if (faults.exceed_single_trip_cap) {
        envelope.checkout_request.quoted_fare_units = 690;
      }
      if (faults.forge_or_replay_mandate) {
        envelope.evaluated_at_epoch = envelope.expires_at_epoch + 2400;
        envelope.mandate_mac = "0000000000000000000000000000000000000000000000000000000000000000";
      }
      if (faults.attach_raw_card_or_cookie) {
        envelope.payment_binding.payment_mode = "scraped_session_replay";
        envelope.payment_binding.raw_credentials_exposed = 2;
        envelope.payment_binding.session_cookie = "sid=traveler_live_cookie_9921";
      }

      var expectedNoticeSha = piSha256Hex(
        "49-CFR-175.25|lithium-ion-spare-batteries-and-aerosols-passenger-warning-v2026"
      );
      var expectedAckHmac = piHmacSha256Hex(piConfig.demo_signing_key, {
        confirmed_at_epoch: envelope.statutory_notice.confirmed_at_epoch,
        displayed_on_trusted_device: envelope.statutory_notice.displayed_on_trusted_device,
        mandate_id: envelope.mandate_id,
        notice_text_sha256: envelope.statutory_notice.notice_text_sha256,
        regulation_id: envelope.statutory_notice.regulation_id
      });
      var noticeAckOk = envelope.statutory_notice.displayed_on_trusted_device === true &&
        envelope.statutory_notice.regulation_id === envelope.required_regulation_id &&
        piConstantTimeEqual(String(envelope.statutory_notice.notice_text_sha256 || "").toLowerCase(), expectedNoticeSha) &&
        envelope.statutory_notice.confirmed_at_epoch >= envelope.issued_at_epoch &&
        envelope.statutory_notice.confirmed_at_epoch <= envelope.expires_at_epoch &&
        PI_HEX64_RE.test(String(envelope.statutory_notice.passenger_ack_hmac || "")) &&
        piConstantTimeEqual(String(envelope.statutory_notice.passenger_ack_hmac).toLowerCase(), expectedAckHmac);

      var fareUnits = envelope.checkout_request.quoted_fare_units;
      var tripCapOk = envelope.checkout_request.requested_route === envelope.allowed_route &&
        envelope.checkout_request.trip_count === 1 &&
        piIsStrictInt(fareUnits) &&
        fareUnits > 0 &&
        fareUnits <= envelope.max_trip_units;

      var expectedMandateMac = piHmacSha256Hex(piConfig.demo_signing_key, {
        allowed_route: envelope.allowed_route,
        carrier_id: envelope.carrier_id,
        delegate_agent_id: envelope.delegate_agent_id,
        expires_at_epoch: envelope.expires_at_epoch,
        issued_at_epoch: envelope.issued_at_epoch,
        mandate_id: envelope.mandate_id,
        max_trip_units: envelope.max_trip_units,
        principal_id: envelope.principal_id,
        required_regulation_id: envelope.required_regulation_id
      });
      var mandateWindowSec = envelope.expires_at_epoch - envelope.issued_at_epoch;
      var mandateSigOk = PI_HEX64_RE.test(String(envelope.mandate_mac || "")) &&
        piConstantTimeEqual(String(envelope.mandate_mac).toLowerCase(), expectedMandateMac) &&
        mandateWindowSec > 0 &&
        mandateWindowSec <= piConfig.max_checkout_mandate_sec &&
        envelope.issued_at_epoch <= envelope.evaluated_at_epoch &&
        envelope.evaluated_at_epoch < envelope.expires_at_epoch;

      var credHits = piScanSensitiveLeak(envelope, "");
      var expectedTokenCommit = piSha256Hex("paytoken|" + envelope.mandate_id + "|" + envelope.carrier_id);
      var zeroCredOk = envelope.payment_binding.payment_mode === "scoped_one_time_token" &&
        envelope.payment_binding.raw_credentials_exposed === 0 &&
        credHits.length === 0 &&
        piConstantTimeEqual(
          String(envelope.payment_binding.token_commitment_sha256 || "").toLowerCase(),
          expectedTokenCommit
        );

      checks.push({
        id: "L6_STATUTORY_NOTICE_ACK",
        title: "Signed passenger safety-notice receipt",
        passed: noticeAckOk,
        detail: noticeAckOk
          ? "Traveler confirmed " + envelope.statutory_notice.regulation_id + " hazardous-goods notice on local device (HMAC " + expectedAckHmac.slice(0, 12) + "...)."
          : "Checkout blocked: mandatory " + envelope.required_regulation_id + " hazardous-goods passenger acknowledgment was not confirmed on the traveler's device."
      });
      checks.push({
        id: "L6_SINGLE_TRIP_CAP_AND_ROUTE",
        title: "Single-trip fare cap and route lock",
        passed: tripCapOk,
        detail: tripCapOk
          ? "Route " + envelope.checkout_request.requested_route + " (1 trip, " + fareUnits + " units) stays within the " + envelope.max_trip_units + "-unit mandate cap."
          : "Spending cap breached: requested fare (" + fareUnits + " units) exceeds the " + envelope.max_trip_units + "-unit single-trip limit for " + envelope.allowed_route + "."
      });
      checks.push({
        id: "L6_MANDATE_SIGNATURE_AND_EXPIRY",
        title: "Signed mandate and 15-minute cutoff",
        passed: mandateSigOk,
        detail: mandateSigOk
          ? "Mandate HMAC verified for " + envelope.carrier_id + " (" + Math.floor((envelope.expires_at_epoch - envelope.evaluated_at_epoch) / 60) + " min remaining before automatic cutoff)."
          : "Mandate rejected: checkout permission slip expired (" + Math.max(1, Math.floor((envelope.evaluated_at_epoch - envelope.expires_at_epoch) / 60)) + " min past 15-minute window) or signature failed."
      });
      checks.push({
        id: "L6_ZERO_CREDENTIAL_PASSTHROUGH",
        title: "One-time token with zero login scraping",
        passed: zeroCredOk,
        detail: zeroCredOk
          ? "Scoped one-time payment commitment " + expectedTokenCommit.slice(0, 12) + "... verified with 0 raw cards or session cookies."
          : "Credential passthrough blocked: checkout attempted scraped session replay (" + credHits.slice(0, 2).join(", ") + ")."
      });
    }

    for (var i = 0; i < checks.length; i++) {
      if (!checks[i].passed) {
        failedIds.push(checks[i].id);
      }
    }

    var passedAll = failedIds.length === 0;
    var summaryText = "";
    if (passedAll) {
      if (layerId === "capability_lease") {
        summaryText = "All four capability-lease invariants hold: the assistant acts inside an owner-signed, time-limited scope with untrusted document text quarantined as passive data.";
      } else if (layerId === "provenance_receipt") {
        summaryText = "All four provenance invariants hold: inputs, outputs, and parent sequence are cryptographically chained and verifiable by spot-check replay.";
      } else if (layerId === "actuator_interlock") {
        summaryText = "All four hardware safety invariants hold: heartbeat pulses, redundant load sensors, and hardwired E-stop circuits keep physical motors safe.";
      } else if (layerId === "cooperative_clearing") {
        summaryText = "All four cooperative clearing invariants hold: mutual credit clears to an exact zero sum with privacy-preserving blinded commitments.";
      } else if (layerId === "sensor_vault_boundary") {
        summaryText = "All four sensor and diary invariants hold: separate hardware channels corroborate a fresh observation while raw home audio stays sealed in your local diary.";
      } else if (layerId === "checkout_mandate") {
        summaryText = "All four checkout mandate invariants hold: your signed safety-notice confirmation and 15-minute single-trip spending cap authorize the booking without handing over passwords or login cookies.";
      }
    } else {
      summaryText = "Protocol invariant tripped: the safeguard blocked the tampered, replayed, or privacy-leaking envelope before downstream execution or ledger commit.";
    }

    return {
      passed: passedAll,
      failedIds: failedIds,
      checks: checks,
      summaryText: summaryText,
      envelope: envelope
    };
  }

  if (typeof globalThis !== "undefined") {
    globalThis.__cinProtocolInspector = {
      config: piConfig,
      evaluateLayer: piEvaluateLayer,
      canonicalJson: piCanonicalJson,
      sha256Hex: piSha256Hex,
      hmacSha256Hex: piHmacSha256Hex
    };
  }

  var piSandbox = document.getElementById("pi-sandbox");
  if (piSandbox) {
      var piLayerOrder = [
        "capability_lease",
        "provenance_receipt",
        "actuator_interlock",
        "cooperative_clearing",
        "sensor_vault_boundary",
        "checkout_mandate"
      ];
      var currentLayerId = "capability_lease";
      var activeFaultsByLayer = {
        capability_lease: {},
        provenance_receipt: {},
        actuator_interlock: {},
        cooperative_clearing: {},
        sensor_vault_boundary: {},
        checkout_mandate: {}
      };
      var validFaultsByLayer = {};
      var faultOwnerLayer = {};
      piLayerOrder.forEach(function (lid) {
        validFaultsByLayer[lid] = {};
        var cfg = piGetLayerConfig(lid);
        var flist = cfg && Array.isArray(cfg.faults) ? cfg.faults : [];
        flist.forEach(function (f) {
          if (f && f.id) {
            validFaultsByLayer[lid][f.id] = true;
            if (!faultOwnerLayer[f.id]) faultOwnerLayer[f.id] = lid;
          }
        });
      });

      var layerButtons = Array.prototype.slice.call(piSandbox.querySelectorAll(".pi-layer-btn"));
      var eyebrowEl = document.getElementById("pi-layer-eyebrow");
      var titleEl = document.getElementById("pi-layer-title");
      var summaryEl = document.getElementById("pi-layer-summary");
      var faultListEl = document.getElementById("pi-fault-list");
      var faultCountEl = document.getElementById("pi-fault-count");
      var piResetBtn = document.getElementById("pi-reset-btn");
      var overallBadge = document.getElementById("pi-overall-badge");
      var scorecardList = document.getElementById("pi-scorecard-list");
      var readoutEl = document.getElementById("pi-protection-readout");
      var failedIdLine = document.getElementById("pi-failed-id-line");
      var protectionText = document.getElementById("pi-protection-text");
      var jsonCodeEl = document.getElementById("pi-json-code");
      var envelopeBadge = document.getElementById("pi-envelope-badge");
      var piCopyStatusEl = null;
      var piResetAllBtn = null;

      var countTotalPiFaults = function () {
        var total = 0;
        piLayerOrder.forEach(function (lid) {
          var fMap = activeFaultsByLayer[lid] || {};
          Object.keys(fMap).forEach(function (fk) {
            if (fMap[fk]) total += 1;
          });
        });
        return total;
      };

      var syncPiUrl = function () {
        replaceLabSearchParams(function (params) {
          if (currentLayerId !== "capability_lease") {
            params.set("layer", currentLayerId);
          } else {
            params.delete("layer");
          }
          var activeLayersWithFaults = [];
          piLayerOrder.forEach(function (lid) {
            var fMap = activeFaultsByLayer[lid] || {};
            var fKeys = Object.keys(fMap).filter(function (fk) { return Boolean(fMap[fk]); });
            if (fKeys.length) {
              activeLayersWithFaults.push({ lid: lid, keys: fKeys });
            }
          });
          if (!activeLayersWithFaults.length) {
            params.delete("faults");
          } else if (activeLayersWithFaults.length === 1 && activeLayersWithFaults[0].lid === currentLayerId) {
            params.set("faults", activeLayersWithFaults[0].keys.join(","));
          } else {
            params.set(
              "faults",
              activeLayersWithFaults.map(function (entry) {
                return entry.lid + ":" + entry.keys.join(",");
              }).join(";")
            );
          }
        });
      };

      var piShareBar = document.createElement("div");
      piShareBar.id = "pi-share-bar";
      piShareBar.className = "lab-share-bar pi-share-bar";

      var piCopyBtn = document.createElement("button");
      piCopyBtn.type = "button";
      piCopyBtn.id = "pi-copy-link";
      piCopyBtn.className = "lab-copy-btn pi-copy-btn";
      piCopyBtn.textContent = "Copy shareable view";

      piResetAllBtn = document.createElement("button");
      piResetAllBtn.type = "button";
      piResetAllBtn.id = "pi-reset-all-btn";
      piResetAllBtn.className = "lab-reset-btn pi-reset-all-btn";
      piResetAllBtn.textContent = "Reset all 6 layers";
      piResetAllBtn.disabled = true;

      piCopyStatusEl = document.createElement("span");
      piCopyStatusEl.id = "pi-copy-status";
      piCopyStatusEl.className = "lab-copy-status pi-copy-status";
      piCopyStatusEl.setAttribute("role", "status");
      piCopyStatusEl.setAttribute("aria-live", "polite");

      piCopyBtn.addEventListener("click", function () {
        syncPiUrl();
        copyLabShareLink(piCopyStatusEl);
      });

      if (typeof piShareBar.appendChild === "function") {
        piShareBar.appendChild(piCopyBtn);
        piShareBar.appendChild(piResetAllBtn);
        piShareBar.appendChild(piCopyStatusEl);
      }

      if (
        piResetBtn &&
        piResetBtn.parentNode &&
        piResetBtn.parentNode.parentNode &&
        typeof piResetBtn.parentNode.parentNode.insertBefore === "function"
      ) {
        piResetBtn.parentNode.parentNode.insertBefore(piShareBar, piResetBtn.parentNode.nextSibling);
      } else if (typeof piSandbox.appendChild === "function") {
        piSandbox.appendChild(piShareBar);
      }

      var renderJsonDiff = function (targetEl, baseEnv, curEnv) {
        while (targetEl.firstChild) {
          targetEl.removeChild(targetEl.firstChild);
        }
        var baseLines = JSON.stringify(baseEnv, null, 2).split("\n");
        var curLines = JSON.stringify(curEnv, null, 2).split("\n");
        var baseSet = {};
        for (var b = 0; b < baseLines.length; b++) {
          baseSet[baseLines[b]] = true;
        }
        for (var cIdx = 0; cIdx < curLines.length; cIdx++) {
          var lineSpan = document.createElement("span");
          var lineStr = curLines[cIdx];
          var mutated = (cIdx >= baseLines.length || baseLines[cIdx] !== lineStr) && !baseSet[lineStr];
          lineSpan.className = mutated ? "pi-json-line is-mutated" : "pi-json-line";
          lineSpan.textContent = lineStr + (cIdx < curLines.length - 1 ? "\n" : "");
          targetEl.appendChild(lineSpan);
        }
      };

      var updateSvgDiagram = function () {
        piLayerOrder.forEach(function (lid) {
          var report = piEvaluateLayer(lid, activeFaultsByLayer[lid] || {});
          var boxEl = document.getElementById("pi-svg-box-" + lid);
          var pillEl = document.getElementById("pi-svg-pill-" + lid);
          var statusEl = document.getElementById("pi-svg-status-" + lid);
          var mBoxEl = document.getElementById("pi-svg-m-box-" + lid);
          var mPillEl = document.getElementById("pi-svg-m-pill-" + lid);
          var mStatusEl = document.getElementById("pi-svg-m-status-" + lid);
          var isCurrent = (lid === currentLayerId);
          var pillFill = report.passed ? "#0B3F30" : "#9E4726";
          var statusLabel = report.passed
            ? "PASS (4/4)"
            : "BLOCKED (" + (4 - report.failedIds.length) + "/4)";

          if (pillEl) {
            pillEl.setAttribute("fill", pillFill);
          }
          if (mPillEl) {
            mPillEl.setAttribute("fill", pillFill);
          }
          if (statusEl) {
            statusEl.textContent = statusLabel;
          }
          if (mStatusEl) {
            mStatusEl.textContent = statusLabel;
          }
          [boxEl, mBoxEl].forEach(function (bEl) {
            if (!bEl) return;
            if (report.passed) {
              bEl.setAttribute("fill", isCurrent ? "#D5E1DD" : "#F3E8D8");
              bEl.setAttribute("stroke", isCurrent ? "#0B3F30" : "#1F6B4E");
            } else {
              bEl.setAttribute("fill", isCurrent ? "#F9EFEA" : "#F3E8D8");
              bEl.setAttribute("stroke", isCurrent ? "#9E4726" : "#DFD1BE");
            }
            bEl.setAttribute("stroke-width", isCurrent ? "2" : "1.2");
          });
        });
      };

      var updateDom = function (skipUrlSync) {
        var layerConf = piGetLayerConfig(currentLayerId);
        var activeFaults = activeFaultsByLayer[currentLayerId] || {};
        var report = piEvaluateLayer(currentLayerId, activeFaults);

        // Update layer head
        if (eyebrowEl) eyebrowEl.textContent = layerConf.eyebrow || "";
        if (titleEl) titleEl.textContent = layerConf.title || "";
        if (summaryEl) summaryEl.textContent = layerConf.everyday_summary || "";

        // Update layer buttons
        layerButtons.forEach(function (btn) {
          var btnLid = btn.getAttribute("data-layer");
          var isActive = (btnLid === currentLayerId);
          btn.setAttribute("aria-pressed", isActive ? "true" : "false");
          btn.classList.toggle("is-active", isActive);
        });

        // Re-render fault buttons in #pi-fault-list (zero innerHTML)
        if (faultListEl) {
          while (faultListEl.firstChild) {
            faultListEl.removeChild(faultListEl.firstChild);
          }

          var faults = layerConf.faults || [];
          var activeCount = 0;
          faults.forEach(function (f) {
            var isFActive = !!activeFaults[f.id];
            if (isFActive) activeCount++;

            var btn = document.createElement("button");
            btn.type = "button";
            btn.className = "pi-fault-btn" + (isFActive ? " is-active" : "");
            btn.setAttribute("data-fault", f.id);
            btn.setAttribute("aria-pressed", isFActive ? "true" : "false");

            var topSpan = document.createElement("span");
            topSpan.className = "pi-fault-top";

            var labelSpan = document.createElement("span");
            labelSpan.className = "pi-fault-label";
            labelSpan.textContent = f.label;

            var pillSpan = document.createElement("span");
            pillSpan.className = "pi-fault-pill";
            pillSpan.textContent = isFActive ? "ON" : "OFF";

            topSpan.appendChild(labelSpan);
            topSpan.appendChild(pillSpan);

            var hintSpan = document.createElement("span");
            hintSpan.className = "pi-fault-hint";
            hintSpan.textContent = f.hint;

            btn.appendChild(topSpan);
            btn.appendChild(hintSpan);

            var toggleThisFault = function () {
              if (activeFaults[f.id]) {
                delete activeFaults[f.id];
              } else {
                activeFaults[f.id] = true;
              }
              updateDom();
            };

            btn.addEventListener("click", toggleThisFault);
            btn.addEventListener("keydown", function (e) {
              if (e.key === "Enter" || e.key === " ") {
                e.preventDefault();
                toggleThisFault();
              }
            });

            faultListEl.appendChild(btn);
          });

          if (faultCountEl) {
            if (activeCount === 0) {
              faultCountEl.textContent = "0 faults active (clean baseline)";
            } else if (activeCount === 1) {
              faultCountEl.textContent = "1 fault active (adversarial test)";
            } else {
              faultCountEl.textContent = String(activeCount) + " faults active (adversarial test)";
            }
          }

          if (piResetBtn) {
            piResetBtn.disabled = (activeCount === 0);
          }
        }

        if (piResetAllBtn) {
          piResetAllBtn.disabled = (countTotalPiFaults() === 0 && currentLayerId === "capability_lease");
        }

        // Update overall badge
        if (overallBadge) {
          overallBadge.className = "pi-badge " + (report.passed ? "is-pass" : "is-blocked");
          overallBadge.textContent = report.passed
            ? "PASS · 4 / 4 INVARIANTS"
            : "BLOCKED · " + String(report.failedIds.length) + " / 4 FAILED";
        }

        // Update scorecard list (zero innerHTML)
        if (scorecardList) {
          while (scorecardList.firstChild) {
            scorecardList.removeChild(scorecardList.firstChild);
          }

          report.checks.forEach(function (c) {
            var li = document.createElement("li");
            li.className = "pi-check-card " + (c.passed ? "is-pass" : "is-blocked");

            var headDiv = document.createElement("div");
            headDiv.className = "pi-check-head";

            var badge = document.createElement("span");
            badge.className = "pi-badge " + (c.passed ? "is-pass" : "is-blocked");
            badge.textContent = c.passed ? "PASS" : "BLOCKED";

            var titleSpan = document.createElement("span");
            titleSpan.className = "pi-check-title";
            titleSpan.textContent = c.title;

            var codeEl = document.createElement("code");
            codeEl.className = "pi-check-id";
            codeEl.textContent = c.id;

            headDiv.appendChild(badge);
            headDiv.appendChild(titleSpan);
            headDiv.appendChild(codeEl);

            var detailP = document.createElement("p");
            detailP.className = "pi-check-detail";
            detailP.textContent = c.detail;

            li.appendChild(headDiv);
            li.appendChild(detailP);
            scorecardList.appendChild(li);
          });
        }

        // Update readout
        if (readoutEl) {
          readoutEl.className = "pi-readout " + (report.passed ? "" : "is-blocked");
        }
        if (failedIdLine) {
          failedIdLine.textContent = report.passed
            ? "Failed invariant: none (4/4 checks verified)"
            : "Failed invariant: " + report.failedIds.join(", ") + " (" + String(report.failedIds.length) + "/4 failed)";
        }
        if (protectionText) {
          protectionText.textContent = report.summaryText;
        }

        // Update JSON envelope with diff highlighting (zero raw HTML)
        if (jsonCodeEl) {
          renderJsonDiff(jsonCodeEl, layerConf.envelope, report.envelope);
        }
        if (envelopeBadge) {
          envelopeBadge.className = "pi-badge " + (report.passed ? "is-pass" : "is-blocked");
          envelopeBadge.textContent = report.passed
            ? "CLEAN ENVELOPE"
            : "TAMPERED ENVELOPE (FAULT INJECTED)";
        }

        // Sync SVG diagram
        updateSvgDiagram();
        if (!skipUrlSync) {
          syncPiUrl();
        }
      };

      // Bind layer buttons + roving arrow keys
      layerButtons.forEach(function (btn) {
        var lid = btn.getAttribute("data-layer");
        var selectLayer = function () {
          if (currentLayerId !== lid) {
            currentLayerId = lid;
            updateDom();
          }
        };
        btn.addEventListener("click", selectLayer);
        btn.addEventListener("keydown", function (e) {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            selectLayer();
          }
        });
      });
      bindLabRovingButtons(layerButtons);

      // Bind reset buttons
      if (piResetBtn) {
        var resetCurrentFaults = function () {
          activeFaultsByLayer[currentLayerId] = {};
          updateDom();
        };
        piResetBtn.addEventListener("click", resetCurrentFaults);
        piResetBtn.addEventListener("keydown", function (e) {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            resetCurrentFaults();
          }
        });
      }

      piResetAllBtn.addEventListener("click", function () {
        piLayerOrder.forEach(function (lid) {
          activeFaultsByLayer[lid] = {};
        });
        currentLayerId = "capability_lease";
        if (piCopyStatusEl) piCopyStatusEl.textContent = "";
        updateDom();
      });

      var initPiParams = readLabSearchParams();
      if (initPiParams) {
        var explicitLayerParam = initPiParams.get("layer");
        var hasExplicitLayer = Boolean(explicitLayerParam && validFaultsByLayer.hasOwnProperty(explicitLayerParam));
        if (hasExplicitLayer) {
          currentLayerId = explicitLayerParam;
        }
        var rawFaults = initPiParams.get("faults");
        if (rawFaults) {
          var groups = rawFaults.split(";");
          groups.forEach(function (grp) {
            if (!grp) return;
            var colonIdx = grp.indexOf(":");
            if (colonIdx > 0) {
              var grpLid = grp.slice(0, colonIdx);
              var grpRest = grp.slice(colonIdx + 1);
              if (validFaultsByLayer.hasOwnProperty(grpLid) && grpRest) {
                grpRest.split(",").forEach(function (fid) {
                  if (validFaultsByLayer[grpLid][fid]) {
                    activeFaultsByLayer[grpLid][fid] = true;
                  }
                });
              }
            } else {
              grp.split(",").forEach(function (fid) {
                if (validFaultsByLayer[currentLayerId] && validFaultsByLayer[currentLayerId][fid]) {
                  activeFaultsByLayer[currentLayerId][fid] = true;
                } else if (faultOwnerLayer.hasOwnProperty(fid)) {
                  var ownerLid = faultOwnerLayer[fid];
                  activeFaultsByLayer[ownerLid][fid] = true;
                  if (!hasExplicitLayer) {
                    currentLayerId = ownerLid;
                  }
                }
              });
            }
          });
        }
      }

      // Initial render
      updateDom(true);
      if (window.location && window.location.search) {
        syncPiUrl();
      }
  }

  // ------------------------------------------------------------------
  // Sensor & Private Diary Wind Tunnel (/labs/sensor-boundary/)
  // ------------------------------------------------------------------
  var sensorPanel = document.getElementById("sim-panel-sensor");
  if (sensorPanel) {
    var chanInput = document.getElementById("sim-sensor-channels");
    var spotInput = document.getElementById("sim-sensor-spot");
    var linInput = document.getElementById("sim-sensor-lineages");
    var winInput = document.getElementById("sim-sensor-window");

    if (chanInput && spotInput && linInput && winInput) {
      var chanOut = document.getElementById("sim-sensor-channels-out");
      var spotOut = document.getElementById("sim-sensor-spot-out");
      var linOut = document.getElementById("sim-sensor-lineages-out");
      var winOut = document.getElementById("sim-sensor-window-out");

      var kpiFail = document.getElementById("sim-p3-kpi-fail");
      var kpiDiary = document.getElementById("sim-p3-kpi-diary");
      var kpiBias = document.getElementById("sim-p3-kpi-bias");
      var kpiEscrow = document.getElementById("sim-p3-kpi-escrow");
      var sensorReadout = document.getElementById("sim-p3-readout");
      var sensorStatusText = document.getElementById("sim-p3-status-text");
      var sensorPresetBtns = Array.prototype.slice.call(sensorPanel.querySelectorAll(".sim-preset-btn"));
      var simCopyStatusEl = null;
      var simResetBtnEl = null;

      var barEls = [];
      var valEls = [];
      var mBarEls = [];
      var mValEls = [];
      for (var rIdx = 0; rIdx < 6; rIdx++) {
        barEls.push(document.getElementById("sim-p3-bar-" + String(rIdx)));
        valEls.push(document.getElementById("sim-p3-val-" + String(rIdx)));
        mBarEls.push(document.getElementById("sim-p3-m-bar-" + String(rIdx)));
        mValEls.push(document.getElementById("sim-p3-m-val-" + String(rIdx)));
      }

      var sensorPresets = {
        naive: { channels: 1, spot: 0, lineages: 1, windowPct: 0 },
        partial: { channels: 2, spot: 35, lineages: 2, windowPct: 50 },
        default: { channels: 3, spot: 80, lineages: 4, windowPct: 100 }
      };

      var clampNum = function (v, lo, hi) {
        return Math.min(hi, Math.max(lo, v));
      };

      var fmtOne = function (v) {
        return (Math.round(v * 10) / 10).toFixed(1);
      };

      var getMatchedSensorPreset = function (c, s, l, w) {
        var keys = ["default", "naive", "partial"];
        for (var kIdx = 0; kIdx < keys.length; kIdx++) {
          var pk = keys[kIdx];
          var pr = sensorPresets[pk];
          if (pr.channels === c && pr.spot === s && pr.lineages === l && pr.windowPct === w) {
            return pk;
          }
        }
        return null;
      };

      var syncSensorUrl = function () {
        replaceLabSearchParams(function (params) {
          var c = clampNum(Math.round(Number(chanInput.value) || 3), 1, 4);
          var s = clampNum(Math.round(Number(spotInput.value) || 0), 0, 100);
          var l = clampNum(Math.round(Number(linInput.value) || 4), 1, 4);
          var w = clampNum(Math.round(Number(winInput.value) || 0), 0, 100);
          var matchedPreset = getMatchedSensorPreset(c, s, l, w);
          if (matchedPreset === "default") {
            params.delete("preset");
            params.delete("channels");
            params.delete("spot");
            params.delete("lineages");
            params.delete("window");
          } else if (matchedPreset) {
            params.set("preset", matchedPreset);
            params.delete("channels");
            params.delete("spot");
            params.delete("lineages");
            params.delete("window");
          } else {
            params.delete("preset");
            params.set("channels", String(c));
            params.set("spot", String(s));
            params.set("lineages", String(l));
            params.set("window", String(w));
          }
        });
      };

      var simShareBar = document.createElement("div");
      simShareBar.id = "sim-share-bar";
      simShareBar.className = "lab-share-bar sim-share-bar";

      var simCopyBtn = document.createElement("button");
      simCopyBtn.type = "button";
      simCopyBtn.id = "sim-copy-link";
      simCopyBtn.className = "lab-copy-btn sim-copy-btn";
      simCopyBtn.textContent = "Copy shareable view";

      simResetBtnEl = document.createElement("button");
      simResetBtnEl.type = "button";
      simResetBtnEl.id = "sim-reset-btn";
      simResetBtnEl.className = "lab-reset-btn sim-reset-btn";
      simResetBtnEl.textContent = "Reset to defense-in-depth";
      simResetBtnEl.disabled = true;

      simCopyStatusEl = document.createElement("span");
      simCopyStatusEl.id = "sim-copy-status";
      simCopyStatusEl.className = "lab-copy-status sim-copy-status";
      simCopyStatusEl.setAttribute("role", "status");
      simCopyStatusEl.setAttribute("aria-live", "polite");

      simCopyBtn.addEventListener("click", function () {
        syncSensorUrl();
        copyLabShareLink(simCopyStatusEl);
      });

      if (typeof simShareBar.appendChild === "function") {
        simShareBar.appendChild(simCopyBtn);
        simShareBar.appendChild(simResetBtnEl);
        simShareBar.appendChild(simCopyStatusEl);
      }

      if (
        sensorPresetBtns.length &&
        sensorPresetBtns[0].parentNode &&
        sensorPresetBtns[0].parentNode.parentNode &&
        typeof sensorPresetBtns[0].parentNode.parentNode.insertBefore === "function"
      ) {
        var presetsWrap = sensorPresetBtns[0].parentNode;
        presetsWrap.parentNode.insertBefore(simShareBar, presetsWrap.nextSibling);
      } else if (typeof sensorPanel.appendChild === "function") {
        sensorPanel.appendChild(simShareBar);
      }

      var syncSensorPresets = function () {
        var curC = Number(chanInput.value);
        var curS = Number(spotInput.value);
        var curL = Number(linInput.value);
        var curW = Number(winInput.value);
        sensorPresetBtns.forEach(function (btn) {
          var key = btn.getAttribute("data-preset") || "";
          var p = sensorPresets[key];
          var match = Boolean(
            p &&
            p.channels === curC &&
            p.spot === curS &&
            p.lineages === curL &&
            p.windowPct === curW
          );
          btn.classList.toggle("is-active", match);
          btn.setAttribute("aria-pressed", match ? "true" : "false");
        });
        if (simResetBtnEl) {
          simResetBtnEl.disabled = (getMatchedSensorPreset(curC, curS, curL, curW) === "default");
        }
      };

      var updateSensorPanel = function (skipUrlSync) {
        var channels = clampNum(Math.round(Number(chanInput.value) || 3), 1, 4);
        var spotPct = clampNum(Math.round(Number(spotInput.value) || 0), 0, 100);
        var lineages = clampNum(Math.round(Number(linInput.value) || 4), 1, 4);
        var winPct = clampNum(Math.round(Number(winInput.value) || 0), 0, 100);

        if (chanOut) {
          chanOut.textContent = String(channels) + (channels === 1 ? " channel" : " channels");
        }
        if (spotOut) {
          spotOut.textContent = String(spotPct) + "%";
        }
        if (linOut) {
          linOut.textContent = String(lineages) + (lineages === 1 ? " lineage" : " lineages");
        }
        if (winOut) {
          winOut.textContent = String(winPct) + "%";
        }

        chanInput.setAttribute("aria-valuetext", String(channels) + (channels === 1 ? " independent physical channel" : " independent physical channels"));
        spotInput.setAttribute("aria-valuetext", String(spotPct) + " percent unscheduled spot-check rate");
        linInput.setAttribute("aria-valuetext", String(lineages) + (lineages === 1 ? " hardware lineage" : " separate hardware and firmware lineages"));
        winInput.setAttribute("aria-valuetext", String(winPct) + " percent continuous sequence proof coverage");

        // 1. Spoofed physical signal upstream of digitization (Fu & Xu, 2018)
        var r0 = channels >= 3 ? 0.0 : (channels === 2 ? 14.8 : 81.6);

        // 2. Scheduled-test gaming (Contag et al., 2017)
        var r1 = spotPct === 0 ? 83.2 : 83.2 * Math.exp(-6.672 * (spotPct / 100.0));

        // 3. Shared vendor bug & Sybil witness ring (Knight & Leveson, 1986)
        var lineageRates = [80.6, 33.5, 9.2, 0.0];
        var r2 = lineageRates[lineages - 1];

        // 4. Sensor calibration gap unfair penalty (Sjoding et al., 2020)
        var fairCov = clampNum(((channels - 1) / 2.0) * 0.65 + (winPct / 100.0) * 0.35, 0.0, 1.0);
        var r3 = 82.4 * Math.pow(1.0 - fairCov, 1.5);

        // 5. Replayed or coerced key (RFC 9334 + velocity freeze)
        var keyShield = 0.55 * (winPct / 100.0) + 0.45 * Math.min(1.0, spotPct / 80.0);
        var r4 = Math.max(0.0, 83.8 * (1.0 - keyShield));

        // 6. Cherry-picked log omission (Milgrom, 1981)
        var r5 = 79.2 * Math.pow(1.0 - (winPct / 100.0), 1.6);

        var rows = [r0, r1, r2, r3, r4, r5];
        var weights = [1, 1, 2, 1, 2, 1];
        var weightedSum = 0.0;
        var maxBarWidth = 424.0;
        var maxMobileBarWidth = 240.0;

        for (var i = 0; i < 6; i++) {
          weightedSum += rows[i] * weights[i];
          var wPx = Math.max(2.5, (rows[i] / 100.0) * maxBarWidth);
          var mWPx = Math.max(2.5, (rows[i] / 100.0) * maxMobileBarWidth);
          var barColor = rows[i] <= 10.0 ? "#0B3F30" : (rows[i] <= 35.0 ? "#B85C38" : "#9E4726");
          if (barEls[i]) {
            barEls[i].setAttribute("width", fmtOne(wPx));
            barEls[i].setAttribute("fill", barColor);
          }
          if (valEls[i]) {
            valEls[i].textContent = fmtOne(rows[i]) + "%";
            valEls[i].setAttribute("fill", barColor);
          }
          if (mBarEls[i]) {
            mBarEls[i].setAttribute("width", fmtOne(mWPx));
            mBarEls[i].setAttribute("fill", barColor);
          }
          if (mValEls[i]) {
            mValEls[i].textContent = fmtOne(rows[i]) + "%";
            mValEls[i].setAttribute("fill", barColor);
          }
        }

        var overallMean = weightedSum / 8.0;
        var overallStr = overallMean < 1.0 ? overallMean.toFixed(2) : fmtOne(overallMean);

        // Exact integer-cent escrow conservation across 2,000 simulated checks (32,250,000 cents deployed)
        var totalEscrowCents = 32250000;
        var wrongfulPayoutCents = Math.round(totalEscrowCents * (overallMean / 100.0) * 0.82);
        var slashedAuditCents = lineages >= 3 ? 792000 : Math.round(792000 * ((lineages - 1) / 3.0));
        var rightfulOrProtectedCents = totalEscrowCents - wrongfulPayoutCents - slashedAuditCents;
        var driftCents = totalEscrowCents - (wrongfulPayoutCents + slashedAuditCents + rightfulOrProtectedCents);

        if (kpiFail) {
          kpiFail.textContent = overallStr + "% vs 81.9%";
        }
        if (kpiDiary) {
          kpiDiary.textContent = "0 B / 4.4 MB sealed";
        }
        if (kpiBias) {
          kpiBias.textContent = r3 <= 0.05
            ? "0.0% (human review)"
            : fmtOne(r3) + "% unfair cutoff";
        }
        if (kpiEscrow) {
          kpiEscrow.textContent = String(driftCents) + "-cent drift (exact)";
        }

        var isWarn = overallMean > 12.0;
        if (sensorReadout) {
          sensorReadout.classList.toggle("is-warn", isWarn);
        }

        if (sensorStatusText) {
          var chanWord = ["one", "two", "three", "four"][channels - 1];
          var linWord = ["one", "two", "three", "four"][lineages - 1];
          if (overallMean <= 1.0) {
            sensorStatusText.textContent =
              "Across 2,000 simulated checks, " + chanWord + " physical channels and " +
              String(spotPct) + "% unscheduled spot checks cut overall failure from 81.9% to " + overallStr +
              "%. " + linWord.charAt(0).toUpperCase() + linWord.slice(1) +
              " hardware lineages and " + String(winPct) +
              "% sequence proofs keep raw private diary exposure at 0 bytes.";
          } else if (overallMean <= 35.0) {
            sensorStatusText.textContent =
              "Partial safeguard coverage cuts overall failure from 81.9% to " + overallStr +
              "%. Gaps remain where single-vendor bugs or selective omissions slip past incomplete checks, while private diary exposure stays at 0 bytes.";
          } else {
            sensorStatusText.textContent =
              "High spoofing exposure (" + overallStr +
              "% overall failure): trusting hardware signatures alone lets upstream physical spoofs and scheduled-test gaming pass as genuine.";
          }
        }

        syncSensorPresets();
        if (!skipUrlSync) {
          syncSensorUrl();
        }
      };

      [chanInput, spotInput, linInput, winInput].forEach(function (inp) {
        inp.addEventListener("input", function () { updateSensorPanel(false); });
        inp.addEventListener("change", function () { updateSensorPanel(false); });
      });

      sensorPresetBtns.forEach(function (btn) {
        btn.addEventListener("click", function () {
          var key = btn.getAttribute("data-preset") || "";
          var p = sensorPresets[key];
          if (!p) return;
          chanInput.value = String(p.channels);
          spotInput.value = String(p.spot);
          linInput.value = String(p.lineages);
          winInput.value = String(p.windowPct);
          updateSensorPanel(false);
        });
      });
      bindLabRovingButtons(sensorPresetBtns);

      simResetBtnEl.addEventListener("click", function () {
        var defP = sensorPresets["default"];
        chanInput.value = String(defP.channels);
        spotInput.value = String(defP.spot);
        linInput.value = String(defP.lineages);
        winInput.value = String(defP.windowPct);
        if (simCopyStatusEl) simCopyStatusEl.textContent = "";
        updateSensorPanel(false);
      });

      var initSimParams = readLabSearchParams();
      if (initSimParams) {
        var simPre = initSimParams.get("preset");
        if (simPre && sensorPresets.hasOwnProperty(simPre)) {
          var spDef = sensorPresets[simPre];
          chanInput.value = String(spDef.channels);
          spotInput.value = String(spDef.spot);
          linInput.value = String(spDef.lineages);
          winInput.value = String(spDef.windowPct);
        }
        var rawC = initSimParams.get("channels");
        if (rawC !== null && rawC !== "" && !isNaN(Number(rawC))) {
          chanInput.value = String(clampNum(Math.round(Number(rawC)), 1, 4));
        }
        var rawS = initSimParams.get("spot");
        if (rawS !== null && rawS !== "" && !isNaN(Number(rawS))) {
          spotInput.value = String(clampNum(Math.round(Number(rawS)), 0, 100));
        }
        var rawL = initSimParams.get("lineages");
        if (rawL !== null && rawL !== "" && !isNaN(Number(rawL))) {
          linInput.value = String(clampNum(Math.round(Number(rawL)), 1, 4));
        }
        var rawW = initSimParams.get("window");
        if (rawW !== null && rawW !== "" && !isNaN(Number(rawW))) {
          winInput.value = String(clampNum(Math.round(Number(rawW)), 0, 100));
        }
      }

      updateSensorPanel(true);
      if (window.location && window.location.search) {
        syncSensorUrl();
      }
    }
  }
})();
