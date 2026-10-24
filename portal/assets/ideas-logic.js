// Pure logic and deterministic filtering helpers for public ideas.
// Exported for testing and browser runtime.

export const IDEA_CATEGORIES = Object.freeze({
  all: 'All ideas',
  safety: 'Safe AI and containment',
  collective: 'Deciding together',
  value: 'Value and contribution',
  simulation: 'Simulations',
  forecast: 'Forecasting',
  interface: 'Your agent and interface',
  other: 'Something else',
});

export const IDEA_STATUSES = Object.freeze({
  accepted: Object.freeze(['Taken up', 'ok']),
  'in-progress': Object.freeze(['Being worked on', 'wip']),
  done: Object.freeze(['Done', 'ok']),
  declined: Object.freeze(['Not now', 'no']),
  reviewing: Object.freeze(['Under review', 'wip']),
});

const VALID_CATEGORIES = new Set(Object.keys(IDEA_CATEGORIES).filter((k) => k !== 'all'));

/**
 * Extract a comparable epoch millisecond timestamp from an idea item.
 */
function parseIdeaTimestamp(item) {
  if (!item || typeof item !== 'object') return 0;
  const d = item.data || {};
  const ts = d.createdAt;
  if (!ts) return 0;
  if (typeof ts.toDate === 'function') {
    try {
      const dt = ts.toDate();
      return dt instanceof Date && Number.isFinite(dt.getTime()) ? dt.getTime() : 0;
    } catch {
      return 0;
    }
  }
  if (typeof ts.seconds === 'number' && Number.isFinite(ts.seconds)) {
    const nanos = typeof ts.nanoseconds === 'number' && Number.isFinite(ts.nanoseconds) ? Math.floor(ts.nanoseconds / 1000000) : 0;
    return ts.seconds * 1000 + nanos;
  }
  if (typeof ts === 'number') return Number.isFinite(ts) ? ts : 0;
  if (typeof ts === 'string') {
    const parsed = Date.parse(ts);
    return Number.isFinite(parsed) ? parsed : 0;
  }
  return 0;
}

/**
 * Extract vote count from an idea item.
 */
function parseIdeaVotes(item) {
  if (!item || typeof item !== 'object') return 0;
  if (typeof item.voteCount === 'number' && Number.isFinite(item.voteCount)) return item.voteCount;
  const d = item.data || {};
  if (typeof d.voteCount === 'number' && Number.isFinite(d.voteCount)) return d.voteCount;
  if (typeof d.votes === 'number' && Number.isFinite(d.votes)) return d.votes;
  return 0;
}

/**
 * Search an array of ideas by keyword text query across title, body, author, and category.
 * Fails closed against null or malformed records; excludes hidden items.
 */
export function searchIdeas(ideas, queryText = '') {
  if (!Array.isArray(ideas)) {
    throw new TypeError('ideas must be an array');
  }
  const q = typeof queryText === 'string' ? queryText.toLowerCase().trim() : '';

  return ideas.filter((item) => {
    if (!item || typeof item !== 'object') return false;
    const s = item.status || {};
    if (s.status === 'hidden') return false;
    if (!q) return true;

    const d = item.data || {};
    const title = typeof d.title === 'string' ? d.title.toLowerCase() : '';
    const body = typeof d.body === 'string' ? d.body.toLowerCase() : '';
    const author = typeof d.authorName === 'string' ? d.authorName.toLowerCase() : '';
    const cat = typeof d.category === 'string' ? d.category.toLowerCase().trim() : '';
    const catLabel = Object.hasOwn(IDEA_CATEGORIES, cat) && typeof IDEA_CATEGORIES[cat] === 'string'
      ? IDEA_CATEGORIES[cat].toLowerCase()
      : '';

    return (
      title.includes(q) ||
      body.includes(q) ||
      author.includes(q) ||
      cat.includes(q) ||
      catLabel.includes(q)
    );
  });
}

/**
 * Sort an array of ideas deterministically.
 * Options: 'newest' (default), 'oldest', 'votes'.
 * Returns a new array, does not mutate input.
 */
export function sortIdeas(ideas, sortBy = 'newest') {
  if (!Array.isArray(ideas)) {
    throw new TypeError('ideas must be an array');
  }
  const mode = typeof sortBy === 'string' ? sortBy.toLowerCase().trim() : 'newest';
  const copy = ideas.slice();

  copy.sort((a, b) => {
    if (mode === 'votes') {
      const va = parseIdeaVotes(a);
      const vb = parseIdeaVotes(b);
      if (vb !== va) return vb - va;
      // tie-breaker: newest first
      return parseIdeaTimestamp(b) - parseIdeaTimestamp(a);
    }
    if (mode === 'oldest') {
      return parseIdeaTimestamp(a) - parseIdeaTimestamp(b);
    }
    // Default: 'newest'
    return parseIdeaTimestamp(b) - parseIdeaTimestamp(a);
  });

  return copy;
}

/**
 * Filter an array of ideas by selected category, optional search query, and optional sort.
 * Fails closed against null or malformed records.
 */
export function filterIdeas(ideas, activeCategory = 'all', searchQuery = '', sortBy = 'none') {
  if (!Array.isArray(ideas)) {
    throw new TypeError('ideas must be an array');
  }
  const category = typeof activeCategory === 'string' ? activeCategory.toLowerCase().trim() : 'all';

  let filtered = ideas.filter((item) => {
    if (!item || typeof item !== 'object') return false;
    const s = item.status || {};
    if (s.status === 'hidden') return false;

    if (category === 'all') return true;

    const data = item.data || {};
    const raw = typeof data.category === 'string' ? data.category.toLowerCase().trim() : 'other';
    const itemCat = VALID_CATEGORIES.has(raw) ? raw : 'other';
    return itemCat === category;
  });

  if (searchQuery && typeof searchQuery === 'string' && searchQuery.trim()) {
    filtered = searchIdeas(filtered, searchQuery);
  }

  if (sortBy && sortBy !== 'none') {
    filtered = sortIdeas(filtered, sortBy);
  }

  return filtered;
}

/**
 * Calculate distribution of visible ideas across all supported categories.
 */
export function calculateCategoryCounts(ideas) {
  if (!Array.isArray(ideas)) {
    throw new TypeError('ideas must be an array');
  }

  const counts = {
    all: 0,
    safety: 0,
    collective: 0,
    value: 0,
    simulation: 0,
    forecast: 0,
    interface: 0,
    other: 0,
  };

  for (const item of ideas) {
    if (!item || typeof item !== 'object') continue;
    const s = item.status || {};
    if (s.status === 'hidden') continue;

    counts.all += 1;
    const data = item.data || {};
    const cat = typeof data.category === 'string' ? data.category.toLowerCase().trim() : 'other';
    if (VALID_CATEGORIES.has(cat)) {
      counts[cat] += 1;
    } else {
      counts.other += 1;
    }
  }

  return counts;
}

/**
 * Validate new idea payload prior to submission.
 */
export function validateIdeaSubmission(title, body, category) {
  if (typeof title !== 'string' || title.trim().length < 5 || title.trim().length > 120) {
    return { ok: false, error: 'Title must be between 5 and 120 characters.' };
  }
  if (typeof body !== 'string' || body.trim().length < 20 || body.trim().length > 4000) {
    return { ok: false, error: 'Description must be between 20 and 4,000 characters.' };
  }
  const cleanCat = typeof category === 'string' ? category.toLowerCase().trim() : '';
  if (!VALID_CATEGORIES.has(cleanCat)) {
    return { ok: false, error: 'Please choose a valid category.' };
  }
  return { ok: true, error: null };
}
