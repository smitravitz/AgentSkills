# Checking the ledger automatically

`ledger_check.py` calls git and nothing else: running it costs no model tokens. Run it outside the agent, and spend tokens only when it reports a stale file.

First copy the script into the project, so hooks and CI can run it without the skill installed:

```
mkdir -p tools
cp <skill-folder>/scripts/ledger_check.py tools/ledger_check.py
```

The examples below assume `tools/ledger_check.py` and a ledger in `docs/agent-context/`.

## Git hook: warn on every push

Create `.githooks/pre-push`:

```sh
#!/bin/sh
# Warn when the context ledger is stale. Does not block the push.
if ! python3 tools/ledger_check.py docs/agent-context; then
    echo "Context ledger is stale: re-verify the files listed above."
fi
exit 0
```

Then, once per clone:

```
chmod +x .githooks/pre-push
git config core.hooksPath .githooks
```

To block the push instead, replace the body with `exec python3 tools/ledger_check.py docs/agent-context`.

## CI: check every push

A GitHub Actions job (other CI systems need the same two points: full history, then the script):

```yaml
name: ledger
on: [push, pull_request]
jobs:
  ledger:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0   # full history: a shallow clone cannot find the verified_at commits
      - run: python3 tools/ledger_check.py docs/agent-context
```

Without `fetch-depth: 0`, every file fails with "is not a commit in this repository".

## Session start

Make the check the agent's first command on the project, for example with a line in `AGENTS.md`:

```markdown
Before working, run `python3 tools/ledger_check.py docs/agent-context`, then read `docs/agent-context/INDEX.md`.
```

The output is a few lines, so this costs very few tokens.

## When the check fails

Hand only the listed files to a cheaper model (see "Running it on a cheaper model" in `SKILL.md`). Nothing stale means nothing to spend.

## What the check cannot see

It compares only the paths in each file's `sources`. A fact that also depends on configuration, data, a lockfile or code outside those paths will not be flagged when they change: list those paths in `sources` too, and prefer a folder over a single file when unsure.
