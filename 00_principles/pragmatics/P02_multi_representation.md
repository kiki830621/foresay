---
id: "P02"
title: "Multi-Representation"
type: "principle"
date_created: "2025-04-08"
date_modified: "2026-08-01"
author: "Claude"
status: "active"
related_to:
  - "MP01": "Language as Index Meta-Principle"
---

# P02: MULTI-REPRESENTATION

## Core Principle

Every computational entity exists simultaneously in **multiple
representations**, and clear communication requires naming which one is
meant. "The CLV function" may denote a concept, a file, a code symbol, a
runtime object, or a button — five different referents sharing one phrase.
Ambiguity *between representations* is a primary source of misunderstanding,
distinct from ambiguity between senses.

## The representation taxonomy (compressed)

| Group | Representations (examples) |
|-------|---------------------------|
| **Conceptual** | the idea ("calculating average"), the mathematical definition (∑x/n), the business meaning |
| **Code** | file name (`fn_calculate_mean.R`), symbol (`calculate_mean`), source text, signature |
| **Language-specific** | the rendered pipeline / SQL / host-language translation of the same operation |
| **Runtime** | the in-memory object, the call-stack frame, the return value |
| **User-facing** | the UI label, the doc sentence, the error-message name, the log line |

## The discipline

1. **Name the representation** when referring to an entity in docs,
   confirmations, or errors:
   - ✅ "The `calculate_mean` function (defined in `fn_calculate_mean.R`)…"
   - ❌ "The mean function calculates averages."
2. **Document transitions** when an entity crosses representations — a
   rendered pipeline, its host translation, and its result are the *same
   request* in three representations, and the chain should be traceable.
3. **Debug along the chain** — a failure lives at one representation
   (malformed rendering? wrong translation? wrong implementation? wrong
   display?), and locating which one is half the diagnosis.

## Where this sits in Foresay

This is the **representation axis of argument ambiguity** (`docs/concept.md`
§4.3). "Sales" meaning revenue-vs-quantity is *sense* ambiguity; "the CLV
function" meaning file-vs-symbol-vs-concept is *representation* ambiguity.
Both are argument-side unclarity, both resolve through the same
disambiguation shape — this principle supplies the taxonomy of what the
options in that menu can be when the ambiguity is representational.

## Provenance

Originated as `NSQL-MRP` (authored 2025-04-08) in the principle catalog of an earlier
private project, and resurrected into this catalog 2026-08-01 (per #16 Phase 2 triage),
compressed from its five full tables to the summary above. The original's frontmatter
implemented that catalog's `MP24` (Natural SQL Language) and related to its `MP01` / `R19`
— external lineage recorded here, not carried as machine-followable links (per catalog
README, those must resolve inside this catalog).
