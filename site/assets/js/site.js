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
    return;
  }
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

  // Close the mobile menu after choosing a link.
  var mobile = document.querySelector(".mobile-nav");
  if (mobile) {
    mobile.addEventListener("click", function (e) {
      if (e.target && e.target.tagName === "A") mobile.removeAttribute("open");
    });
  }
})();
