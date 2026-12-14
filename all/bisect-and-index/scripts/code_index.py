#!/usr/bin/env python3
"""Structural code index for a git repository: definitions, outlines and references,
answered from a local SQLite file instead of reading the codebase.

The index lives in the repository's git folder (never committed). Every query first
re-parses only the files whose size or modification time changed, so answers always
match the working tree, uncommitted edits included. No language model is involved.

Usage (from anywhere inside the repository):
  code_index.py build              refresh the index (every query also does this)
  code_index.py def NAME           where NAME is defined (a name or Class.method)
  code_index.py find TEXT          definitions whose name contains TEXT
  code_index.py outline PATH       the definitions in one file, in order
  code_index.py refs NAME [PATH]   lines that use NAME, each with the definition it sits in
  code_index.py show NAME          the source of NAME's definition, and nothing else
  code_index.py stats              files and definitions in the index

Python is parsed exactly with the ast module. Other languages use line patterns:
good for finding definitions, approximate for where a definition ends.
"""

import argparse
import ast
import os
import re
import sqlite3
import stat
import subprocess
import sys
import time

SCHEMA_VERSION = 1
MAX_FILE_BYTES = 1_000_000
MAX_SHOW_LINES = 150
MAX_GUESSED_LENGTH = 300  # cap for definitions whose end is estimated
SKIP_DIRS = {"node_modules", "vendor", "dist", "build", ".venv", "venv", "__pycache__",
             "third_party", ".git", ".tox", ".mypy_cache", "target"}
KEYWORDS = {"if", "for", "while", "switch", "catch", "return", "else", "do", "try",
            "with", "new", "typeof", "await", "yield", "sizeof", "elif", "until", "unless"}

# ---------------------------------------------------------------------------
# Line patterns for languages without a bundled parser. Each has a "name" group.
# ---------------------------------------------------------------------------

NAME = r"(?P<name>[A-Za-z_$][\w$]*)"
MODS = r"(?:(?:public|private|protected|internal|static|final|abstract|sealed|open|data|partial|override|virtual|async|synchronized|readonly|inline|suspend)\s+)*"

def compile_all(pairs):
    return [(kind, re.compile(regex)) for kind, regex in pairs]

PY_PATTERNS = compile_all([
    ("function", r"^\s*(?:async\s+)?def\s+" + NAME),
    ("class", r"^\s*class\s+" + NAME),
])
JS = compile_all([
    ("function", r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s*\*?\s*" + NAME),
    ("class", r"^\s*(?:export\s+)?(?:default\s+)?(?:abstract\s+)?class\s+" + NAME),
    ("function", r"^\s*(?:export\s+)?(?:const|let|var)\s+" + NAME
     + r"\s*(?::[^=]+)?=\s*(?:async\s+)?(?:function\b|\([^)]*\)\s*(?::[^=]+)?=>|[A-Za-z_$][\w$]*\s*=>)"),
    ("type", r"^\s*(?:export\s+)?(?:declare\s+)?(?:interface|type|enum)\s+" + NAME),
    ("method", r"^\s+(?:(?:static|async|public|private|protected|readonly|override|get|set)\s+)*"
     + NAME + r"\s*\([^)]*\)\s*(?::\s*[^{]+)?\{\s*$"),
])
GO = compile_all([
    ("function", r"^func\s+(?:\([^)]*\)\s*)?" + NAME + r"\s*[\[(]"),
    ("type", r"^type\s+" + NAME + r"\s+(?:struct|interface)\b"),
])
RUST = compile_all([
    ("function", r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:const\s+)?(?:async\s+)?(?:unsafe\s+)?(?:extern\s+\"[^\"]*\"\s+)?fn\s+" + NAME),
    ("type", r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:struct|enum|trait|union|mod)\s+" + NAME),
])
JVM = compile_all([
    ("class", r"^\s*" + MODS + r"(?:class|interface|enum|record|object|struct|trait)\s+" + NAME),
    ("function", r"^\s*" + MODS + r"(?:fun|def)\s+(?:<[^>]+>\s*)?(?:[\w.]+\.)?" + NAME + r"\s*[\[(]"),
    ("method", r"^\s+" + MODS.replace(")*", ")+") + r"[\w<>\[\],.?]+(?:\s*<[^>]*>)?\s+" + NAME + r"\s*\("),
])
C = compile_all([
    ("type", r"^\s*(?:typedef\s+)?(?:struct|class|enum|union|namespace)\s+" + NAME + r"\s*(?:[{:]|$)"),
    ("function", r"^(?![\s#])(?:[A-Za-z_][\w:<>,*&]*\s+)+[*&]*" + r"(?P<name>[A-Za-z_~][\w:~]*)\s*\([^;]*$"),
])
RUBY = compile_all([
    ("function", r"^\s*def\s+(?:self\.)?(?P<name>[\w?!=]+)"),
    ("class", r"^\s*(?:class|module)\s+(?P<name>[\w:]+)"),
])
PHP = compile_all([
    ("function", r"^\s*(?:(?:public|private|protected|static|abstract|final)\s+)*function\s+&?" + NAME),
    ("class", r"^\s*(?:abstract\s+|final\s+)?(?:class|interface|trait|enum)\s+" + NAME),
])
SHELL = compile_all([
    ("function", r"^\s*function\s+(?P<name>[A-Za-z_][\w-]*)"),
    ("function", r"^\s*(?P<name>[A-Za-z_][\w-]*)\s*\(\)\s*\{?\s*$"),
])
SWIFT = compile_all([
    ("function", r"^\s*" + MODS + r"(?:mutating\s+)?func\s+" + NAME),
    ("class", r"^\s*" + MODS + r"(?:class|struct|enum|protocol|extension)\s+" + NAME),
])

PYTHON_EXTS = {".py", ".pyi"}
LANGUAGES = {
    ".js": JS, ".jsx": JS, ".mjs": JS, ".cjs": JS, ".ts": JS, ".tsx": JS,
    ".go": GO, ".rs": RUST,
    ".java": JVM, ".kt": JVM, ".kts": JVM, ".cs": JVM, ".scala": JVM,
    ".c": C, ".h": C, ".cc": C, ".cpp": C, ".cxx": C, ".hpp": C, ".hh": C,
    ".rb": RUBY, ".php": PHP, ".sh": SHELL, ".bash": SHELL, ".swift": SWIFT,
}
NO_BRACES = {".rb"}


# ---------------------------------------------------------------------------
# Parsing: one file's text -> (name, qualname, kind, line, end_line) tuples
# ---------------------------------------------------------------------------

def statement_children(node):
    # Only walk statement bodies: definitions never hide inside expressions.
    for field in ("body", "orelse", "finalbody", "handlers", "cases"):
        for child in getattr(node, field, None) or []:
            yield child


def python_symbols(text):
    try:
        tree = ast.parse(text)
    except (SyntaxError, ValueError, RecursionError):
        return pattern_symbols(text, PY_PATTERNS, use_braces=False)
    found = []

    def visit(node, prefix, in_class):
        for child in statement_children(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                is_class = isinstance(child, ast.ClassDef)
                kind = "class" if is_class else ("method" if in_class else "function")
                qualname = f"{prefix}.{child.name}" if prefix else child.name
                end = getattr(child, "end_lineno", None) or child.lineno
                found.append((child.name, qualname, kind, child.lineno, end))
                visit(child, qualname, is_class)
            elif not prefix and isinstance(child, (ast.Assign, ast.AnnAssign)):
                # Module-level names such as RATE = 0.1: often what a regression changed.
                targets = child.targets if isinstance(child, ast.Assign) else [child.target]
                end = getattr(child, "end_lineno", None) or child.lineno
                for target in targets:
                    if isinstance(target, ast.Name):
                        found.append((target.id, target.id, "variable", child.lineno, end))
            else:
                visit(child, prefix, in_class)

    visit(tree, "", False)
    return found


def brace_end(lines, start):
    # Follow braces from the definition line to where its body closes.
    depth, opened = 0, False
    for index in range(start, min(len(lines), start + 5000)):
        for char in lines[index]:
            if char == "{":
                depth += 1
                opened = True
            elif char == "}":
                depth -= 1
                if opened and depth <= 0:
                    return index + 1
        if not opened and index - start >= 5:
            return start + 1  # no body: a declaration
    return None


def pattern_symbols(text, patterns, use_braces=True):
    lines = text.splitlines()
    found = []
    for index, line in enumerate(lines):
        if len(line) > 500:
            continue
        for kind, regex in patterns:
            match = regex.match(line)
            if match and match.group("name") not in KEYWORDS:
                found.append((match.group("name"), kind, index))
                break

    result = []
    for number, (name, kind, index) in enumerate(found):
        end = brace_end(lines, index) if use_braces else None
        if end is None:
            next_start = found[number + 1][2] if number + 1 < len(found) else len(lines)
            end = min(max(index + 1, next_start), index + MAX_GUESSED_LENGTH)
        result.append([name, name, kind, index + 1, end])

    # Name methods after the class around them: Widget.draw.
    classes = [row for row in result if row[2] in ("class", "type")]
    for row in result:
        if row[2] in ("method", "function"):
            around = [c for c in classes if c[3] < row[3] <= c[4]]
            if around:
                row[1] = max(around, key=lambda c: c[3])[0] + "." + row[0]
    return [tuple(row) for row in result]


def parse_text(text, path):
    extension = os.path.splitext(path)[1].lower()
    if extension in PYTHON_EXTS:
        return python_symbols(text)
    return pattern_symbols(text, LANGUAGES[extension], extension not in NO_BRACES)


def supported(path):
    extension = os.path.splitext(path)[1].lower()
    parts = path.split("/")
    return (extension in PYTHON_EXTS or extension in LANGUAGES) and not SKIP_DIRS.intersection(parts[:-1])


# ---------------------------------------------------------------------------
# Repository and database
# ---------------------------------------------------------------------------

GIT_ENV = {key: value for key, value in os.environ.items() if key != "GIT_INDEX_FILE"}


def git(args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, env=GIT_ENV)


def repository():
    top = git(["rev-parse", "--show-toplevel"], os.getcwd())
    if top.returncode != 0:
        sys.exit("Not inside a git repository.")
    root = top.stdout.decode().strip()
    db_path = git(["rev-parse", "--git-path", "code-index.sqlite"], root).stdout.decode().strip()
    return root, os.path.join(root, db_path)


def git_busy(root):
    # A bisect, rebase or merge is checking out many states: don't index them.
    for marker in ("BISECT_LOG", "rebase-merge", "rebase-apply", "MERGE_HEAD"):
        path = git(["rev-parse", "--git-path", marker], root).stdout.decode().strip()
        if os.path.exists(os.path.join(root, path)):
            return True
    return False


SCHEMA = (
    "DROP TABLE IF EXISTS files",
    "DROP TABLE IF EXISTS symbols",
    "CREATE TABLE files (path TEXT PRIMARY KEY, mtime INTEGER, size INTEGER)",
    "CREATE TABLE symbols (name TEXT, qualname TEXT, kind TEXT, path TEXT, line INTEGER, end_line INTEGER)",
    "CREATE INDEX symbols_name ON symbols(name)",
    "CREATE INDEX symbols_qualname ON symbols(qualname)",
    "CREATE INDEX symbols_path ON symbols(path, line)",
)


def open_db(db_path):
    con = sqlite3.connect(db_path, timeout=60)
    if con.execute("PRAGMA user_version").fetchone()[0] != SCHEMA_VERSION:
        # Take the write lock, then check again: a hook and a query can open a new
        # index at the same moment, and only the first may create the tables, or the
        # second would drop what the first has already indexed.
        con.execute("BEGIN IMMEDIATE")
        if con.execute("PRAGMA user_version").fetchone()[0] != SCHEMA_VERSION:
            for statement in SCHEMA:
                con.execute(statement)
            con.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")
        con.commit()
    return con


def refresh(con, root):
    started = time.time()
    listing = git(["ls-files", "-z", "--cached", "--others", "--exclude-standard"], root)
    if listing.returncode != 0:
        return None  # never wipe the index because git could not list files
    current = {}
    for path in set(listing.stdout.decode("utf-8", "surrogateescape").split("\0")):
        if not path or not supported(path):
            continue
        try:
            info = os.stat(os.path.join(root, path))
        except OSError:
            continue
        if stat.S_ISREG(info.st_mode) and info.st_size <= MAX_FILE_BYTES:
            current[path] = (info.st_mtime_ns, info.st_size)

    known = {path: (mtime, size) for path, mtime, size in con.execute("SELECT path, mtime, size FROM files")}
    changed = [path for path, signature in current.items() if known.get(path) != signature]
    removed = [path for path in known if path not in current]

    if changed or removed:
        with con:
            for path in removed + changed:
                con.execute("DELETE FROM symbols WHERE path = ?", (path,))
            con.executemany("DELETE FROM files WHERE path = ?", [(path,) for path in removed])
            for path in changed:
                try:
                    with open(os.path.join(root, path), "rb") as handle:
                        data = handle.read()
                except OSError:
                    continue
                if b"\0" not in data[:8000]:
                    rows = parse_text(data.decode("utf-8", "replace"), path)
                    con.executemany("INSERT INTO symbols VALUES (?, ?, ?, ?, ?, ?)",
                                    [(n, q, k, path, s, e) for n, q, k, s, e in rows])
                con.execute("INSERT OR REPLACE INTO files VALUES (?, ?, ?)", (path, *current[path]))
    return len(current), len(changed), len(removed), time.time() - started


# ---------------------------------------------------------------------------
# Queries
# ---------------------------------------------------------------------------

def definitions(con, name, limit):
    rows = con.execute(
        "SELECT qualname, kind, path, line, end_line FROM symbols WHERE name = ? OR qualname = ? "
        "ORDER BY path, line LIMIT ?", (name, name, limit + 1)).fetchall()
    if not rows and "." in name:
        rows = con.execute(
            "SELECT qualname, kind, path, line, end_line FROM symbols WHERE qualname LIKE ? "
            "ORDER BY path, line LIMIT ?", ("%." + name, limit + 1)).fetchall()
    return rows


def enclosing(con, path, line):
    row = con.execute(
        "SELECT qualname, line FROM symbols WHERE path = ? AND line <= ? AND end_line >= ? "
        "ORDER BY line DESC LIMIT 1", (path, line, line)).fetchone()
    return row


def print_rows(rows, limit):
    for qualname, kind, path, line, end in rows[:limit]:
        print(f"{path}:{line}-{end}  {kind}  {qualname}")
    if len(rows) > limit:
        print(f"... more than {limit}; narrow the name")


def command_def(con, root, args):
    rows = definitions(con, args.name, args.limit)
    if rows:
        print_rows(rows, args.limit)
    else:
        print(f"No definition of {args.name} in the index. Try: find {args.name}, or git grep -n -w {args.name}")


def command_find(con, root, args):
    pattern = "%" + args.text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
    rows = con.execute(
        "SELECT qualname, kind, path, line, end_line FROM symbols WHERE name LIKE ? ESCAPE '\\' "
        "ORDER BY length(name), path, line LIMIT ?", (pattern, args.limit + 1)).fetchall()
    print_rows(rows, args.limit) if rows else print(f"No definitions containing {args.text}.")


def relative(root, path):
    return os.path.relpath(os.path.abspath(path), root).replace(os.sep, "/")


def command_outline(con, root, args):
    path = relative(root, args.path)
    rows = con.execute("SELECT qualname, kind, line, end_line FROM symbols WHERE path = ? ORDER BY line",
                       (path,)).fetchall()
    if not rows:
        print(f"No definitions indexed for {path}.")
    for qualname, kind, line, end in rows:
        print(f"{line:>6}-{end:<6} {kind:<9} {qualname}")


def command_refs(con, root, args):
    short = args.name.split(".")[-1]
    search = git(["grep", "-n", "-I", "-w", "-F", "--untracked", "-e", short, "--", *args.paths], root)
    hits = []
    for raw in search.stdout.decode("utf-8", "replace").splitlines():
        match = re.match(r"^(.*?):(\d+):(.*)$", raw)
        if match and not SKIP_DIRS.intersection(match.group(1).split("/")[:-1]):
            hits.append((match.group(1), int(match.group(2)), match.group(3)))
    if not hits:
        print(f"No uses of {short} found.")
        return
    files = len({path for path, _, _ in hits})
    print(f"{len(hits)} lines in {files} files use {short}:")
    for path, line, text in hits[:args.limit]:
        around = enclosing(con, path, line)
        where = "top level" if not around else ("definition" if around[1] == line else around[0])
        print(f"{path}:{line}  [{where}]  {text.strip()[:140]}")
    if len(hits) > args.limit:
        print(f"... {len(hits) - args.limit} more; add a path to narrow, e.g. refs {args.name} src/")


def command_show(con, root, args):
    rows = definitions(con, args.name, args.limit)
    if not rows:
        print(f"No definition of {args.name} in the index.")
        return
    qualname, kind, path, line, end = rows[0]
    with open(os.path.join(root, path), encoding="utf-8", errors="replace") as handle:
        lines = handle.read().splitlines()
    last = min(end, line + MAX_SHOW_LINES - 1, len(lines))
    print(f"{path}:{line}-{end}  {kind}  {qualname}")
    for number in range(line, last + 1):
        print(f"{number:>6}  {lines[number - 1]}")
    if last < end:
        print(f"... {end - last} more lines; read {path} from line {last + 1}")
    if len(rows) > 1:
        print(f"({len(rows) - 1} other definitions named {args.name}: run def {args.name})")


def command_stats(con, root, args):
    files = con.execute("SELECT count(*) FROM files").fetchone()[0]
    symbols = con.execute("SELECT count(*) FROM symbols").fetchone()[0]
    print(f"{files} files, {symbols} definitions")


def main():
    # The shared flags work before or after the command name.
    shared = argparse.ArgumentParser(add_help=False)
    shared.add_argument("--limit", type=int, default=argparse.SUPPRESS, help="most results to print (default 30)")
    shared.add_argument("--no-refresh", action="store_true", default=argparse.SUPPRESS,
                        help="answer from the index as it is")
    parser = argparse.ArgumentParser(description="Query a structural index of this git repository.",
                                     parents=[shared])
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build", parents=[shared])
    build.add_argument("--quiet", action="store_true")
    build.add_argument("--from-hook", action="store_true", help="skip during bisects, rebases and merges")
    commands.add_parser("def", parents=[shared]).add_argument("name")
    commands.add_parser("find", parents=[shared]).add_argument("text")
    commands.add_parser("outline", parents=[shared]).add_argument("path")
    refs = commands.add_parser("refs", parents=[shared])
    refs.add_argument("name")
    refs.add_argument("paths", nargs="*", help="limit the search to these paths")
    commands.add_parser("show", parents=[shared]).add_argument("name")
    commands.add_parser("stats", parents=[shared])
    args = parser.parse_args()
    args.limit = getattr(args, "limit", 30)
    args.no_refresh = getattr(args, "no_refresh", False)

    root, db_path = repository()
    if args.command == "build" and args.from_hook and git_busy(root):
        return
    con = open_db(db_path)

    if args.command == "build" or not args.no_refresh:
        result = refresh(con, root)
        if result is None:
            print("git could not list files; index left unchanged.", file=sys.stderr)
        elif args.command == "build" and not args.quiet:
            total, changed, removed, seconds = result
            print(f"Indexed {total} files ({changed} re-parsed, {removed} removed) in {seconds:.1f}s")
        elif args.command != "build" and result[3] > 2:
            print(f"(index refreshed: {result[1]} files re-parsed in {result[3]:.1f}s)", file=sys.stderr)

    handlers = {"def": command_def, "find": command_find, "outline": command_outline,
                "refs": command_refs, "show": command_show, "stats": command_stats}
    if args.command in handlers:
        handlers[args.command](con, root, args)


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        # The reader stopped early (for example "| head"): not an error.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        sys.exit(0)
