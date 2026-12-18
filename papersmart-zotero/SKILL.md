---
name: papersmart-zotero
description: "Zotero Connector 采集前查重、指定集合复用、只补 PDF、知网转换器、附件核验、合并复核与网页收尾。Literature coordinates research."
---

# PaperSmart Zotero

Literature 主导研究，受其协调后直接完成采集、回读与交接。只检索、预览或排错时不写 Zotero。只在用户授权的库、项目和批次内操作。禁止直接修改 Zotero 数据库、伪造 Connector 调用、自动同意授权或绕过访问限制。

## Project location

使用用户指定论文目录或当前论文目录。项目可以在任意文件夹，无需注册、迁移或初始化。沿用现有项目约定，私有计划、状态、附件和日志留在该项目，按同级 papersmart-workspace/scripts/projects.py 解析共享证据库。历史 active_project 不改变当前目标。

## 每批必做

1. 先读 [Connector 操作与收尾](references/connector.md)。确认桌面实例、个人库或群组、集合键与名称、浏览器和登录状态。记录原有窗口及标签归属，标明本任务新增的检索、详情、PDF 和验证标签。
2. **先查同一库，再决定是否点击。** 使用 [只读预检](scripts/connector_guard.py) 检查候选与本批记录。未授权跨集合读取、读库失败或无法确认身份时只做检索和暂存，说明去重范围。不要把当前分类未命中当作全库未收录。
3. **只有确认全新的作品才执行一次新建。** 在 Connector 与 DOI/API、RIS、BibTeX 等入口中选一条路径。优先使用论文详情页的专用转换器。知网见 [CNKI](references/cnki.md)，未要求安装不传 --install。出版平台本身不能证明 Web of Science 或 SCIE 收录。
4. 库内已存在就沿用原父条目。其他分类已有时只添加分类关系。缺全文只向已确认的父条目补附件。已有附件先验证文件与版本。多重命中、首发转正式版、疑似重复、不同 PDF 版本进入复核。不要因超时、空题录、快照或 PDF 下载失败再次保存文章。
5. [本地回读](references/local.md)确认父键、集合、附件键、文件可读且题名和作者对应。仅对核实过的版本交给 Literature 预处理。若需要 API 写入，遵守同级 papersmart-literature/references/workflow.md。用户明确同意特定范围的合并时才用 Zotero 原生合并，先备份冲突字段并核验附件，禁止以删代合。
6. **收尾是完成条件。** 每批、任务改线、中断及交付前，关闭本任务已处理的检索、论文及 PDF 标签。留下还需验证、登录、授权、选择、下载或排错的网页。用户原有、已接管、归属不明的标签保持不动。复查浏览器并说明保留原因和恢复位置。不要整窗批量关闭。

返回新增、复用、仅补附件、待确认、有效全文、预处理成功和待复核页数，并简报网页收尾。不把点击次数、网页快照或下载提示当成入库结果。
