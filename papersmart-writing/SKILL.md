---
name: papersmart-writing
description: "撰写 Markdown 或 Word 论文，按行修改或按选区改写、高亮和插图。Draft and edit MD or Word manuscripts."
---

# PaperSmart Writing

## 作者选择主稿

先读 [格式与修改规则](references/formats.md)。两种格式都能从初稿用到发表前，每篇独立选择，不强制转换。明确或已有主稿就沿用；新稿未定先询问。接收 Literature 的写作或修订任务时直接实施。
- Markdown 读 [按行规则](references/markdown.md)，用 scripts/md_lines.py 按磁盘行号编辑。
- Word 用 Documents 技能与原生选区或 scripts/word_selection.py，核对当前版本，局部修改默认标黄变化文字，保护图片、图注、引文域和作者格式。只处理选区时不触发整篇写作步骤。

## Project location

以用户指定的论文目录为准，否则使用当前论文目录。任意文件夹均可直接使用，无需注册、迁移、共享配置或创建模板。需要解析时用同级 papersmart-workspace/scripts/projects.py，保留用户工作目录。跨项目文献库使用其 library 值，受授权范围限制。共享资料可缺省，历史 active_project 不得改变当前目标。沿用现有目录、语言与用户约定，下面的路径是相对论文目录的默认值。只读任务不写文件。


纯审阅交 review，系统返修按 revision 规则，仅讨论交 research。写稿读 [完整写作流程](references/draft.md)，保留原有污染检查。
复用已确认论证，委托 literature 补检、analysis 复算、figures 制图。已有资料充分时无需机械重复步骤。逐条维护主张与证据映射，不凑文献数量。
Markdown 直接引文用 {{quote:证据ID}}，按 papersmart-literature/references/evidence.md 核验渲染。Word 依格式规则从已核记录插入并回读。不得重打原话。缺证据保留明确 TODO。主结论变化时先列备选解释，禁止将讨论、审稿意见和操作说明写进正文。
