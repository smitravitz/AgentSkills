"""Arrange the skills by plugin: copy each plugin's skills into plugins/<plugin>/<skill>/.

Run from the repository root after changing any skill or plugin:  python3 scripts/sync_plugins.py

skills/<skill>/ is the only source. Which skills belong to which plugin is set in
.claude-plugin/marketplace.json. The skill folders under plugins/ are generated
copies, for browsing or copying a whole plugin; each plugin's README.md is
written by hand and kept. scripts/check.py fails while a copy differs.
"""

import json
import pathlib
import shutil

root = pathlib.Path(__file__).resolve().parent.parent
plugins_folder = root / "plugins"

# Files that are build output, not part of a skill.
ignored = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store")

# Each plugin's skills, by folder name, as the catalogue lists them.
marketplace = json.loads((root / ".claude-plugin" / "marketplace.json").read_text())
plugins = {
    entry["name"]: [pathlib.PurePosixPath(path).name for path in entry["skills"]]
    for entry in marketplace["plugins"]
}

plugins_folder.mkdir(exist_ok=True)

# Remove folders of plugins that are no longer in the catalogue.
for folder in sorted(plugins_folder.iterdir()):
    if folder.is_dir() and folder.name not in plugins:
        shutil.rmtree(folder)
        print(f"removed plugins/{folder.name}")

for plugin, skill_names in sorted(plugins.items()):
    plugin_folder = plugins_folder / plugin
    plugin_folder.mkdir(exist_ok=True)

    # Remove copies of skills that left this plugin.
    for copy in sorted(plugin_folder.iterdir()):
        if copy.is_dir() and copy.name not in skill_names:
            shutil.rmtree(copy)
            print(f"removed plugins/{plugin}/{copy.name}")

    # Replace each copy with a fresh one.
    for name in skill_names:
        target = plugin_folder / name
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(root / "skills" / name, target, ignore=ignored)

print(f"plugins/ holds {len(plugins)} plugins")
