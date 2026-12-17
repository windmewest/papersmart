---
name: papersmart-review
description: "独立审阅研究方案、方法、稿件，模拟同行评审与投稿前检查。Critique manuscripts without editing."
---

# PaperSmart Review

先读同级 Writing 的 [格式规则](../papersmart-writing/references/formats.md)。作者自选 Markdown 或 Word 主稿，优先本次明确目标和当前版本。Markdown 按实际行号；Word 按选区、章节与原句，保留图表、域和作者格式，只标黄改动文字。指定范围外的联动只报告。仅审阅不写稿。

## Project location

以用户指定的论文目录为准，否则使用当前论文目录。任意文件夹均可直接使用，无需注册、迁移、共享配置或创建模板。需要解析时用同级 papersmart-workspace/scripts/projects.py，保留用户工作目录。跨项目文献库使用其 library 值，受授权范围限制。共享资料可缺省，历史 active_project 不得改变当前目标。沿用现有目录、语言与用户约定，下面的路径是相对论文目录的默认值。只读任务不写文件。


冻结输入版本、可见材料和审阅问题。默认只给意见，禁止改稿。
1. 先按读者可见材料评估推断有效性、原创性、方法与呈现。未经实际隔离不得虚称多位评审。
2. 再按授权回查原始材料。analysis 复算，airef 核查引用。区分正文未交代、原件缺失、证据冲突和改进建议。即便只有一个视角提出，也要检查可验证的硬错误。
3. 每项保留 ID、严重程度、版本与位置、主张、证据、影响、修法和关闭条件。仅要求讨论则口头反馈，否则存 revision 下的版本化报告。
4. 复审逐条标明已解决、部分解决、保留异议、待补实验或新增。要求实施才交 revision。主线调整回 research。
