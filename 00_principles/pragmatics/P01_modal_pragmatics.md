---
id: "P01"
title: "Modal Pragmatics"
type: "principle"
date_created: "2026-08-01"
date_modified: "2026-08-01"
author: "Claude"
status: "active"
related_to:
  - "MP01": "Language as Index Meta-Principle"
---

# P01: MODAL PRAGMATICS

## Core Principle

Modal words carry **pragmatic force**: they encode both the strength of a
directive and its enforcement behavior. Their meaning must be consistent
everywhere the protocol speaks — in the spec's own normative language
(`protocol.yaml`'s MUSTs, the rules in every shape), and in what a host
renders back to a human (a confirmation that says an operation *cannot* be
undone is making a different claim than one that says it *may* be slow).

A modal word is itself an index ([MP01](../meta/MP01_language_as_index.md)):
a closed vocabulary term that maps to a defined enforcement behavior. Using
SHOULD where MUST is meant does not soften the sentence — it changes which
behavior the reader is entitled to rely on.

## The modal hierarchy

### Deontic (obligation / permission)

| Modal | Pragmatic force | Enforcement behavior |
|-------|----------------|----------------------|
| **MUST** | Absolute requirement | Violation is failure — the operation (or the conformance check) blocks |
| **SHOULD** | Strong recommendation | Violation is a warning — proceed, but the deviation is visible |
| **MAY** | Discretionary option | No enforcement — recorded, not judged |
| **CAN** | Capability statement | Informational only — describes what is possible, prescribes nothing |

### Epistemic (knowledge / belief)

| Modal | Pragmatic force | Behavior on contradiction |
|-------|----------------|---------------------------|
| **KNOW** | Certainty claim | Contradiction is an error — the claim was load-bearing |
| **BELIEVE** | Confidence, not certainty | Contradiction is logged, not fatal |
| **POSSIBLY** | One alternative among several | No error — probability shifts |
| **NECESSARILY** | Logical entailment from premises | Inconsistency is an error in the premises or the inference |

## Composition rules

1. **Highest modal wins** — when conflicting modals govern the same thing,
   the stronger one controls (a MUST is not averaged against a SHOULD).
2. **Same modal conjoins** — two MUSTs on one operation are both binding (AND).
3. **Required before optional** — MUST/SHOULD constraints are evaluated
   before MAY/CAN statements are even consulted.

## Where this bites in Foresay

- `residue.rule`'s "the rendering MUST append" is a blocking obligation —
  `check-conformance.py` treats its structural preconditions as failures,
  not warnings.
- A confirmation's "[Warning: this action cannot be undone.]" is epistemic
  KNOW — if it turns out to be reversible, the confirmation *lied*, which is
  worse than having gated a reversible action.
- Spec prose that means "we recommend" must say SHOULD. Writing MUST and
  enforcing nothing manufactures exactly the kind of unbacked obligation
  that #10 existed to remove.

## Provenance

Distilled 2026-08-01 (per #16 Phase 2 triage) from
a legacy specification file, `modal_pragmatics_principle.md` (undated, circa 2025-04,
authored when the project was named NSQL). The original's NSQL-statement
implementation examples (`TABLE … MUST HAVE COLUMN …`) presumed a
human-written input language — a premise inverted by core P1 (Read-Only for
Humans) — and are deliberately not carried forward; its modal hierarchy and
composition rules are carried in compressed form. The original also defined
MORALLY SHOULD (ethical recommendation); dropped here as out of the
protocol's scope, recorded for lineage.
