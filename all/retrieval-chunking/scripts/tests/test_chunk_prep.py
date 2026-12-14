"""Tests for chunk_prep.py. Run: python3 -m unittest discover -s scripts/tests"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "chunk_prep.py"


def run(files, *options):
    """Write the input files to a temporary folder, run the script, return its chunks."""
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        for name, text in files.items():
            (folder / name).write_text(text, encoding="utf-8")
        inputs = [str(folder / name) for name in files if not name.startswith("glossary")]
        result = subprocess.run([sys.executable, str(SCRIPT), *inputs, *options],
                                capture_output=True, text=True, cwd=folder)
        if result.returncode != 0:
            raise AssertionError(result.stderr)
        first = folder / Path(inputs[0]).with_suffix(".chunks.jsonl").name
        return [json.loads(line) for line in first.read_text(encoding="utf-8").splitlines() if line]


class ChunkPrepTest(unittest.TestCase):
    def test_markdown_chunks_start_at_headings_with_breadcrumbs(self):
        chunks = run({"guide.md": "# Setup\nInstall it.\n\n## Linux\nUse apt.\n\n## Mac\nUse brew.\n"})
        paths = [chunk["path"] for chunk in chunks]
        self.assertTrue(any(path.endswith("Setup > Linux") for path in paths), paths)
        linux = next(chunk for chunk in chunks if chunk["path"].endswith("Linux"))
        self.assertTrue(linux["content"].startswith(linux["path"]))
        self.assertIn("Use apt.", linux["content"])
        self.assertNotIn("Use brew.", linux["content"])

    def test_acronyms_are_expanded_from_the_glossary(self):
        chunks = run({"notes.md": "# Intro\nFOSS apps are good.\n",
                      "glossary.json": json.dumps({"FOSS": "Free and Open-Source Software"})},
                     "--glossary", "glossary.json")
        self.assertIn("Free and Open-Source Software", chunks[0]["content"])

    def test_json_records_become_one_chunk_each(self):
        records = [{"name": "Alpha", "size": 1}, {"name": "Beta", "size": 2}]
        chunks = run({"items.json": json.dumps(records)})
        self.assertEqual(len(chunks), 2)
        self.assertIn("Alpha", chunks[0]["content"])
        self.assertIn("Beta", chunks[1]["content"])

    def test_jsonl_is_read_line_by_line(self):
        chunks = run({"rows.jsonl": '{"name": "One"}\n{"name": "Two"}\n'})
        self.assertEqual(len(chunks), 2)

    def test_long_sections_are_split_under_the_budget(self):
        body = "\n".join(f"Line {n} has some words in it." for n in range(200))
        chunks = run({"long.md": f"# Big\n{body}\n"}, "--max-tokens", "100")
        self.assertGreater(len(chunks), 1)
        for chunk in chunks:
            self.assertLessEqual(len(chunk["content"]) // 4 + 1, 100)
            self.assertTrue(chunk["content"].startswith(chunk["path"]))


if __name__ == "__main__":
    unittest.main()
