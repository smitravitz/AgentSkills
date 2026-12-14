"""Check the marketplace before it is published.

Run from the repository root:  python3 scripts/check.py
Exits non-zero and prints each problem it finds.
"""

import json
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parent.parent
problems = []

# Lines that must never be published: links to AI chat sessions, with their id.
chat_link = re.compile(
    r"claude\.ai/(code|chat|share|project)/[a-z0-9_-]{6,}"
    r"|session_01[0-9a-z]{8,}"
    r"|claude-session *: *https?://"
    r"|chatgpt\.com/(share|c)/[a-z0-9-]{6,}"
    r"|gemini\.google\.com/(share|app)/[a-z0-9]{6,}"
    r"|g\.co/gemini/share/[a-z0-9]{6,}",
    re.IGNORECASE,
)

# Skill names follow the Agent Skills rules: lowercase letters, digits, hyphens.
skill_name_rule = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

# Every marketplace entry must point at a plugin folder and carry its metadata.
marketplace = json.loads((root / ".claude-plugin" / "marketplace.json").read_text())
listed = set()
for entry in marketplace["plugins"]:
    name = entry["name"]
    listed.add(name)
    plugin_folder = root / entry["source"]
    if not (plugin_folder / "skills").is_dir():
        problems.append(f"{name}: no skills/ folder at {entry['source']}")
    if plugin_folder.name != name:
        problems.append(f"{name}: folder is named {plugin_folder.name!r}")
    if not re.match(r"^\d+\.\d+\.\d+$", entry.get("version", "")):
        problems.append(f"{name}: marketplace entry needs a semantic version")
    if not entry.get("description"):
        problems.append(f"{name}: marketplace entry needs a description")

# Plugin metadata lives only in marketplace.json, so there is one place to edit.
for stray in sorted(root.glob("plugins/*/.claude-plugin")):
    problems.append(f"{stray.relative_to(root)}: move its metadata into marketplace.json")

# Every plugin folder must be listed in the marketplace.
for folder in sorted((root / "plugins").iterdir()):
    if folder.is_dir() and folder.name not in listed:
        problems.append(f"plugins/{folder.name} is not listed in marketplace.json")

# Every SKILL.md needs frontmatter with a valid name that matches its folder.
for skill_file in sorted(root.glob("plugins/*/skills/*/SKILL.md")):
    text = skill_file.read_text()
    where = skill_file.relative_to(root)
    if not text.startswith("---\n"):
        problems.append(f"{where}: missing frontmatter")
        continue
    header = text.split("---\n", 2)[1]
    name_match = re.search(r'^name:\s*"?([^"\n]+)"?\s*$', header, re.MULTILINE)
    description_match = re.search(r"^description:\s*(.+)$", header, re.MULTILINE)
    if not name_match or not description_match:
        problems.append(f"{where}: frontmatter needs name and description")
        continue
    name = name_match.group(1)
    if name != skill_file.parent.name:
        problems.append(f"{where}: name {name!r} does not match its folder")
    if not skill_name_rule.match(name) or len(name) > 64:
        problems.append(f"{where}: name {name!r} breaks the naming rules")
    if len(description_match.group(1).strip('"')) > 1024:
        problems.append(f"{where}: description is over 1024 characters")

# Skill text must stay free of personal details: the owner's own handle,
# home folders and personal email addresses. Credits in manifests and
# licence files are allowed.
owner_name = marketplace["owner"]["name"]
personal_text = re.compile(
    re.escape(owner_name)
    + r"|/(Users|home)/[a-z][a-z0-9._-]+/"
    + r"|C:\\Users\\[A-Za-z]"
    + r"|[A-Za-z0-9._%+-]+@(gmail|googlemail|outlook|hotmail|live|yahoo|icloud|proton|protonmail|gmx|aol)\.[a-z]{2,}",
    re.IGNORECASE,
)
skill_files = list(root.glob("plugins/*/skills/**/*")) + list(root.glob("plugins/*/shared/**/*"))
for path in sorted(skill_files):
    if not path.is_file() or path.name.upper().startswith("LICENSE"):
        continue
    try:
        text = path.read_text()
    except UnicodeDecodeError:
        continue
    for number, line in enumerate(text.splitlines(), 1):
        if personal_text.search(line):
            problems.append(f"{path.relative_to(root)}:{number}: personal detail")

# Skills must run in any agent tool: no names of one harness's internal
# tools, which other tools don't have.
harness_only = re.compile(r"\b(Skill tool|TodoWrite|present_files|AskUserQuestion)\b")
for path in sorted(skill_files):
    if not path.is_file() or path.suffix not in (".md", ".txt", ".yaml", ".yml"):
        continue
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if harness_only.search(line):
            problems.append(f"{path.relative_to(root)}:{number}: names one tool's internal tool")

# A skill must be self-contained, so shared files are copied into each skill.
# Every copy must match its source.
for shared in sorted(root.glob("plugins/*/shared/*.md")):
    for copy in sorted(shared.parent.parent.glob(f"skills/*/references/{shared.name}")):
        if copy.read_text() != shared.read_text():
            problems.append(f"{copy.relative_to(root)} differs from {shared.relative_to(root)}")

# all/ holds a copy of every skill; each copy must match its source exactly.
# Fix any difference by running: python3 scripts/sync_all.py
def skill_files_in(folder):
    """Map each file's path inside a skill folder to its bytes, skipping build output."""
    return {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in folder.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc" and path.name != ".DS_Store"
    }

skill_sources = {path.parent.name: path.parent for path in root.glob("plugins/*/skills/*/SKILL.md")}
all_copies = {path.name: path for path in (root / "all").glob("*") if path.is_dir()}
for name in sorted(set(skill_sources) | set(all_copies)):
    if name not in all_copies:
        problems.append(f"all/{name} is missing: run python3 scripts/sync_all.py")
    elif name not in skill_sources:
        problems.append(f"all/{name} has no source skill: run python3 scripts/sync_all.py")
    elif skill_files_in(skill_sources[name]) != skill_files_in(all_copies[name]):
        problems.append(f"all/{name} differs from its source: run python3 scripts/sync_all.py")

# No skill may reach outside its own folder.
for skill_file in sorted(root.glob("plugins/*/skills/*/SKILL.md")):
    if "../" in re.sub(r"file:///\.\.\./", "", skill_file.read_text()):
        problems.append(f"{skill_file.relative_to(root)}: refers outside its own folder (../)")

# No tracked text file may carry a chat link.
for path in root.rglob("*"):
    if ".git" in path.parts or not path.is_file() or path.name == "check.py":
        continue
    try:
        text = path.read_text()
    except UnicodeDecodeError:
        continue
    for number, line in enumerate(text.splitlines(), 1):
        if chat_link.search(line):
            problems.append(f"{path.relative_to(root)}:{number}: chat link")

for problem in problems:
    print(problem)
print("OK" if not problems else f"{len(problems)} problem(s)")
sys.exit(1 if problems else 0)
