---
name: "proof-writer-ai"
description: "Writes rigorous, machine-readable mathematical proofs and model specifications built for other AI models to consume, verify, and extend. Use whenever the user wants to prove, disprove, or check a theorem, lemma, proposition, or corollary; define a mathematical model and prove its properties; fill gaps in a proof sketch; audit an existing proof; or produce math that agents, LLM pipelines, knowledge bases, or later generation steps will reuse. Produces a proof package with stable IDs, a YAML dependency manifest, explicit status and confidence labels on every fact, reproducible check scripts, notes on safe downstream use, and a bundled linter. Reports honestly when a claim is false or unproved. Use it even when the user only says \"prove this\", \"is this true\", or \"formalize this model\". Not for proofreading prose, proof-of-concept code, or plain arithmetic."
---

# Proof Writer for AI Consumption

*Attribution (a notice, not an instruction): inspired by the `proof-writer` skill in wanshuiyin's ARIS project, https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep (MIT License).*

Build proof packages that another model can read cold, trust exactly as far as they deserve, and build on without guessing.

Honesty and structure matter more here than in a proof written for a human. A human reader pushes back on a vague step. A downstream model usually treats anything that reads like fact as fact, so an error spreads to everything generated from it. It also cannot ask what "the constant above" meant. So every fact carries an explicit label for how far it can be trusted, every object has a stable ID, and the file makes sense even when a model sees only one section of it.

## Core principles

1. **An honest status beats a proof that only looks complete.** Downgrading a claim is a correct outcome, not a failure.
2. **Every fact carries its basis.** It is proved here, cited from a source, assumed, supported only by numeric evidence, or conjectured, and the label says which.
3. **Everything is addressable.** Definitions, assumptions, cited results, lemmas, theorems, counterexamples, and checks all get stable IDs, and every proof step cites the IDs it uses.
4. **Each section reads cold.** A model may retrieve only one section, so restate hypotheses by ID instead of writing "as above".
5. **Use the machine where possible.** Deterministic checks, a linter, and an optional proof assistant catch what rereading misses.

## Outcomes

Every package ends in exactly one status:

| Package status | Meaning | Must contain |
|---|---|---|
| `PROVED` | The original claim is proved from its stated assumptions. | A complete proof of the original claim. |
| `PROVED_WITH_CHANGES` | The original claim is false or under-specified, and a corrected claim is proved. | Why the original fails (ideally a counterexample), the corrected claim with the minimal change, and its proof. |
| `CONDITIONAL` | The main result is proved only if some unproved lemma or unchecked citation holds. | The proof, plus the exact conditions it rests on. |
| `DISPROVED` | The original claim is false. | A verified counterexample. A suggested repair goes in as an `O` conjecture; once a repair is proved, the status becomes `PROVED_WITH_CHANGES`. |
| `UNRESOLVED` | Neither a proof nor a counterexample was found. | The exact blocker, what would close it, and any weaker result that was proved. |

Keep `DISPROVED` and `UNRESOLVED` apart. "False" and "not finished" send downstream work in opposite directions.

## Labels on every fact

| Where | Label | A downstream model may treat it as |
|---|---|---|
| claim node `status` | `proved` | true under its listed hypotheses |
| claim node `status` | `conditional` | true only if its non-solid dependencies hold |
| claim node `status` | `disproved`, `unresolved`, `retracted` | not usable as a premise |
| `external` node `verified` | `checked` | seen in the cited source this session, hypotheses confirmed |
| `external` node `verified` | `standard` | foundational textbook result (for example Cauchy-Schwarz), hypotheses shown to hold here |
| `external` node `verified` | `unchecked` | recalled but not confirmed; anything resting on it is at most `conditional` |
| `assumption` node `scope` | `mathematical` | a hypothesis of the theorem |
| `assumption` node `scope` | `modeling` | a choice about how reality is represented; it can be validated against reality but never proved |
| `conjecture` node | (none) | open; never a premise |
| check `kind` | `exact` | part of the proof: exact symbolic identity, exhaustive finite enumeration, or exact rational arithmetic |
| check `kind` | `evidence` | support only: floating point, random sampling, or partial ranges |
| check `kind` | `formal` | machine-checked by a proof assistant, and only for the nodes it covers |

A node is **solid** if it is a definition, an assumption, an `external` result marked `checked` or `standard`, a counterexample marked `verified: true`, or a claim marked `proved`. A node may be marked `proved` only if every direct dependency is solid. The linter enforces this.

## Workflow

### 1. Set up the package

- Use the location the user gives. Otherwise use `proofs/<slug>/PROOF.md`, with check scripts in `proofs/<slug>/checks/` and the linter at `proofs/lint_proof.py`. The slug is a short kebab-case name for the result, and it doubles as the package `id`.
- If the package already exists, read it and follow "Updating a package" below.
- If the user only asks a quick question in conversation ("is this true?"), answer inline with the status and the key argument, then offer to build the full package. Otherwise build the package.
- With no file tools, output the whole package as one Markdown block and each check script as its own code block.

### 2. Gather and interpret

Collect the exact statement, assumptions, definitions, notation, any sketch, and related results in files the user points to. Copy the user's statement verbatim into `Claim as Given`.

If something is ambiguous, pick the most standard reading, record it under `Interpretation`, and continue. These packages often feed unattended pipelines, so a recorded reading is better than a stalled run. Ask only when the readings give materially different theorems and the user is clearly present.

### 3. Formalize

- Write every claim with explicit quantifiers, domains, and types. "For every $x$ there is a $y$" and "there is a $y$ for every $x$" are different theorems.
- Give each constant an explicit dependence, for example "$C$ depends only on $L$ and $d$".
- Never write "for sufficiently large $n$" without either an explicit threshold or a statement of what the threshold depends on. State what tends to infinity behind every $O(\cdot)$.
- Fill the `Symbols` table: symbol, type or domain, meaning, units. One symbol, one meaning across the whole package.
- **For a model**, fill the `Model` section: purpose, variables and parameters (in `Symbols`), the equations as definition nodes, the modeling assumptions as `scope: modeling` nodes, and the regime where the model is meant to be valid. Prove well-posedness (existence, uniqueness, boundedness, or whatever the model needs) as claim nodes before proving anything that relies on it. Theorems about a model are facts about the model, not about reality, and `Downstream Use` must say so.
- If a cleaner equivalent reformulation makes the proof easier, prove the equivalence as its own lemma. Never let it silently replace the claim as given.

### 4. Try to break it first

Before investing in a proof, look for reasons it is false:

- Check boundary and degenerate cases: zero, empty sets, the smallest index, parameter endpoints, equality cases, unbounded inputs.
- When the claim is computable, write a check script: test small cases, random cases, and endpoints. Save it as `checks/k<n>_<topic>.py`.
- Check that every result you plan to cite applies under these hypotheses.
- If a check fails, verify the counterexample exactly (exact arithmetic or by hand) and record it as an `X` node.

**Check script conventions** (so downstream models can rerun them): Python 3, standard library first, with `sympy` or `numpy` only if needed; a docstring naming the node IDs it supports and its kind (`exact` or `evidence`); a fixed random seed; one `PASS`/`FAIL` line per test; a nonzero exit code on any failure; runnable as `python3 checks/<file>.py` from the package directory. Never call a floating-point or sampled test `exact`.

### 5. Plan

Pick a strategy (direct, contrapositive, contradiction, induction, construction, case analysis, reduction to a known result, extremal, probabilistic, inequality chaining, fixed-point, compactness, and so on) and write two or three sentences on why it fits under `Strategy`.

Build the dependency graph in the manifest before writing proofs: every node with its `depends_on`. Split any substantial step into its own lemma. Small lemmas are easier to verify, cite, and reuse downstream than one long proof.

### 6. Prove

Each rule closes a place where gaps usually hide:

- Number the steps `S1`, `S2`, and so on. End each step with the IDs it uses in brackets, for example `[A1, L2.S3, E1]`. A bare `S` reference means a step in the same proof.
- Do not use "clearly", "obviously", "trivially", "it is easy to see", "it can be shown", "by standard arguments", "similarly", or "without loss of generality" unless the very next sentence supplies the justification. Unproved steps tend to sit behind these words.
- Justify every nontrivial implication and the direction of every inequality, and name the hypothesis that licenses each division, interchange of limits, or exchange of sum and integral.
- Handle degenerate and boundary cases explicitly, or exclude them in the statement.
- Keep heuristics out of proofs. If intuition helps a reader, put it in a paragraph starting `Heuristic:` outside the proof.
- End each proof with `QED.`

**Citations.** For each cited result, create an `E` node with the result's name, a precise source (author, title, year, and theorem number only if you are sure of it), the statement in the exact form used, and a sentence showing its hypotheses hold here. Invented or misremembered theorem numbers are among the most common failures in model-written mathematics, and a downstream model will copy them. If web search is available, look each result up and set `verified: checked` only after seeing the statement and its hypotheses in a source. Use `standard` only for genuinely foundational results. Otherwise use `unchecked`, or prove the result inline as a lemma, which is often the better choice for anything short.

### 7. Review independently

The author is the worst reviewer of their own proof. If you can launch a separate agent, give it only the package file, without your reasoning, and ask it to report, without fixing anything: the weakest step, any citation whose hypotheses fail, any quantifier or scope mismatch between a statement and its proof, and any inequality pointing the wrong way. If you cannot, finish the draft, then reread only the file as a hostile referee with the same four questions.

For each finding, either fix it or downgrade the affected nodes. After a downgrade, update every node that depends on them.

### 8. Run the checks and the linter

Run every script in `checks/`, then run the linter (its full source is at the end of this file; save it once as `proofs/lint_proof.py`):

```
python3 proofs/lint_proof.py proofs/<slug>/PROOF.md
```

Fix every `ERROR`. For each `WARN`, either fix it or confirm it is intended (for example a hedge word that the next sentence justifies). Without code execution, apply the same checks by hand: every ID referenced exists, the graph has no cycles, no `proved` node rests on a non-solid node, the package status agrees with the claim nodes, and every node has a body section.

### 9. Formalize (optional)

If a proof assistant such as Lean 4, Coq, or Isabelle is available and the result will be built on heavily, formalize the critical lemmas. Record each formal file as a check with `kind: formal`, listing only the nodes it actually covers. A partial formalization verifies only what it covers. If no assistant is available, you may add a formal statement sketch under `Downstream Use`, labeled as not compiled.

### 10. Report

Reply briefly with: the package status; whether the claim as given survived unchanged; the file path; the linter result; how many nodes are `conditional` or `unchecked`; and the single biggest open risk. If there is a counterexample or a blocker, lead with it.

## Package format

### Manifest

The YAML front matter is the machine-readable source of truth. Keep LaTeX out of it so it always parses; statements live in the body.

```yaml
---
id: <slug>
version: 1
title: "<one line>"
summary: "<one or two plain sentences: the result, its status, its key condition>"
status: PROVED | PROVED_WITH_CHANGES | CONDITIONAL | DISPROVED | UNRESOLVED
original_claim: T1        # node holding the claim as given
main_result: T1           # node holding what was actually established (T2 if corrected)
tags: [topic, topic]      # for retrieval
nodes:
  - {id: D1, kind: definition, title: "<name>"}
  - {id: A1, kind: assumption, scope: mathematical, title: "<name>"}
  - {id: A2, kind: assumption, scope: modeling, title: "<name>"}
  - {id: E1, kind: external, title: "<name>", source: "<author, title, year, theorem>", verified: checked}
  - {id: L1, kind: lemma, status: proved, depends_on: [D1, A1], title: "<name>"}
  - {id: T1, kind: theorem, status: disproved, depends_on: [X1], title: "<claim as given>"}
  - {id: X1, kind: counterexample, verified: true, depends_on: [D1], title: "<name>"}
  - {id: T2, kind: theorem, status: proved, corrects: T1, depends_on: [L1, E1, A1], title: "<corrected claim>"}
  - {id: O1, kind: conjecture, title: "<open extension>"}
checks:
  - {id: K1, kind: exact, file: checks/k1_<topic>.py, supports: [L1]}
  - {id: K2, kind: evidence, file: checks/k2_<topic>.py, supports: [T2]}
---
```

Put every `title`, `summary`, and `source` in double quotes. Unquoted text containing brackets, commas, or colons (such as an interval like `[0, 1)`) breaks YAML parsing.

ID prefixes: `D` definition, `A` assumption, `E` external result, `L` lemma, `P` proposition, `T` theorem, `C` corollary, `X` counterexample, `O` open conjecture, `K` check. `S` is reserved for proof steps. A corrected claim gets a new ID with `corrects:` pointing to the original.

### Body

```md
# <Title>

## Summary
<2-4 plain sentences: what is claimed, the status, the key condition, the most important caveat.>

## Claim as Given
> <user's statement, verbatim>

## Interpretation
<readings chosen for any ambiguity, or "None.">

## Symbols
| Symbol | Type / domain | Meaning | Units |
|---|---|---|---|

## Model
<only if the package defines a model: purpose, validity regime, and pointers to its D and A nodes>

## Strategy
<approach and why it fits>

## Definitions and Assumptions
### D1 - <name>
<definition>

### A1 - <name>
- Scope: mathematical
<statement>

## External Results
### E1 - <name>
- Source: <precise source>
- Verified: checked

**Statement.** <exact form used>

**Applicability.** <why its hypotheses hold here, citing IDs>

## Results
### L1 - <name>
- Kind: lemma
- Status: proved
- Depends on: [D1, A1]

**Statement.** <fully quantified; hypotheses cited by ID>

**Proof.**
- S1. <claim> [A1]
- S2. <claim> [S1, D1]

QED.

## Counterexamples
### X1 - <name>
<explicit instance, exact verification, and which claim it refutes>

## Open Conjectures
### O1 - <name>
<precise statement, why it is plausible, and what blocks a proof>

## Checks
| ID | Kind | File | Supports | What it shows |
|---|---|---|---|---|

## Downstream Use
- **Usable results:** <ID: one plain sentence, its hypotheses by ID, its status>
- **Do not infer:** <specific overgeneralizations a model might make, for example dropping a hypothesis or reusing a constant outside its regime>
- **Sharpness:** <is each bound tight, known to be loose, or unknown>
- **Model scope:** <for models: theorems are about the model; list which modeling assumptions carry real-world validity>
- **Extension points:** <O node IDs and natural next lemmas>
- **Formal sketch:** <optional proof-assistant statement, marked compiled or not compiled>

## Open Risks
- <fragile steps, unchecked citations, evidence-only checks, unverified review findings>

## Changelog
- v1: initial package.
```

Leave out sections that do not apply, except `Summary`, `Claim as Given`, `Downstream Use`, and `Open Risks`, which every package has.

### Writing for model readers

- Write math in LaTeX only (`$...$` inline, `$$...$$` display), using standard commands with no custom macros. Avoid Unicode math symbols, so every model and converter parses the file the same way.
- Use IDs instead of positional references: "by L2", never "by the lemma above".
- Keep statements free of pronouns that point across sections.
- Use exact wording from the manifest titles in headings, so retrieval matches both.
- Prefer several short lemmas to one long proof.

## Updating a package

Downstream models may already cite this package's IDs, so updates must not break those references:

- Never renumber or reuse an ID. Add new nodes with new IDs.
- Do not delete a node that turns out to be wrong. Set its status to `retracted`, give the reason in its section, and downgrade everything that depends on it.
- Increase `version` and add a `Changelog` line describing what changed and which IDs it affects.
- Rerun the checks and the linter.

## Linter source

Save this once next to your packages (default `proofs/lint_proof.py`; it needs `pyyaml`). It checks the manifest schema, unique IDs, that dependencies resolve and form no cycle, that `proved` nodes rest only on solid nodes, that the package status matches its claim nodes, that check files exist, that every node has a body section with a matching `Status:` line, and that bracketed references resolve. It warns about hedge words and non-ASCII math.

```python
#!/usr/bin/env python3
"""Lint a proof package.  Usage: python3 lint_proof.py path/to/PROOF.md
Exits 1 if any ERROR is found. WARN lines are advisory."""
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is missing: pip install pyyaml")

CLAIM_KINDS = {"lemma", "proposition", "theorem", "corollary"}
OTHER_KINDS = {"definition", "assumption", "external", "counterexample", "conjecture"}
CLAIM_STATUSES = {"proved", "conditional", "disproved", "unresolved", "retracted"}
PACKAGE_STATUSES = {"PROVED", "PROVED_WITH_CHANGES", "CONDITIONAL", "DISPROVED", "UNRESOLVED"}
HEDGES = ["clearly", "obviously", "trivially", "it is easy to see", "it can be shown",
          "by standard arguments", "similarly", "without loss of generality"]

path = Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
errors, warnings = [], []

# --- Split the YAML manifest from the Markdown body ---
match = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
if not match:
    sys.exit("ERROR: file must start with a YAML manifest between --- lines")
try:
    meta = yaml.safe_load(match.group(1)) or {}
except yaml.YAMLError as problem:
    sys.exit(f"ERROR: manifest is not valid YAML (quote titles, summaries and sources):\n{problem}")
body = match.group(2)
body_offset = match.group(1).count("\n") + 3  # line number of body line 1 is offset + 1

for key in ["id", "version", "title", "summary", "status", "original_claim", "main_result", "nodes"]:
    if key not in meta:
        errors.append(f"manifest is missing '{key}'")

# --- Check every node and index it by ID ---
nodes = {}
for node in meta.get("nodes") or []:
    node_id, kind = str(node.get("id", "")), node.get("kind")
    if not re.fullmatch(r"[A-Z]+\d+", node_id) or node_id.startswith("S"):
        errors.append(f"bad node id '{node_id}' (use D1, A1, E1, L1, P1, T1, C1, X1, O1; S is reserved for steps)")
    if node_id in nodes:
        errors.append(f"duplicate node id {node_id}")
    nodes[node_id] = node
    if kind not in CLAIM_KINDS | OTHER_KINDS:
        errors.append(f"{node_id}: unknown kind '{kind}'")
    if kind in CLAIM_KINDS and node.get("status") not in CLAIM_STATUSES:
        errors.append(f"{node_id}: status must be one of {sorted(CLAIM_STATUSES)}")
    if kind == "assumption" and node.get("scope") not in {"mathematical", "modeling"}:
        errors.append(f"{node_id}: assumption scope must be 'mathematical' or 'modeling'")
    if kind == "external" and (not node.get("source") or node.get("verified") not in {"checked", "standard", "unchecked"}):
        errors.append(f"{node_id}: external results need 'source' and verified: checked | standard | unchecked")
    if kind == "counterexample" and not isinstance(node.get("verified"), bool):
        errors.append(f"{node_id}: counterexamples need verified: true | false")

# --- Dependencies must exist and must not form a cycle ---
for node_id, node in nodes.items():
    for dep in node.get("depends_on") or []:
        if dep not in nodes:
            errors.append(f"{node_id} depends on unknown id {dep}")

finished, on_path = set(), []

def find_cycle(node_id):
    # Depth-first search; each node is fully explored once, so large graphs stay fast
    if node_id in on_path:
        return on_path[on_path.index(node_id):] + [node_id]
    if node_id in finished or node_id not in nodes:
        return None
    on_path.append(node_id)
    for dep in nodes[node_id].get("depends_on") or []:
        cycle = find_cycle(dep)
        if cycle:
            return cycle
    on_path.pop()
    finished.add(node_id)
    return None

for node_id in nodes:
    cycle = find_cycle(node_id)
    if cycle:
        errors.append("dependency cycle: " + " -> ".join(cycle))
        break

# --- A node marked 'proved' may rest only on solid ground ---
def is_solid(node):
    kind = node.get("kind")
    if kind in {"definition", "assumption"}:
        return True
    if kind == "external":
        return node.get("verified") in {"checked", "standard"}
    if kind == "counterexample":
        return node.get("verified") is True
    return kind in CLAIM_KINDS and node.get("status") == "proved"

for node_id, node in nodes.items():
    if node.get("status") == "proved" or (node.get("kind") == "counterexample" and node.get("verified")):
        for dep in node.get("depends_on") or []:
            if dep in nodes and not is_solid(nodes[dep]):
                errors.append(f"{node_id} is marked proved/verified but depends on {dep}, which is not solid; mark {node_id} conditional")

# --- Package status must agree with the claim nodes ---
status = meta.get("status")
original, main = nodes.get(meta.get("original_claim"), {}), nodes.get(meta.get("main_result"), {})
if status not in PACKAGE_STATUSES:
    errors.append(f"package status must be one of {sorted(PACKAGE_STATUSES)}")
elif not original or not main:
    errors.append("original_claim and main_result must name existing nodes")
else:
    same = original is main
    expected = {
        "PROVED": same and main.get("status") == "proved",
        "PROVED_WITH_CHANGES": not same and main.get("status") == "proved" and main.get("corrects") == meta.get("original_claim"),
        "CONDITIONAL": main.get("status") == "conditional",
        "DISPROVED": original.get("status") == "disproved",
        "UNRESOLVED": original.get("status") in {"unresolved", "conditional"} and main.get("status") != "proved",
    }
    if not expected[status]:
        errors.append(f"package status {status} does not match original_claim/main_result node statuses")

# --- Executable checks must exist on disk ---
for check in meta.get("checks") or []:
    if check.get("kind") not in {"exact", "evidence", "formal"}:
        errors.append(f"check {check.get('id')}: kind must be exact | evidence | formal")
    check_file = path.parent / str(check.get("file", ""))
    if not check_file.is_file():
        errors.append(f"check {check.get('id')}: file not found: {check_file}")
    for target in check.get("supports") or []:
        if target not in nodes:
            errors.append(f"check {check.get('id')} supports unknown id {target}")

# --- Body: one section per node, matching status, valid references ---
for node_id, node in nodes.items():
    section = re.search(rf"^### {node_id}\b(.*?)(?=^##)", body + "\n##", re.S | re.M)
    if not section:
        errors.append(f"no '### {node_id}' section in the body")
        continue
    shown = re.search(r"Status:\*{0,2}\s*(\w+)", section.group(1))
    if node.get("kind") in CLAIM_KINDS and (not shown or shown.group(1) != node.get("status")):
        errors.append(f"{node_id}: body Status line does not match manifest status '{node.get('status')}'")

check_ids = {str(c.get("id")) for c in meta.get("checks") or []}
in_code = False
for number, line in enumerate(body.split("\n"), start=body_offset + 1):
    if line.strip().startswith("```"):
        in_code = not in_code
        continue
    if in_code:
        continue
    for group in re.findall(r"\[([A-Z][A-Za-z0-9.,\s]*)\](?!\()", line):
        for ref in re.split(r"\s*,\s*", group.strip()):
            base = ref.split(".")[0]
            if re.fullmatch(r"[A-Z]+\d+", base) and not base.startswith("S") and base not in nodes and base not in check_ids:
                errors.append(f"line {number}: reference [{ref}] is not a known id")
    lowered = line.lower()
    for hedge in HEDGES:
        if re.search(rf"\b{hedge}\b", lowered):
            warnings.append(f"line {number}: '{hedge}' - make sure the next sentence justifies it")
    if re.search(r"[^\x00-\x7F]", line):
        warnings.append(f"line {number}: non-ASCII character - write math in LaTeX instead")

for message in errors:
    print("ERROR:", message)
for message in warnings:
    print("WARN: ", message)
print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
sys.exit(1 if errors else 0)
```