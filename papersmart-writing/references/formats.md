# 由作者决定 Markdown 或 Word 主稿

此规范供 Literature、Writing、Revision、Review、AIREF、Translation、Figures 和 Submission 共用。以下脚本相对 papersmart-writing 安装目录。

## 选择与延续

1. 只查资料或讨论时不询问稿件格式、不创建主稿。用户直接指定本次文件或使用可识别的 Word 选区时优先处理它。若当前指令和选区冲突、多个目标不明确，先确认对象。
2. 用户没指定时，先用 scripts/manuscript.py --project ROOT 查看项目设置与既有主稿。自定义目录遵从作者的项目说明。无既有主稿时询问一次“这篇论文用 Markdown（.md，按行编辑）还是 Word（.docx，选区、图片与高亮）？”未收到选择时继续做检索、证据核验等独立工作，暂不落稿。不要在已有多个候选时按修改时间猜测。
3. 新建时可用 --format md 或 --format word 解析建议路径。中文目录用 03_输出/正文，英文目录用 03_output/manuscript。仅在首次确定主稿或作者明确更换主稿后，调用 scripts/manuscript.py --project ROOT --file "相对路径" --remember 将已存在主稿相对路径记入该项目 .papersmart-manuscript.json。一次性修改、只读和只改选区不写设置。无配置也能用。禁止把论文选择写入共享库或从另一项目继承。
4. 用户选择切换主稿时保留原件，另存新格式并核对图像、公式、引文、脚注和交叉引用后再改设置。导出副本不自动切换。没有双向自动同步。PDF 预处理生成的 Markdown 与主稿格式无关。

## Markdown

按 [按行编辑](markdown.md) 读取最新磁盘版本，以实际行号、原句和哈希校验范围，显示差异。仅此分支使用 md_lines.py 与 Markdown 引文模板。

## Word

- 有连接时先列出 Word 会话，确认文档，再检查该会话的工具清单与参数。优先读取实时选区、上下文与版本并使用相应原生范围操作。写入前再次确认选区未改变，只替换所选内容，回读核实。如无选区权限，使用用户提供的原句或已保存文件中的唯一位置；不能假装看到了实时选区。未保存修改优先于磁盘副本。禁止绕过正在编辑的 Word 覆盖磁盘文件。
- Windows 桌面 Word 中作者已明确选定目标时，若没有宿主选区工具，可用 PowerShell 的 scripts/word_live.ps1 -File "完整路径.docx" 只读取得 Text 与 Fingerprint。确认内容后追加 -Expected 指纹 -Replacement "替换文字" -Apply。仅支持主文档同格式单段纯文字，整段替换内容标黄，可用 -NoHighlight。只传需替换的选区，未选部分保持不变。脚本验证活动文件与选区，提供一次撤销，不会保存或关闭 Word，需提示用户保存。连接失败或有复杂对象时停用脚本，禁止切换到其他文档。
- 新建完整 Word 稿或做复杂修改时遵循 Documents 技能，使用原生标题、段落、表格和嵌入式图片、题注、替代文本。优先用户模板，图片保留比例、来源与编号。读回并渲染检查受影响的页面与全部交付页。不要先转 Markdown 再覆盖 Word。
- 默认只将新增或替换的文字标黄，保留其他高亮和作者格式。用户可要求取消本次高亮、使用修订模式或只给建议。删除内容用差异说明或真实修订展示。高亮不等于修订记录。涉及跨段、表格结构、Zotero 引文字段、公式、脚注、域、批注、文本框和修订记录时使用支持该对象的原生工具，不能抹平格式。无法保留时给出待选方案，勿覆盖。
- 对已保存的单段普通文字，可用 Python 3.10+ 与 python-docx 1.2 的 scripts/word_selection.py。先定位，核对段落、原句和文件哈希。段落从 1 起，按文档顺序包括表格单元格。重复文本需明确 --offset（段内 Unicode 字符从 0 起）。--output 写全新副本；只在明确编辑关闭的主稿时使用 --apply；--no-highlight 不加新高亮。

      python scripts/word_selection.py paper.docx --find "选中的原句"
      python scripts/word_selection.py paper.docx --paragraph 8 --find "选中的原句" --new "核对后的新句" --expect SHA256 --output checked.docx

## 引用与检查

两种格式都核对附件版本、原页、上下文与限制。Word 中引用取自已批准的证据记录，逐字符回读核对，在项目证据对应表记录章节、段落、原句、证据 ID 与出处。保留既有 Zotero 字段，禁止将静态引用标成动态字段。不能对 DOCX 运行 evidence.py 的 Markdown render/audit。用 scripts/audit_manuscript_contamination.py --file 主稿 扫描 MD 行或 DOCX 正文段落，另查 Word 页眉页脚、脚注与批注。主稿有变化再核查受影响的图、表、引文和声明，不扩大局部修改。
