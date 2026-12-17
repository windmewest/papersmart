---
name: papersmart-airef
description: "AIREF 补引、精确原文页码和主张核验。Verify exact quotations and citation support."
---

# PaperSmart Airef

先读同级 Writing 的 [格式规则](../papersmart-writing/references/formats.md)。作者自选 Markdown 或 Word 主稿，优先本次明确目标和当前版本。Markdown 按实际行号；Word 按选区、章节与原句，保留图表、域和作者格式，只标黄改动文字。指定范围外的联动只报告。仅审阅不写稿。

## Project location

以用户指定的论文目录为准，否则使用当前论文目录。任意文件夹均可直接使用，无需注册、迁移、共享配置或创建模板。需要解析时用同级 papersmart-workspace/scripts/projects.py，保留用户工作目录。跨项目文献库使用其 library 值，受授权范围限制。共享资料可缺省，历史 active_project 不得改变当前目标。沿用现有目录、语言与用户约定，下面的路径是相对论文目录的默认值。只读任务不写文件。


收到 Review 委托或仅要求核对时，仅读取并返回位置、缺页、支持程度和修正建议。以下替换正文、清除标记和更新书目步骤仅适用于明确要求实施的任务。

先拆解范围、数字和因果。按项目、授权集合、许可外部来源逐级核对反例。采用 papersmart-literature/references/evidence.md 的逐页检索与 {{quote:证据ID}}。原话准确和语义支持分别记录，缺证据保留 TODO 并阻止终稿。原稿保留，不以翻译、未核 OCR 或二手材料冒充原话。

# PaperSmart-AIREF

Use this skill for inline evidence-support markers in PaperSmart manuscripts.

## Marker Meaning

`*content*AIREF` means: verify the marked claim, find appropriate support, add citation markers, and remove the marker. The marked content may be edited if the evidence supports a narrower or more precise claim.

## Workflow

1. Read the surrounding paragraph, section thesis, current references, figure/table captions, and existing claim-source map if available.
2. Decide whether current references already support the claim.
3. If current references are insufficient, search scholarly databases, reference indexes, publisher pages, institutional reports, or the web, prioritizing:
   - peer-reviewed reviews and systematic reviews;
   - seminal books or classic theory sources;
   - transparent empirical studies;
   - official institutional or professional reports for adoption/regulation/practice claims.
4. Do not add a source merely because it sounds related. The citation must support the marked claim's specific verb and scope.
5. If evidence supports only part of the claim, revise the claim to match the evidence.
6. In numbered-reference manuscripts, keep citation numbers continuous and ordered by first appearance.
7. Replace the entire marked pattern, including asterisks and `AIREF`, with clean manuscript prose and citation markers.
8. Update the reference list, figure/table source statements, and change logs when sources or figure claims change.

## CNKI sources

When the user requests CNKI collection, use `papersmart-zotero` if available. Match each record to its attachment and check the exact passage, version and page before resolving a marker. Track missing full text separately.

## Boundaries

- Do not invent citations, DOIs, URLs, page ranges, publication years, or source claims.
- Prefer existing verified references when they are adequate.
- New sources should be necessary, reliable, and proportionate to the manuscript length.
- Keep unsupported claims as `TODO: [specific missing evidence or action]` only when no adequate evidence can be found.
- Do not leave `AIREF` markers in the final manuscript unless explicitly requested.

## Logging

For each resolved marker, record:

- marked claim summary;
- evidence used or search result;
- manuscript change;
- whether the claim was narrowed;
- any rejected or unused evidence and reason.
