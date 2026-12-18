# 只读接入

集合预览只描述该集合的现状。执行新建或补件前先按 [预检和网页收尾](connector.md) 区分库内已有记录、仅缺附件、未同步文件和新作品。

省略 --library 时默认使用共享目录下的 literature，与论文目录无关。显式指定可使用独立索引。

参照 [Zotero Local API](https://www.zotero.org/support/dev/web_api/v3/local_api)。开启本机 API 后运行 scripts/zotero_read.py。以下命令在本 Skill 目录下运行，Python 使用装好 literature 依赖的解释器。

    python scripts/zotero_read.py
    python scripts/zotero_read.py --collection ABCD1234
    python scripts/zotero_read.py --collection ABCD1234 --profile home --root "允许的附件根目录" --library "本地派生库" --apply

默认个人库，群组加 --group 数字ID。profile 用该 Zotero 实例的唯一固定别名。每次只处理指定集合本身，子集合单独运行。预览不建库。apply 仅写 PaperSmart 本地派生库，Zotero 仅 GET。只索引根目录内已有 PDF。缺附件、同步未完成或路径越界会列出。混合排版先按默认导入，对有问题的单篇使用 evidence.py ingest --layout two 重建。可选 --ocr chi_sim+eng。人工新增后重新执行，按字节与抽取配置复用；没有后台监听。不要把个人库、派生文本或本机路径提交到公开库。
