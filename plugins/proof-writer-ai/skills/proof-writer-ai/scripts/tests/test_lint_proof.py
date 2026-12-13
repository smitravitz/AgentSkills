"""Tests for lint_proof.py. Run: python3 -m unittest discover -s scripts/tests"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

LINTER = Path(__file__).resolve().parent.parent / "lint_proof.py"

VALID = """---
id: sum-of-evens
version: 1
title: "The sum of two even integers is even"
summary: "Direct proof from the definition of even."
status: PROVED
original_claim: T1
main_result: T1
nodes:
  - id: D1
    kind: definition
  - id: T1
    kind: theorem
    status: proved
    depends_on: [D1]
---

## Nodes

### D1
An integer $n$ is even if $n = 2k$ for some integer $k$.

### T1
**Status:** proved

If $a$ and $b$ are even, then $a + b$ is even [D1].

## End
"""


def lint(text):
    with tempfile.TemporaryDirectory() as folder:
        proof = Path(folder) / "PROOF.md"
        proof.write_text(text, encoding="utf-8")
        result = subprocess.run([sys.executable, str(LINTER), str(proof)], capture_output=True, text=True)
        return result.returncode, result.stdout + result.stderr


class LintProofTest(unittest.TestCase):
    def test_valid_package_passes(self):
        code, output = lint(VALID)
        self.assertEqual(code, 0, output)
        self.assertIn("0 error(s)", output)

    def test_unknown_dependency_fails(self):
        code, output = lint(VALID.replace("depends_on: [D1]", "depends_on: [D1, L9]"))
        self.assertEqual(code, 1)
        self.assertIn("depends on unknown id L9", output)

    def test_dependency_cycle_fails(self):
        text = VALID.replace("  - id: D1\n    kind: definition",
                             "  - id: D1\n    kind: definition\n    depends_on: [T1]")
        code, output = lint(text)
        self.assertEqual(code, 1)
        self.assertIn("dependency cycle", output)

    def test_body_status_must_match_manifest(self):
        code, output = lint(VALID.replace("**Status:** proved", "**Status:** conditional"))
        self.assertEqual(code, 1)
        self.assertIn("body Status line does not match", output)

    def test_unknown_reference_fails(self):
        code, output = lint(VALID.replace("even [D1].", "even [D1, L4]."))
        self.assertEqual(code, 1)
        self.assertIn("reference [L4] is not a known id", output)

    def test_hedge_word_warns_only(self):
        code, output = lint(VALID.replace("then $a + b$", "then clearly $a + b$"))
        self.assertEqual(code, 0, output)
        self.assertIn("'clearly'", output)


if __name__ == "__main__":
    unittest.main()
