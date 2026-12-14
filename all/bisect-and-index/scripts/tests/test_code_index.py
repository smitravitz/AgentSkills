"""Tests for code_index.py. Run: python3 -m unittest discover -s scripts/tests"""
import tempfile
import unittest
from pathlib import Path

from repo_helpers import git, make_repo, run_script, write

PRICING = '''RATE = 0.10


class Cart:
    def __init__(self):
        self.items = []

    def total(self):
        return apply_discount(sum(self.items))


def apply_discount(total):
    if total > 100:
        total = total - total * RATE
    return total
'''

UI = '''export function render(cart) {
  return cart.total();
}

class Widget {
  draw() {
    return render(this.cart);
  }
}

export const handler = async (event) => {
  return new Widget().draw();
};
'''


class CodeIndexTest(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.repo = make_repo(self.folder.name, {"shop/pricing.py": PRICING, "web/ui.js": UI,
                                                 "README.md": "# Shop\n"})

    def tearDown(self):
        self.folder.cleanup()

    def index(self, *args):
        result = run_script(self.repo, "code_index.py", *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_def_finds_functions_methods_and_module_names(self):
        self.assertIn("shop/pricing.py:12-15  function  apply_discount", self.index("def", "apply_discount"))
        self.assertIn("shop/pricing.py:8-9  method  Cart.total", self.index("def", "Cart.total"))
        self.assertIn("variable  RATE", self.index("def", "RATE"))

    def test_refs_name_the_definition_each_use_sits_in(self):
        output = self.index("refs", "apply_discount")
        self.assertIn("shop/pricing.py:9  [Cart.total]", output)
        self.assertIn("shop/pricing.py:12  [definition]", output)

    def test_show_prints_only_the_definition(self):
        output = self.index("show", "Cart.total")
        self.assertIn("def total(self):", output)
        self.assertNotIn("def apply_discount", output)
        self.assertNotIn("__init__", output)

    def test_javascript_outline(self):
        output = self.index("outline", "web/ui.js")
        for expected in ("function  render", "class     Widget", "method    Widget.draw", "handler"):
            self.assertIn(expected, output)

    def test_queries_see_uncommitted_edits_and_removed_files(self):
        self.index("build")
        write(self.repo, {"shop/extra.py": "def fresh_function():\n    return 1\n"})
        self.assertIn("shop/extra.py:1-2  function  fresh_function", self.index("def", "fresh_function"))
        (self.repo / "shop" / "extra.py").unlink()
        self.assertIn("No definition of fresh_function", self.index("def", "fresh_function"))

    def test_a_file_with_a_syntax_error_still_lists_its_definitions(self):
        write(self.repo, {"broken.py": "def still_found(x):\n    return (\n"})
        self.assertIn("still_found", self.index("def", "still_found"))

    def test_shared_flags_work_after_the_command(self):
        self.index("build")
        self.assertIn("apply_discount", self.index("def", "apply_discount", "--no-refresh", "--limit", "5"))

    def test_the_index_never_shows_up_as_a_change(self):
        self.index("build")
        self.assertEqual(git(self.repo, "status", "--porcelain"), "")

    def test_hook_builds_wait_while_a_bisect_is_running(self):
        Path(self.repo, ".git", "BISECT_LOG").write_text("", encoding="utf-8")
        self.index("build", "--from-hook")
        self.assertFalse(Path(self.repo, ".git", "code-index.sqlite").exists())


if __name__ == "__main__":
    unittest.main()
