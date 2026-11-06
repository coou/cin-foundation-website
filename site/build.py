#!/usr/bin/env python3
"""Build the cintnet.org ORG site (specs/org/requirements-and-tasks.md, Spec 03 v2).

Content lives in site/content/ as HTML fragments with a small front-matter block:

    ---
    title: Vision
    description: One sentence for search engines and link previews.
    reader: Who this page is written for.
    takeaway: What they should understand or do after reading.
    template: page            # home | page | article | index
    section: vision           # which nav item is highlighted
    ---
    <p>Body HTML…</p>

Articles also need: date (YYYY-MM-DD), category, minutes, lede, and optionally image and image_alt.

    python site/build.py           # build into site/dist and run every check
    python site/build.py --serve   # build, then serve on http://localhost:8080

The build fails if any requirement check fails (R3 front-matter, R4 plain language,
R5 steward gate, broken internal links, unsafe JS).
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import http.server
import re
import shutil
import socketserver
import sys
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
ASSETS = ROOT / "assets"
DIST = ROOT / "dist"
SITE_URL = "https://cintnet.org"
CONTACT = "contact@collectiveintelligencenetwork.org"

NAV = [("vision", "Vision", "/vision/"), ("research", "Research", "/research/"),
       ("labs", "Labs", "/labs/"), ("blog", "Blog", "/blog/"), ("about", "About", "/about/")]

REQUIRED = ("title", "description", "reader", "takeaway", "template")
ARTICLE_REQUIRED = ("date", "category", "minutes", "lede", "image", "image_alt")  # every post ships with its own illustration

# R5 steward gate: no money, savings, token, royalty or reward promises.
FORBIDDEN = [
    (re.compile(r"\bContribution\s+Tokens?\b", re.I), "token framing"),
    (re.compile(r"\bMMCT\b"), "token ticker"),
    (re.compile(r"\$\s?[0-9][0-9,]*(\.[0-9]+)?\s*(k|K|/|per)\s*(yr|year|month)?", re.I), "dollar figure"),
    (re.compile(r"\broyalt(y|ies)\b", re.I), "royalty claim"),
    (re.compile(r"\b(airdrop|tokenomics|staking rewards?)\b", re.I), "crypto reward framing"),
]
# R4 plain language: no internal codes, and research coinages only inside "for researchers" asides or footnotes.
INTERNAL_IDS = re.compile(r"\b(?:[DLP]-\d{3,4}|F\d{1,2}|GAP-\d+|Axiom\s*#\d+)\b")
COINAGES = re.compile(r"Markov|Neuro-Symbiont|Isomorphic|We-Ledger|Sensorium|Somatic Witness|Pre-ADC|"
                      r"Data Shapley|Proof-Carrying|Object-Capability|demurrage|TIES-Merging|LoRA", re.I)
EXEMPT_BLOCKS = re.compile(r'<aside class="for-researchers".*?</aside>|<section class="footnotes".*?</section>', re.S)
UNSAFE_JS = (".innerHTML", "outerHTML", "insertAdjacentHTML", "document.write(", "eval(", "new Function(")


# ---------------------------------------------------------------- parsing

def parse(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.S)
    if not m:
        raise SystemExit(f"{path}: missing front-matter block")
    meta = {}
    for line in m.group(1).splitlines():
        if line.strip() and not line.lstrip().startswith("#"):
            k, _, v = line.partition(":")
            meta[k.strip()] = v.split("  #")[0].strip()
    rel = path.relative_to(CONTENT).with_suffix("")
    parts = list(rel.parts)
    if parts[-1] == "index":
        parts = parts[:-1]
    meta["route"] = "/" + "/".join(parts) + ("/" if parts else "")
    meta["body"] = m.group(2)
    meta["src"] = path
    return meta


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def nice_date(d: str) -> str:
    return dt.date.fromisoformat(d).strftime("%b %-d, %Y") if sys.platform != "win32" else \
        dt.date.fromisoformat(d).strftime("%b %#d, %Y")


# ---------------------------------------------------------------- templates

def header(active: str) -> str:
    cur = ' aria-current="page"'
    links = "".join(
        f'<a href="{href}"{cur if key == active else ""}>{label}</a>'
        for key, label, href in NAV)
    return f"""<header class="site-header">
  <div class="wrap header-inner">
    <a class="wordmark" href="/" aria-label="Collective Intelligence Network, home">
      <img class="mark" src="/assets/img/logo-192.png" alt="" width="32" height="32">
      <span>Collective Intelligence Network</span>
    </a>
    <nav class="primary" aria-label="Main">{links}</nav>
    <a class="pill pill-dark header-cta" href="/get-involved/">Get involved</a>
    <details class="mobile-nav">
      <summary aria-label="Menu"><span></span><span></span></summary>
      <nav aria-label="Main (mobile)">{links}<a href="/get-involved/">Get involved</a></nav>
    </details>
  </div>
</header>"""


FOOTER = f"""<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="footer-about">
      <p class="footer-name"><img class="footer-mark" src="/assets/img/logo-192.png" alt="" width="28" height="28">Collective Intelligence Network</p>
      <p>An independent research foundation working on one question: as AI grows more capable, how do people keep the ability to see what it is doing, and a say in what it does?</p>
      <p class="muted small">This site is written with the help of AI agents and reviewed by a person. It sets no cookies, runs no analytics and makes no third-party requests.</p>
    </div>
    <nav aria-label="Foundation"><p class="footer-h">Foundation</p>
      <a href="/vision/">Vision</a><a href="/research/">Research</a><a href="/labs/">Labs</a><a href="/blog/">Blog</a><a href="/about/">About</a></nav>
    <nav aria-label="Get involved"><p class="footer-h">Get involved</p>
      <a href="/get-involved/policy/">Policy makers</a><a href="/get-involved/researchers/">Researchers</a><a href="/get-involved/labs/">AI labs</a><a href="/get-involved/builders/">Builders</a><a href="/get-involved/everyone/">Everyone</a></nav>
    <nav aria-label="Policies"><p class="footer-h">Policies</p>
      <a href="/privacy/">Privacy</a><a href="/terms/">Terms</a><a href="/cookies/">Cookies</a><a href="/support/">Support</a><a href="/corrections/">Corrections</a><a href="/contact/">Contact</a></nav>
  </div>
  <div class="wrap footer-base"><span>© {dt.date.today().year} Collective Intelligence Network</span><span>Ottawa, Canada</span></div>
</footer>"""


def page_shell(meta: dict, main: str) -> str:
    title = "Collective Intelligence Network" if meta["route"] == "/" else f'{meta["title"]} · Collective Intelligence Network'
    og_img = f'{SITE_URL}/assets/img/{meta["image"]}' if meta.get("image") else f"{SITE_URL}/assets/img/hero-commons.jpg"
    return f"""<!doctype html>
<html lang="en-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(meta['description'])}">
<link rel="canonical" href="{SITE_URL}{meta['route']}">
<meta property="og:title" content="{esc(meta['title'])}">
<meta property="og:description" content="{esc(meta['description'])}">
<meta property="og:image" content="{og_img}">
<meta property="og:type" content="{'article' if meta['template'] == 'article' else 'website'}">
<meta name="theme-color" content="#FAF3EA">
<link rel="icon" href="/assets/favicon.ico" sizes="any">
<link rel="icon" href="/assets/img/logo-192.png" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/logo-192.png">
<link rel="stylesheet" href="/assets/css/site.css?v={BUILD_ID}">
<script src="/assets/js/site.js?v={BUILD_ID}" defer></script>
</head>
<body class="t-{meta['template']}">
<a class="skip" href="#main">Skip to content</a>
{header(meta.get('section', ''))}
<main id="main">
{main}
</main>
{FOOTER}
</body>
</html>
"""


def figure(meta: dict, cls: str = "art") -> str:
    img = meta.get("image")
    if not img:
        return ""
    if not (ASSETS / "img" / img).exists():
        WARNINGS.append(f"{meta['src'].name}: image {img} not found yet; figure omitted")
        return ""
    return (f'<figure class="{cls} reveal"><img src="/assets/img/{img}" alt="{esc(meta.get("image_alt", ""))}" '
            f'loading="lazy" decoding="async"></figure>')


def post_card(a: dict, tint: int) -> str:
    img = a.get("image")
    pic = (f'<div class="card-art"><img src="/assets/img/{img}" alt="" loading="lazy" decoding="async"></div>'
           if img and (ASSETS / "img" / img).exists() else '<div class="card-art card-art-empty"></div>')
    return f"""<a class="post-card tint-{tint % 5} reveal" href="{a['route']}">
  {pic}
  <div class="card-body"><p class="meta">{esc(a['category'])} · {nice_date(a['date'])}</p>
  <h3>{esc(a['title'])}</h3><p>{esc(a['description'])}</p>
  <span class="read">Read · {esc(a['minutes'])} min</span></div>
</a>"""


def render_article(meta: dict, articles: list[dict]) -> str:
    others = [a for a in articles if a["route"] != meta["route"]][:3]
    recent = "".join(post_card(a, i) for i, a in enumerate(others))
    return f"""<article class="article">
  <header class="article-head wrap-narrow reveal">
    <p class="meta"><a href="/blog/">Blog</a> · {esc(meta['category'])} · {nice_date(meta['date'])} · {esc(meta['minutes'])} min read</p>
    <h1>{esc(meta['title'])}</h1>
    <p class="lede">{meta['lede']}</p>
  </header>
  <div class="wrap-wide">{figure(meta, 'art art-wide')}</div>
  <div class="prose wrap-narrow">
{meta['body']}
  </div>
  <p class="wrap-narrow back"><a href="/blog/">← All articles</a></p>
</article>
<section class="recent wrap"><h2 class="section-h">Recent articles</h2><div class="post-grid">{recent}</div></section>"""


def render_page(meta: dict) -> str:
    eyebrow = f'<p class="eyebrow">{esc(meta["eyebrow"])}</p>' if meta.get("eyebrow") else ""
    lede = f'<p class="lede">{meta["lede"]}</p>' if meta.get("lede") else ""
    head_cls = "page-head head-wide" if meta.get("layout") == "wide" else "page-head"
    return f"""<header class="{head_cls} reveal">{eyebrow}<h1>{esc(meta['title'] if not meta.get('heading') else meta['heading'])}</h1>{lede}</header>
<div class="wrap-wide">{figure(meta, 'art art-wide')}</div>
<div class="page-body">
{meta['body']}
</div>"""


# ---------------------------------------------------------------- checks

def check_page(meta: dict, out_html: str) -> list[str]:
    errs = []
    name = meta["src"].relative_to(CONTENT).as_posix()
    for f in REQUIRED:
        if not meta.get(f):
            errs.append(f"{name}: missing front-matter '{f}' (R3)")
    if meta.get("template") == "article":
        for f in ARTICLE_REQUIRED:
            if not meta.get(f):
                errs.append(f"{name}: article missing '{f}'")
        if meta.get("image") and not (ASSETS / "img" / meta["image"]).exists():
            errs.append(f"{name}: article image assets/img/{meta['image']} not found (generate it per specs/05)")
        if meta.get("image") and (ASSETS / "img" / meta["image"]).exists() and (ASSETS / "img" / meta["image"]).stat().st_size > 300_000:
            errs.append(f"{name}: article image is over 300 KB; compress it (R10)")
    text = meta["body"] + " " + meta.get("lede", "") + " " + meta.get("title", "")
    for rx, why in FORBIDDEN:
        if rx.search(text):
            errs.append(f"{name}: steward gate, {why}: '{rx.search(text).group(0)}' (R5)")
    plain = EXEMPT_BLOCKS.sub("", text)
    for m in INTERNAL_IDS.finditer(plain):
        errs.append(f"{name}: internal code '{m.group(0)}' in public text (R4)")
    for m in COINAGES.finditer(plain):
        errs.append(f"{name}: research term '{m.group(0)}' outside a for-researchers aside or footnote (R4)")
    for p in re.findall(r"<p\b[^>]*>(.*?)</p>", plain, re.S):
        words = len(re.sub(r"<[^>]+>", " ", p).split())
        if words > 95:
            WARNINGS.append(f"{name}: a paragraph has {words} words (voice guide: under ~70)")
    return errs


def check_links(pages: dict[str, str]) -> list[str]:
    errs = []
    routes = set(pages)
    for route, doc in pages.items():
        for href in re.findall(r'(?:href|src)="(/[^"#?]*)', doc):
            if href.startswith("/assets/"):
                if not (ROOT / href.lstrip("/")).exists():
                    errs.append(f"{route}: missing asset {href}")
            elif href not in routes and href + "/" not in routes:
                errs.append(f"{route}: broken internal link {href}")
    return errs


def check_js() -> list[str]:
    errs = []
    for js in (ASSETS / "js").glob("*.js"):
        t = js.read_text(encoding="utf-8")
        for bad in UNSAFE_JS:
            if bad in t:
                errs.append(f"{js.name}: unsafe DOM/JS pattern '{bad}' (R10)")
    return errs


# ---------------------------------------------------------------- build

WARNINGS: list[str] = []
BUILD_ID = dt.datetime.now().strftime("%Y%m%d%H%M")


def build() -> int:
    WARNINGS.clear()
    metas = [parse(p) for p in sorted(CONTENT.rglob("*.html"))]
    articles = [m for m in metas if m.get("template") == "article"]
    articles.sort(key=lambda m: int(m.get("order", 99)))          # within a day, lower order first
    articles.sort(key=lambda m: m["date"], reverse=True)          # newest day first (sort is stable)
    for i, a in enumerate(articles):
        a["section"] = "blog"

    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(ASSETS, DIST / "assets")

    pages: dict[str, str] = {}
    errors: list[str] = []
    for m in metas:
        if m["template"] == "article":
            main = render_article(m, articles)
        elif m["template"] == "home":
            main = m["body"]
        else:
            main = render_page(m)
        main = main.replace("{{recent_posts}}", "".join(post_card(a, i) for i, a in enumerate(articles[:3])))
        main = main.replace("{{all_posts}}", "".join(post_card(a, i) for i, a in enumerate(articles)))
        doc = page_shell(m, main)
        errors += check_page(m, doc)
        pages[m["route"]] = doc
        out = DIST / m["route"].strip("/") / "index.html" if m["route"] != "/" else DIST / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(doc, encoding="utf-8")

    errors += check_links(pages)
    errors += check_js()

    # 404 and sitemap
    nf = {"title": "Page not found", "description": "This page does not exist.", "route": "/404/",
          "template": "page", "section": ""}
    (DIST / "404.html").write_text(page_shell(nf, '<header class="page-head wrap"><h1>We couldn\'t find that page.</h1>'
                                   '<p class="lede">It may have moved while we rebuild the site. <a href="/">Go to the home page</a>.</p></header>'),
                                   encoding="utf-8")
    urls = "".join(f"<url><loc>{SITE_URL}{r}</loc></url>" for r in sorted(pages))
    (DIST / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>', encoding="utf-8")
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")

    for w in WARNINGS:
        print("warn ", w)
    for e in errors:
        print("FAIL ", e)
    print(f"{len(pages)} pages, {len(articles)} articles built into {DIST} — {len(errors)} error(s), {len(WARNINGS)} warning(s)")
    return 1 if errors else 0


def serve(port: int = 8080) -> None:
    handler = partial(http.server.SimpleHTTPRequestHandler, directory=str(DIST))
    with socketserver.TCPServer(("127.0.0.1", port), handler) as httpd:
        print(f"serving {DIST} on http://localhost:{port}")
        httpd.serve_forever()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--serve", action="store_true")
    ap.add_argument("--port", type=int, default=8080)
    a = ap.parse_args()
    code = build()
    if a.serve:
        serve(a.port)
    sys.exit(code)
