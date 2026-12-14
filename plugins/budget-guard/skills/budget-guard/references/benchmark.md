# Benchmark: regressions with a known-good commit

Model: Opus 5.5 as a coding agent with shell access. Each setup ran 3 times on its own copy of the repository. All runs fixed the bug correctly; the comparison is cost.

## Scenario

A generated invoicing library: 118 files, 299 commits, a release tag 241 commits before HEAD. One commit changes the default rounding mode in a settings module, which a report test reaches through five calls (report, aggregate, invoice, tax, money). The test fails by 3 cents. Five other commits after the tag touch the same core modules harmlessly.

- **S1:** the guilty commit's subject names the area ("Centralize settings for amounts and add export helpers").
- **S2:** the guilty commit's subject hides it ("Add export helpers"), and a harmless commit is titled "Fix rounding in tax display".

Task given to every run: the test fails, it passed at the release tag, find the cause and fix it with the smallest change.

## Measures

- **Calls:** model calls. Each re-sends the whole conversation, so calls drive cost.
- **Input tokens:** fresh plus cached input across all calls. About 70k of every call was the agent tool's own instructions, the same for all setups.
- Runs within one round share cache conditions; compare setups within a round.

## Rounds 1 and 2

| Round | Scenario | Setup | What the agent did | Calls | Input tokens |
|---|---|---|---|---|---|
| 1 | S1 | no skill | read the commit log, opened the commit its subject named | 5.3 | 377k |
| 1 | S1 | skill listed by description | ran `git bisect run` itself; never loaded the skill | 6.0 | 408k |
| 1 | S1 | skill loaded, scripts | `bisect.sh`, whose output order hid the result; bisected twice | 8.7 | 601k |
| 2 | S1 | skill loaded, output fixed | `bisect.sh`, then read the focus pack | 7.3 | 509k |
| 2 | S2 | no skill | read the log and diffs, checked the decoy | 7.3 | 516k |
| 2 | S2 | skill listed by description | `git bisect run` itself; never loaded the skill | 5.7 | 385k |
| 2 | S2 | skill loaded, scripts | `bisect.sh`, then read the focus pack | 6.3 | 437k |

Findings:

- With no hint, the agent never bisected; it read history. That is cheapest when a commit subject names the change and costs more when it doesn't.
- A one-line hint to use `git bisect run` was enough: every hinted run bisected in a single call, and no run loaded the skill to do it.
- Loading the skill and using its scripts cost more than the plain command: a call to load, a larger result to read, extra setup.

These results moved the recommendation from the scripts to the always-on block.

## Stale bytecode

A separate check on a 60-commit Python repository where the guilty edit keeps the file size (`RATE = 0.10` to `RATE = 0.01`): plain `git bisect run python3 check.py`, after the check had run once at HEAD, named a commit 6 before the real one. With `env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX="$(mktemp -d)"` in front of the check, it named the right commit. Checkouts set file times to the current second, so Python can treat old bytecode as current.

## Round 3

Pending.
