import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as twinCore from '../assets/twin-core.js';
import * as twinWebGpu from '../assets/twin-webgpu-adapter.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PORTAL_ROOT = path.resolve(__dirname, '..');
const TWIN_HTML_PATH = path.join(PORTAL_ROOT, 'twin', 'index.html');
const TWIN_JS_PATH = path.join(PORTAL_ROOT, 'assets', 'twin.js');
const PORTAL_JS_PATH = path.join(PORTAL_ROOT, 'assets', 'portal.js');
const PORTAL_CSS_PATH = path.join(PORTAL_ROOT, 'assets', 'portal.css');

test('portal/twin/index.html contains zero inline style attributes or <style> blocks under style-src self', () => {
  const html = fs.readFileSync(TWIN_HTML_PATH, 'utf8');
  assert.equal(/<style\b/i.test(html), false, 'twin/index.html must not contain <style> blocks');
  assert.equal(/\sstyle\s*=/i.test(html), false, 'twin/index.html must not contain inline style="..." attributes');
  assert.ok(
    html.includes('id="consent-record-table" class="font-mono-tabular twin-consent-table"'),
    'consent-record-table must use named CSS classes'
  );
});

test('portal/assets/twin.js sets zero style attributes, .style.* properties, or invalid el() object/array arguments', () => {
  const js = fs.readFileSync(TWIN_JS_PATH, 'utf8');
  assert.equal(/\.style\b/.test(js), false, 'twin.js must not access or mutate .style.* properties');
  assert.equal(/\bcssText\b/.test(js), false, 'twin.js must not use cssText');
  assert.equal(/setAttribute\s*\(\s*['"]style['"]/i.test(js), false, 'twin.js must not call setAttribute("style", ...)');
  assert.equal(/\bstyle\s*:/.test(js), false, 'twin.js must not pass { style: ... } attribute objects');

  const badElCall = /\bel\s*\(\s*['"][a-z0-9-]+['"]\s*,\s*\{/i.test(js)
    || /\bel\s*\(\s*['"][a-z0-9-]+['"]\s*,\s*[^,]+,\s*\[/i.test(js);
  assert.equal(badElCall, false, 'twin.js must pass string class names and scalar text to el(tag, cls, text)');
});

test('portal/assets/twin.js ES module named imports resolve against portal.js, twin-webgpu-adapter.js, and twin-core.js', () => {
  const js = fs.readFileSync(TWIN_JS_PATH, 'utf8');
  const portalJs = fs.readFileSync(PORTAL_JS_PATH, 'utf8');
  const portalExports = new Set(
    [...portalJs.matchAll(/export\s+(?:const|function|let|class)\s+([A-Za-z0-9_$]+)/g)].map((m) => m[1])
  );

  const importRegex = /import\s*\{([^}]+)\}\s*from\s*['"]([^'"]+)['"]/g;
  let matchCount = 0;
  for (const m of js.matchAll(importRegex)) {
    matchCount++;
    const specifiers = m[1]
      .split(',')
      .map((s) => s.trim().split(/\s+as\s+/)[0].trim())
      .filter(Boolean);
    const target = m[2].split('?')[0];
    if (target === './portal.js') {
      for (const sym of specifiers) {
        assert.ok(portalExports.has(sym), `portal.js does not export '${sym}' imported by twin.js`);
      }
    } else if (target === './twin-webgpu-adapter.js') {
      for (const sym of specifiers) {
        assert.ok(sym in twinWebGpu, `twin-webgpu-adapter.js does not export '${sym}' imported by twin.js`);
      }
    } else if (target === './twin-core.js') {
      for (const sym of specifiers) {
        assert.ok(sym in twinCore, `twin-core.js does not export '${sym}' imported by twin.js`);
      }
    }
  }
  assert.equal(matchCount, 3, 'twin.js should declare its 3 local ES module import blocks');

  const cacheInitIdx = js.indexOf('const twinCacheAdapter = new TwinLocalCacheAdapter()');
  const firstBootRenderIdx = js.indexOf('\nrenderAll();');
  assert.ok(cacheInitIdx !== -1 && firstBootRenderIdx !== -1, 'twin.js must initialize twinCacheAdapter and invoke renderAll()');
  assert.ok(cacheInitIdx < firstBootRenderIdx, 'twinCacheAdapter must be initialized before initial renderAll() execution');
});

test('portal/assets/portal.css defines all named classes used by the twin consent record breakdown', () => {
  const css = fs.readFileSync(PORTAL_CSS_PATH, 'utf8');
  const requiredClasses = [
    '.font-mono-tabular',
    '.twin-consent-table',
    '.twin-consent-row',
    '.twin-consent-info',
    '.twin-consent-who',
    '.twin-consent-scope',
    '.status-pass',
    '.status-err'
  ];
  for (const selector of requiredClasses) {
    assert.ok(css.includes(selector), `portal.css missing required named class ${selector}`);
  }
});
