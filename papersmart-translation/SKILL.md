---
name: papersmart-translation
description: "中英双向翻译、术语与双语校对。Translate scholarly manuscripts between Chinese and English."
---

# PaperSmart Translation

先读同级 Writing 的 [格式规则](../papersmart-writing/references/formats.md)。作者自选 Markdown 或 Word 主稿，优先本次明确目标和当前版本。Markdown 按实际行号；Word 按选区、章节与原句，保留图表、域和作者格式，只标黄改动文字。指定范围外的联动只报告。仅审阅不写稿。

## Project location

以用户指定的论文目录为准，否则使用当前论文目录。任意文件夹均可直接使用，无需注册、迁移、共享配置或创建模板。需要解析时用同级 papersmart-workspace/scripts/projects.py，保留用户工作目录。跨项目文献库使用其 library 值，受授权范围限制。共享资料可缺省，历史 active_project 不得改变当前目标。沿用现有目录、语言与用户约定，下面的路径是相对论文目录的默认值。只读任务不写文件。


下文中文流程为默认范例，中译英时另存 paper_en（与主稿同格式）。记录源段落版本，标记过期译文。Markdown 保留 {{quote:...}} 与原语，译文标明作者译，核对数字、语气和引用。

# PaperSmart-translation

## Overview

Create a Chinese academic version of an existing PaperSmart manuscript. This is a translation and localization workflow, not a new drafting workflow.

## Required Reading

Read from the active project:

1. `the selected manuscript`
2. `03_output/tables` when table titles, captions, or terminology must match
3. `03_output/figures` when figure titles, captions, or labels must match
4. `03_output/supplement/claim_source_map.md` when claims or terminology need traceability
5. `02_reference/style_notes.md` if the Chinese version must match a journal style

In Chinese workspace mode, use the equivalent configured paths.

Do not translate from obsolete drafts unless the user explicitly selects them.

## Workflow

1. Confirm the source manuscript path. Default: `the selected manuscript`.
2. Extract terminology choices from the manuscript, tables, figures, and claim-source map.
3. Translate into polished Chinese academic prose suitable for Chinese scholarly readers.
4. Preserve scientific meaning, cautious claim boundaries, numeric values, citations, table/figure numbering, declarations, and all `TODO:` markers.
5. Keep stable file names unchanged while translating table and figure titles/captions.
6. Keep original English technical terms in parentheses at first mention when useful.
7. Write the Chinese manuscript to `03_output/translation/paper_zh.<md or docx>` unless the user specifies another path.
8. Write `03_output/translation/translation_notes.md`.
9. Record the translation pass in `03_output/revision/change_log.md`.

## Terminology Guidance

Prefer established Chinese academic terms for:

- generative AI
- latent diffusion model
- LoRA
- image aesthetic assessment
- computational aesthetics
- computational creativity
- diachronic trajectory
- static specimen
- expert blind review
- triangulated evaluation

When a term is ambiguous or field-specific, preserve the English term at first mention and list the choice in `translation_notes.md`.

## Boundaries

- Do not add new data, citations, claims, journal requirements, author information, ethics statements, funding, conflicts, or acknowledgements.
- Do not smooth away `TODO:` markers.
- Do not change citation numbering unless the source manuscript already has an error and the user asks for citation repair.
- Do not make the Chinese text more conclusive than the English source.

## Translation Notes

Create:

```markdown
# Translation notes

Date:
Source manuscript:

## Terminology choices

| English term | Chinese term | Note |
| --- | --- | --- |

## Preserved TODOs

## Passages requiring author confirmation

## Files generated
```

## Final Check

Before finishing, check that:

- `paper_zh.<md or docx>` exists.
- `translation_notes.md` lists terminology and unresolved items.
- All citations, figure/table references, declarations, and TODOs remain aligned with the source.
- The change log records the translation.
