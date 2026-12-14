"""Turn JSON, JSONL and Markdown files into self-contained retrieval chunks.

Every chunk:
  - starts at a real structural boundary (a heading or a JSON record)
  - carries its breadcrumb (heading path or JSON key path) on the first line
  - spells out acronyms on first use, so keyword and vector search both match
  - stays under a token budget, so a fixed-window chunker can't cut it in half

Outputs two files next to each other:
  <name>.chunks.md     one "## breadcrumb" section per chunk (for file search uploads)
  <name>.chunks.jsonl  one JSON object per chunk (for an Azure AI Search jsonLines indexer)

Usage:
  python3 chunk_prep.py INPUT [INPUT ...] [--glossary acronyms.json] [--max-tokens 400]

The glossary file is a JSON object such as {"FOSS": "Free and Open-Source Software"}.
"""

import argparse
import json
import re
import sys
from pathlib import Path


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def estimate_tokens(text):
    # Rough rule of thumb for English: about 4 characters per token.
    # Good enough for budget checks without needing a tokenizer installed.
    return len(text) // 4 + 1


def make_label(key):
    # Turn "max_chunk_size" or "maxChunkSize" into "Max chunk size".
    spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", str(key))
    spaced = spaced.replace("_", " ").replace("-", " ").strip()
    return spaced[:1].upper() + spaced[1:]


def expand_acronyms(text, glossary):
    # Write "FOSS (Free and Open-Source Software)" the first time each acronym
    # appears in this chunk. Keep the short form too, so exact-match search still hits.
    for acronym, meaning in glossary.items():
        pattern = re.compile(r"\b" + re.escape(acronym) + r"\b(?!\s*\()")
        already_expanded = meaning.lower() in text.lower()
        if not already_expanded:
            text = pattern.sub(f"{acronym} ({meaning})", text, count=1)
    return text


def is_scalar(value):
    return value is None or isinstance(value, (str, int, float, bool))


def scalar_text(value):
    if value is None:
        return "none"
    if isinstance(value, bool):
        return "yes" if value else "no"
    return str(value)


# ---------------------------------------------------------------------------
# JSON: one chunk per record, with its full key path
# ---------------------------------------------------------------------------

def find_record_name(record):
    # Pick a human name for a record from common identifying keys.
    for key in ("name", "title", "term", "label", "id", "key", "code"):
        if key in record and is_scalar(record[key]):
            return scalar_text(record[key])
    return None


def json_to_chunks(data, path, chunks):
    """Walk the JSON tree. Each object becomes one chunk holding its scalar
    fields; nested objects and lists become their own chunks with a longer path."""

    if isinstance(data, list):
        all_scalars = all(is_scalar(item) for item in data)
        if all_scalars:
            # A list of plain values reads fine on one line.
            line = ", ".join(scalar_text(item) for item in data)
            chunks.append({"path": path, "lines": [f"Values: {line}"], "fields": {}})
            return
        for index, item in enumerate(data):
            item_name = None
            if isinstance(item, dict):
                item_name = find_record_name(item)
            step = item_name if item_name else f"item {index + 1}"
            json_to_chunks(item, path + [step], chunks)
        return

    if isinstance(data, dict):
        lines = []
        fields = {}
        child_names = []

        for key, value in data.items():
            if is_scalar(value):
                lines.append(f"{make_label(key)}: {scalar_text(value)}")
                fields[key] = value
            elif isinstance(value, list) and all(is_scalar(item) for item in value):
                joined = ", ".join(scalar_text(item) for item in value)
                lines.append(f"{make_label(key)}: {joined}")
                fields[key] = value
            else:
                child_names.append(key)

        # Tell the reader (and the embedder) what lives under this node.
        if child_names:
            listed = ", ".join(make_label(name) for name in child_names)
            lines.append(f"Contains: {listed}")

        # Skip pure containers: a "Contains:" line alone is noise for retrieval.
        if fields:
            chunks.append({"path": path, "lines": lines, "fields": fields})

        for key in child_names:
            json_to_chunks(data[key], path + [make_label(key)], chunks)
        return

    # A bare scalar at the top level.
    chunks.append({"path": path, "lines": [scalar_text(data)], "fields": {}})


def load_json_file(file_path):
    text = file_path.read_text(encoding="utf-8")
    if file_path.suffix == ".jsonl":
        records = []
        for line in text.splitlines():
            if line.strip():
                records.append(json.loads(line))
        return records
    return json.loads(text)


# ---------------------------------------------------------------------------
# Markdown: one chunk per heading section, with its heading path
# ---------------------------------------------------------------------------

HEADING = re.compile(r"^(#{1,6})\s+(.*)$")


def markdown_to_chunks(text, document_title):
    chunks = []
    heading_path = [document_title]
    current_lines = []
    inside_code_block = False

    def save_current_section():
        body = [line for line in current_lines]
        while body and not body[0].strip():
            body.pop(0)
        while body and not body[-1].strip():
            body.pop()
        if body:
            chunks.append({"path": list(heading_path), "lines": body, "fields": {}})

    for line in text.splitlines():
        # Never treat "#" lines inside fenced code as headings.
        code_fence = "`" * 3
        if line.strip().startswith(code_fence):
            inside_code_block = not inside_code_block

        match = None
        if not inside_code_block:
            match = HEADING.match(line)

        if match:
            save_current_section()
            current_lines = []
            level = len(match.group(1))
            title = match.group(2).strip()
            # An H1 that repeats the file name adds nothing to the breadcrumb.
            if level == 1 and title.lower() == document_title.lower():
                heading_path = [document_title]
                continue
            # Keep the document title, then trim the path back to the parent level.
            heading_path = heading_path[:level] + [title]
        else:
            current_lines.append(line)

    save_current_section()
    return chunks


# ---------------------------------------------------------------------------
# Size control: split oversized chunks at paragraph or line breaks
# ---------------------------------------------------------------------------

def split_oversized(chunk, max_tokens):
    body = "\n".join(chunk["lines"])
    breadcrumb = " > ".join(chunk["path"])
    if estimate_tokens(f"{breadcrumb}\n{body}") <= max_tokens:
        return [chunk]

    # Every piece repeats the breadcrumb plus a "part N of M" label, so budget for that.
    label = f"{breadcrumb} > part 999 of 999\n"
    max_tokens = max(1, max_tokens - estimate_tokens(label))

    # Prefer blank-line paragraphs; fall back to single lines.
    pieces = re.split(r"\n\s*\n", body)
    if len(pieces) == 1:
        pieces = body.split("\n")

    parts = []
    current = []
    for piece in pieces:
        candidate = "\n\n".join(current + [piece])
        if current and estimate_tokens(candidate) > max_tokens:
            parts.append(current)
            current = [piece]
        else:
            current.append(piece)
    if current:
        parts.append(current)

    result = []
    for number, part in enumerate(parts, start=1):
        path = chunk["path"] + [f"part {number} of {len(parts)}"]
        result.append({"path": path, "lines": ["\n\n".join(part)], "fields": chunk["fields"]})
    return result


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Prepare retrieval-ready chunks.")
    parser.add_argument("inputs", nargs="+", help=".json, .jsonl or .md files")
    parser.add_argument("--glossary", help="JSON object of ACRONYM: expansion")
    parser.add_argument("--max-tokens", type=int, default=400,
                        help="token budget per chunk (default 400 = Foundry auto overlap)")
    args = parser.parse_args()

    glossary = {}
    if args.glossary:
        glossary = json.loads(Path(args.glossary).read_text(encoding="utf-8"))

    for input_name in args.inputs:
        file_path = Path(input_name)
        document_title = make_label(file_path.stem)

        # Step 1: cut at real structure.
        if file_path.suffix in (".json", ".jsonl"):
            raw_chunks = []
            json_to_chunks(load_json_file(file_path), [document_title], raw_chunks)
        elif file_path.suffix in (".md", ".markdown"):
            raw_chunks = markdown_to_chunks(file_path.read_text(encoding="utf-8"), document_title)
        else:
            print(f"Skipping {file_path}: unsupported type", file=sys.stderr)
            continue

        # Step 2: enforce the size budget.
        sized_chunks = []
        for chunk in raw_chunks:
            sized_chunks.extend(split_oversized(chunk, args.max_tokens))

        # Step 3: write the breadcrumb first, then the body, with acronyms expanded.
        markdown_output = []
        jsonl_output = []
        too_big = 0
        for number, chunk in enumerate(sized_chunks, start=1):
            breadcrumb = " > ".join(chunk["path"])
            body = expand_acronyms("\n".join(chunk["lines"]), glossary)
            content = f"{breadcrumb}\n{body}"
            if estimate_tokens(content) > args.max_tokens:
                too_big += 1

            markdown_output.append(f"## {breadcrumb}\n\n{body}\n")
            jsonl_output.append(json.dumps({
                "id": f"{file_path.stem}-{number}",
                "source": file_path.name,
                "path": breadcrumb,
                "content": content,
                "fields": chunk["fields"],
            }, ensure_ascii=False))

        stem = file_path.with_suffix("")
        Path(f"{stem}.chunks.md").write_text("\n".join(markdown_output), encoding="utf-8")
        Path(f"{stem}.chunks.jsonl").write_text("\n".join(jsonl_output) + "\n", encoding="utf-8")

        print(f"{file_path.name}: {len(sized_chunks)} chunks", end="")
        if too_big:
            print(f", {too_big} still over {args.max_tokens} tokens (single long line)", end="")
        print()


if __name__ == "__main__":
    main()
