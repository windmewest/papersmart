{
	"translatorID": "22f52fc7-4dd2-470c-9308-5946304410a9",
	"label": "CNKI Search",
	"creator": "Local Zotero integration",
	"target": "^https://kns\\.cnki\\.net/kns8?s?/(?:defaultresult(?:/|\\?|$)|(?:search|AdvSearch)(?:[/?#]|$))",
	"minVersion": "7.0",
	"maxVersion": "",
	"priority": 80,
	"inRepository": false,
	"translatorType": 4,
	"browserSupport": "gcs",
	"lastUpdated": "2026-12-16 16:30:00"
}

// The initial CNKI document may not yet contain #ModuleSearchResult.
// Only this site's search routes match the translator's target.
function detectWeb(doc, url) {
	if (Object.keys(articleList(doc)).length) return 'multiple';
	const page = new URL(url);
	if (page.searchParams.get('kw') || /\/AdvSearch\/?$/i.test(page.pathname)) {
		return 'multiple';
	}
	const root = doc.querySelector('#ModuleSearchResult') || doc.body;
	if (root) Z.monitorDOMChanges(root, { childList: true, subtree: true });
	return false;
}

function articleList(doc) {
	const items = {};
	let rank = 0;
	for (const link of doc.querySelectorAll('#ModuleSearchResult .result-table-list .name a[href]')) {
		const title = (link.textContent || '').replace(/\s+/g, ' ').trim();
		if (!title) continue;
		let dest;
		try {
			dest = new URL(link.getAttribute('href'), doc.location.href);
		}
		catch (e) {
			continue;
		}
		if (dest.origin !== 'https://kns.cnki.net' || dest.username || dest.password
			|| !/^\/kcms2?\/(?:article\/abstract|detail\/detail\.aspx)\/?$/i.test(dest.pathname)) continue;
		dest.hash = '';
		if (!items[dest.href]) items[dest.href] = '【' + (++rank) + '】 ' + title;
	}
	return items;
}

async function doWeb(doc, url) {
	// Collect at click time, after filters or pagination have changed the list.
	const choices = articleList(doc);
	if (!Object.keys(choices).length) return;
	const selected = await Z.selectItems(choices);
	if (!selected) return;
	for (const href of Object.keys(selected)) {
		if (!Object.prototype.hasOwnProperty.call(choices, href)) continue;
		const page = await requestDocument(href);
		const translator = Z.loadTranslator('web');
		// Use the installed CNKI translator for metadata and file preference.
		translator.setTranslator('9b2409a0-34b1-480c-a9e0-1bda74eadcd7');
		translator.setDocument(page);
		// Register before getTranslatorObject, which otherwise adds its own
		// itemDone handler. Each child must be completed exactly once.
		translator.setHandler('itemDone', (_obj, item) => {
			item.libraryCatalog = 'CNKI';
			item.complete();
		});
		const cnki = await translator.getTranslatorObject();
		await cnki.scrapeMain(page, href);
	}
}
