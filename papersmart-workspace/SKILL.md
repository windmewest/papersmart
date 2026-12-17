---
name: papersmart-workspace
description: "在任意目录使用 PaperSmart，按需创建论文模板、定位共享文献库或维护旧结构。Resolve any project folder and shared resources."
---

# PaperSmart Workspace

已有论文可直接读取与使用，日常调用无需初始化、注册、移动、切换或新建目录。先读所在目录约定。用户明确指定目录优先，否则从工作目录向上找最近的论文配置；未命中时直接使用当前文件夹。不要把用户明确选定的子项目归到父项目。只读任务不写入。
- 运行 scripts/projects.py 只读查看路径。脚本路径从 Skill 目录解析，保留用户的当前工作目录，或传 --project-dir 绝对路径。共享位置见 [配置](references/init.md)。
- 要求创建结构时用 [建项目](references/new-project.md)；已有目录按 [补缺](references/update.md) 操作。先检查自定义路径、语言、原稿与输出位置。仅创建所请求的文件。
- 论文的文献选择、主张、审阅、稿件和快照保留在本项目。跨项目复用仅限授权书目、附件派生内容、模板与通用工具。
