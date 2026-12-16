# cintnet.org ORG site

The foundation site: vision, research, labs, blog, about, get involved and policy pages. Specs: `E:\CIN\specs\03-SITEMAP-AND-PAGE-SCHEMATICS-SPEC.md`, `E:\CIN\specs\org\requirements-and-tasks.md`, and the voice guide `E:\CIN\specs\org\voice.md`.

## Layout

- `content/` holds one HTML fragment per page, with front-matter (`title`, `description`, `reader`, `takeaway`, `template`; articles also need `date`, `category`, `minutes`, `lede`).
- `assets/` holds CSS, JS (progressive enhancement only; the site works without it) and illustrations.
- `build.py` renders everything into `dist/` and fails on: missing front-matter, money, token or royalty claims, internal codes, research jargon outside "For researchers" asides, broken internal links and unsafe JS.

## Commands

```
python site/build.py              # build and check
python site/build.py --serve      # build, then preview at http://localhost:8080
python -m unittest discover -s site
```

## Adding or rewriting a blog post

Follow the **10-Rule Frontier Columnist Flow** in `E:\CIN\specs\org\voice.md` and `.agents/skills/humanizer/SKILL.md`: open inside real sourced institutional friction (no parables or verbatim lede echoes), report facts neutrally before critiquing (zero loaded physical verbs like *"welded shut"*, zero inanimate personification, zero coined euphemisms like *"steering hub"*), unpack `2–4` earned technical concepts Phenomenon-First with zero mid-sentence `<strong>` flashcards, delete redundant prose-echoing figures, preserve original YAML `date:` and `order:` on rewrites, and verify with `python site/build.py`, `python E:\CIN\loop\humanizer_audit.py`, and `python E:\CIN\loop\prose_style_perturbation_engine.py check <path> --gate`.

## Cutover (steward gate, not done yet)

1. Add a hosting target for `site/dist`, for example `"target": "org", "public": "site/dist"` in `firebase.json`, and map it to the site currently serving `cintnet.org` in `.firebaserc`.
2. Preview first: `firebase hosting:channel:deploy preview --only org`.
3. Create a new Firebase hosting site for `horizon.cintnet.org`, move the frozen portal there under `/legacy/`, and add the custom domain (DNS record).
4. Deploy `org` to `cintnet.org`.
