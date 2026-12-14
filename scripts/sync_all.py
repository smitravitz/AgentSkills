"""Copy every skill into all/<skill>/, so all skills sit in one folder.

Run from the repository root after changing any skill:  python3 scripts/sync_all.py
The plugins/ folders are the source; all/ is a generated copy, and
scripts/check.py fails while the two differ.
"""

import pathlib
import shutil

root = pathlib.Path(__file__).resolve().parent.parent
all_folder = root / "all"

# Files that are build output, not part of a skill.
ignored = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store")

# The skills that should be in all/, by folder name.
sources = {path.parent.name: path.parent for path in root.glob("plugins/*/skills/*/SKILL.md")}

all_folder.mkdir(exist_ok=True)

# Remove copies of skills that were renamed or deleted.
for copy in sorted(all_folder.iterdir()):
    if copy.is_dir() and copy.name not in sources:
        shutil.rmtree(copy)
        print(f"removed all/{copy.name}")

# Replace each copy with a fresh one.
for name, source in sorted(sources.items()):
    target = all_folder / name
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(source, target, ignore=ignored)

print(f"all/ holds {len(sources)} skills")
