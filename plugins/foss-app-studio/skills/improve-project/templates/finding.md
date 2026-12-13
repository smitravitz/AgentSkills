# Finding format

Use for every finding in an audit, a review and survey mode, and paste it verbatim into audit subagent prompts. One block per finding.

```markdown
### [CATEGORY-NN] Short imperative title
- **Evidence**: `path/file.ts:123` — what's there (2–5 strongest sites; "and ~N similar").
- **Impact**: what goes wrong or is being paid, concretely.
- **Effort**: S (hours) / M (about a day) / L (days), including tests.
- **Risk**: what the fix could break: LOW/MED/HIGH and why.
- **Confidence**: HIGH (read it, certain) / MED (needs verifying) / LOW (smell: an "investigate" plan, not a fix).
- **Fix sketch**: 1–3 sentences.
```
