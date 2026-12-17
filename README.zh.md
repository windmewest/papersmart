# PaperSmart 技能

[English](README.md)

![PaperSmart workflow](assets/papersmart-hero.png)

PaperSmart 是一组用于科研论文项目的可复用技能。它不是“一键写论文”的工具，而是一套可执行的工作流程：原始材料、参考资料、生成稿、图表、修订、翻译和投稿文件各放其位，后续修改可以追踪。

当一个论文项目不再只是一个文档时，PaperSmart 会更有用：它适合管理数据表、图像、期刊规则、写作样本、审稿意见、中文翻译和投稿材料。

## 技能列表

| 技能 | 什么时候用 | 主要输出 |
| --- | --- | --- |
| [`PaperSmart-init`](papersmart-init/SKILL.md) | 第一次搭建工作区 | 工作区目录、语言配置、模板、可选配套技能 |
| [`PaperSmart-update`](papersmart-update/SKILL.md) | PaperSmart 升级后，需要更新既有工作区结构 | 缺失目录和模板、保留记录、迁移说明、更新报告 |
| [`PaperSmart-new-project`](papersmart-new-project/SKILL.md) | 开始新的论文项目 | 新的 `paper_XX_slug` 项目文件夹 |
| [`PaperSmart-CNKI`](papersmart-cnki/SKILL.md) | 从知网检索结果批量保存论文到 Zotero | 当前页所选题录、全文核验和缺失清单 |
| [`PaperSmart-outline`](papersmart-outline/SKILL.md) | 正式起草前梳理论证 | 核心论点、章节计划、证据计划、图表计划 |
| [`PaperSmart-draft`](papersmart-draft/SKILL.md) | 生成全文初稿或大幅重写 | 正文，以及分析、文献、可视化、主张来源文件 |
| [`PaperSmart-revision`](papersmart-revision/SKILL.md) | 已有正文后做局部修改 | 修订后的文字、同步后的引用和图表、修改记录 |
| [`PaperSmart-AIREF`](papersmart-airef/SKILL.md) | 正文含有 `*内容*AIREF` 标记 | 已验证的引用支持、必要时收窄后的主张、引用决策记录 |
| [`PaperSmart-translation`](papersmart-translation/SKILL.md) | 需要中文学术版本 | `paper_zh.md` 和翻译说明 |
| [`PaperSmart-figures`](papersmart-figures/SKILL.md) | 规划、生成或检查论文图表 | 图表文件、题注、可视化计划 |
| [`PaperSmart-submission`](papersmart-submission/SKILL.md) | 准备期刊投稿包 | 标题页、匿名稿、声明、投稿信、检查清单 |

## 语言模式

`PaperSmart-init` 会先询问工作区语言。默认使用英文。选择中文后，工作区会使用中文文件夹名和中文模板文件。

后续 PaperSmart 技能会读取 `papersmart_profile.md`，并按配置语言输出。

| 模式 | 配置文件位置 | 文件夹命名 | 输出语言 |
| --- | --- | --- | --- |
| 英文 | `shared/memory/papersmart_profile.md` | `projects/`、`shared/`、`01_draft/`、`02_reference/`、`03_output/` | 英文 |
| 中文 | `共享/记忆/papersmart_profile.md` | `项目/`、`共享/`、`01_草稿/`、`02_参考/`、`03_输出/` | 中文 |

## 澄清提问机制

`PaperSmart-outline` 和 `PaperSmart-draft` 内置类似 grill me 的澄清提问机制。当当前项目、目标期刊、文章类型、核心论点、证据边界、资料权威性、数据分析准备状态或文献检索范围存在会影响写作方向的不确定性时，PaperSmart 会先暂停并提出少量关键问题。

每个问题会给出明确选项，标注一个可辩护的 `(Recommended)` 默认选项，并保留最后一个 `自行输入` 选项。重要决定会记录在日志或补充文件中，不会写入论文正文。

## 文件结构

英文模式：

```text
PaperSmart/
  projects/
    paper_01_short_slug/
      config/
        project_config.md
      logs/
        writing_log.md
        decision_log.md
      01_draft/
        README.md
        data_inventory.md
        data/
        figures/
        tables/
        notes/
      02_reference/
        README.md
        style_notes.md
        reference_index.md
        literature/
        target_journal/
        writing_samples/
      03_output/
        README.md
        manuscript/
        tables/
        figures/
        supplement/
        revision/
        translation/
        submission/
  shared/
    docs/
    prompts/
    tools/
    skills/
    memory/
```

中文模式：

```text
PaperSmart/
  项目/
    paper_01_short_slug/
      配置/
        项目配置.md
      日志/
        写作日志.md
        决策日志.md
      01_草稿/
        说明.md
        数据清单.md
        数据/
        图像/
        表格/
        笔记/
      02_参考/
        说明.md
        风格说明.md
        参考索引.md
        文献/
        目标期刊/
        写作样本/
      03_输出/
        说明.md
        正文/
        表格/
        图像/
        补充材料/
        修订/
        翻译/
        投稿/
  共享/
    文档/
    提示/
    工具/
    技能/
    记忆/
```

## 目录规则

| 目录 | 放什么 | 不放什么 |
| --- | --- | --- |
| `01_draft/` 或 `01_草稿/` | 原始草稿、数据、图片、表格、笔记、作者指示 | 最终生成稿 |
| `02_reference/` 或 `02_参考/` | 期刊文件、文献、引用文件、风格说明、写作样本 | 项目输出或修订日志 |
| `02_reference/writing_samples/` 或 `02_参考/写作样本/` | 用于学习语气、结构、标题和段落节奏的写作样本 | 证据材料，除非正文明确讨论其观点 |
| `03_output/` 或 `03_输出/` | 正文、表格、图像、补充材料、翻译稿、投稿包 | 未追踪来源的原始材料 |
| `config/` 或 `配置/` | 项目元数据、期刊信息、待确认声明 | 正文 |
| `logs/` 或 `日志/` | 写作过程和重要决策 | 数据文件或投稿包 |
| `shared/` 或 `共享/` | 跨项目文档、提示、工具、技能、记忆 | 单篇论文材料 |

## 更新既有工作区

拉取新版 PaperSmart 后，使用 `PaperSmart-update` 更新既有工作区。它只补齐当前版本需要的目录和模板，不破坏已有项目文件。

```text
使用 $papersmart-update 安全更新当前 PaperSmart 工作区。
```

更新脚本会创建缺失的文件夹和缺失模板，并保留已有项目文件、原始材料、输出、memory、shared 资源、修订记录和投稿包。需要先检查计划时，先运行 dry run。

```bash
python shared/skills/papersmart-update/scripts/update_papersmart.py --workspace . --dry-run
```

## 工作流程

```mermaid
flowchart LR
  A["PaperSmart-init<br/>工作区初始化"] --> U["PaperSmart-update<br/>安全结构更新"]
  A --> B["PaperSmart-new-project<br/>新论文项目"]
  U --> B
  B --> C["草稿/原始材料"]
  B --> D["参考材料<br/>期刊、文献、写作样本"]
  C --> E["PaperSmart-outline<br/>论证和证据计划"]
  K["PaperSmart-CNKI<br/>知网检索与 Zotero 附件核验"] -.-> D
  D --> E
  E --> F["PaperSmart-draft<br/>正文和分析输出"]
  F --> G["PaperSmart-figures<br/>图表、题注、检查"]
  F --> H["PaperSmart-revision<br/>局部修订"]
  F --> I["PaperSmart-translation<br/>中文学术版本"]
  G --> J["PaperSmart-submission<br/>投稿包"]
  H --> J
  I --> J
```

## 从知网关键词检索页批量保存到 Zotero

用 `/papersmart-cnki` 或 `$papersmart-cnki` 检查配置、测试或导入论文。技能自带[关键词检索转换器](<papersmart-cnki/assets/CNKI Search.js>)。另需安装 Zotero Connector 和兼容的中文社区基础转换器 `CNKI.js`。详见[依赖检查与回退说明](papersmart-cnki/SKILL.md)。

1. 关闭 Zotero，在仓库根目录用 Python 3.9 或更高版本执行下方命令。请把占位路径换成 Zotero 数据目录中的实际 translators 文件夹。第一条命令只检查，第二条只新增文件，发生冲突时保留原件。
2. 启动 Zotero，在知网检索关键词，选择“学术期刊”。等列表加载后点击浏览器工具栏的 **Save to Zotero (CNKI Search)**，在弹窗中勾选论文，确认一次。翻页后重新选择。若仍显示 **Web Page**，在 Connector 选项确认桌面端已连接，再刷新结果页。
3. 逐篇核对题录和 PDF。能否获取全文取决于访问权限。用于写作前，核对支持具体主张的原文和页码。

```sh
python papersmart-cnki/scripts/install_cnki.py "<Zotero 数据目录>/translators"
python papersmart-cnki/scripts/install_cnki.py "<Zotero 数据目录>/translators" --install
```

验证环境为 Zotero 10.0.10、Edge Connector 5.0.218 和 2026-12-03 版 CNKI 基础转换器。独立库实测一次勾选两篇，新增两条题录，各有一份可读 PDF。离线测试可运行 `node --test tests/cnki-search.test.cjs` 和 `python -m unittest discover -s tests`。

## 安装

PaperSmart 支持两种安装方式。

如果需要 `/papersmart-draft` 这类 slash commands，请使用 **plugin 安装**。如果你的助手环境只支持直接读取技能文件夹，可以使用 **skills-only 安装**。

### 支持 Slash Commands 的 Plugin 安装

将本仓库作为本地 plugin 安装。plugin manifest 位于：

```text
.codex-plugin/plugin.json
```

安装并重启后，可以使用这些 slash commands：

| Slash command | 对应流程 |
| --- | --- |
| `/papersmart` | 自动选择合适的 PaperSmart 工作流 |
| `/papersmart-init` | `PaperSmart-init` |
| `/papersmart-update` | `PaperSmart-update` |
| `/papersmart-new-project` | `PaperSmart-new-project` |
| `/papersmart-outline` | `PaperSmart-outline` |
| `/papersmart-draft` | `PaperSmart-draft` |
| `/papersmart-revision` | `PaperSmart-revision` |
| `/papersmart-cnki` | `PaperSmart-CNKI` |
| `/papersmart-airef` | `PaperSmart-AIREF` |
| `/papersmart-translation` | `PaperSmart-translation` |
| `/papersmart-figures` | `PaperSmart-figures` |
| `/papersmart-submission` | `PaperSmart-submission` |

### Skills-Only 安装

将 `papersmart-*` 文件夹复制到你的助手技能目录，然后重启对应环境。

```text
<skills-dir>/
  papersmart-init/
  papersmart-update/
  papersmart-new-project/
  papersmart-cnki/
  papersmart-outline/
  papersmart-draft/
  papersmart-revision/
  papersmart-airef/
  papersmart-translation/
  papersmart-figures/
  papersmart-submission/
```

PowerShell：

```powershell
$dest = "<skills-dir>"
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Copy-Item -Recurse -Force .\papersmart-* $dest
```

Bash：

```bash
mkdir -p "<skills-dir>"
cp -R papersmart-* "<skills-dir>/"
```

## 快速开始

使用 slash commands：

```text
/papersmart-init
```

```text
/papersmart-draft
```

直接调用 skill：

```text
使用 $papersmart-init 初始化 PaperSmart 工作区。
```

```text
使用 $papersmart-update 在拉取新版后安全更新既有 PaperSmart 工作区。
```

```text
使用 $papersmart-new-project 为我关于 AI 与建筑教育的论文创建新项目。
```

```text
使用 $papersmart-outline 为当前 PaperSmart 项目生成基于证据的提纲。
```

```text
使用 $papersmart-draft 根据当前 PaperSmart 项目材料生成完整论文初稿。
```

```text
使用 $papersmart-airef 为 AIREF 标记的主张补充已验证引用。
```

## 写作边界

PaperSmart 的底线明确：

- 不编造数据、结果、引用、作者信息、伦理声明、基金、利益冲突或致谢。
- 不把聊天回复、用户评论、截图来源说明或写作计划写进论文正文。
- 缺失信息写成 `TODO: [具体缺失证据或待执行动作]`。
- 不在论文正文里解释证据缺口为什么可以后补、为什么不影响发表、为什么暂时保留。论文正文保持正式学术语气，相关判断写入修订记录、补充材料或日志。
- 原始材料留在草稿和参考目录。
- 生成物写入输出目录。
- Results 先分析再写，不机械复述表格内容。
- 每张图和每张表都要有稳定文件名、标题、题注、来源说明和正文引用。
- 重要主张必须能追溯到原始材料、数据、图表、文献或明确的作者指示。

## AIGEN、AIPO 与 AIREF

PaperSmart 支持在草稿和修订流程中使用行内编辑标记：

- `*内容*AIGEN` 表示根据上下文和已验证证据，重新生成这段实质性正文。
- `*内容*AIPO` 表示在不改变原意的前提下润色这段文字。
- `*内容*AIREF` 表示核验这条主张，寻找合适的学术或权威来源，加入引用标记，并在证据只支持较窄表述时同步收窄主张。

最终交付前应清除这些标记，除非用户明确要求保留标记版供审阅。它们只是工作流指令，本身不是证据。证据不足时，使用 `TODO: [具体缺失证据或待执行动作]`。

如果期刊、机构或出版方要求披露 AI 辅助，应把这些工作流记录整理成正式的 AI 使用声明或投稿说明，不要把零散的 `AIGEN`、`AIPO` 留在论文正文中。

## 公开同步隐私规则

同步 PaperSmart skill 到 GitHub 前，必须移除个人姓名、学者姓名、本地路径、私人项目标题、未发表论文细节、记忆文件摘录、机构内部材料、用户或客户标识，以及项目特定证据。公开 skill 文档只保留通用工作流规则。

## 许可证

专心研究和生活，论文这种杂活就交给AI吧
