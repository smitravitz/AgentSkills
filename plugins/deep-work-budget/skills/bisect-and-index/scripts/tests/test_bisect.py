"""Tests for bisect.sh and focus_pack.py. Run: python3 -m unittest discover -s scripts/tests"""
import re
import tempfile
import unittest
from pathlib import Path

from repo_helpers import ENV, commit, git, make_repo, run_script, write

PRICING = '''from shop.util import money

RATE = 0.10


class Cart:
    def __init__(self):
        self.items = []

    def total(self):
        return apply_discount(sum(self.items))


def apply_discount(total):
    if total > 100:
        total = total - total * RATE
    return money(total)
'''

# Kept outside the repository so the same check runs at every commit.
CHECK = '''import os, sys
sys.path.insert(0, os.getcwd())
from shop.pricing import apply_discount
got = apply_discount(200)
print("apply_discount(200) =", got)
if got != 180:
    raise AssertionError(f"expected 180, got {got}")
'''

COMMITS = 40
BROKEN_AT = 23


class BisectTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.temp = Path(self.folder.name) / "tmp"
        self.temp.mkdir()
        self.env = dict(ENV, TMPDIR=str(self.temp))
        self.repo = make_repo(self.folder.name, {
            "shop/__init__.py": "", "shop/pricing.py": PRICING,
            "shop/util.py": "def money(x):\n    return round(x, 2)\n",
            "package-lock.json": "{}\n", "docs/pricing.md": "# Pricing\n"})
        for number in range(2, COMMITS + 1):
            with open(self.repo / "shop" / "util.py", "a", encoding="utf-8") as handle:
                handle.write(f"# change {number}\n")
            if number == BROKEN_AT:
                # Same file size before and after: stale bytecode would hide this change.
                write(self.repo, {"shop/pricing.py": PRICING.replace("RATE = 0.10", "RATE = 0.01"),
                                  "package-lock.json": '{"n": 1}\n',
                                  "docs/pricing.md": "# Pricing\nRate notes.\n"})
            commit(self.repo, f"change {number}")
        self.check = Path(self.folder.name) / "check.py"
        self.check.write_text(CHECK, encoding="utf-8")

    def tearDown(self):
        self.folder.cleanup()

    def bisect(self, good, bad, *command):
        command = command or ("python3", str(self.check))
        return run_script(self.repo, "bisect.sh", good, bad, "--", *command, env=self.env)

    def test_finds_the_breaking_commit_and_writes_a_focus_pack(self):
        result = self.bisect(f"HEAD~{COMMITS - 1}", "HEAD")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(f"change {BROKEN_AT} (", result.stdout)
        tested = int(re.search(r"Ran the check (\d+) times", result.stdout).group(1))
        self.assertTrue(7 <= tested <= 9, tested)  # about log2(40) steps plus the two end checks
        self.assertEqual(git(self.repo, "symbolic-ref", "--short", "HEAD").strip(), "main")
        self.assertEqual(git(self.repo, "status", "--porcelain"), "")

        pack = Path(re.search(r"Focus pack \(\d+ lines\), read it next: (\S+)", result.stdout).group(1)).read_text()
        self.assertIn("AssertionError: expected 180, got 198.0", pack)
        self.assertIn("- shop/pricing.py: `RATE`", pack)
        self.assertIn("total = total - total * RATE", pack)  # where the changed name is used
        order = [pack.index(f"### {path} (") for path in ("shop/pricing.py", "shop/util.py", "docs/pricing.md")]
        self.assertEqual(order, sorted(order))
        self.assertIn("- package-lock.json (lockfile)", pack)
        self.assertNotIn('"n": 1', pack)

    def test_refuses_a_tree_with_uncommitted_changes(self):
        write(self.repo, {"shop/util.py": "changed\n"})
        result = self.bisect("HEAD~5", "HEAD")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Uncommitted changes", result.stdout)

    def test_stops_when_the_check_fails_at_good(self):
        result = self.bisect("HEAD~2", "HEAD")
        self.assertEqual(result.returncode, 1)
        self.assertIn("fails at GOOD", result.stdout)
        self.assertEqual(git(self.repo, "symbolic-ref", "--short", "HEAD").strip(), "main")

    def test_stops_when_the_check_passes_at_bad(self):
        result = self.bisect(f"HEAD~{COMMITS - 1}", "HEAD", "true")
        self.assertEqual(result.returncode, 1)
        self.assertIn("passes at BAD", result.stdout)


class FocusPackTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.repo = make_repo(self.folder.name, {
            "app/models.py": "class Order:\n    def total(self):\n        return 1\n\n    def tax(self):\n        return 0\n\n\n"
                             "def old_helper():\n    return 2\n",
            "app/views.py": "def index():\n    return 'ok'\n",
            "tests/test_models.py": "def test_total():\n    assert True\n",
            "dist/bundle.js": "var a = 1;\n", "notes.md": "# Notes\n"})

    def tearDown(self):
        self.folder.cleanup()

    def pack(self, *args):
        result = run_script(self.repo, "focus_pack.py", "HEAD", *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_ranks_files_and_names_the_innermost_changed_definitions(self):
        write(self.repo, {
            "app/models.py": "class Order:\n    def total(self):\n        return 10\n\n    def tax(self):\n        return 0\n",
            "app/views.py": "def index():\n    return 'changed'\n",
            "tests/test_models.py": "def test_total():\n    assert 1 == 1\n",
            "dist/bundle.js": "var a = 2;\n", "notes.md": "# Notes\nMore.\n"})
        commit(self.repo, "change totals")
        output_file = Path(self.folder.name) / "output.txt"
        output_file.write_text('File "app/views.py", line 2, in index\n', encoding="utf-8")
        pack = self.pack("--output", str(output_file))

        self.assertIn("- app/models.py: `Order.total`", pack)
        self.assertNotIn("`Order`", pack)          # the class itself did not change
        self.assertNotIn("Order.tax", pack)        # context lines do not count
        self.assertIn("- app/models.py: `old_helper`", pack)  # removed, found at the parent
        order = [pack.index(f"### {path} (") for path in
                 ("app/views.py", "app/models.py", "tests/test_models.py", "notes.md")]
        self.assertEqual(order, sorted(order))
        self.assertIn("### app/views.py (named by the failing check)", pack)
        self.assertIn("- dist/bundle.js (generated or vendored)", pack)

    def test_files_over_the_line_budget_are_listed_not_pasted(self):
        write(self.repo, {"app/views.py": "def index():\n    return 'changed'\n",
                          "app/big.py": "".join(f"VALUE_{n} = {n}\n" for n in range(300))})
        commit(self.repo, "add a large file")
        pack = self.pack("--max-lines", "40")
        self.assertIn("### app/views.py", pack)
        self.assertIn("- app/big.py (over the line budget", pack)
        self.assertNotIn("VALUE_150", pack)


class InstallHooksTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.repo = make_repo(self.folder.name, {"app.py": "def first():\n    return 1\n"})
        self.hooks = self.repo / ".git" / "hooks"

    def tearDown(self):
        self.folder.cleanup()

    def test_appends_once_and_keeps_existing_hooks(self):
        existing = self.hooks / "post-commit"
        existing.write_text("#!/bin/sh\necho existing\n", encoding="utf-8")
        for _ in range(2):
            result = run_script(self.repo, "install_hooks.sh")
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        text = existing.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("#!/bin/sh\necho existing\n"))
        self.assertEqual(text.count("code-index: background refresh"), 1)
        for hook in ("post-checkout", "post-merge", "post-rewrite"):
            self.assertIn("code_index.py", (self.hooks / hook).read_text(encoding="utf-8"))

    def test_a_commit_refreshes_the_index(self):
        run_script(self.repo, "install_hooks.sh")
        write(self.repo, {"app.py": "def first():\n    return 1\n\n\ndef second():\n    return 2\n"})
        commit(self.repo, "add second")
        for _ in range(100):  # the hook runs in the background
            result = run_script(self.repo, "code_index.py", "def", "second", "--no-refresh")
            if "function  second" in result.stdout:
                break
            import time
            time.sleep(0.1)
        self.assertIn("app.py:5-6  function  second", result.stdout)

    def test_leaves_shared_hooks_alone(self):
        git(self.repo, "config", "core.hooksPath", ".githooks")
        result = run_script(self.repo, "install_hooks.sh")
        self.assertEqual(result.returncode, 0)
        self.assertIn("add these lines", result.stdout)
        self.assertFalse((self.repo / ".githooks").exists())


if __name__ == "__main__":
    unittest.main()
