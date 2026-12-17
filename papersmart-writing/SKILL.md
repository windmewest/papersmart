---
name: papersmart-writing
description: "论文正文写作、重大章节重构和全文整合。Draft manuscripts or rebuild Results and Discussion."
---

# PaperSmart Writing

## Project location

以用户指定的论文目录为准，否则使用当前论文目录。任意文件夹均可直接使用，无需注册、迁移、共享配置或创建模板。需要解析时用同级 papersmart-workspace/scripts/projects.py，保留用户工作目录。跨项目文献库使用其 library 值，受授权范围限制。共享资料可缺省，历史 active_project 不得改变当前目标。沿用现有目录、语言与用户约定，下面的路径是相对论文目录的默认值。只读任务不写文件。


纯审阅交 review，局部修改交 revision，仅讨论交 research。写稿读 [完整写作流程](references/draft.md)，保留原有污染检查。
复用已确认论证，委托 literature 补检、analysis 复算、figures 制图。已有资料充分时无需机械重复步骤。逐条维护主张与证据映射，不凑文献数量。
直接引文用 {{quote:证据ID}}，按 papersmart-literature/references/evidence.md 核验渲染。不得重打原话。缺证据保留明确 TODO。主结论变化时先列备选解释，禁止将讨论、审稿意见和操作说明写进正文。
