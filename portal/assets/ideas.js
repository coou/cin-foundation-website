// Ideas and discussion. Everyone can read; signed-in people can post, vote and comment.
// The agents read every idea every hour; their response (and anything they hid) is in /data/idea-status.json.
import { backend, mountAuth, signIn, el, getJSON, ago } from './portal.js?v=26';
import { collection, addDoc, getDocs, query, orderBy, limit, serverTimestamp, doc, setDoc, deleteDoc, getCountFromServer, getDoc }
  from 'https://www.gstatic.com/firebasejs/10.12.2/firebase-firestore.js';
import { IDEA_CATEGORIES, IDEA_STATUSES, filterIdeas, searchIdeas, sortIdeas, calculateCategoryCounts, validateIdeaSubmission } from './ideas-logic.js?v=26';
import {
  COMMUNITY_QUEST_TEMPLATES,
  exportCommunityQuestSpecAsync,
  verifyCommunityQuestSpec
} from './who-am-i-engine.js?v=26';

let user = null, db = null, status = {};
let allIdeas = [];
let activeCategory = 'all';
let searchQuery = '';
let sortBy = 'newest';
let renderGeneration = 0;
let loadGen = 0;
const TAKING_A_WHILE_MSG = 'Ideas are taking a while to load. Check your connection, or check back shortly.';

const list = document.getElementById('ideas');
const form = document.getElementById('idea-form');
const note = document.getElementById('form-note');
const filterHost = document.getElementById('category-filters');
const searchInput = document.getElementById('search-ideas');
const sortSelect = document.getElementById('sort-ideas');

function when(ts) {
  if (!ts) return '';
  if (typeof ts === 'string') return ago(ts);
  return ts.toDate ? ago(ts.toDate().toISOString()) : '';
}

function renderFilterBar(counts) {
  if (!filterHost) return;
  filterHost.textContent = '';
  const filterKeys = [
    ['all', 'All'],
    ['safety', 'Safe AI'],
    ['collective', 'Deciding together'],
    ['value', 'Value'],
    ['simulation', 'Simulations'],
    ['forecast', 'Forecasting'],
    ['interface', 'Your agent'],
    ['other', 'Other'],
  ];

  for (const [key, label] of filterKeys) {
    const btn = el('button', 'filter-pill');
    btn.type = 'button';
    btn.setAttribute('aria-pressed', String(activeCategory === key));
    btn.append(
      document.createTextNode(label + ' '),
      el('span', 'pill-count', String(counts[key] || 0))
    );
    btn.onclick = () => {
      if (activeCategory === key) return;
      activeCategory = key;
      renderFilterBar(counts);
      renderIdeaList();
    };
    filterHost.appendChild(btn);
  }
}

async function renderIdeaList(callingGen) {
  const gen = ++renderGeneration;
  const filtered = filterIdeas(allIdeas, activeCategory, searchQuery, sortBy);
  if (!list) return;

  if (!filtered.length) {
    if (gen !== renderGeneration || (callingGen !== undefined && callingGen !== loadGen)) return;
    const emptyMsg = searchQuery
      ? `No ideas matching "${searchQuery}". Try a different keyword or category.`
      : (activeCategory === 'all'
        ? 'No ideas yet. Be the first.'
        : 'No ideas in this category yet. Be the first to post one.');
    list.replaceChildren(el('p', 'muted', emptyMsg));
    return;
  }

  const frag = document.createDocumentFragment();
  for (const item of filtered) {
    const cardEl = await card(item.id, item.data, item.status, item);
    if (gen !== renderGeneration || (callingGen !== undefined && callingGen !== loadGen)) return;
    frag.appendChild(cardEl);
  }

  if (gen !== renderGeneration || (callingGen !== undefined && callingGen !== loadGen)) return;
  list.replaceChildren(frag);
}

async function buildFallbackIdeas() {
  const upd = await getJSON('/data/updates.json').catch(() => ({ updates: [] }));
  const items = Array.isArray(upd.updates) ? upd.updates.slice(0, 8) : [];
  const kindToCat = {
    software: 'interface',
    simulation: 'simulation',
    research: 'safety',
    site: 'collective',
    community: 'value'
  };
  return items.map((u, idx) => ({
    id: u.id || `shipped-${idx}`,
    data: {
      title: u.title,
      body: u.summary,
      category: kindToCat[u.kind] || 'safety',
      authorName: 'CIN Agent & Community Stream',
      createdAt: u.at
    },
    status: {
      status: 'done',
      note: u.link ? `Shipped & live at ${u.link}` : 'Verified and merged into the public network.'
    },
    voteCount: 0
  }));
}

async function load() {
  const gen = ++loadGen;
  try {
    status = await getJSON('/data/idea-status.json');
    if (gen !== loadGen) return;
    const b = await backend();
    if (gen !== loadGen) return;
    if (!b) {
      allIdeas = await buildFallbackIdeas();
      if (gen !== loadGen) return;
      const counts = calculateCategoryCounts(allIdeas);
      renderFilterBar(counts);
      await renderIdeaList(gen);
      return;
    }
    db = b.db;
    let snap;
    try {
      snap = await getDocs(query(collection(db, 'ideas'), orderBy('createdAt', 'desc'), limit(100)));
    } catch (e) {
      allIdeas = await buildFallbackIdeas();
      if (gen !== loadGen) return;
      const counts = calculateCategoryCounts(allIdeas);
      renderFilterBar(counts);
      await renderIdeaList(gen);
      return;
    }
    if (gen !== loadGen) return;

    allIdeas = snap.docs.map((d) => ({
      id: d.id,
      data: d.data(),
      status: status[d.id] || {},
      voteCount: typeof d.data().voteCount === 'number' ? d.data().voteCount : 0
    }));

    if (!allIdeas.length) {
      allIdeas = await buildFallbackIdeas();
    }
    if (gen !== loadGen) return;

    const counts = calculateCategoryCounts(allIdeas);
    renderFilterBar(counts);
    await renderIdeaList(gen);
  } catch (err) {
    if (gen !== loadGen) return;
    const box = list || document.getElementById('ideas');
    if (box && box.textContent && box.textContent.trim().startsWith('Loading')) {
      box.textContent = TAKING_A_WHILE_MSG;
    }
  }
}

async function card(id, it, s, itemRef = null) {
  const c = el('article', 'card idea');
  const meta = el('div', 'meta');
  meta.appendChild(el('span', 'tag', IDEA_CATEGORIES[it.category] || it.category));
  if (IDEA_STATUSES[s.status]) meta.appendChild(el('span', 'tag ' + IDEA_STATUSES[s.status][1], IDEA_STATUSES[s.status][0]));
  meta.appendChild(el('span', 'muted', (it.authorName || 'Someone') + ' · ' + when(it.createdAt)));
  c.append(meta, el('h3', null, it.title), el('p', 'body', it.body));
  if (s.note) c.appendChild(el('p', 'notice', 'Our agents: ' + s.note));
  if (!db) return c;

  const row = el('div', 'meta');
  const votes = await getCountFromServer(collection(db, 'ideas', id, 'votes')).then((r) => r.data().count).catch(() => 0);
  if (itemRef) itemRef.voteCount = votes;
  const vote = el('button', 'btn sm vote', '▲ ' + votes);
  let mine = false;
  if (user) mine = (await getDoc(doc(db, 'ideas', id, 'votes', user.uid)).catch(() => null))?.exists() || false;
  vote.setAttribute('aria-pressed', String(mine));
  vote.onclick = async () => {
    if (!user) { vote.title = 'Sign in to vote'; return; }
    const ref = doc(db, 'ideas', id, 'votes', user.uid);
    if (mine) await deleteDoc(ref); else await setDoc(ref, { createdAt: serverTimestamp() });
    mine = !mine;
    const n = parseInt(vote.textContent.slice(2), 10) + (mine ? 1 : -1);
    vote.textContent = '▲ ' + n;
    vote.setAttribute('aria-pressed', String(mine));
    if (itemRef) itemRef.voteCount = n;
  };
  const talk = el('button', 'btn sm', 'Discussion');
  row.append(vote, talk);
  c.appendChild(row);
  const thread = el('div', 'comments');
  thread.hidden = true;
  c.appendChild(thread);
  talk.onclick = () => {
    thread.hidden = !thread.hidden;
    if (!thread.hidden && !thread.dataset.loaded) comments(id, thread);
  };
  return c;
}

async function comments(id, host) {
  host.dataset.loaded = '1';
  host.textContent = '';
  const snap = await getDocs(query(collection(db, 'ideas', id, 'comments'), orderBy('createdAt', 'asc'), limit(200))).catch(() => null);
  (snap ? snap.docs : []).forEach((d) => {
    const x = d.data();
    const p = el('div', 'comment');
    p.append(el('b', null, (x.authorName || 'Someone') + ' · ' + when(x.createdAt)), el('div', null, x.body));
    host.appendChild(p);
  });
  if (user) {
    const f = el('form', 'stack');
    const t = el('textarea');
    t.required = true;
    t.minLength = 2;
    t.maxLength = 2000;
    t.placeholder = 'Add to the discussion';
    const go = el('button', 'btn sm', 'Post');
    f.append(t, go);
    f.onsubmit = async (e) => {
      e.preventDefault();
      go.disabled = true;
      await addDoc(collection(db, 'ideas', id, 'comments'), {
        body: t.value.trim(),
        authorUid: user.uid,
        authorName: (user.displayName || 'Member').slice(0, 60),
        createdAt: serverTimestamp()
      }).then(() => comments(id, host)).catch(() => {
        go.disabled = false;
        f.appendChild(el('p', 'muted', 'That did not post. Comments are 2 to 2,000 characters.'));
      });
    };
    host.appendChild(f);
  } else {
    host.appendChild(el('p', 'muted', 'Sign in to join the discussion.'));
  }
}

if (form) {
  form.onsubmit = async (e) => {
    e.preventDefault();
    if (!user || !db) { note.textContent = 'Sign in first.'; return; }
    const btn = form.querySelector('button[type="submit"]');
    if (btn) btn.disabled = true;
    note.textContent = '';
    const title = form.elements.title.value.trim();
    const body = form.elements.body.value.trim();
    const category = form.elements.category.value;

    const val = validateIdeaSubmission(title, body, category);
    if (!val.ok) {
      note.textContent = val.error;
      if (btn) btn.disabled = false;
      return;
    }

    const data = {
      title,
      body,
      category,
      authorUid: user.uid,
      authorName: (user.displayName || 'Member').slice(0, 60),
      createdAt: serverTimestamp()
    };
    try {
      await addDoc(collection(db, 'ideas'), data);
      form.reset();
      note.textContent = 'Thank you. Our agents read every idea, usually within a few hours.';
      load();
    } catch (err) {
      note.textContent = 'That did not post. Titles are 5 to 120 characters, descriptions 20 to 4,000.';
    }
    if (btn) btn.disabled = false;
  };
}

if (searchInput) {
  searchInput.oninput = () => {
    searchQuery = searchInput.value.trim();
    renderIdeaList();
  };
}

if (sortSelect) {
  sortSelect.onchange = () => {
    sortBy = sortSelect.value;
    renderIdeaList();
  };
}

const here = document.getElementById('signin-here');
if (here) {
  here.onclick = () => {
    const m = document.getElementById('signin-msg');
    m.textContent = '';
    signIn().then((err) => { m.textContent = err; });
  };
}

const loadTimeout = setTimeout(() => {
  const box = document.getElementById('ideas');
  if (box && box.textContent.trim().startsWith('Loading')) {
    box.textContent = 'Ideas are taking a while to load. Check your connection, or check back shortly.';
  }
}, 3500);

load().finally(() => clearTimeout(loadTimeout));

mountAuth((u) => {
  const prevUser = user;
  user = u;
  if (form) {
    const fs = form.querySelector('fieldset');
    if (fs) fs.disabled = !u;
  }
  const hint = document.getElementById('signin-hint');
  if (hint) hint.hidden = !!u;
  if (u || (prevUser && !u)) {
    load();
  }
});


// --- Interactive Community Quest Blueprint Studio (W3C PROV-DM) ---
function initBlueprintStudio() {
  const selTmpl = document.getElementById('blueprint-template-select');
  const inputMetro = document.getElementById('blueprint-metro-input');
  const cardTitle = document.getElementById('blueprint-card-title');
  const cardCategory = document.getElementById('blueprint-card-category');
  const cardPrompt = document.getElementById('blueprint-card-prompt');
  const cardTopology = document.getElementById('blueprint-card-topology');
  const btnGen = document.getElementById('btn-generate-blueprint');
  const btnVerify = document.getElementById('btn-verify-blueprint');
  const btnCopy = document.getElementById('btn-copy-blueprint');
  const statusEl = document.getElementById('blueprint-output-status');

  if (!selTmpl || !btnGen || !statusEl) return;

  let currentSpec = null;

  function updatePreview() {
    const tmplId = selTmpl.value;
    const tmpl = COMMUNITY_QUEST_TEMPLATES.find((t) => t.id === tmplId) || COMMUNITY_QUEST_TEMPLATES[0];
    const metro = (inputMetro && inputMetro.value.trim()) || 'your local community';

    if (cardTitle) cardTitle.textContent = tmpl.title.replace(/\${cityLabel}/g, metro);
    if (cardCategory) cardCategory.textContent = tmpl.category;
    if (cardPrompt) {
      cardPrompt.textContent = tmpl.narrativePrompt.includes(metro)
        ? tmpl.narrativePrompt
        : `${tmpl.narrativePrompt.replace(/\.$/, '')} in ${metro}.`;
    }
    if (cardTopology) cardTopology.textContent = tmpl.topologyId;
    currentSpec = null;
    statusEl.textContent = 'Preview updated. Click Generate W3C PROV-DM Blueprint to compile specification.';
  }

  selTmpl.onchange = updatePreview;
  if (inputMetro) inputMetro.oninput = updatePreview;

  btnGen.onclick = async () => {
    try {
      btnGen.disabled = true;
      statusEl.textContent = 'Computing WebCrypto SHA-256 digest and W3C PROV-DM lineage...';
      const tmplId = selTmpl.value;
      const tmpl = COMMUNITY_QUEST_TEMPLATES.find((t) => t.id === tmplId) || COMMUNITY_QUEST_TEMPLATES[0];
      const metro = (inputMetro && inputMetro.value.trim()) || 'Local Metro';
      const userCtx = { city: metro, country: 'Local Region', governanceModel: 'Cooperative / Municipal' };

      const boundQuest = {
        ...tmpl,
        title: tmpl.title.replace(/\${cityLabel}/g, metro),
        narrativePrompt: tmpl.narrativePrompt.includes(metro)
          ? tmpl.narrativePrompt
          : `${tmpl.narrativePrompt.replace(/\.$/, '')} in ${metro}.`
      };

      currentSpec = await exportCommunityQuestSpecAsync(boundQuest, userCtx);
      statusEl.textContent = `Generated: ${currentSpec.entityType} [ID: ${currentSpec.questId}] | SHA-256: ${currentSpec.sha256Digest.slice(0, 16)}... | Standard: ${currentSpec.standard}`;
    } catch (err) {
      statusEl.textContent = `Blueprint generation failed: ${err.message}`;
    } finally {
      btnGen.disabled = false;
    }
  };

  if (btnVerify) {
    btnVerify.onclick = () => {
      if (!currentSpec) {
        statusEl.textContent = 'Generate a blueprint first before verifying.';
        return;
      }
      const res = verifyCommunityQuestSpec(currentSpec);
      if (res.valid) {
        statusEl.textContent = `Verification PASS: Spec is valid W3C PROV-DM. SHA-256 digest: ${res.sha256Digest.slice(0, 16)}... Steward Gate: Certified.`;
      } else {
        statusEl.textContent = `Verification FAIL: ${res.reason}`;
      }
    };
  }

  if (btnCopy) {
    btnCopy.onclick = async () => {
      if (!currentSpec) {
        statusEl.textContent = 'Generate a blueprint first before copying.';
        return;
      }
      try {
        const text = JSON.stringify(currentSpec, null, 2);
        if (navigator.clipboard && navigator.clipboard.writeText) {
          await navigator.clipboard.writeText(text);
          statusEl.textContent = `Copied W3C PROV-DM blueprint specification (${text.length} chars) to clipboard. Ready for /twin import.`;
        } else {
          statusEl.textContent = `Blueprint JSON (${text.length} chars) generated. Clipboard write unavailable in this context.`;
        }
      } catch (err) {
        statusEl.textContent = `Copy failed: ${err.message}`;
      }
    };
  }

  updatePreview();
}

initBlueprintStudio();
