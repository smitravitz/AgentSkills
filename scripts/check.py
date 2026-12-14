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

# skills/<skill>/ is the only source of each skill. Every marketplace entry
# lists its skills there, and every skill belongs to at least one plugin.
marketplace = json.loads((root / ".claude-plugin" / "marketplace.json").read_text())
skill_sources = {path.parent.name: path.parent for path in root.glob("skills/*/SKILL.md")}
plugin_skills = {}
for entry in marketplace["plugins"]:
    name = entry["name"]
    if entry.get("source") != "./":
        problems.append(f"{name}: source must be \"./\", with its skills listed in \"skills\"")
    names = []
    for path in entry.get("skills", []):
        skill = pathlib.PurePosixPath(path).name
        if path != f"./skills/{skill}" or skill not in skill_sources:
            problems.append(f"{name}: {path} is not a folder in skills/")
        names.append(skill)
    if not names:
        problems.append(f"{name}: marketplace entry lists no skills")
    plugin_skills[name] = names
    if not re.match(r"^\d+\.\d+\.\d+$", entry.get("version", "")):
        problems.append(f"{name}: marketplace entry needs a semantic version")
    if not entry.get("description"):
        problems.append(f"{name}: marketplace entry needs a description")

for skill in sorted(set(skill_sources) - {s for names in plugin_skills.values() for s in names}):
    problems.append(f"skills/{skill} belongs to no plugin in marketplace.json")

# Plugin metadata lives only in marketplace.json, so there is one place to edit.
for stray in sorted(root.glob("plugins/*/.claude-plugin")) + sorted(root.glob("skills/*/.claude-plugin")):
    problems.append(f"{stray.relative_to(root)}: move its metadata into marketplace.json")

# plugins/<plugin>/ arranges the skills by plugin: a hand-written README.md and a
# generated copy of each skill. The README also keeps GitHub from folding a
# one-skill plugin's folder path into one line.
def skill_files_in(folder):
    """Map each file's path inside a skill folder to its bytes, skipping build output."""
    return {
        path.relative_to(folder).as_posix(): path.read_bytes()
        for path in folder.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc" and path.name != ".DS_Store"
    }

sync_hint = "run python3 scripts/sync_plugins.py"
for folder in sorted((root / "plugins").iterdir()):
    if folder.is_dir() and folder.name not in plugin_skills:
        problems.append(f"plugins/{folder.name} is not in marketplace.json: {sync_hint}")
for plugin, names in sorted(plugin_skills.items()):
    plugin_folder = root / "plugins" / plugin
    if not (plugin_folder / "README.md").is_file():
        problems.append(f"plugins/{plugin}/README.md is missing")
    copies = {path.name for path in plugin_folder.glob("*") if path.is_dir()}
    for skill in sorted(copies - set(names)):
        problems.append(f"plugins/{plugin}/{skill} is not in the plugin: {sync_hint}")
    for skill in names:
        if skill not in copies:
            problems.append(f"plugins/{plugin}/{skill} is missing: {sync_hint}")
        elif skill in skill_sources and skill_files_in(skill_sources[skill]) != skill_files_in(plugin_folder / skill):
            problems.append(f"plugins/{plugin}/{skill} differs from skills/{skill}: {sync_hint}")

# Every SKILL.md needs frontmatter with a valid name that matches its folder.
for skill_file in sorted(root.glob("skills/*/SKILL.md")):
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
skill_files = list(root.glob("skills/**/*")) + list(root.glob("shared/**/*"))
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

# A skill must be self-contained, so a file shared by a plugin's skills lives in
# shared/<plugin>/ and is copied into each skill's references/. Every copy must match.
for shared in sorted(root.glob("shared/*/*.md")):
    for skill in plugin_skills.get(shared.parent.name, []):
        copy = root / "skills" / skill / "references" / shared.name
        if copy.exists() and copy.read_text() != shared.read_text():
            problems.append(f"{copy.relative_to(root)} differs from {shared.relative_to(root)}")

# No skill may reach outside its own folder.
for skill_file in sorted(root.glob("skills/*/SKILL.md")):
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
