# PaperSmart 0.6.2 · portable projects

Use $papersmart-literature to coordinate search, selection, authorized Zotero intake, PDF indexing and synthesis. See the [batch guide](papersmart-literature/references/workflow.md). Writes require Zotero 10 local authorization and a selected personal collection. Web access and subscriptions still depend on the host. Keep the manuscript in Markdown and request edits with one-based, inclusive line numbers. See [Markdown editing](papersmart-writing/references/markdown.md).


Open any paper folder and call a Skill directly. Explicit paths win. From a nested directory, the nearest paper configuration identifies the root, otherwise the current directory is used. No projects/ parent, registration or scaffolding is required. To use a shared library, point PAPERSMART_SHARED or ~/.papersmart/shared-path.txt at the absolute shared directory. Run python papersmart-workspace/scripts/projects.py to inspect resolved paths. Optional setup uses new_project.py --project-dir "folder" --dry-run. Legacy projects stay in place.


Install the twelve papersmart-* directories containing SKILL.md together as siblings. Restart or start a fresh Codex session. Existing command aliases route init/new-project/update to workspace, cnki to zotero, outline to research and draft to writing. Keep old script wrappers for path compatibility. No Atlas component is required.

See the [task router](commands/papersmart.md), [local collection guide](papersmart-zotero/references/local.md), [page evidence guide](papersmart-literature/references/evidence.md) and [Chinese overview](README.zh.md). Python 3.10+ with SQLite FTS5 trigram and papersmart-literature/requirements.txt handles local PDF indexing. Optional OCR requires Tesseract and language packs. Use a separate local library for each access scope. Keep private data outside the plugin.

Run python -B -m unittest discover -s tests with reportlab installed, then node --test tests/cnki-search.test.cjs. Tests use synthetic PDFs, temporary workspaces and mock collections. Live publisher integration and final document formatting are separate checks. Human verification is required for direct quotes.
