// Synthetic inputs only. No live account, network, or Zotero library.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const test = require('node:test');
const source = fs.readFileSync(path.join(__dirname, '../papersmart-zotero/assets/CNKI Search.js'), 'utf8');
const end = source.indexOf('\n}') + 2;
const meta = JSON.parse(source.slice(0, end));
const root = 'https://kns.cnki.net';
const query = root + '/kns8s/search?kw=test';
const a = root + '/kcms2/article/abstract?v=first';
const b = root + '/kcms2/article/abstract?v=second';

function setup(url, links = [], select = () => false) {
  const seen = { dialogs: [], requests: [], saved: [] };
  const doc = {
    location: new URL(url),
    querySelector: () => null,
    querySelectorAll: () => links.map(([href, textContent]) => ({
      textContent, getAttribute: key => key === 'href' ? href : null
    }))
  };
  const Z = {
    monitorDOMChanges() {},
    selectItems: async options => {
      seen.dialogs.push(options);
      return select(options);
    },
    loadTranslator() {
      const handlers = [];
      let detail;
      return {
        setTranslator(id) { assert.equal(id, '9b2409a0-34b1-480c-a9e0-1bda74eadcd7'); },
        setDocument(page) { detail = page; },
        setHandler(event, fn) { if (event === 'itemDone') handlers.push(fn); },
        async getTranslatorObject() {
          // Connector registers a default handler if the parent hasn't provided one.
          if (!handlers.length) handlers.push((_, item) => item.complete());
          return {
            async scrapeMain(page, href) {
              assert.equal(page, detail);
              assert.equal(page.location.href, href);
              const item = { complete() { seen.saved.push([href, this.libraryCatalog]); } };
              for (const handle of handlers) handle(null, item);
            }
          };
        }
      };
    }
  };
  const ctx = { URL, Z, requestDocument: async href => {
    seen.requests.push(href);
    return { location: new URL(href) };
  }};
  vm.runInNewContext(source.slice(end), ctx, { timeout: 1500 });
  return {
    detect: () => new RegExp(meta.target, 'i').test(url) && ctx.detectWeb(doc, url),
    save: () => ctx.doWeb(doc, url),
    seen
  };
}

test('submitted searches are detected before the table loads', () => {
  for (const url of [query, root + '/kns8s/defaultresult/index?kw=x', root + '/kns8s/AdvSearch?classid=x']) {
    assert.equal(setup(url).detect(), 'multiple');
  }
});

test('detail and journal URLs remain with the original translator', () => {
  for (const url of [a, 'https://navi.cnki.net/knavi/detail?p=x', 'https://example.org/kns8s/search?kw=x']) {
    assert.ok(!setup(url).detect());
  }
});

test('one dialog, unique local details, only selected URLs requested', async () => {
  const rows = [[a, ' A '], [a + '#foo', 'duplicate'], ['/kcms2/article/abstract?v=second', 'B'],
    ['https://example.org/kcms2/article/abstract', 'ad'], ['javascript:void(0)', 'ignore']];
  const t = setup(query, rows, opts => ({ [b]: opts[b], 'https://example.org/': 'unknown' }));
  await t.save();
  assert.equal(t.seen.dialogs.length, 1);
  assert.deepEqual(Object.keys(t.seen.dialogs[0]), [a, b]);
  assert.deepEqual(t.seen.requests, [b]);
  assert.deepEqual(t.seen.saved, [[b, 'CNKI']]);
});

test('cancel and empty pages do not request articles', async () => {
  for (const rows of [[], [[a, 'A']]]) {
    const t = setup(query, rows);
    await t.save();
    assert.deepEqual(t.seen.requests, []);
  }
});

test('the list reflects the current page after filtering', async () => {
  const rows = [[a, 'A']];
  const t = setup(query, rows, opts => opts);
  assert.equal(t.detect(), 'multiple');
  rows.splice(0, 1, [b, 'B']);
  await t.save();
  assert.deepEqual(t.seen.saved, [[b, 'CNKI']]);
});

test('each selected paper is completed exactly once', async () => {
  const t = setup(query, [[a, 'A'], [b, 'B']], opts => opts);
  await t.save();
  assert.deepEqual(t.seen.saved, [[a, 'CNKI'], [b, 'CNKI']]);
});
