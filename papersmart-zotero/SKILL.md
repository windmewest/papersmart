---
name: papersmart-zotero
description: "Zotero 专项维护、集合读取、知网转换器和导入排错。For research collection use papersmart-literature."
---

# PaperSmart Zotero

Literature 主导研究流程。受其协调时直接完成本步骤并向同一任务返回结果，不再次转交入口。对明确要求入库的个人集合，使用同级 papersmart-literature/references/workflow.md 和 scripts/pipeline.py 经 Zotero 10 授权写入。读库、安装检查、仅检索不写 Zotero。禁止直接修改数据库。

## Project location

以用户指定的论文目录为准，否则使用当前论文目录。任意文件夹均可直接使用，无需注册、迁移、共享配置或创建模板。需要解析时用同级 papersmart-workspace/scripts/projects.py，保留用户工作目录。跨项目文献库使用其 library 值，受授权范围限制。共享资料可缺省，历史 active_project 不得改变当前目标。沿用现有目录、语言与用户约定，下面的路径是相对论文目录的默认值。只读任务不写文件。


确定库、集合和来源。知网多选及转换器维护见 [CNKI](references/cnki.md)，未要求安装不传 --install。
1. Web of Science 留下数据库、检索式、时间与收录依据。Elsevier ScienceDirect 等文章页优先 Connector，核对 DOI 和出版版本，出版平台不能证明 SCIE 收录。
2. DOI 用 Zotero 按标识符添加，RIS/BibTeX 用导入预览。登录、机构权限及付费由用户处理。无法使用浏览器时明确未实测。
3. 按 [本地同步](references/local.md) 只读预览指定集合，按授权索引本次附件。区分题录、已绑定、有效 PDF、缺件、重复、待复核。不得直接修改数据库、自动合并、删除或上传。
4. 交 literature 做内容判断。仅阅读已有库时不导入新记录。
