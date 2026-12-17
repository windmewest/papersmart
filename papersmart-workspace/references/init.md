# 共享目录可选

调用任何 Skill 都无需预先创建工作区。只读定位用 python scripts/projects.py --project-dir "论文目录"。需要初始化公共资源时才运行 python scripts/init_papersmart.py --workspace "共享区父目录" --language en（或 zh）。分别创建 shared 或 共享，含 literature 和工具等目录。仅在用户明确要求时安装配套技能。保留现有配置。

共享目录按 --shared、环境变量 PAPERSMART_SHARED、用户主目录 .papersmart/shared-path.txt（单行绝对路径）、共享目录内的安装位置、用户主目录 PaperSmart/shared 依次选择。--workspace 是旧版指定共享区父目录的方式。可将 projects.py 输出的 library 传给 evidence.py 与 zotero_read.py 的 --library。若目录受同步软件管理，避免多台机器同时打开同步中的 SQLite；可用 --library 指定本地库。共享目录不可用时仍可处理当前论文，报告缺失资源，不能自动改用其他论文。
