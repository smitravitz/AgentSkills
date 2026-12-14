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
