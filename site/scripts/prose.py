"""Prose gate: catch the rhetorical tics, leaked internal labels, and Goodhart rubric-stuffing
that make cintnet.org read as machine-written.

Counts, per page (body prose only; footnotes, researcher boxes, SVG and styles are skipped):
  staged           staged contrasts: "X isn't A. It's B", "not just A but B", headings shaped "A, not B"
  tics             stock phrases: quiet/quietly, Tuesday scenes, "the trap of", "the real question",
                   "here's the thing", "we don't have all the answers", "we do not pretend", "it turns out"
  aphorism         closing-line maxims: "Real progress is not ...", "True safety is never ..."
  buried           articles only: subject (AI, agents, software...) first named after 150 words,
                   or the front-matter takeaway not stated within the lede + first 150 words
  internal_leak    hard limit 0 for ALL pages: internal L1-L5 layer codes, Layer 1-5: architecture
                   labels, 5-Layer Functional Deliverable, Waymo-grade, Heartbeat Stack, Base Thesis,
                   Title-Case ledger names (Wide Network Ledger, Private Autobiographical Ledger,
                   Public Attestation & Escrow Ledger), or bare ungrounded jargon (Markov blanket,
                   exocortex, teleonomic) in body prose
  rubric_stuffing  hard limit 0 for ALL pages: single everyday paragraph/lede cramming >= 5 distinct
                   ontology-rubric checklist phrases (e.g. "cannot verify physical truth alone",
                   "zero-tool airlock", "expiring capability lease", "dead-man relay",
                   "capacity-backed mutual credit", "40 AI labs and 50 safety groups")
  duplicate_prose  hard limit 0 for ALL pages: verbatim >= 18-word body <p> sentence copy-pasted
                   across two or more distinct pages in site/content/

Ratchet: scripts/prose_baseline.json holds today's counts. An existing page fails if any count
rises above its baseline. A new page fails above NEW_PAGE_LIMITS. Hard-zero gates (internal_leak,
rubric_stuffing, duplicate_prose) are always enforced at 0 regardless of baseline.
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTENT = HERE.parent / "content"
BASELINE = HERE / "prose_baseline.json"
NEW_PAGE_LIMITS = {
    "staged": 1,
    "tics": 0,
    "aphorism": 0,
    "buried": 0,
    "internal_leak": 0,
    "rubric_stuffing": 0,
    "duplicate_prose": 0,
}
HARD_ZERO_KEYS = frozenset({"internal_leak", "rubric_stuffing", "duplicate_prose"})
RUBRIC_STUFFING_MIN_HITS = 5
RUBRIC_STUFFING_PAIR_MIN_HITS = 5
DUPLICATE_SENTENCE_MIN_WORDS = 18

PATTERNS = {
    "staged": [
        re.compile(r"\b(?:isn['’]t|is not|aren['’]t|are not|wasn['’]t|was not)\b[^.!?<]{0,70}[.;]\s+(?:it|they|that|this)(?:['’]s| is| are| was)\b", re.I),
        re.compile(r"\bnot (?:just|only|merely|simply)\b[^.?!]{1,90}\bbut\b", re.I),
        re.compile(r"\b(?:is|are) not about\b[^.?!]{3,80}[.;,]\s*(?:it|they)(?:['’]s| is| are)\b", re.I),
    ],
    "tics": [
        re.compile(r"\bquiet(?:ly)?\b", re.I),
        re.compile(r"\bTuesday\b"),
        re.compile(r"\bthe trap of\b", re.I),
        re.compile(r"\bthe (?:real|deeper|true) (?:question|problem|issue|lesson)\b", re.I),
        re.compile(r"\bhere['’]s the (?:thing|catch|twist)\b", re.I),
        re.compile(r"\bwe (?:don['’]t|do not) have all the answers\b", re.I),
        re.compile(r"\bwe (?:do not|don['’]t) pretend\b", re.I),
        re.compile(r"\bit turns out\b", re.I),
    ],
    "aphorism": [
        re.compile(r"\b(?:Real|True|Genuine|Lasting) [a-z]+ (?:is|are) (?:not|never|rarely)\b"),
        re.compile(r"\bthe (?:loudest|quietest|smallest|humblest) [a-z]+ is (?:rarely|often|always)\b", re.I),
    ],
    "internal_leak": [
        re.compile(r"\bL[1-5]\b(?!\s*(?i:cache|(?:instruction|data)\s+cache|/\s*L[1-3]\s+cache))"),
        re.compile(
            r"\bLayer\s+[1-5]\s*:(?!\s*(?:Public\s+libraries|Co-operatives\s+and\s+municipal|Personal\s+devices\s+at\s+the\s+edge))",
            re.I,
        ),
        re.compile(r"\b5-Layer\s+Functional\s+Deliverable\b", re.I),
        re.compile(r"\bWaymo-grade\b|\bWaymo\s+like\s+hardware\b", re.I),
        re.compile(r"\bHeartbeat\s+Stack\b", re.I),
        re.compile(r"\bBase\s+Thesis\b", re.I),
        re.compile(r"\bWide\s+Network\s+Ledger\b|\bwide\s+network\s+ledger\b"),
        re.compile(r"\b(?:Private|Public)\s+Ledger\b"),
        re.compile(
            r"\bPrivate\s+Autobiographical\s+Ledger\b|\bPublic\s+Attestation\s+(?:&|and)\s+Escrow\s+Ledger\b"
        ),
        re.compile(r"\b(?:40|forty)\s+AI\s+lab\s+and\b", re.I),
        re.compile(r"\bplay\s+shared\s+horizon\b|\bplay\s+a\s+four-turn\b|\bchoose\s+your\s+character\b", re.I),
        re.compile(r"\bMarkov\s+[Bb]lankets?\b", re.I),
        re.compile(r"\bexocortex(?:es)?\b|\bexocortices\b", re.I),
        re.compile(r"\bteleonomic\b", re.I),
    ],
}

RUBRIC_STUFFING_PHRASES = [
    re.compile(r"\bcannot\s+verify\s+physical\s+truth\s+alone\b|\banalog\s+gap\b", re.I),
    re.compile(r"\bundivided\s+loyalty\b", re.I),
    re.compile(r"\bhonest\s+uncertainty\b", re.I),
    re.compile(r"\bprivate\s+ledger\b.*\bpublic\s+ledger\b|\bpublic\s+ledger\b.*\bprivate\s+ledger\b", re.I),
    re.compile(r"\bseparate\s+(?:agent\s+)?network(?:\s+for\s+agents)?\b|\bsecond\s+road\s+for\s+agent", re.I),
    re.compile(r"\bselective\s+disclosure\b", re.I),
    re.compile(r"\bzero-tool\s+(?:airlock|reader)\b|\bphysical\s+airlock\b|\bquarantine\s+reader\b", re.I),
    re.compile(r"\bexpiring\s+capability\s+lease\b", re.I),
    re.compile(r"\bdead-man\s+(?:relay|cutoff|interlock)\b", re.I),
    re.compile(r"\bcapacity-backed\s+mutual[- ]credit\b", re.I),
    re.compile(r"\b(?:40|forty)(?:\s+main)?\s+ai\s+labs?\s+and\s+(?:50|fifty)\s+safety\s+groups?\b", re.I),
    re.compile(r"\bemergent\s+self-rule\b|\bwithout\s+turning\s+it\s+into\s+a\s+currency\b", re.I),
]

HEADING_CONTRAST = re.compile(r"<h[23][^>]*>[^<]{2,60}, not [^<]{2,40}</h[23]>", re.I)
TOPIC = re.compile(r"\b(?:AI|agents?|assistants?|software|algorithms?|bots?|chatbots?|machines?|models?)\b")
STOP = set("""a an the and or but of to in on for with by at as is are be been being it its it's this that these those
we you your our they their them he she his her not no rather than instead more most less very can could should would will
real really just only even also into from about over under when what which who whom how why where while than then so
do does did done has have had make makes made one ones own any every each some all many much such through without within
there here other others people person thing things way ways""".split())

_SENTENCE_CACHE: dict[str, set[str]] | None = None


def split_doc(text: str):
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n(.*)", text, re.S)
    fm, body = (m.group(1), m.group(2)) if m else ("", text)
    meta = {}
    for line in fm.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, body


def prose_html(body: str) -> str:
    body = re.split(r"<h2[^>]*>\s*(?:Sources|Footnotes|Notes and sources|References|Further reading)\b", body)[0]
    body = re.sub(r"<(style|script|svg|aside|figure)[^>]*>.*?</\1>", " ", body, flags=re.S | re.I)
    return re.sub(r'<section class="footnotes".*?</section>', " ", body, flags=re.S)


def plain(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def keys(s: str) -> set[str]:
    return {w[:5] for w in re.findall(r"[a-z']+", s.lower()) if w not in STOP and len(w) > 3}


def _everyday_blocks(lede: str, ph: str) -> list[str]:
    blocks = [lede.strip()] if lede.strip() else []
    for m in re.finditer(r"<(?:p|li)\b[^>]*>(.*?)</(?:p|li)>", ph, flags=re.S | re.I):
        blk = plain(m.group(1))
        if blk:
            blocks.append(blk)
    return blocks


def _long_paragraph_sentences(ph: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for m in re.finditer(r"<p\b[^>]*>(.*?)</p>", ph, flags=re.S | re.I):
        txt = plain(m.group(1))
        for raw_s in re.split(r"[.!?]+\s+", txt):
            s = raw_s.strip().rstrip(".!?")
            if len(s.split()) >= DUPLICATE_SENTENCE_MIN_WORDS:
                norm = re.sub(r"[^a-z0-9 ]+", "", s.lower()).strip()
                norm = re.sub(r"\s+", " ", norm)
                if norm:
                    out.append((norm, s))
    return out


def build_sentence_index(pages: dict[str, str]) -> dict[str, set[str]]:
    index: dict[str, set[str]] = {}
    for name, raw in pages.items():
        _, body = split_doc(raw)
        ph = prose_html(body)
        for norm, _ in _long_paragraph_sentences(ph):
            index.setdefault(norm, set()).add(name)
    return index


def reset_duplicate_cache() -> None:
    global _SENTENCE_CACHE
    _SENTENCE_CACHE = None


def _get_sentence_index() -> dict[str, set[str]]:
    global _SENTENCE_CACHE
    if _SENTENCE_CACHE is None:
        _SENTENCE_CACHE = build_sentence_index(dict(all_pages())) if CONTENT.exists() else {}
    return _SENTENCE_CACHE


def duplicate_sentences_for(
    name: str, text: str, sentence_index: dict[str, set[str]] | None = None
) -> list[tuple[str, list[str]]]:
    idx = _get_sentence_index() if sentence_index is None else sentence_index
    _, body = split_doc(text)
    ph = prose_html(body)
    dups: list[tuple[str, list[str]]] = []
    seen_norms: set[str] = set()
    for norm, orig in _long_paragraph_sentences(ph):
        if norm in seen_norms:
            continue
        others = sorted(p for p in idx.get(norm, set()) if p != name)
        if others:
            seen_norms.add(norm)
            dups.append((orig, others))
    return dups


def stuffed_blocks_for(text: str) -> list[tuple[int, str]]:
    meta, body = split_doc(text)
    ph = prose_html(body)
    out: list[tuple[int, str]] = []
    blocks = _everyday_blocks(meta.get("lede", ""), ph)
    for blk in blocks:
        hit_count = sum(1 for rx in RUBRIC_STUFFING_PHRASES if rx.search(blk))
        if hit_count >= RUBRIC_STUFFING_MIN_HITS:
            out.append((hit_count, blk))
    p_blocks = [plain(m.group(1)) for m in re.finditer(r"<p\b[^>]*>(.*?)</p>", ph, flags=re.S | re.I)]
    p_blocks = [b for b in p_blocks if b]
    for i in range(len(p_blocks) - 1):
        h1 = {idx for idx, rx in enumerate(RUBRIC_STUFFING_PHRASES) if rx.search(p_blocks[i])}
        h2 = {idx for idx, rx in enumerate(RUBRIC_STUFFING_PHRASES) if rx.search(p_blocks[i + 1])}
        union_hits = len(h1 | h2)
        if len(h1) >= 2 and len(h2) >= 2 and union_hits >= RUBRIC_STUFFING_PAIR_MIN_HITS:
            out.append((union_hits, f"{p_blocks[i]} / {p_blocks[i + 1]}"))
    return out


def measure(
    text: str,
    *,
    name: str = "",
    sentence_index: dict[str, set[str]] | None = None,
) -> dict:
    meta, body = split_doc(text)
    ph = prose_html(body)
    lede = meta.get("lede", "")
    prose = (lede + " " + plain(ph)).strip()
    counts = {k: sum(len(rx.findall(prose)) for rx in rxs) for k, rxs in PATTERNS.items()}
    counts["staged"] += len(HEADING_CONTRAST.findall(ph))
    counts["buried"] = 0
    if meta.get("template") == "article":
        m = TOPIC.search(prose)
        if not m or len(prose[:m.start()].split()) > 150:
            counts["buried"] += 1
        tk = keys(meta.get("takeaway", ""))
        if tk:
            opening = " ".join(prose.split()[: len(lede.split()) + 150])
            if len(keys(opening) & tk) < max(3, round(len(tk) * 0.3)):
                counts["buried"] += 1
    counts["rubric_stuffing"] = len(stuffed_blocks_for(text))
    counts["duplicate_prose"] = (
        len(duplicate_sentences_for(name, text, sentence_index)) if (name or sentence_index is not None) else 0
    )
    return counts


def load_baseline() -> dict:
    return json.loads(BASELINE.read_text(encoding="utf-8")) if BASELINE.exists() else {}


def check_text(
    name: str,
    text: str,
    baseline: dict,
    *,
    sentence_index: dict[str, set[str]] | None = None,
) -> list[str]:
    counts = measure(text, name=name, sentence_index=sentence_index)
    limits = baseline.get(name, NEW_PAGE_LIMITS)
    errs = []
    for k, v in counts.items():
        limit = 0 if k in HARD_ZERO_KEYS else limits.get(k, NEW_PAGE_LIMITS[k])
        if v > limit:
            what = {
                "staged": "staged 'not X, it's Y' contrasts",
                "tics": "stock phrases (quiet, Tuesday, the trap of, the real question...)",
                "aphorism": "closing maxims ('Real X is not...')",
                "buried": "buried point (subject or takeaway missing from the first 150 words)",
                "internal_leak": "internal architecture or ungrounded jargon leak (L1-L5, Layer 1-5:, Waymo-grade, Heartbeat Stack, Base Thesis, Wide Network Ledger, Markov blanket, exocortex, teleonomic)",
                "rubric_stuffing": f"Goodhart rubric-stuffed everyday paragraph(s) (>= {RUBRIC_STUFFING_MIN_HITS} ontology checklist phrases crammed into one block; move protocol jargon to <aside class='for-researchers'>)",
                "duplicate_prose": f"verbatim cross-page duplicate sentence(s) (>= {DUPLICATE_SENTENCE_MIN_WORDS} words repeated across multiple pages)",
            }[k]
            errs.append(f"{name}: {v} {what}, limit {limit} (specs/org/voice.md; run scripts/prose.py for details)")
    return errs


def all_pages():
    for f in sorted(CONTENT.rglob("*.html")):
        yield f.relative_to(CONTENT).as_posix(), f.read_text(encoding="utf-8")


def detail(name: str, text: str, sentence_index: dict[str, set[str]] | None = None) -> None:
    meta, body = split_doc(text)
    prose = (meta.get("lede", "") + " " + plain(prose_html(body)))
    for k, rxs in PATTERNS.items():
        for rx in rxs:
            for m in rx.finditer(prose):
                print(f"  {k}: …{prose[max(0, m.start() - 40):m.end() + 40]}…")
    for m in HEADING_CONTRAST.finditer(prose_html(body)):
        print(f"  staged heading: {plain(m.group(0))}")
    for hits, blk in stuffed_blocks_for(text):
        print(f"  rubric_stuffing ({hits} phrases): {blk[:140]}…")
    for orig, others in duplicate_sentences_for(name, text, sentence_index):
        print(f"  duplicate_prose (also in {', '.join(others)}): {orig[:120]}…")


def main(argv: list[str]) -> int:
    pages = dict(all_pages())
    s_idx = build_sentence_index(pages)
    if "--write-baseline" in argv:
        BASELINE.write_text(
            json.dumps({n: measure(t, name=n, sentence_index=s_idx) for n, t in pages.items()}, indent=1, sort_keys=True)
            + "\n",
            encoding="utf-8",
        )
        print(f"baseline written for {len(pages)} pages")
        return 0
    base = load_baseline()
    if "--lower-baseline" in argv:
        for n, t in pages.items():
            if n in base:
                cur = measure(t, name=n, sentence_index=s_idx)
                base[n] = {k: min(base[n].get(k, v), v) for k, v in cur.items()}
        base = {n: v for n, v in base.items() if n in pages}
        BASELINE.write_text(json.dumps(base, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        print("baseline lowered where pages improved")
        return 0
    targets = [a for a in argv if not a.startswith("-")]
    errs = []
    for n, t in pages.items():
        if targets and n not in targets:
            continue
        e = check_text(n, t, base, sentence_index=s_idx)
        errs += e
        if targets:
            print(n, measure(t, name=n, sentence_index=s_idx))
            detail(n, t, sentence_index=s_idx)
    for e in errs:
        print(e)
    total = {k: sum(measure(t, name=n, sentence_index=s_idx)[k] for n, t in pages.items()) for k in NEW_PAGE_LIMITS}
    print(f"{len(errs)} prose problem(s); site totals {total}")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
