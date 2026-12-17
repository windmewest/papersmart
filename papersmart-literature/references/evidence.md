# 本地证据工具

省略 --library 时默认使用共享目录下的 literature，与论文目录无关。指定 --library 可使用独立本地索引。查看共享路径运行同级 papersmart-workspace/scripts/projects.py。

从本 Skill 目录运行 scripts/evidence.py，Python 3.10+ 与 SQLite FTS5 trigram。安装 requirements.txt 或复用含 pdfplumber、pypdf、pypdfium2 的环境。Windows Codex 可用用户目录下 .cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe。数据库放本机授权目录，不同步运行中的 SQLite。每个权限范围用独立库，跨项目复用限同一获准范围。数据库包含原文和路径。

    python scripts/evidence.py --library LIB ingest "paper.pdf" --ref Yi2023 --layout two
    python scripts/evidence.py --library LIB search "highly subjective nature" --limit 5
    python scripts/evidence.py --library LIB page DOC 1
    python scripts/evidence.py --library LIB quote DOC 1 START END "p. 22388" --ref Yi2023
    python scripts/evidence.py --library LIB approve ID PROJECT REVIEWER "原页核对和项目适用理由" --confirmed-by-human
    python scripts/evidence.py --library LIB render PROJECT draft.md checked.md
    python scripts/evidence.py --library LIB audit PROJECT draft.md checked.md

LIB 代表数据库目录，DOC 是 document 输出值。默认单栏，双栏按左右半页抽取，需检查跨栏标题、表格和脚注。追加 --ocr chi_sim+eng 时用本机 Tesseract 和已安装语言包处理疑似扫描页。未启用 OCR 或失败页查 attention。每个版本有 manifest.json、pages.jsonl 和 fulltext.md。重新运行同版同配置复用。检索用规范化文本，候选上限 50 页。只把相关页带回上下文。

START 和 END 是 page 返回的 text 解码后的 Unicode 字符半开区间，不在检索摘要中计数。可用 Python text.index 和 len 计算，重复文本要按上下文消歧。工具从页面切片生成 ID 和原文。PDF 页序从 1 起，标签单列，printed 参数由人对照页面核实；没有印刷页码时按期刊允许的 PDF 页或段落明确标记。跨页拆成多个记录，分别检查。逐字核对原 PDF 和语境，OCR、连字符、公式或空格不可靠时停下，不能猜字或静默改写。只在人明确确认该段与适用范围后记录批准，AI 不能自签。审核日志是本地记录，不提供身份认证。

正文模板用 {{quote:ev_...}}，原文外的引号由作者设置。render 只向新路径写 UTF-8 Markdown 与 .evidence.json，插入原文和来源定位，保留原始换行。audit 重验源文件、页、文字、项目、模板与输出。失败退出 4。只审计已标记引文；另查未标引文、意译、来源适用性及最终 Word/PDF 排版。此工具不代替全文学术审阅或 CSL 渲染。
