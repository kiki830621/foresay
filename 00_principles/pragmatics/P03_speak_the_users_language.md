---
id: "P03"
title: "Speak the User's Language"
type: "principle"
date_created: "2026-08-01"
date_modified: "2026-08-01"
author: "Claude"
status: "active"
related_to:
  - "P02": "Multi-Representation"
---

# P03: SPEAK THE USER'S LANGUAGE

## Core Principle

Everything the protocol says **to** a human — disambiguation questions,
option menus, feedback, error messages — uses the human's vocabulary, not
the implementation's. The confirmation loop only works if the person
choosing can read the menu: an option phrased in schema-and-predicate
language has not surfaced a choice, it has relocated the ambiguity into the
question itself.

This is a per-audience instance of [P02](P02_multi_representation.md): every
entity has a user-facing representation, and dialogue with the user is
conducted in that one. (The *rendered confirmation* itself is the deliberate
exception — its precision is the point, and `docs/ambiguity.md` §5 governs
its skeleton. This principle governs the prose *around* it.)

## Vocabulary discipline (illustrative pairs)

| Say | Not | 
|-----|-----|
| dataset | schema, table entity |
| Excel file | .xlsx artifact |
| last month | previous-30-day temporal window |
| total sales | sum of transaction amounts |
| filter to US customers | WHERE-clause predicate on geography |

## In disambiguation questions

- ✅ "Do you want this year's or last year's data?"
- ✅ "Found 3 datasets with customer information. Which one?"
- ❌ "Specify the temporal parameter range for your query."
- ❌ "Which schema contains the customer entity?"

## In feedback and errors

- ✅ "Your sales report has been saved to the reports directory."
- ✅ "The dates don't make sense — the end date is before the start date."
- ❌ "Output persisted to filesystem with XLSX encoding."
- ❌ "Filter condition applied: transaction_amount > 100."

## Context adapts the register, not the principle

Disambiguation and errors always take everyday language. Explanation to a
technical user may take technical terms — the principle is *match the
audience*, and the disambiguation moment's audience is always "a person
being asked to choose", whatever their role. When in doubt, plain.

## Provenance

Distilled and merged 2026-08-01 (per #16 Phase 2 triage) from two legacy
files authored circa 2025-04 under the project's former name (NSQL):
`natural_language_rule.md` (the vocabulary tables and
DO/DON'T pairs, compressed) and `language_usage_principle.md`
(the context/role-adaptation framework, compressed to one paragraph; its
embedded multi-representation half was already resurrected separately as
[P02](P02_multi_representation.md)). The originals' role-detection
machinery (inferring user type from language patterns) is not carried —
it is host implementation guidance, not protocol.
