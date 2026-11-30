#!/usr/bin/env python3
"""Headless browser smoke test for the CIN website's interactive pieces.

Standard-library-only verifier that serves `src/` (or `--target site/dist`)
on an ephemeral localhost port with clean URLs, renders the homepage in
headless Chrome or Edge with `--dump-dom` (blocking all non-localhost DNS),
confirms every interactive widget hydrates in the DOM, and verifies that every
internal link from the homepage responds with HTTP 200.

How to run:
    python tools/smoke.py                 # verify src/ (default for L-0104)
    python tools/smoke.py --target site   # verify compiled site/dist/
    python tools/smoke.py --both          # verify both src/ and site/dist/
"""
from __future__ import annotations

import argparse
import functools
import html.parser
import http.server
import os
from pathlib import Path
import re
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.request

REPO_ROOT = Path(__file__).resolve().parents[1]

BROWSER_CANDIDATES = (
    "msedge",
    "chrome",
    "chromium",
    "google-chrome",
    "chromium-browser",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
)


class _CleanUrlHandler(http.server.SimpleHTTPRequestHandler):
    """Serve static directories with clean URLs (.html and /index.html fallback)."""

    def translate_path(self, path: str) -> str:
        raw_path = path.split("?", 1)[0].split("#", 1)[0]
        fs_path = Path(super().translate_path(raw_path))
        if fs_path.is_file():
            return str(fs_path)
        if fs_path.is_dir():
            idx = fs_path / "index.html"
            if idx.is_file():
                return str(idx)
        if not fs_path.suffix:
            html_file = fs_path.with_suffix(".html")
            if html_file.is_file():
                return str(html_file)
            sub_idx = fs_path / "index.html"
            if sub_idx.is_file():
                return str(sub_idx)
        return str(fs_path)

    def log_message(self, format: str, *args: object) -> None:
        return


class _LocalTcpServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def handle_error(self, request: object, client_address: object) -> None:
        # Headless Chrome may close connections immediately after --dump-dom completes.
        return


class _LinkAndScriptCollector(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[str] = []
        self.scripts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if tag == "a" and attr_map.get("href"):
            self.links.append(attr_map["href"])  # type: ignore[arg-type]
        elif tag == "script" and attr_map.get("src"):
            self.scripts.append(attr_map["src"])  # type: ignore[arg-type]


def find_browser() -> str:
    env_bin = os.environ.get("CIN_HEADLESS_BROWSER", "").strip()
    if env_bin and Path(env_bin).exists():
        return env_bin
    for cand in BROWSER_CANDIDATES:
        which_path = shutil.which(cand)
        if which_path:
            return which_path
        if Path(cand).exists():
            return cand
    raise RuntimeError(
        "No Chrome or Edge binary found. Install Edge/Chrome or set CIN_HEADLESS_BROWSER."
    )


def _start_server(serve_dir: Path) -> tuple[_LocalTcpServer, int]:
    handler = functools.partial(_CleanUrlHandler, directory=str(serve_dir))
    server = _LocalTcpServer(("127.0.0.1", 0), handler)
    port = int(server.server_address[1])
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


def dump_dom_localhost(browser_bin: str, url: str, timeout: int = 30) -> str:
    """Render `url` in headless Chrome/Edge while blocking all non-localhost hosts."""
    with tempfile.TemporaryDirectory(prefix="cin-smoke-") as profile_dir:
        cmd = [
            browser_bin,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--disable-background-networking",
            "--disable-component-update",
            "--disable-sync",
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
            f"--user-data-dir={profile_dir}",
            "--virtual-time-budget=4000",
            "--dump-dom",
            url,
        ]
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"Headless browser failed on {url} (exit {proc.returncode}): {proc.stderr[-500:]}"
            )
        if not proc.stdout.strip():
            raise RuntimeError(f"Headless browser returned empty DOM for {url}")
        return proc.stdout


class _SubtreeExtractor(html.parser.HTMLParser):
    """Extract balanced inner HTML for a target `id` attribute."""

    VOID_TAGS = frozenset(
        {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
    )

    def __init__(self, target_id: str) -> None:
        super().__init__(convert_charrefs=False)
        self.target_id = target_id
        self.capturing = False
        self.depth = 0
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if not self.capturing:
            if attr_map.get("id") == self.target_id:
                self.capturing = True
                self.depth = 1
            return
        self.parts.append(self.get_starttag_text() or f"<{tag}>")
        if tag.lower() not in self.VOID_TAGS:
            self.depth += 1

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self.capturing:
            self.parts.append(self.get_starttag_text() or f"<{tag}/>")

    def handle_endtag(self, tag: str) -> None:
        if not self.capturing:
            return
        if tag.lower() in self.VOID_TAGS:
            return
        self.depth -= 1
        if self.depth <= 0:
            self.capturing = False
        else:
            self.parts.append(f"</{tag}>")

    def handle_data(self, data: str) -> None:
        if self.capturing:
            self.parts.append(data)

    def handle_entityref(self, name: str) -> None:
        if self.capturing:
            self.parts.append(f"&{name};")

    def handle_charref(self, name: str) -> None:
        if self.capturing:
            self.parts.append(f"&#{name};")


def _extract_by_id(dom: str, elem_id: str) -> str:
    extractor = _SubtreeExtractor(elem_id)
    extractor.feed(dom)
    return "".join(extractor.parts).strip()


def _check_internal_links(port: int, html_text: str) -> list[str]:
    collector = _LinkAndScriptCollector()
    collector.feed(html_text)
    failures: list[str] = []
    seen_paths: set[str] = set()

    for raw in [*collector.links, *collector.scripts]:
        if raw.startswith(("http://", "https://", "mailto:", "javascript:", "#")):
            continue
        clean = raw.split("#", 1)[0]
        if not clean.startswith("/"):
            clean = "/" + clean
        if clean in seen_paths:
            continue
        seen_paths.add(clean)
        url = f"http://127.0.0.1:{port}{clean}"
        try:
            req = urllib.request.Request(url, method="GET")
            with urllib.request.urlopen(req, timeout=5) as resp:
                if resp.status >= 400:
                    failures.append(f"{clean} returned HTTP {resp.status}")
        except urllib.error.HTTPError as err:
            failures.append(f"{clean} returned HTTP {err.code}")
        except Exception as err:
            failures.append(f"{clean} request failed: {err}")
    return failures


def verify_src(serve_dir: Path, browser_bin: str) -> dict[str, int]:
    """Smoke-test `src/` homepage interactive widgets and internal links."""
    if not (serve_dir / "index.html").is_file():
        raise RuntimeError(f"Missing {serve_dir / 'index.html'}")

    server, port = _start_server(serve_dir)
    try:
        base_url = f"http://127.0.0.1:{port}/"
        with urllib.request.urlopen(base_url, timeout=5) as resp:
            raw_html = resp.read().decode("utf-8", errors="replace")

        dom = dump_dom_localhost(browser_bin, base_url)

        # Verify each interactive piece hydrates in rendered DOM
        hero_svg = _extract_by_id(dom, "hero-d3-alarm-svg")
        bd_scenes = _extract_by_id(dom, "bd-scenes")
        nw_scenes = _extract_by_id(dom, "nw-scenes")
        em_grid = _extract_by_id(dom, "em-grid7")
        hw_svg = _extract_by_id(dom, "hw-svg")
        rl_analogy = _extract_by_id(dom, "rl-analogy")
        fut_grid = _extract_by_id(dom, "fut-grid")

        # Also check /trajectory clean URL hydration (trajectory.js)
        traj_dom = dump_dom_localhost(browser_bin, f"http://127.0.0.1:{port}/trajectory")
        fa_ex_grid = _extract_by_id(traj_dom, "fa-ex-grid")

        checks = {
            "hero_d3_alarm_nodes": len(re.findall(r"<(?:path|rect|circle|line|g)\b", hero_svg, re.I)),
            "boundary_scene_buttons": len(re.findall(r"<button\b", bd_scenes, re.I)),
            "network_scene_buttons": len(re.findall(r"<button\b", nw_scenes, re.I)),
            "everyday_grid_cards": len(re.findall(r'class=["\'][^"\']*\bem-card7\b', em_grid)),
            "opportunity_archetype_buttons": len(re.findall(r'class=["\'][^"\']*\bopp-arch-btn\b', dom)),
            "opportunity_business_cards": len(re.findall(r'class=["\'][^"\']*\bopp-biz-card\b', dom)),
            "risk_lab_bars": len(re.findall(r'class=["\'][^"\']*\brl-bar\b', dom)),
            "risk_lab_analogy_chars": len(re.sub(r"<[^>]+>", "", rl_analogy).strip()),
            "principle_dots": len(re.findall(r'class=["\'][^"\']*\bpr-dot\b', dom)),
            "role_dots": len(re.findall(r'class=["\'][^"\']*\bpv-dot\b', dom)),
            "role_buttons": len(re.findall(r"<button\b", _extract_by_id(dom, "pv-roles"), re.I)),
            "hardware_svg_nodes": len(re.findall(r"<(?:rect|circle|line)\b", hw_svg, re.I)),
            "hardware_list_items": len(re.findall(r"<li\b", _extract_by_id(dom, "hw-list"), re.I)),
            "trajectory_hydrated_items": len(re.findall(r"<(?:article|div|button)\b", fa_ex_grid, re.I)) + len(re.findall(r'id=["\']fa-cone["\']', traj_dom)),
            "live_futures_cards": len(re.findall(r"<article\b", fut_grid, re.I)),
        }

        minimums = {
            "hero_d3_alarm_nodes": 3,
            "boundary_scene_buttons": 2,
            "network_scene_buttons": 2,
            "everyday_grid_cards": 4,
            "opportunity_archetype_buttons": 3,
            "opportunity_business_cards": 1,
            "risk_lab_bars": 2,
            "risk_lab_analogy_chars": 10,
            "principle_dots": 40,
            "role_dots": 8,
            "role_buttons": 4,
            "hardware_svg_nodes": 5,
            "hardware_list_items": 4,
            "trajectory_hydrated_items": 2,
            "live_futures_cards": 1,
        }

        missing = [
            f"{k} (got {checks[k]}, expected >= {req})"
            for k, req in minimums.items()
            if checks[k] < req
        ]
        if missing:
            raise RuntimeError("Interactive widgets failed to hydrate: " + "; ".join(missing))

        # Ensure every static script tag in index.html is present and matches expected count
        collector = _LinkAndScriptCollector()
        collector.feed(raw_html)
        expected_scripts = (
            "d3.v7.min.js",
            "opportunity-demo.js",
            "site.js",
            "risk-lab.js",
            "trajectory.js",
            "network.js",
            "principles.js",
            "all-principles-data.js",
            "everyday.js",
            "power.js",
            "hardware.js",
            "live.js",
        )
        loaded_scripts = " ".join(collector.scripts)
        missing_scripts = [s for s in expected_scripts if s not in loaded_scripts]
        if missing_scripts:
            raise RuntimeError("Missing required homepage <script> tag(s): " + ", ".join(missing_scripts))

        link_failures = _check_internal_links(port, raw_html)
        if link_failures:
            raise RuntimeError("Broken internal routes/assets: " + "; ".join(link_failures))

        return checks
    finally:
        server.shutdown()
        server.server_close()


def verify_site_dist(dist_dir: Path, browser_bin: str) -> dict[str, int]:
    """Smoke-test compiled `site/dist/` (cintnet.org) interactive labs and CSP compliance."""
    if not (dist_dir / "index.html").is_file():
        raise RuntimeError(f"Missing {dist_dir / 'index.html'} (run site/build.py first)")

    server, port = _start_server(dist_dir)
    try:
        routes = (
            "/",
            "/labs/",
            "/labs/sensor-boundary/",
            "/labs/protocol-inspector/",
            "/labs/shared-horizon/",
            "/labs/observatory/",
            "/labs/institutions/",
            "/labs/lab-overlays/",
            "/labs/sovereign-authorities/",
        )
        counts: dict[str, int] = {}
        for route in routes:
            url = f"http://127.0.0.1:{port}{route}"
            with urllib.request.urlopen(url, timeout=5) as resp:
                raw_html = resp.read().decode("utf-8", errors="replace")
            # Check CSP compliance: no executable inline <script> (only application/ld+json allowed)
            for m in re.finditer(r"<script\b([^>]*)>(.*?)</script>", raw_html, re.S | re.I):
                attrs, body = m.group(1), m.group(2).strip()
                if "src=" not in attrs.lower() and "application/ld+json" not in attrs.lower() and body:
                    raise RuntimeError(f"CSP inline executable <script> detected on {route}")
            if route == "/":
                link_failures = _check_internal_links(port, raw_html)
                if link_failures:
                    raise RuntimeError("Broken links from site/dist /: " + "; ".join(link_failures))
            dom = dump_dom_localhost(browser_bin, url)
            counts[route] = len(dom)

        # Verify interactive hydration on key labs pages
        sh_dom = dump_dom_localhost(browser_bin, f"http://127.0.0.1:{port}/labs/shared-horizon/")
        if len(re.findall(r"<button\b", sh_dom, re.I)) < 4:
            raise RuntimeError("/labs/shared-horizon/ interactive controls missing after hydration")
        return counts
    finally:
        server.shutdown()
        server.server_close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Headless smoke test for CIN website interactive pieces.")
    parser.add_argument(
        "--target",
        choices=("src", "site", "both"),
        default="src",
        help="Which site build to verify (default: src for L-0104 compatibility).",
    )
    parser.add_argument("--src-dir", type=Path, default=REPO_ROOT / "src")
    parser.add_argument("--dist-dir", type=Path, default=REPO_ROOT / "site" / "dist")
    args = parser.parse_args(argv)

    browser_bin = find_browser()
    if args.target in ("src", "both"):
        checks = verify_src(args.src_dir, browser_bin)
        print("smoke(src) PASS:", ", ".join(f"{k}={v}" for k, v in sorted(checks.items())))
    if args.target in ("site", "both"):
        counts = verify_site_dist(args.dist_dir, browser_bin)
        print("smoke(site/dist) PASS:", f"{len(counts)} routes verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
