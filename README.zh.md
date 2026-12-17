# PaperSmart 0.6.1 · 任意目录项目

直接在任意论文目录调用 Skill。指定路径优先，未指定时从当前目录向上识别最近的论文配置，否则使用当前文件夹。无需 projects/、注册或初始化。既有项目保留原位。共享文献与模板独立存放，见[共享目录配置](papersmart-workspace/references/init.md)。

安装时将带 SKILL.md 的 12 个 papersmart-* 目录作为同级文件夹放入个人技能目录。升级时备份并停用旧版 init、new-project、update、outline、draft、cnki 自动入口，兼容命令留在 commands。Python 3.10+，文献依赖见 [requirements.txt](papersmart-literature/requirements.txt)。[English](README.en.md)


按研究任务选择 Skill。需要直接引文时先核对原页，保留未解决事项。旧命令继续可用。原项目无需迁移目录。此版本不含 Atlas。

| 入口（均以 papersmart- 开头） | 主要任务 |
|---|---|
| workspace | 合并 init、new-project、update。初始化、创建、查看、切换与补缺 |
| zotero | 替代 cnki，保留知网采集与排错，加入指定 Zotero 集合的只读预览和附件索引 |
| literature | 分批精读、检索原页、复用证据、生成阅读卡和综述 |
| research | 承接 outline，讨论选题、研究设计、结果解释和大纲 |
| analysis | 数据处理、复算、配对检查和敏感性分析 |
| writing | 承接 draft，起草与重构正文 |
| airef | 逐条检查主张、来源、引文与页码 |
| figures | 科研制图、来源和图文一致性 |
| review | 独立审阅，默认不改正文 |
| revision | 实施指定修改并逐项回复 |
| translation | 中英双向翻译与版本核对 |
| submission | 投稿材料与正式交付检查 |

## 使用

在新会话中输入 $papersmart-review 只评审方法，不改稿。或使用 $papersmart-zotero 预览指定集合，再用 $papersmart-literature 检索证据。使用 $papersmart-analysis 时提供源表和配对依据。无需新建论文即可讨论或分析。

- [总入口与任务分派](commands/papersmart.md)
- [Zotero 预览、权限范围与同步](papersmart-zotero/references/local.md)
- [逐页提取、文字定位与审计](papersmart-literature/references/evidence.md)
- [知网转换器与 Connector](papersmart-zotero/references/cnki.md)

程序以按需执行为主。自动后台监听、真实站点认证、无人审核的直接引文、Word 字段更新和完整 CSL 排版均未提供。分析、审阅、翻译等以 Skill 引导实际任务，非全自动批处理软件。Markdown 审计仅核对通过标记加入的引文。旧版 README.pdf 若存在只作历史参考。
