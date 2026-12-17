# 在任意文件夹开始论文

直接打开论文文件夹即可使用，无需写入标志文件。给定任意外部目录时，把它作为论文根，无需 paper_ 编号或特定语言。已有结构先沿用，按需创建输出文件。只有明确要求生成整套模板时才运行以下命令。

    python scripts/new_project.py --project-dir "论文目录" --title "题目" --workspace-language zh --language English --dry-run

确认范围后去掉 --dry-run。目录语言与稿件语言独立。默认保留已有文件，不传 --overwrite-templates。只有 --workspace 与 --slug 兼容模式会在指定父目录下创建命名子目录；--no-set-active 保留旧活动记录。路径中空格和中文无需改名。
