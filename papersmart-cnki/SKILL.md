---
name: papersmart-cnki
description: Set up or troubleshoot CNKI Search for Zotero Connector, save selected papers from a China National Knowledge Infrastructure (中国知网) keyword results page, and check the resulting records and PDFs for PaperSmart. Use for 知网关键词检索、批量下载、Zotero 多选 or missing attachments.
---

# PaperSmart-CNKI

Use the user's language or the existing PaperSmart workspace profile. Setup and download checks can run independently of a manuscript project.

## Check the integration

- Identify the active Zotero data directory and the browser with Zotero Connector. Use the desktop data directory's `translators` folder. Leave the database, storage and browser credentials alone.
- The bundled [CNKI Search.js](<assets/CNKI Search.js>) adds a current-page selector. It calls the separately installed Chinese community translator `CNKI.js` for detail pages, metadata and attachments. The tested base exports `scrapeMain` and uses ID `9b2409a0-34b1-480c-a9e0-1bda74eadcd7`. A known compatible version is dated 2026-12-03. Check the installed file, since a translator with the same name may have a different interface.
- If the base is missing, use the author's trusted Chinese translator source, such as the translator manager in [Jasminum](https://github.com/l0o0/jasminum). Check again after installation. Preserve existing custom translators. Never download and execute an unreviewed replacement as part of a check.
- From this skill's folder, run the [helper](scripts/install_cnki.py) with Python 3.9+ and the actual folder path. The first command only checks files. Run the second when installation is requested and Zotero is closed.

```sh
python scripts/install_cnki.py "<Zotero data directory>/translators"
python scripts/install_cnki.py "<Zotero data directory>/translators" --install
```

Alternatively, copy only the bundled JS file into the verified folder while Zotero is closed. Never overwrite a different file. To roll back this addition, close Zotero and move only the installed copy of `CNKI Search.js` outside the translators folder. Restart Zotero and reconnect the browser.

## Save one batch

1. For a test, use a disposable profile and data directory with sync off. Verify that the Connector points to that instance. For an actual import, use the intended library and collection. Do not silently switch destinations.
2. Start Zotero first. Open a CNKI keyword search on `kns.cnki.net`, choose academic journals and wait for the titles. If the toolbar still shows **Web Page**, open Connector preferences, confirm desktop availability and refresh the results page.
3. Click **Save to Zotero (CNKI Search)**. Select only the requested titles in the Zotero dialog, then confirm once. The list is rebuilt on each click. After changing pages or filters, reopen it and check the titles. The original CNKI translator handles individual articles and journal catalogs.
4. If no interactive browser is available, give the preceding steps to the user and report that browser saving remains unverified. Let the user handle login, institutional access, payment decisions and verification challenges. Never request passwords, cookies or verification codes.
5. Compare the selected titles with the saved parent items and their attachments. Inspect the PDF title page and author, check that the body is readable, and match DOI or journal details when present. A progress message alone cannot establish success. Report missing records, metadata-only entries, CAJ files, inaccessible PDFs and duplicates separately. Retry only missing items after resolving the cause. Do not merge or delete existing records automatically.

## Hand off to PaperSmart

Report the number selected, distinct records saved and verified PDFs. For project work, use the existing reference index and record source identifiers and attachment status when requested. Before citing a result, check the relevant passage and page against the claim. Flag online-first metadata for review. Use `papersmart-airef` for marked claims if available. Keep papers, private URLs and local logs out of public repositories.
