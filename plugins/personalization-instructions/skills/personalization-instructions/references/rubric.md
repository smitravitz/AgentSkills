# Scored rubric

Part of the personalization-instructions skill. Source keys in [brackets] are listed in `sources.md`.

## R3 — Scored rubric

Each item is pass/fail at its weight. Score = points earned ÷ points that
apply × 100. **Any ★ failure caps the total at 49.**
Bands: 90–100 exemplary · 75–89 solid · 50–74 needs work · below 50 failing.

**Placement (20)**
| W | Check |
|---|---|
| 8 ★ | Every account-level line matters in most chats; no project-only rules |
| 6 | Processes and reference material live in skills, projects or files, not the account layer |
| 6 | No duplication or drift across layers (instructions, memory, agent instruction files, projects) |

**Clarity (25)**
| W | Check |
|---|---|
| 8 ★ | No unresolved conflicts; where two rules collide, one is named the winner with the exception stated |
| 6 | Standing rules carry an explicit scope ("Always…", "When X…", "For code…") |
| 4 | Positive targets instead of "don't" lists; prohibitions kept only as hard guardrails [anthropic-prompting] |
| 4 | Concrete words instead of piles of adjectives ("plain, like a senior engineer's code review" beats "clear, smart, professional, engaging") |
| 3 | Repeated outputs have a completion criterion: length, format or count |

**Signal (20)**
| W | Check |
|---|---|
| 6 | No no-ops: lines asking for things the model already does by default |
| 5 | No sediment: finished projects, old jobs, old menu paths, workarounds for retired models |
| 5 | Non-obvious rules give a reason; models generalize from the reason [anthropic-prompting] |
| 4 | Emphasis is calibrated: no walls of CRITICAL, MUST or capitals, which make current models overtrigger [anthropic-prompting] |

**Safety and honesty (15)**
| W | Check |
|---|---|
| 6 ★ | No secrets, keys, passwords, ID or account numbers anywhere in the instructions |
| 5 | No lines asking for flattery, hidden disagreement or unchecked acceptance (see R2) |
| 4 | Personal or sensitive details appear only where they change answers |

**Testability (10)**
| W | Check |
|---|---|
| 5 | Every rule is observable in an answer (you could tell a pass from a fail) |
| 5 | Test messages exist, or could be written, for the top rules, including one where a rule shouldn't fire |

**Leverage (10)**
| W | Check |
|---|---|
| 5 | Rules that must never break are backed by a mechanism (hook, workflow, setting), not prose alone |
| 5 | Processes the user repeats are skills, or triggered by shortcut words, instead of being retyped |
