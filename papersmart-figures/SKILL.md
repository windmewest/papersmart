---
name: papersmart-figures
description: "科研图表、流程图、图注和图件质量检查。Create, revise or audit PaperSmart figures and tables."
---

# PaperSmart Figures

先读同级 Writing 的 [格式规则](../papersmart-writing/references/formats.md)。作者自选 Markdown 或 Word 主稿，优先本次明确目标和当前版本。Markdown 按实际行号；Word 按选区、章节与原句，保留图表、域和作者格式，只标黄改动文字。指定范围外的联动只报告。仅审阅不写稿。

## Project location

以用户指定的论文目录为准，否则使用当前论文目录。任意文件夹均可直接使用，无需注册、迁移、共享配置或创建模板。需要解析时用同级 papersmart-workspace/scripts/projects.py，保留用户工作目录。跨项目文献库使用其 library 值，受授权范围限制。共享资料可缺省，历史 active_project 不得改变当前目标。沿用现有目录、语言与用户约定，下面的路径是相对论文目录的默认值。只读任务不写文件。


复用 analysis 结果、版本和数据位置。保存脚本参数、原图、单位与排除规则。仅按要求同步正文，保持统计口径。

# PaperSmart-figures

## Overview

Make figures serve the manuscript argument. Figure work starts by defining the conclusion each figure should support, then choosing the data, visual form, caption, and manuscript placement.

Use `nature-figure` for journal-grade scientific plotting when its trigger fits. If that skill requires the user to choose Python or R, ask exactly that before plotting.

## Required Reading

Read from the active project:

1. `config/project_config.md`
2. `01_draft/data_inventory.md`
3. `02_reference/style_notes.md`
4. `02_reference/reference_index.md`
5. Relevant target-journal files and `02_reference/writing_samples`
6. Existing `03_output/supplement/data_analysis_plan.md`, if present
7. Existing `03_output/supplement/visualization_plan.md`, if present
8. Relevant source data, images, tables, figure scripts, and captions

In Chinese mode, use the equivalent configured paths.

## Workflow

1. Define the manuscript claim or result each requested figure should support.
2. Audit the relevant data or source images before plotting or composing.
3. Choose the figure type because it clarifies interpretation, not because the source file is available.
4. Create or update `03_output/supplement/visualization_plan.md` for substantial figure work.
5. Generate or revise files in `03_output/figures` using stable names such as `figure_1_methodology_flowchart.svg`.
6. Create a figure note or caption file when useful, for example `figure_1_methodology_flowchart.md`.
7. Update `03_output/supplement/claim_source_map.md` when the figure supports a major claim.
8. Update manuscript in-text citations and figure numbering when the user asks for integration.
9. Record figure generation or revision in `03_output/revision/change_log.md`.

## Figure Selection

Consider:

- Radar charts, heatmaps, paired profile plots, parallel coordinates, or slope charts for multi-attribute aesthetic profiles.
- Expert scoring heatmaps, mean/range plots, disagreement plots, ranking plots, or qualitative theme summaries.
- Traditional computer-vision metric heatmaps, scatterplots, paired-difference plots, or metric-conflict figures.
- Integrated multi-panel figures when the study depends on triangulated evidence.
- Manuscript-ready workflow diagrams for methods, data flow, model flow, evaluation design, or submission logic.
- Tables only when structured comparison is clearer than a plot.

## Figure Quality Rules

- Every figure must have a stable file name, title, complete caption, data/source note, and manuscript placement.
- Workflow figures must be finished scientific diagrams, not rough sketches.
- Use clear hierarchy, consistent typography, labeled stages, meaningful color coding, and journal-suitable resolution.
- Do not make decorative figures that do not support an argument.
- Do not use source images without checking copyright, permission, and source attribution needs.
- Preserve original image orientation in composite figures unless source evidence requires rotation.
- Verify orientation against the original files, especially photographs and user-flagged orientation-sensitive images.
- Keep figure numbering in first-citation order when integrating into the manuscript.
- In Markdown manuscript bodies, do not add visible local image file paths or address lines after figures. Keep only the figure image, title, caption, and concise source note; hidden Markdown image links may still contain the path needed for rendering.
- For manuscript SVG figures, do not place explanatory small-print notes, source notes, method notes, or file addresses inside the SVG. Keep the diagram itself clean and move explanation to the manuscript body, caption, source note, or formal note section.

## Visualization Plan Shape

Use:

```markdown
# Visualization plan

| Figure/table | Claim served | Source data | Visual form | Output file | Manuscript placement | Status |
| --- | --- | --- | --- | --- | --- | --- |

## Excluded candidate figures

| Candidate | Reason excluded |
| --- | --- |

## QA notes

- Orientation checks:
- Caption checks:
- Journal format checks:
```

## Final Check

Report:

- Files created or changed.
- Data or image sources used.
- Claims each figure supports.
- Remaining permission, resolution, orientation, or caption TODOs.
