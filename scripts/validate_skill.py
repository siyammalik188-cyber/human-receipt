#!/usr/bin/env python3
"""Fail if the skill folder is not a portable Agent Skill."""
import pathlib
import re
import sys
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL = ROOT
problems = []

skill = SKILL / "SKILL.md"
if not skill.exists():
    sys.exit("SKILL.md is missing")
text = skill.read_text(encoding="utf-8")
match = re.match(r"^---\n(.*?)\n---", text, re.S)
if not match:
    sys.exit("SKILL.md has no YAML frontmatter")
front = yaml.safe_load(match.group(1))
if front.get("name") != "human-receipt":
    problems.append(f"frontmatter name is {front.get('name')!r}, expected 'human-receipt'")
if not front.get("description"):
    problems.append("frontmatter has no description")
if not front.get("license"):
    problems.append("frontmatter has no license")

allowed = {"SKILL.md", "references", "assets", "README.md", "LICENSE", "CONTRIBUTING.md", ".github", "scripts", ".gitignore", ".git"}
extra = {p.name for p in SKILL.iterdir() if p.name != "__pycache__"} - allowed
if extra:
    problems.append(f"unexpected files at the root: {sorted(extra)}")
if not (SKILL / "references").is_dir():
    problems.append("references/ is missing")

for doc in SKILL.rglob("*.md"):
    for link in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
        if link.startswith("http") or link.startswith("#"):
            continue
        if not (doc.parent / link.split("#")[0]).exists():
            problems.append(f"{doc.relative_to(SKILL)}: broken link {link}")

if problems:
    print("\n".join(f"- {problem}" for problem in problems))
    sys.exit(1)
print(f"OK: {len(list(SKILL.rglob('*.md')))} markdown file(s), skill name and links check out")
