# 指定范围补缺

    python scripts/update_papersmart.py --project-dir "论文目录" --dry-run
    python scripts/update_papersmart.py --workspace "共享区父目录" --dry-run

第一条仅预览单篇内部模板，第二条仅预览共享结构。明确要求应用后去掉 --dry-run。保留旧目录，不批量更新其中的论文。已有个性化结构无需套用模板。旧版 --workspace ROOT --switch NAME 只记录历史偏好，不凌驾于当前路径。
