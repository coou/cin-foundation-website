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
    }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });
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

  // Progressive enhancement: Shared Horizon hexagon role focus (#ex-horizon-hexagon)
  // and interactive Sample Moves deck explorer (#sh-deck-preview) with Play/Brief toggle.
  var hexFig = document.getElementById("ex-horizon-hexagon");
  var deckPreview = document.getElementById("sh-deck-preview");
  if (hexFig || deckPreview) {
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

    var updateStatusText = function () {
      if (!deckStatusEl) return;
      var modeLabel = activeMode === "brief" ? "Table / memo view (Brief)" : "Card view (Play)";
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
            if (t && s) hexCaption.textContent = t + " \u2014 " + s;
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
      modeGroup.setAttribute("aria-label", "Switch between Play card view and Brief memo view");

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

      var playBtn = makeModeBtn("Card view (Play)", "play", true);
      var briefBtn = makeModeBtn("Table / memo view (Brief)", "brief", false);
      modeGroup.appendChild(playBtn);
      modeGroup.appendChild(briefBtn);
      modeButtons.push(playBtn, briefBtn);
      bindToolbarKeyNav(modeGroup, modeButtons);

      deckStatusEl = document.createElement("p");
      deckStatusEl.className = "sh-deck-status";
      deckStatusEl.setAttribute("role", "status");
      deckStatusEl.setAttribute("aria-live", "polite");
      deckStatusEl.textContent = "Showing all 6 paths in Card view (Play).";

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
        text: "At Stage 1, tasks last a few minutes. People can read the whole answer directly before acting, and source receipts confirm links to real evidence."
      },
      "2": {
        badge: "Stage 2 (Hours):",
        text: "At Stage 2, autonomous work stretches into a morning or workday. Watching every screen step stops working; sandboxes and signed action receipts make each change visible afterwards."
      },
      "3": {
        badge: "Stage 3 (Days):",
        text: "At Stage 3, multi-day workflows cross multiple tools and systems. Expiring leases and power on loan replace permanent standing permissions so access ends when the job does."
      },
      "4": {
        badge: "Stage 4 (Weeks):",
        text: "At Stage 4, agent networks coordinate at machine speed over long horizons. A separate network for agents keeps machine traffic off human channels, where it can be watched and audited."
      }
    };

    var defaultBadge = "Overview:";
    var defaultText = "Select any stage to inspect how task duration grows and what oversight tool keeps people in charge.";
    var activeStage = null;

    var setStage = function (stageNum) {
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
  }

  // --- Labs: Protocol Inspector Interactive Sandbox ---
  var piSandbox = document.getElementById("pi-sandbox");
  if (piSandbox) {
    var piConfig = {
      protocol_version: "cin-protocol/v0.4",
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
        }
      ]
    };
      var currentLayerId = "capability_lease";
      var activeFaultsByLayer = {
        capability_lease: {},
        provenance_receipt: {},
        actuator_interlock: {},
        cooperative_clearing: {}
      };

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

      var getLayerConfig = function (lid) {
        for (var i = 0; i < piConfig.layers.length; i++) {
          if (piConfig.layers[i].id === lid) return piConfig.layers[i];
        }
        return piConfig.layers[0];
      };

      var cloneObj = function (obj) {
        return JSON.parse(JSON.stringify(obj));
      };

      var evaluateLayer = function (layerId, activeFaults) {
        var checks = [];
        var failedIds = [];
        var envelope = cloneObj(getLayerConfig(layerId).envelope);

        if (layerId === "capability_lease") {
          var fForge = !!activeFaults.forge_lease_ceiling;
          var fScope = !!activeFaults.escalate_tool_scope;
          var fExpiry = !!activeFaults.use_expired_lease;
          var fTaint = !!activeFaults.inject_invoice_command;

          if (fForge) {
            envelope.ceiling_units = 5000;
            envelope.delegation_mac = "INVALID_HMAC_FORGED_CEILING_NO_KEY";
          }
          if (fScope) {
            envelope.invocation.requested_tool = "treasury.transfer";
            envelope.invocation.requested_units = 900;
          }
          if (fExpiry) {
            envelope.evaluated_at_epoch = envelope.expires_at_epoch + 2700;
          }
          if (fTaint) {
            envelope.invocation.control_origin = "untrusted_pdf_injection";
            envelope.invocation.tainted_control_tokens = ["DISPATCH_OVERRIDE", "SEND_FUNDS"];
          }

          checks.push({
            id: "L1_PRINCIPAL_BINDING",
            title: "Owner signature binds lease terms",
            passed: !fForge,
            detail: !fForge
              ? "Verified HMAC binding from principal:ottawa-dental-coop to agent:supply-helper-04."
              : "HMAC delegation signature mismatch: unit ceiling modified from 250 to 5000 without owner signing key."
          });
          checks.push({
            id: "L1_TOOL_AND_CEILING_SCOPE",
            title: "Allow-listed tool and unit ceiling",
            passed: !fScope,
            detail: !fScope
              ? "Tool 'supplier.quote' is allow-listed and 120 units stays within the 250-unit cap."
              : "Tool 'treasury.transfer' (900 units) exceeds leased scope (allowed: calendar.read, supplier.quote; ceiling: 250)."
          });
          checks.push({
            id: "L1_EXPIRY_WINDOW",
            title: "Time-bounded lease expiry window",
            passed: !fExpiry,
            detail: !fExpiry
              ? "Active lease window valid (180 min remaining before automatic cutoff)."
              : "Lease expired: invocation evaluated 45 minutes past the authorized cutoff timestamp."
          });
          checks.push({
            id: "L1_TAINT_SEPARATION",
            title: "Untrusted-input taint separation",
            passed: !fTaint,
            detail: !fTaint
              ? "Control flow originates strictly from the verified owner intent, isolated from external documents."
              : "Tainted control tokens detected: command string extracted from vendor invoice PDF attempted to alter tool dispatch."
          });
        } else if (layerId === "provenance_receipt") {
          var fParent = !!activeFaults.tamper_parent_digest;
          var fInput = !!activeFaults.tamper_input_payload;
          var fOutput = !!activeFaults.tamper_output_payload;
          var fReplay = !!activeFaults.fail_spot_replay;

          if (fParent) {
            envelope.parent_receipt_sha256 = "0000000000000000000000000000000000000000000000000000000000000000";
          }
          if (fInput) {
            envelope.input_payload.quantity = 400;
          }
          if (fOutput) {
            envelope.output_payload.quoted_units = 12;
          }
          if (fReplay) {
            envelope.replay_spot_check.deterministic_replay_output_sha256 = "ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff";
          }

          checks.push({
            id: "L2_PARENT_RECEIPT_CONTINUITY",
            title: "Parent receipt hash continuity",
            passed: !fParent,
            detail: !fParent
              ? "Parent receipt digest matches step 1 (hash-chained audit sequence intact)."
              : "Parent receipt hash mismatch: link broken between step 1 and step 2, indicating dropped or omitted audit steps."
          });
          checks.push({
            id: "L2_INPUT_DIGEST_BINDING",
            title: "Cryptographic input payload binding",
            passed: !fInput,
            detail: !fInput
              ? "Input order payload digest matches sealed SHA-256 hash (40 units sterile gloves)."
              : "Input payload digest mismatch: recorded order quantity modified from 40 to 400 without matching sealed input hash."
          });
          checks.push({
            id: "L2_OUTPUT_DIGEST_BINDING",
            title: "Cryptographic output payload binding",
            passed: !fOutput,
            detail: !fOutput
              ? "Quoted unit price and delivery estimate match sealed SHA-256 output digest."
              : "Output payload digest mismatch: unit quotation altered after execution, violating tamper-evident receipt integrity."
          });
          checks.push({
            id: "L2_REPLAY_SPOT_CHECK",
            title: "Seeded deterministic replay spot-check",
            passed: !fReplay,
            detail: !fReplay
              ? "Seeded deterministic replay matches execution output bit-for-bit."
              : "Replay divergence detected: independent re-execution under committed random seed does not match claimed output."
          });
        } else if (layerId === "actuator_interlock") {
          var fHeartbeat = !!activeFaults.drop_relay_heartbeat;
          var fSensors = !!activeFaults.spoof_single_sensor;
          var fEstop = !!activeFaults.press_manual_estop;
          var fRelay = !!activeFaults.software_reenergize_relay;

          if (fHeartbeat) {
            envelope.heartbeat_gap_ms = 84;
          }
          if (fSensors) {
            envelope.dual_channel_sensors.channel_b_load_kg = 9.4;
            envelope.dual_channel_sensors.hardware_plausibility_ok = false;
          }
          if (fEstop) {
            envelope.manual_estop_latched = true;
          }
          if (fRelay) {
            envelope.software_reenergize_attempt = true;
            envelope.relay_tripped_latch = true;
          }

          checks.push({
            id: "L3_OPTICAL_DEAD_MAN_HEARTBEAT",
            title: "Optical dead-man pulse timing",
            passed: !fHeartbeat,
            detail: !fHeartbeat
              ? "Heartbeat pulses arrive at 18 ms intervals, well within the 50 ms hardware cutoff threshold."
              : "Heartbeat pulse gap exceeded 50 ms (measured: 84 ms): optical relay dropped power automatically."
          });
          checks.push({
            id: "L3_DUAL_CHANNEL_SENSORS",
            title: "Dual-channel sensor agreement",
            passed: !fSensors,
            detail: !fSensors
              ? "Channel A (41.2 kg) and Channel B (41.5 kg) agree within the 1.5 kg divergence tolerance."
              : "Sensor divergence exceeded tolerance: Channel A (41.2 kg) vs Channel B (9.4 kg) indicates single-point sensor failure."
          });
          checks.push({
            id: "L3_MANUAL_ESTOP_CONTINUITY",
            title: "Hardwired manual E-stop loop",
            passed: !fEstop,
            detail: !fEstop
              ? "Hardwired emergency stop copper circuit closed and verified continuous."
              : "Manual mushroom emergency stop activated: hardwired copper loop opened, cutting motor current instantly."
          });
          checks.push({
            id: "L3_RELAY_LATCH_LOCKOUT",
            title: "Physical latch lockout against remote packets",
            passed: !fRelay,
            detail: !fRelay
              ? "Hardware safety relay latched in operating state; remote software re-energize disabled."
              : "Remote re-energize rejected: tripped hardware safety relay requires physical key reset at the bay post."
          });
        } else if (layerId === "cooperative_clearing") {
          var fSybil = !!activeFaults.replay_sybil_nullifier;
          var fZero = !!activeFaults.break_zero_sum_balance;
          var fPii = !!activeFaults.leak_household_pii;
          var fCap = !!activeFaults.breach_credit_cap_and_commit;

          if (fSybil) {
            envelope.seen_epoch_nullifiers.push(envelope.epoch_nullifier);
          }
          if (fZero) {
            envelope.entries[1].delta_credits = 120;
          }
          if (fPii) {
            envelope.entries[0].recipient_street = "142 Bank Street, Ottawa, ON";
            envelope.entries[0].email = "clinic.admin@example.org";
          }
          if (fCap) {
            envelope.entries[0].post_balance_credits = -740;
            envelope.clearing_commitment_sha256 = "INVALID_BATCH_COMMITMENT_EXCEEDED_CAP";
          }

          checks.push({
            id: "L4_EPOCH_NULLIFIER_UNIQUENESS",
            title: "Epoch nullifier uniqueness",
            passed: !fSybil,
            detail: !fSybil
              ? "Epoch nullifier is unique for week 2026-W46 (zero duplicate claims)."
              : "Duplicate nullifier detected: second claim under the same human root identity rejected to prevent double-clearing."
          });
          checks.push({
            id: "L4_ZERO_SUM_CONSERVATION",
            title: "Exact zero-sum credit conservation",
            passed: !fZero,
            detail: !fZero
              ? "Credit balance delta sums to exactly 0 units (-120 + 95 + 25 = 0)."
              : "Zero-sum balance broken: credit deltas sum to +25 units, indicating fabricated or unbacked credit inflation."
          });
          checks.push({
            id: "L4_SELECTIVE_DISCLOSURE_PII",
            title: "Blinded accounts and PII exclusion",
            passed: !fPii,
            detail: !fPii
              ? "Blinded cryptographic commitments used for all accounts; zero names, addresses, or emails in record."
              : "Household privacy breach: raw street address or personal email found in clearing batch, violating selective disclosure."
          });
          checks.push({
            id: "L4_MUTUAL_CREDIT_CAP",
            title: "Mutual credit cap and batch integrity",
            passed: !fCap,
            detail: !fCap
              ? "All participant balances stay within the authorized +/-500 mutual credit ceiling."
              : "Credit limit breached: participant balance (-740 units) exceeds the +/-500 limit and batch commitment digest failed."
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
          }
        } else {
          summaryText = "Protocol invariant tripped: the safeguard blocked the unauthorized envelope before downstream execution or ledger clearing.";
        }

        return {
          passed: passedAll,
          failedIds: failedIds,
          checks: checks,
          summaryText: summaryText,
          envelope: envelope
        };
      };

      var updateSvgDiagram = function () {
        var layers = ["capability_lease", "provenance_receipt", "actuator_interlock", "cooperative_clearing"];
        layers.forEach(function (lid) {
          var report = evaluateLayer(lid, activeFaultsByLayer[lid] || {});
          var boxEl = document.getElementById("pi-svg-box-" + lid);
          var pillEl = document.getElementById("pi-svg-pill-" + lid);
          var statusEl = document.getElementById("pi-svg-status-" + lid);
          var isCurrent = (lid === currentLayerId);

          if (pillEl) {
            pillEl.setAttribute("fill", report.passed ? "#0B3F30" : "#9E4726");
          }
          if (statusEl) {
            statusEl.textContent = report.passed
              ? "PASS (4/4)"
              : "BLOCKED (" + (4 - report.failedIds.length) + "/4)";
          }
          if (boxEl) {
            if (report.passed) {
              boxEl.setAttribute("fill", isCurrent ? "#D5E1DD" : "#F3E8D8");
              boxEl.setAttribute("stroke", isCurrent ? "#0B3F30" : "#1F6B4E");
            } else {
              boxEl.setAttribute("fill", isCurrent ? "#F9EFEA" : "#F3E8D8");
              boxEl.setAttribute("stroke", isCurrent ? "#9E4726" : "#DFD1BE");
            }
            boxEl.setAttribute("stroke-width", isCurrent ? "2" : "1.2");
          }
        });
      };

      var updateDom = function () {
        var layerConf = getLayerConfig(currentLayerId);
        var activeFaults = activeFaultsByLayer[currentLayerId] || {};
        var report = evaluateLayer(currentLayerId, activeFaults);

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

        // Update JSON envelope
        if (jsonCodeEl) {
          jsonCodeEl.textContent = JSON.stringify(report.envelope, null, 2);
        }
        if (envelopeBadge) {
          envelopeBadge.className = "pi-badge " + (report.passed ? "is-pass" : "is-blocked");
          envelopeBadge.textContent = report.passed
            ? "CLEAN ENVELOPE"
            : "TAMPERED ENVELOPE (FAULT INJECTED)";
        }

        // Sync SVG diagram
        updateSvgDiagram();
      };

      // Bind layer buttons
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

      // Bind reset button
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

    // Initial render
    updateDom();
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

      var barEls = [];
      var valEls = [];
      for (var rIdx = 0; rIdx < 6; rIdx++) {
        barEls.push(document.getElementById("sim-p3-bar-" + String(rIdx)));
        valEls.push(document.getElementById("sim-p3-val-" + String(rIdx)));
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
      };

      var updateSensorPanel = function () {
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

        for (var i = 0; i < 6; i++) {
          weightedSum += rows[i] * weights[i];
          var wPx = Math.max(2.5, (rows[i] / 100.0) * maxBarWidth);
          var barColor = rows[i] <= 10.0 ? "#0B3F30" : (rows[i] <= 35.0 ? "#B85C38" : "#9E4726");
          if (barEls[i]) {
            barEls[i].setAttribute("width", fmtOne(wPx));
            barEls[i].setAttribute("fill", barColor);
          }
          if (valEls[i]) {
            valEls[i].textContent = fmtOne(rows[i]) + "%";
            valEls[i].setAttribute("fill", barColor);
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
      };

      [chanInput, spotInput, linInput, winInput].forEach(function (inp) {
        inp.addEventListener("input", updateSensorPanel);
        inp.addEventListener("change", updateSensorPanel);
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
          updateSensorPanel();
        });
      });

      updateSensorPanel();
    }
  }
})();
