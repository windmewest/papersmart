#!/usr/bin/env python3
"""Initialize a PaperSmart workspace in English or Chinese."""

from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import shutil
import subprocess
import tempfile
import textwrap
import urllib.request
from pathlib import Path


FIND_SKILLS_RAW = (
    "https://raw.githubusercontent.com/vercel-labs/skills/main/"
    "skills/find-skills/SKILL.md"
)
HUMANIZER_RAW = "https://raw.githubusercontent.com/blader/humanizer/main/SKILL.md"
NATURE_REPO = "https://github.com/Yuan1z0825/nature-skills.git"
NATURE_SKILLS = [
    "nature-academic-search",
    "nature-citation",
    "nature-data",
    "nature-figure",
    "nature-paper2ppt",
    "nature-polishing",
    "nature-reader",
    "nature-response",
    "nature-reviewer",
    "nature-writing",
]

PROFILE_NAME = "papersmart_profile.md"

PATHS = {
    "en": {
        "projects": "projects",
        "shared": "shared",
        "docs": "docs",
        "prompts": "prompts",
        "tools": "tools",
        "skills": "skills",
        "memory": "memory",
        "config": "config",
        "logs": "logs",
        "draft": "01_draft",
        "reference": "02_reference",
        "output": "03_output",
        "data": "data",
        "figures": "figures",
        "tables": "tables",
        "notes": "notes",
        "literature": "literature",
        "target_journal": "target_journal",
        "writing_samples": "writing_samples",
        "manuscript": "manuscript",
        "supplement": "supplement",
        "revision": "revision",
        "translation": "translation",
        "submission": "submission",
        "workspace_readme": "README.md",
        "project_readme": "README.md",
        "shared_readme": "README.md",
        "draft_readme": "README.md",
        "reference_readme": "README.md",
        "output_readme": "README.md",
        "project_config": "project_config.md",
        "data_inventory": "data_inventory.md",
        "style_notes": "style_notes.md",
        "reference_index": "reference_index.md",
        "change_log": "change_log.md",
        "local_revision_tasks": "local_revision_tasks.md",
        "writing_log": "writing_log.md",
        "decision_log": "decision_log.md",
    },
    "zh": {
        "projects": "项目",
        "shared": "共享",
        "docs": "文档",
        "prompts": "提示",
        "tools": "工具",
        "skills": "技能",
        "memory": "记忆",
        "config": "配置",
        "logs": "日志",
        "draft": "01_草稿",
        "reference": "02_参考",
        "output": "03_输出",
        "data": "数据",
        "figures": "图像",
        "tables": "表格",
        "notes": "笔记",
        "literature": "文献",
        "target_journal": "目标期刊",
        "writing_samples": "写作样本",
        "manuscript": "正文",
        "supplement": "补充材料",
        "revision": "修订",
        "translation": "翻译",
        "submission": "投稿",
        "workspace_readme": "说明.md",
        "project_readme": "说明.md",
        "shared_readme": "说明.md",
        "draft_readme": "说明.md",
        "reference_readme": "说明.md",
        "output_readme": "说明.md",
        "project_config": "项目配置.md",
        "data_inventory": "数据清单.md",
        "style_notes": "风格说明.md",
        "reference_index": "参考索引.md",
        "change_log": "修改记录.md",
        "local_revision_tasks": "局部修改任务.md",
        "writing_log": "写作日志.md",
        "decision_log": "决策日志.md",
    },
}


def today() -> str:
    return dt.date.today().isoformat()


def assistant_skills_dir(override: str | None = None) -> Path:
    if override:
        return Path(override).expanduser().resolve()
    for name in ("PAPERSMART_SKILLS_DIR", "ASSISTANT_SKILLS_DIR", "SKILLS_DIR"):
        value = os.environ.get(name)
        if value:
            return Path(value).expanduser().resolve()
    return Path.home() / ".skills"


def write_file(path: Path, content: str, overwrite: bool) -> bool:
    if path.exists() and not overwrite:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(content).strip() + "\n", encoding="utf-8")
    return True


def mkdir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def slugify(text: str) -> str:
    ascii_text = text.lower().encode("ascii", "ignore").decode("ascii")
    ascii_text = re.sub(r"[^a-z0-9]+", "_", ascii_text)
    ascii_text = re.sub(r"_+", "_", ascii_text).strip("_")
    return ascii_text[:48].strip("_") or "new_project"


def profile_path(root: Path, p: dict[str, str]) -> Path:
    return root / p["shared"] / p["memory"] / PROFILE_NAME


def profile_content(language: str, active_project: str | None = None) -> str:
    p = PATHS[language]
    lines = [
        "# PaperSmart profile" if language == "en" else "# PaperSmart 配置",
        "",
        f"- language: `{language}`",
        f"- output_language: `{'English' if language == 'en' else '中文'}`",
        f"- active_project: `{active_project or 'TODO:'}`",
        "",
        "## Path map" if language == "en" else "## 路径映射",
        "",
    ]
    for key in [
        "shared",
        "config",
        "logs",
        "draft",
        "reference",
        "writing_samples",
        "output",
        "manuscript",
        "revision",
        "translation",
        "submission",
    ]:
        lines.append(f"- {key}: `{p[key]}`")
    return "\n".join(lines)


def workspace_files(root: Path, language: str, overwrite: bool) -> list[str]:
    p = PATHS[language]
    created: list[str] = []
    for relative in [
        f"{p['shared']}/literature",
        f"{p['shared']}/{p['docs']}",
        f"{p['shared']}/{p['prompts']}",
        f"{p['shared']}/{p['tools']}",
        f"{p['shared']}/{p['skills']}",
        f"{p['shared']}/{p['memory']}",
    ]:
        mkdir(root / relative)

    if language == "zh":
        files = {
            p["workspace_readme"]: """
            # PaperSmart

            每篇论文可使用任意独立目录；跨项目复用的文档、提示、工具、技能和记忆
            放在 `共享/`。
            """,
            f"{p['shared']}/{p['shared_readme']}": """
            # 共享

            这里只放跨项目复用资源。不要把单篇论文的草稿、数据、生成输出或投稿
            文件放在这里。
            """,
        }
    else:
        files = {
            p["workspace_readme"]: """
            # PaperSmart

            PaperSmart is a workspace for scientific manuscript projects. Keep each paper in any folder outside shared/.
            Put reusable documentation, prompts, tools, skills, and memory under
            `shared/`.
            """,
            f"{p['shared']}/{p['shared_readme']}": """
            # Shared

            Use this folder for reusable PaperSmart resources only. Do not put
            project-specific drafts, data, generated outputs, or submission
            files here.
            """,
        }

    files[f"{p['shared']}/{p['memory']}/{PROFILE_NAME}"] = profile_content(language)
    for relative, content in files.items():
        if write_file(root / relative, content, overwrite):
            created.append(relative)
    return created


def project_files(root, slug, title, language, overwrite):
    from new_project import PATHS as PROJECT_PATHS, create_dirs, project_templates
    project = root / slug
    create_dirs(project, PROJECT_PATHS[language])
    return project_templates(project, slug, title, "TODO:", "TODO:", "TODO:", "TODO:", language, overwrite)


def install_raw_skill(name: str, raw_url: str, dest: Path) -> tuple[bool, str]:
    skill_dir = dest / name
    skill_file = skill_dir / "SKILL.md"
    if skill_file.exists():
        return True, f"{name}: already installed"
    try:
        with urllib.request.urlopen(raw_url, timeout=30) as response:
            content = response.read().decode("utf-8")
        skill_dir.mkdir(parents=True, exist_ok=True)
        skill_file.write_text(content, encoding="utf-8")
        return True, f"{name}: installed from {raw_url}"
    except Exception as exc:
        return False, f"{name}: failed raw install: {exc}"


def run_command(args: list[str]) -> tuple[bool, str]:
    try:
        result = subprocess.run(
            args,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=240,
            check=False,
        )
    except Exception as exc:
        return False, f"{' '.join(args)} failed to start: {exc}"
    return result.returncode == 0, result.stdout.strip()


def copy_nature_from_clone(dest: Path) -> tuple[bool, str]:
    if all((dest / name / "SKILL.md").exists() for name in NATURE_SKILLS):
        return True, "nature skills: already installed"
    git = shutil.which("git")
    if not git:
        return False, "nature skills: git not found"
    with tempfile.TemporaryDirectory(prefix="papersmart-nature-") as tmp:
        repo_dir = Path(tmp) / "nature-skills"
        ok, output = run_command([git, "clone", "--depth", "1", NATURE_REPO, str(repo_dir)])
        if not ok:
            return False, f"nature skills: git clone failed: {output}"
        source_root = repo_dir / "skills"
        if not source_root.exists():
            return False, "nature skills: cloned repo has no skills directory"
        installed = []
        for source in source_root.iterdir():
            if not source.is_dir() or not source.name.startswith("nature-"):
                continue
            target = dest / source.name
            if target.exists():
                continue
            shutil.copytree(source, target)
            installed.append(source.name)
        if installed:
            return True, "nature skills: installed " + ", ".join(installed)
        return True, "nature skills: no missing nature skills found"


def install_companion_skills(root: Path, language: str, skills_dir: str | None = None) -> list[str]:
    dest = assistant_skills_dir(skills_dir)
    dest.mkdir(parents=True, exist_ok=True)
    notes = [f"Skills directory: {dest}"]

    for name, raw_url in [("find-skills", FIND_SKILLS_RAW), ("humanizer", HUMANIZER_RAW)]:
        ok, message = install_raw_skill(name, raw_url, dest)
        notes.append(message)
        if not ok:
            notes.append(f"Manual command: npx skills add {raw_url} -g -y")

    missing_nature = [name for name in NATURE_SKILLS if not (dest / name / "SKILL.md").exists()]
    if missing_nature:
        ok, output = run_command(["npx", "skills", "add", "Yuan1z0825/nature-skills", "-g", "-y"])
        notes.append("nature skills via npx: " + ("ok" if ok else "failed"))
        if output:
            notes.append(output)
    missing_nature = [name for name in NATURE_SKILLS if not (dest / name / "SKILL.md").exists()]
    if missing_nature:
        ok, message = copy_nature_from_clone(dest)
        notes.append(message)
    missing_nature = [name for name in NATURE_SKILLS if not (dest / name / "SKILL.md").exists()]
    if missing_nature:
        notes.append("Missing nature skills after install attempt: " + ", ".join(missing_nature))
        notes.append("Manual command: npx skills add Yuan1z0825/nature-skills -g -y")

    p = PATHS[language]
    notes_name = "install_notes.md" if language == "en" else "安装说明.md"
    write_file(
        root / p["shared"] / p["memory"] / notes_name,
        "# PaperSmart install notes\n\n" + "\n".join(f"- {note}" for note in notes),
        True,
    )
    return notes


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Initialize a PaperSmart workspace.")
    parser.add_argument("--workspace", default=".", help="Workspace root to initialize.")
    parser.add_argument("--language", choices=["en", "zh"], default="en", help="Workspace language. Default: en.")
    parser.add_argument("--project-slug", help="Optional project folder name.")
    parser.add_argument("--project-title", default="TODO: Working title", help="Project working title.")
    parser.add_argument("--install-skills", action="store_true", help="Install companion skills.")
    parser.add_argument("--skills-dir", help="Local assistant skills directory. Defaults to PAPERSMART_SKILLS_DIR, ASSISTANT_SKILLS_DIR, SKILLS_DIR, or ~/.skills.")
    parser.add_argument("--overwrite-templates", action="store_true", help="Overwrite template files.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = Path(args.workspace).resolve()
    root.mkdir(parents=True, exist_ok=True)

    slug = args.project_slug
    if slug and not re.fullmatch(r"[A-Za-z0-9_-]+",slug):
        raise SystemExit("Use a project slug without path components.")
    if slug is None and args.project_title != "TODO: Working title":
        slug = f"paper_01_{slugify(args.project_title)}"

    if slug and slug.lower() in ("shared", "共享"):
        raise SystemExit("Choose a paper name outside shared resources")
    created = workspace_files(root, args.language, args.overwrite_templates)
    if slug:
        created.extend(project_files(root, slug, args.project_title, args.language, args.overwrite_templates))

    print(f"PaperSmart workspace: {root}")
    print(f"Language mode: {args.language}")
    if created:
        print("Created or updated files:")
        for path in created:
            print(f"- {path}")
    else:
        print("No template files created; existing files were preserved.")

    if args.install_skills:
        print("\nInstalling companion skills...")
        for note in install_companion_skills(root, args.language, args.skills_dir):
            print(f"- {note}")
        print("\nRestart your assistant environment to pick up newly installed skills.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
