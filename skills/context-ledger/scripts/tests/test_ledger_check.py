"""Tests for ledger_check.py. Run: python3 -m unittest discover -s scripts/tests"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "ledger_check.py"


def git(folder, *arguments):
    subprocess.run(["git", "-C", str(folder), *arguments], check=True, capture_output=True)


def head(folder):
    return subprocess.run(["git", "-C", str(folder), "rev-parse", "--short", "HEAD"],
                          check=True, capture_output=True, text=True).stdout.strip()


def topic(sources, commit, body="- A fact.\n"):
    return f"---\ncovers: test\nsources: [{sources}]\nverified_at: {commit}\n---\n\n{body}"


class LedgerCheckTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.project = Path(self.temporary.name)
        git(self.project, "init", "-q")
        git(self.project, "config", "user.email", "test@example.com")
        git(self.project, "config", "user.name", "Test")
        (self.project / "src").mkdir()
        (self.project / "src" / "app.py").write_text("x = 1\n")
        (self.project / "src" / "other.py").write_text("y = 1\n")
        git(self.project, "add", ".")
        git(self.project, "commit", "-qm", "start")
        self.ledger = self.project / "docs" / "agent-context"
        self.ledger.mkdir(parents=True)

    def tearDown(self):
        self.temporary.cleanup()

    def run_check(self, *options):
        return subprocess.run([sys.executable, str(SCRIPT), "docs/agent-context", *options],
                              capture_output=True, text=True, cwd=self.project)

    def write(self, name, text):
        (self.ledger / name).write_text(text)

    def test_current_ledger_passes(self):
        self.write("INDEX.md", "| invariants.md | rules |\n")
        self.write("invariants.md", topic("src/app.py", head(self.project)))
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("all current", result.stdout)

    def test_changed_source_marks_file_stale(self):
        self.write("INDEX.md", "| invariants.md | rules |\n")
        self.write("invariants.md", topic("src/app.py", head(self.project)))
        (self.project / "src" / "app.py").write_text("x = 2\n")
        git(self.project, "commit", "-qam", "change")
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("stale", result.stdout)
        self.assertIn("src/app.py", result.stdout)

    def test_change_outside_sources_is_ignored(self):
        self.write("INDEX.md", "| invariants.md | rules |\n")
        self.write("invariants.md", topic("src/app.py", head(self.project)))
        (self.project / "src" / "other.py").write_text("y = 2\n")
        git(self.project, "commit", "-qam", "change other")
        self.assertEqual(self.run_check().returncode, 0)

    def test_missing_frontmatter_unknown_commit_and_index_gaps(self):
        self.write("INDEX.md", "| decisions.md | why |\n")
        self.write("decisions.md", "# No frontmatter\n")
        self.write("glossary.md", topic("src/", "deadbeef"))
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("decisions.md: no frontmatter", result.stdout)
        self.assertIn("glossary.md: not listed in INDEX.md", result.stdout)
        self.assertIn("deadbeef is not a commit", result.stdout)

    def test_oversized_file_and_deleted_source(self):
        self.write("INDEX.md", "| architecture.md | flow |\n")
        self.write("architecture.md", topic("src/gone.py", head(self.project), "- fact\n" * 200))
        result = self.run_check("--max-tokens", "100")
        self.assertIn("over the 100 limit", result.stdout)
        self.assertIn("src/gone.py no longer exists", result.stdout)

    def test_missing_index_is_reported(self):
        self.write("invariants.md", topic("src/app.py", head(self.project)))
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("INDEX.md: missing", result.stdout)


if __name__ == "__main__":
    unittest.main()
