---
name: papersmart-analysis
description: "数据清洗、统计、实验评价、数值复算、敏感性与复现。Analyze research data and verify quantitative claims."
---

# PaperSmart Analysis

## Project location

以用户指定的论文目录为准，否则使用当前论文目录。任意文件夹均可直接使用，无需注册、迁移、共享配置或创建模板。需要解析时用同级 papersmart-workspace/scripts/projects.py，保留用户工作目录。跨项目文献库使用其 library 值，受授权范围限制。共享资料可缺省，历史 active_project 不得改变当前目标。沿用现有目录、语言与用户约定，下面的路径是相对论文目录的默认值。只读任务不写文件。


允许无稿件分析。先查原数据、字段、代码和环境。确定分析单位、量表、独立性、配对、缺失和排除。原件只读。
1. 保留输入哈希和数据字典。对括号、混合量表、异常编码同时保留原值、解析规则和依据。歧义影响结果则列替代口径。
2. 在项目 supplement/analysis 下保存分析代码、输入版本、参数、环境、随机种子与结果。仅核验时用隔离任务目录。按键校验缺失和重复，先计算再舍入。
3. 描述性配对可用 scripts/paired.py --help，检查共同基线和聚类，不能把多次比较算作独立重复。模型评价检查数据泄漏与划分。定性分析保留反例和原位置。
4. 输出逐项结果、异常、分母、敏感性、局限及复算命令。区分重算存档和重新训练。研究解释交 research，图件交 figures。默认不改正文。
