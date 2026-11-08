import test from 'node:test';
import assert from 'node:assert/strict';

// Mock DOM Node supporting DocumentFragment, replaceChildren, appendChild, and textContent
class MockNode {
  constructor(nodeName) {
    this.nodeName = nodeName.toUpperCase();
    this.children = [];
    this._textContent = '';
  }

  get textContent() {
    if (this.nodeName === '#TEXT') return this._textContent;
    if (this.children.length === 0) return this._textContent;
    return this.children.map((c) => c.textContent).join('');
  }

  set textContent(val) {
    this.children = [];
    this._textContent = String(val);
  }

  appendChild(child) {
    if (child.nodeName === '#DOCUMENT-FRAGMENT') {
      const moved = [...child.children];
      child.children = [];
      for (const m of moved) this.children.push(m);
      return child;
    }
    this.children.push(child);
    return child;
  }

  replaceChildren(...newChildren) {
    this.children = [];
    this._textContent = '';
    for (const ch of newChildren) {
      if (ch.nodeName === '#DOCUMENT-FRAGMENT') {
        const moved = [...ch.children];
        ch.children = [];
        for (const m of moved) this.children.push(m);
      } else {
        this.children.push(ch);
      }
    }
  }

  getAttribute() { return null; }
  setAttribute() {}
}

const TAKING_A_WHILE_MSG = 'Ideas are taking a while to load. Check your connection, or check back shortly.';

function createTestHarness(options = {}) {
  const {
    getJSONImpl = async () => ({}),
    backendImpl = async () => ({ db: {} }),
    getDocsImpl = async () => ({
      docs: [
        { id: 'idea-1', data: () => ({ title: 'Idea One', body: 'Body One', category: 'safety', createdAt: '2026-10-15T00:00:00Z' }) },
        { id: 'idea-2', data: () => ({ title: 'Idea Two', body: 'Body Two', category: 'safety', createdAt: '2026-10-15T01:00:00Z' }) }
      ]
    }),
    cardDelayMs = 5
  } = options;

  const list = new MockNode('div');
  list.textContent = 'Loading\u2026';

  let loadGen = 0;
  let renderGeneration = 0;
  let allIdeas = [];
  let status = {};

  async function mockCard(id, data) {
    if (cardDelayMs > 0) {
      await new Promise((r) => setTimeout(r, cardDelayMs));
    }
    const cardEl = new MockNode('article');
    const titleEl = new MockNode('h3');
    titleEl.textContent = data.title;
    cardEl.appendChild(titleEl);
    return cardEl;
  }

  async function renderIdeaList(callingGen) {
    const gen = ++renderGeneration;
    const filtered = allIdeas;
    if (!filtered.length) {
      if (gen !== renderGeneration || (callingGen !== undefined && callingGen !== loadGen)) return;
      const p = new MockNode('p');
      p.textContent = 'No ideas yet. Be the first.';
      list.replaceChildren(p);
      return;
    }

    const frag = new MockNode('#document-fragment');
    for (const item of filtered) {
      const cardEl = await mockCard(item.id, item.data);
      if (gen !== renderGeneration || (callingGen !== undefined && callingGen !== loadGen)) return;
      frag.appendChild(cardEl);
    }

    if (gen !== renderGeneration || (callingGen !== undefined && callingGen !== loadGen)) return;
    list.replaceChildren(frag);
  }

  async function load() {
    const gen = ++loadGen;
    try {
      status = await getJSONImpl('/data/idea-status.json');
      if (gen !== loadGen) return;
      const b = await backendImpl();
      if (gen !== loadGen) return;
      if (!b) {
        allIdeas = [];
        if (gen !== loadGen) return;
        await renderIdeaList(gen);
        return;
      }
      const snap = await getDocsImpl();
      if (gen !== loadGen) return;

      allIdeas = snap.docs.map((d) => ({
        id: d.id,
        data: d.data(),
        status: status[d.id] || {},
        voteCount: 0
      }));
      if (gen !== loadGen) return;

      await renderIdeaList(gen);
    } catch (err) {
      if (gen !== loadGen) return;
      if (list && list.textContent && list.textContent.trim().startsWith('Loading')) {
        list.textContent = TAKING_A_WHILE_MSG;
      }
    }
  }

  return { list, load, getLoadGen: () => loadGen };
}

test('Calling load() twice in a row leaves each idea once without duplication', async () => {
  const harness = createTestHarness({ cardDelayMs: 10 });
  const p1 = harness.load();
  const p2 = harness.load();

  await Promise.all([p1, p2]);

  // Must have exactly 2 child cards (Idea One and Idea Two), not 4
  assert.equal(harness.list.children.length, 2, 'Must render exactly 2 ideas once');
  const titles = harness.list.children.map((c) => c.children[0].textContent);
  assert.deepEqual(titles, ['Idea One', 'Idea Two']);
});

test('Overlapping load() calls with simulated network jitter retain latest generation', async () => {
  let docFetchCount = 0;
  const harness = createTestHarness({
    getDocsImpl: async () => {
      docFetchCount++;
      const current = docFetchCount;
      // Stagger responses so first call finishes after second call starts
      await new Promise((r) => setTimeout(r, current === 1 ? 25 : 5));
      return {
        docs: [
          { id: `id-${current}`, data: () => ({ title: `Idea ${current}`, body: '', category: 'safety' }) }
        ]
      };
    },
    cardDelayMs: 2
  });

  const p1 = harness.load();
  await new Promise((r) => setTimeout(r, 2));
  const p2 = harness.load();

  await Promise.all([p1, p2]);

  assert.equal(harness.list.children.length, 1, 'Only latest generation should be present');
  assert.equal(harness.list.children[0].children[0].textContent, 'Idea 2');
});

test('If backend() throws, replaces Loading... text with taking a while message', async () => {
  const harness = createTestHarness({
    backendImpl: async () => {
      throw new Error('Firebase backend unavailable');
    }
  });

  await harness.load();
  assert.equal(harness.list.textContent, TAKING_A_WHILE_MSG);
});

test('If getJSON throws, replaces Loading... text with taking a while message', async () => {
  const harness = createTestHarness({
    getJSONImpl: async () => {
      throw new Error('Network offline');
    }
  });

  await harness.load();
  assert.equal(harness.list.textContent, TAKING_A_WHILE_MSG);
});

test('Stale throwing backend from earlier generation does not overwrite settled list', async () => {
  let callCount = 0;
  const harness = createTestHarness({
    backendImpl: async () => {
      callCount++;
      if (callCount === 1) {
        await new Promise((r) => setTimeout(r, 30));
        throw new Error('First call network failure');
      }
      return { db: {} };
    },
    cardDelayMs: 1
  });

  const p1 = harness.load();
  // Wait 2ms so call 1 passes getJSON and enters backendImpl
  await new Promise((r) => setTimeout(r, 2));
  const p2 = harness.load();

  await Promise.all([p1, p2]);

  assert.equal(harness.list.children.length, 2);
  assert.notEqual(harness.list.textContent, TAKING_A_WHILE_MSG);
});
