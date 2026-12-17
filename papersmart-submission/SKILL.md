---
name: papersmart-submission
description: "投稿材料、匿名稿、附信与正式包检查。Prepare journal submission packages and verify readiness."
---

# PaperSmart Submission

先读同级 Writing 的 [格式规则](../papersmart-writing/references/formats.md)。作者自选 Markdown 或 Word 主稿，优先本次明确目标和当前版本。Markdown 按实际行号；Word 按选区、章节与原句，保留图表、域和作者格式，只标黄改动文字。指定范围外的联动只报告。仅审阅不写稿。

## Project location

以用户指定的论文目录为准，否则使用当前论文目录。任意文件夹均可直接使用，无需注册、迁移、共享配置或创建模板。需要解析时用同级 papersmart-workspace/scripts/projects.py，保留用户工作目录。跨项目文献库使用其 library 值，受授权范围限制。共享资料可缺省，历史 active_project 不得改变当前目标。沿用现有目录、语言与用户约定，下面的路径是相对论文目录的默认值。只读任务不写文件。


区分带待补项的准备包与正式交付。核验作者、声明、匿名、权限及未决项。按 papersmart-literature/references/evidence.md 验证引文，复核所有主要主张、表图与引文。冻结稿件、证据、分析与工具版本，从同一快照生成交付文件。关键检查失败仅交问题清单。剔除内部路径、密钥和日志，未经请求不对外提交。

# PaperSmart-submission

## Overview

Package a finished PaperSmart manuscript for journal submission. This skill organizes and verifies submission materials; it does not invent missing author, ethics, funding, conflict, permission, or journal metadata.

## Required Reading

Read from the active project:

1. `config/project_config.md`
2. `02_reference/style_notes.md`
3. `02_reference/reference_index.md`
4. `02_reference/target_journal` files relevant to submission
5. `02_reference/writing_samples` when submission tone or format needs style comparison
6. `the selected manuscript`
7. `03_output/tables`
8. `03_output/figures`
9. `03_output/supplement/claim_source_map.md`, if present
10. `03_output/revision/change_log.md`

In Chinese mode, use the equivalent configured paths.

## Workflow

1. Identify the target journal and submission type.
2. Extract verified submission requirements: manuscript structure, anonymization, title page, abstract, keywords, declarations, references, figure formats, table placement, file naming, cover letter, permissions, and supplementary files.
3. Create a package folder under `03_output/submission/<journal_or_package_slug>/`.
4. Prepare only materials supported by the manuscript and verified project metadata.
5. Use `TODO:` for missing required metadata, including author details, corresponding author, ethics, funding, conflicts, acknowledgements, data availability, image permissions, or author contributions.
6. Separate blinded and non-blinded materials when the journal requires anonymous review.
7. Copy or export figure/table files into the package only when their source, captions, and permissions are known.
8. Create a submission checklist and package README.
9. Record the package in `03_output/revision/change_log.md`.

## Typical Outputs

Use stable names such as:

```text
03_output/submission/<package_slug>/
  README.md
  title_page.md
  manuscript_main.md
  manuscript_main_anonymized.md
  figure_captions.md
  tables_for_submission.md
  declarations.md
  cover_letter.md
  submission_checklist.md
  metadata_template.md
  figures/
  supplementary/
```

When preparing additional delivery copies, generate `.docx`, `.pdf`, `.xlsx`, or other formatted files only when the user asks or the journal requires them. Use the Documents, Spreadsheets, or Presentations skills when those formats require rendering and verification.

## Anonymization Rules

When preparing blinded materials:

- Remove author names, affiliations, acknowledgements, funding identifiers, and self-identifying file metadata when required.
- Replace self-identifying statements with `TODO: restore after review` or neutral wording only when the journal allows it.
- Keep citations to the authors' prior work if removing them would distort the scholarly record, unless journal guidance says otherwise.
- Do not anonymize generated package files by deleting source project files.

## Cover Letter Rules

Draft a cover letter only from verified information:

- Manuscript title.
- Article type.
- Target journal.
- Concise contribution.
- Confirmation statements required by the journal.
- Suggested reviewers or exclusions only if the user provides them.

Use `TODO:` for missing editorial, author, reviewer, ethics, permission, or declaration information.

## Package QA

Before finishing, check:

- Required files exist in the package folder.
- Manuscript and title page are correctly separated when needed.
- Figure and table numbering match the manuscript.
- Captions are complete and match files.
- Declarations match project metadata and do not invent missing statements.
- References are cited in text and formatted according to verified journal style as far as possible.
- Remaining `TODO:` items are listed in `submission_checklist.md`.

## Final Report

Tell the user:

- Package path.
- Files created.
- Missing metadata or permissions.
- Any journal rules that still require human confirmation.
