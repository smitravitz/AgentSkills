---
name: "retrieval-chunking"
description: "Prepare JSON, JSONL and Markdown for retrieval: structure-aligned chunks with breadcrumbs, expanded acronyms, flattened records. Use before uploading to any RAG (retrieval-augmented generation) index, such as Azure AI Foundry, Azure AI Search or another vector store."
---

# Retrieval chunking

Turn source files into chunks that each make sense on their own, so retrieval finds the right one. Works for prose, definitions, acronyms, scalar records and nested JSON hierarchies.

## Core rules (ranked by measured effect)

1. **Cut where the document's own structure cuts.** Headings for Markdown, one object per record for JSON. Never let fixed windows decide boundaries. In a 2026 controlled ablation (arXiv 2610.10170), boundary placement was the largest single gain, roughly 2-4x the effect of adding heading paths.
2. **Put the real breadcrumb first in every chunk.** For Markdown, `Doc > Section > Subsection`. For JSON, `File > Key > Record name`. Real paths help, and shuffled (fake) paths do no better than none, so the gain comes from accurate context, not extra tokens.
3. **Make every record self-contained (flatten).** Repeat the parent context that gives a record its meaning (region, product, version). A chunk must answer "what is this about?" without its neighbours.
4. **Expand acronyms on first use in *each* chunk:** `FOSS (Free and Open-Source Software)`. Keep the short form too. Vector search matches the meaning and keyword search (BM25) matches the exact token.
5. **Keep each chunk smaller than the downstream chunker's overlap,** so a sliding window can never cut it in half (see Platform settings).
6. **Prefer structure over LLM-written context.** Per-chunk generated context (Contextual Retrieval, published by Anthropic) reported 35-49% fewer retrieval failures on fixed windows, but in the independent ablation, structure-aligned chunks with heading paths beat it. Spend LLM budget on recovering structure (adding headings to flat text) first. Add generated context only to chunks that can't carry a real breadcrumb.

## Content-type playbook

| Content | Chunk unit | Render as |
|---|---|---|
| Prose / docs | One heading section; split long sections at paragraphs | Breadcrumb line, then the text |
| Definitions / glossary | One term per chunk | `Term: X (expansion)` + `Definition: ...` + `Also called: ...` |
| Acronyms | Glossary file fed to the preprocessor | Expanded inline in every chunk that uses them |
| Scalar records (flat JSON) | One record per chunk | `Label: value` lines with **units** (`Mass: 12.011 u`, not `12.011`) |
| Hierarchies / schemas (nested JSON) | One node per chunk with its key path; arrays of objects become one chunk per item, named by `name`/`title`/`id` | Breadcrumb + scalar fields + `Contains: child, child` |
| Lists of plain values | Inline in the parent | `Colors: blue, white, red` |

**Scalars and numbers:** embeddings handle numbers poorly. Keep a text form for meaning (`Adopted: 1794`), *and* copy exact values into filterable index fields (the `fields` object in the JSONL output). Route exact lookups ("which flags have red?") to filters or keyword search, not vector similarity.

**Schemas:** put the field's description, type, allowed values and unit in the same chunk as its path (`Config > retry > max_attempts — integer 1-10, default 3`). Never split a field from its description.

## Workflow

1. Classify each input file using the table above.
2. Build a glossary JSON (`{"ACRONYM": "Expansion"}`) from the corpus. Ask the user for any acronym you can't confidently expand. Don't guess.
3. Run the preprocessor (see Preprocessor below).
4. Read 5-10 output chunks at random. Each one must make sense alone. Fix the source (add headings, rename keys) instead of patching the output.
5. Pick the upload path (Platform settings) and upload either `*.chunks.md` or `*.chunks.jsonl`.
6. Sanity test: write 5 real questions, run them, and confirm the expected chunk is in the top 5. If it isn't, check the boundaries first, then the breadcrumbs, then the glossary.

## Platform settings

**Azure Foundry agent file search (vector store):**
- You can set size and overlap only, not boundaries. Auto = 800-token chunks with 400 overlap. Static allows `max_chunk_size_tokens` 100-4096, with overlap at most half the chunk size.
- Upload `*.chunks.md`, with every chunk ≤ the overlap (default `--max-tokens 400`). Any span no longer than the overlap then lands whole in at least one window.
- The chunking strategy is fixed once a file is added. Changing it means removing the file and adding it again.

**Azure AI Search indexer / Foundry IQ knowledge source:**
- Upload `*.chunks.jsonl` with `parsingMode: jsonLines`. Each line becomes one search document, so no further splitting happens.
- Map `content` to the vectorized field and `path` to a searchable field. Map `fields` to filterable fields, or flatten them into top-level index fields.
- For raw Markdown with no preprocessing, `parsingMode: markdown` (oneToMany) splits on headers, which is the next-best option.
- Turn on hybrid search (keyword + vector) plus the semantic ranker. Two-stage "pick section, then chunk" routing hurt recall in the ablation unless a reranker was added.

**Any other RAG stack:** use `*.chunks.jsonl` as documents, one per line. Start around 512 tokens with ~25% overlap if the stack re-chunks, and keep `--max-tokens` at or under that overlap.

## Don'ts

- Don't upload nested JSON raw to a fixed-window chunker.
- Don't add placeholder or invented breadcrumbs. They test no better than nothing.
- Don't strip the short acronym form. Exact-match search needs it.
- Don't push long records over budget. Split them at paragraphs; the script labels the pieces `part N of M`.

## Preprocessor

The preprocessor is bundled as `scripts/chunk_prep.py` (relative to this skill's base directory). It needs only the Python standard library:

```
python3 <skill-dir>/scripts/chunk_prep.py FILES --glossary acronyms.json --max-tokens 400
```

It writes `<name>.chunks.md` (one `## breadcrumb` section per chunk, for file-search uploads) and `<name>.chunks.jsonl` (one JSON object per chunk, with `path`, `content` and filterable `fields`) next to each input. Token counts are estimated at about 4 characters per token, so leave some headroom. If the project should keep its own copy, copy the script into it rather than retyping it.
