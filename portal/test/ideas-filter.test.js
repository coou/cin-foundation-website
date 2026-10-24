import test from 'node:test';
import assert from 'node:assert/strict';
import {
  IDEA_CATEGORIES,
  IDEA_STATUSES,
  filterIdeas,
  searchIdeas,
  sortIdeas,
  calculateCategoryCounts,
  validateIdeaSubmission,
} from '../assets/ideas-logic.js';

test('IDEA_CATEGORIES and IDEA_STATUSES constants integrity', () => {
  assert.ok(Object.isFrozen(IDEA_CATEGORIES), 'IDEA_CATEGORIES must be frozen');
  assert.ok(Object.isFrozen(IDEA_STATUSES), 'IDEA_STATUSES must be frozen');

  const expectedCategories = ['all', 'safety', 'collective', 'value', 'simulation', 'forecast', 'interface', 'other'];
  for (const cat of expectedCategories) {
    assert.ok(cat in IDEA_CATEGORIES, `Missing category: ${cat}`);
    assert.strictEqual(typeof IDEA_CATEGORIES[cat], 'string');
  }

  const expectedStatuses = ['accepted', 'in-progress', 'done', 'declined', 'reviewing'];
  for (const st of expectedStatuses) {
    assert.ok(st in IDEA_STATUSES, `Missing status: ${st}`);
    assert.strictEqual(IDEA_STATUSES[st].length, 2);
  }
});

test('filterIdeas: basic filtering and category isolation', () => {
  const sample = [
    { id: '1', data: { title: 'Idea 1', category: 'safety' }, status: {} },
    { id: '2', data: { title: 'Idea 2', category: 'collective' }, status: {} },
    { id: '3', data: { title: 'Idea 3', category: 'interface' }, status: {} },
    { id: '4', data: { title: 'Idea 4', category: 'safety' }, status: {} },
  ];

  const all = filterIdeas(sample, 'all');
  assert.strictEqual(all.length, 4);

  const safety = filterIdeas(sample, 'safety');
  assert.strictEqual(safety.length, 2);
  assert.strictEqual(safety[0].id, '1');
  assert.strictEqual(safety[1].id, '4');

  const collective = filterIdeas(sample, 'collective');
  assert.strictEqual(collective.length, 1);
  assert.strictEqual(collective[0].id, '2');

  const empty = filterIdeas(sample, 'simulation');
  assert.strictEqual(empty.length, 0);
});

test('filterIdeas: hidden ideas exclusion', () => {
  const sample = [
    { id: '1', data: { title: 'Visible', category: 'safety' }, status: { status: 'in-progress' } },
    { id: '2', data: { title: 'Hidden', category: 'safety' }, status: { status: 'hidden' } },
    { id: '3', data: { title: 'Hidden 2', category: 'value' }, status: { status: 'hidden' } },
  ];

  const all = filterIdeas(sample, 'all');
  assert.strictEqual(all.length, 1);
  assert.strictEqual(all[0].id, '1');

  const safety = filterIdeas(sample, 'safety');
  assert.strictEqual(safety.length, 1);
  assert.strictEqual(safety[0].id, '1');

  const value = filterIdeas(sample, 'value');
  assert.strictEqual(value.length, 0);
});

test('filterIdeas: fail-closed input bounds and malformed records', () => {
  assert.throws(() => filterIdeas(null), TypeError);
  assert.throws(() => filterIdeas('not-an-array'), TypeError);
  assert.throws(() => filterIdeas(12345), TypeError);

  const malformed = [
    null,
    undefined,
    'string-item',
    42,
    {},
    { id: 'valid', data: { title: 'Safe', category: 'interface' } },
  ];

  const res = filterIdeas(malformed, 'interface');
  assert.strictEqual(res.length, 1);
  assert.strictEqual(res[0].id, 'valid');

  // Case insensitivity and whitespace trimming
  const trimmed = filterIdeas(malformed, '  INTERFACE  ');
  assert.strictEqual(trimmed.length, 1);
  assert.strictEqual(trimmed[0].id, 'valid');
});

test('searchIdeas: keyword search across title, body, author, and category', () => {
  const sample = [
    { id: '1', data: { title: 'Local audit logging', body: 'Enforce tamper evident logs', authorName: 'Alice', category: 'safety' }, status: {} },
    { id: '2', data: { title: 'Decentralized voting', body: 'Quadratic funding protocol', authorName: 'Bob', category: 'collective' }, status: {} },
    { id: '3', data: { title: 'Offline Twin Sandbox', body: 'Run evaluations locally without network', authorName: 'Charlie', category: 'interface' }, status: {} },
    { id: '4', data: { title: 'Hidden proposal', body: 'This should never match', authorName: 'Eve', category: 'safety' }, status: { status: 'hidden' } },
  ];

  // Match title
  const matchTitle = searchIdeas(sample, 'audit');
  assert.strictEqual(matchTitle.length, 1);
  assert.strictEqual(matchTitle[0].id, '1');

  // Match body
  const matchBody = searchIdeas(sample, 'quadratic');
  assert.strictEqual(matchBody.length, 1);
  assert.strictEqual(matchBody[0].id, '2');

  // Match author
  const matchAuthor = searchIdeas(sample, 'charlie');
  assert.strictEqual(matchAuthor.length, 1);
  assert.strictEqual(matchAuthor[0].id, '3');

  // Match category label ("Safe AI")
  const matchCat = searchIdeas(sample, 'containment');
  assert.strictEqual(matchCat.length, 1);
  assert.strictEqual(matchCat[0].id, '1');

  // Case insensitivity and whitespace
  const trimmed = searchIdeas(sample, '   SANDBOX  ');
  assert.strictEqual(trimmed.length, 1);
  assert.strictEqual(trimmed[0].id, '3');

  // Empty query returns all non-hidden
  const empty = searchIdeas(sample, '');
  assert.strictEqual(empty.length, 3);

  // Hidden ideas never returned
  const hiddenSearch = searchIdeas(sample, 'Hidden proposal');
  assert.strictEqual(hiddenSearch.length, 0);

  // Fail-closed
  assert.throws(() => searchIdeas(null), TypeError);
  assert.throws(() => searchIdeas('not-array'), TypeError);
});

test('searchIdeas: prototype property categories fail-closed without crashing', () => {
  const sample = [
    { id: '1', data: { title: 'Prototype test 1', category: 'constructor' }, status: {} },
    { id: '2', data: { title: 'Prototype test 2', category: '__proto__' }, status: {} },
    { id: '3', data: { title: 'Prototype test 3', category: 'toString' }, status: {} },
    { id: '4', data: { title: 'Normal idea', category: 'safety' }, status: {} },
  ];

  // Must not throw TypeError: IDEA_CATEGORIES[cat].toLowerCase is not a function
  assert.doesNotThrow(() => searchIdeas(sample, 'constructor'));
  const res = searchIdeas(sample, 'constructor');
  assert.strictEqual(res.length, 1);
  assert.strictEqual(res[0].id, '1');

  const normal = searchIdeas(sample, 'normal');
  assert.strictEqual(normal.length, 1);
  assert.strictEqual(normal[0].id, '4');
});

test('sortIdeas: handles non-finite numbers and NaN values deterministically', () => {
  const sample = [
    { id: 'valid-num', data: { createdAt: 5000 }, voteCount: 10 },
    { id: 'nan-ts', data: { createdAt: NaN }, voteCount: 5 },
    { id: 'inf-ts', data: { createdAt: Infinity }, voteCount: 2 },
    { id: 'nan-votes', data: { createdAt: 1000 }, voteCount: NaN },
    { id: 'inf-votes', data: { createdAt: 2000 }, voteCount: Infinity },
  ];

  assert.doesNotThrow(() => sortIdeas(sample, 'newest'));
  assert.doesNotThrow(() => sortIdeas(sample, 'votes'));
  assert.doesNotThrow(() => sortIdeas(sample, 'oldest'));
});

test('sortIdeas: deterministic sorting by newest, oldest, and votes', () => {
  const sample = [
    { id: '1', data: { title: 'Idea 1', createdAt: 1000 }, voteCount: 5 },
    { id: '2', data: { title: 'Idea 2', createdAt: 3000 }, voteCount: 2 },
    { id: '3', data: { title: 'Idea 3', createdAt: 2000 }, voteCount: 10 },
    { id: '4', data: { title: 'Idea 4', createdAt: 4000 }, voteCount: 10 }, // same votes as 3, but newer
  ];

  // Newest first (default)
  const newest = sortIdeas(sample, 'newest');
  assert.deepStrictEqual(newest.map((x) => x.id), ['4', '2', '3', '1']);

  // Oldest first
  const oldest = sortIdeas(sample, 'oldest');
  assert.deepStrictEqual(oldest.map((x) => x.id), ['1', '3', '2', '4']);

  // Top voted (with newest tie-breaker)
  const votes = sortIdeas(sample, 'votes');
  assert.deepStrictEqual(votes.map((x) => x.id), ['4', '3', '1', '2']);

  // Original array remains unmodified
  assert.strictEqual(sample[0].id, '1');

  // Fail-closed
  assert.throws(() => sortIdeas(null), TypeError);
  assert.throws(() => sortIdeas(123), TypeError);
});

test('sortIdeas: timestamp format resilience', () => {
  const sample = [
    { id: 'firestore-fn', data: { createdAt: { toDate: () => new Date(5000) } } },
    { id: 'firestore-sec', data: { createdAt: { seconds: 4, nanoseconds: 0 } } }, // 4000ms
    { id: 'iso-string', data: { createdAt: new Date(3000).toISOString() } },
    { id: 'number-epoch', data: { createdAt: 2000 } },
    { id: 'missing-ts', data: {} }, // 0ms
  ];

  const sorted = sortIdeas(sample, 'newest');
  assert.deepStrictEqual(sorted.map((x) => x.id), [
    'firestore-fn',
    'firestore-sec',
    'iso-string',
    'number-epoch',
    'missing-ts',
  ]);
});

test('filterIdeas: combined category, search query, and sorting', () => {
  const sample = [
    { id: '1', data: { title: 'Local audit', category: 'safety', createdAt: 1000 }, voteCount: 5 },
    { id: '2', data: { title: 'Network audit', category: 'safety', createdAt: 2000 }, voteCount: 1 },
    { id: '3', data: { title: 'Network voting', category: 'collective', createdAt: 3000 }, voteCount: 10 },
  ];

  // Category 'safety' + search 'audit' + sort 'newest'
  const res1 = filterIdeas(sample, 'safety', 'audit', 'newest');
  assert.strictEqual(res1.length, 2);
  assert.strictEqual(res1[0].id, '2');
  assert.strictEqual(res1[1].id, '1');

  // Category 'all' + search 'network' + sort 'votes'
  const res2 = filterIdeas(sample, 'all', 'network', 'votes');
  assert.strictEqual(res2.length, 2);
  assert.strictEqual(res2[0].id, '3'); // 10 votes
  assert.strictEqual(res2[1].id, '2'); // 1 vote
});

test('calculateCategoryCounts: accurate aggregation', () => {
  const sample = [
    { id: '1', data: { category: 'safety' }, status: {} },
    { id: '2', data: { category: 'safety' }, status: {} },
    { id: '3', data: { category: 'collective' }, status: {} },
    { id: '4', data: { category: 'value' }, status: {} },
    { id: '5', data: { category: 'simulation' }, status: {} },
    { id: '6', data: { category: 'forecast' }, status: {} },
    { id: '7', data: { category: 'interface' }, status: {} },
    { id: '8', data: { category: 'other' }, status: {} },
    { id: '9', data: { category: 'unrecognized_key' }, status: {} },
    { id: '10', data: { category: 'safety' }, status: { status: 'hidden' } },
  ];

  const counts = calculateCategoryCounts(sample);
  assert.strictEqual(counts.all, 9); // item 10 hidden
  assert.strictEqual(counts.safety, 2);
  assert.strictEqual(counts.collective, 1);
  assert.strictEqual(counts.value, 1);
  assert.strictEqual(counts.simulation, 1);
  assert.strictEqual(counts.forecast, 1);
  assert.strictEqual(counts.interface, 1);
  assert.strictEqual(counts.other, 2); // 'other' + 'unrecognized_key'
});

test('calculateCategoryCounts: fail-closed bounds', () => {
  assert.throws(() => calculateCategoryCounts(null), TypeError);
  assert.throws(() => calculateCategoryCounts({}), TypeError);

  const emptyCounts = calculateCategoryCounts([]);
  assert.strictEqual(emptyCounts.all, 0);
  assert.strictEqual(emptyCounts.safety, 0);
  assert.strictEqual(emptyCounts.other, 0);
});

test('validateIdeaSubmission: validation rules and edge cases', () => {
  // Valid submission
  const valid = validateIdeaSubmission(
    'Deterministic audit logging for browser agents',
    'We should require tamper-evident local audit records for every agent invocation on device.',
    'safety'
  );
  assert.strictEqual(valid.ok, true);
  assert.strictEqual(valid.error, null);

  // Short title
  const shortTitle = validateIdeaSubmission(
    'Tiny',
    'A sufficiently long description explaining the proposed architectural adjustment in detail.',
    'collective'
  );
  assert.strictEqual(shortTitle.ok, false);
  assert.match(shortTitle.error, /Title must be between 5 and 120/);

  // Long title
  const longTitle = validateIdeaSubmission(
    'A'.repeat(121),
    'A sufficiently long description explaining the proposed architectural adjustment in detail.',
    'collective'
  );
  assert.strictEqual(longTitle.ok, false);
  assert.match(longTitle.error, /Title must be between 5 and 120/);

  // Short body
  const shortBody = validateIdeaSubmission(
    'Valid Title',
    'Too brief.',
    'value'
  );
  assert.strictEqual(shortBody.ok, false);
  assert.match(shortBody.error, /Description must be between 20 and 4,000/);

  // Invalid category
  const badCategory = validateIdeaSubmission(
    'Valid Title',
    'A sufficiently long description explaining the proposed architectural adjustment in detail.',
    'nonexistent_category'
  );
  assert.strictEqual(badCategory.ok, false);
  assert.match(badCategory.error, /Please choose a valid category/);

  // Null/undefined handling
  assert.strictEqual(validateIdeaSubmission(null, 'Some body', 'safety').ok, false);
  assert.strictEqual(validateIdeaSubmission('Title', null, 'safety').ok, false);
  assert.strictEqual(validateIdeaSubmission('Title', 'Some body', null).ok, false);
});

test('unknown categories are listed under Other, matching the Other count', () => {
  const ideas = [
    { id: 'a', data: { category: 'gardening' }, status: {} },
    { id: 'b', data: { category: 'other' }, status: {} },
    { id: 'c', data: {}, status: {} },
  ];
  const counts = calculateCategoryCounts(ideas);
  assert.equal(counts.other, 3);
  assert.equal(filterIdeas(ideas, 'other').length, counts.other);
});
