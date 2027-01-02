#!/usr/bin/env python3
"""Validate skill directories: SKILL.md presence/frontmatter and no trailing whitespace in names."""

from __future__ import annotations

import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKIP_DIR_NAMES = {".git", ".github", ".venv", "venv", "__pycache__", "node_modules"}
FRONTMATTER_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|$)", re.S)
NAME_RE = re.compile(r"(?m)^name:\s*(.+?)\s*$")
DESCRIPTION_RE = re.compile(r"(?m)^description:\s*(.*)$")


def iter_dirs(root: str):
    for dirpath, dirnames, _filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIR_NAMES and not d.startswith(".")]
        for name in dirnames:
            yield os.path.join(dirpath, name), name


def skill_dirs(root: str) -> list[str]:
    skills = []
    for name in sorted(os.listdir(root)):
        path = os.path.join(root, name)
        if not os.path.isdir(path):
            continue
        if name in SKIP_DIR_NAMES or name.startswith("."):
            continue
        skills.append(path)
    return skills


def parse_frontmatter(text: str) -> dict[str, str] | None:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None
    block = match.group(1)
    data: dict[str, str] = {}
    name_match = NAME_RE.search(block)
    desc_match = DESCRIPTION_RE.search(block)
    if name_match:
        data["name"] = name_match.group(1).strip().strip("\"'")
    if desc_match:
        value = desc_match.group(1).strip()
        if value in {">", "|", ">-", "|-"}:
            # Folded/literal block: collect subsequent indented lines.
            lines = block.splitlines()
            collecting = False
            collected: list[str] = []
            for line in lines:
                if collecting:
                    if line.startswith(" ") or line.startswith("\t") or line.strip() == "":
                        collected.append(line.strip())
                    else:
                        break
                elif line.startswith("description:"):
                    collecting = True
            value = " ".join(part for part in collected if part)
        data["description"] = value.strip().strip("\"'")
    return data


def main() -> int:
    errors: list[str] = []

    for path, name in iter_dirs(REPO_ROOT):
        if name != name.strip() or name[:1].isspace() or name[-1:].isspace():
            rel = os.path.relpath(path, REPO_ROOT)
            errors.append(f"目录名含首尾空白: {rel!r}")

    skills = skill_dirs(REPO_ROOT)
    if not skills:
        errors.append("仓库根目录下没有找到任何 Skill 目录")

    for skill_path in skills:
        dirname = os.path.basename(skill_path)
        skill_md = os.path.join(skill_path, "SKILL.md")
        rel = os.path.relpath(skill_md, REPO_ROOT)

        if dirname != dirname.strip():
            errors.append(f"Skill 目录名含首尾空白: {dirname!r}")

        if not os.path.isfile(skill_md):
            errors.append(f"缺少 SKILL.md: {dirname}/")
            continue

        with open(skill_md, "r", encoding="utf-8") as f:
            text = f.read()

        if not text.strip():
            errors.append(f"{rel} 为空")
            continue

        meta = parse_frontmatter(text)
        if meta is None:
            errors.append(f"{rel} 缺少 YAML frontmatter（需以 --- 包裹）")
            continue

        name = meta.get("name", "")
        description = meta.get("description", "")
        if not name:
            errors.append(f"{rel} frontmatter 缺少 name")
        elif name != dirname:
            errors.append(f"{rel} 的 name={name!r} 与目录名 {dirname!r} 不一致")
        if not description:
            errors.append(f"{rel} frontmatter 缺少 description")

        print(f"OK  {dirname}/SKILL.md  name={name}")

    if errors:
        print("SKILL.md 校验失败:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"全部 {len(skills)} 个 Skill 目录校验通过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
