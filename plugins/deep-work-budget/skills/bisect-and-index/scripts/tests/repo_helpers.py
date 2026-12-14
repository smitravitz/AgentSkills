"""Throwaway git repositories for the script tests, isolated from the user's git settings."""
import os
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent

# No global or system git settings (hooks paths, signing, templates) leak into the tests.
ENV = dict(os.environ,
           GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
           GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="test@example.com",
           GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="test@example.com")


def git(repo, *args):
    result = subprocess.run(["git", *args], cwd=repo, env=ENV, capture_output=True, text=True)
    if result.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed: {result.stderr}")
    return result.stdout


def make_repo(folder, files):
    """Create a repository in folder holding files ({path: text}) as its first commit."""
    repo = Path(folder) / "repo"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    write(repo, files)
    commit(repo, "initial")
    return repo


def write(repo, files):
    for path, text in files.items():
        target = repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")


def commit(repo, message):
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message)


def run_script(repo, name, *args, env=None):
    """Run one of the skill's scripts from inside repo and return the finished process."""
    script = SCRIPTS / name
    command = ["bash", str(script)] if name.endswith(".sh") else [sys.executable, str(script)]
    return subprocess.run([*command, *args], cwd=repo, env=env or ENV, capture_output=True, text=True)
