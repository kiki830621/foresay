---
id: "R01"
title: "Reversibility Governs Argument Openness"
type: "rule"
date_created: "2026-08-06"
date_modified: "2026-08-06"
author: "Claude"
status: "active"
related_to:
  - "MP01": "Language as Index Meta-Principle"
  - "MP02": "Canonical Invocation Form"
---

# R01: REVERSIBILITY GOVERNS ARGUMENT OPENNESS

## The Rule

The function/argument model fixes one asymmetry: a host's **function** set is
closed, its **argument** frontier is open (`core/protocol.yaml` §
`function_argument_model`). This rule fixes a second, orthogonal one — *how far*
the argument frontier may reach depends on whether the operation can be undone.

- **Reversible operations (reads, queries, retrievals)** — the argument MUST
  carry the expressiveness. A host MUST NOT grow its function set to cover
  anticipated requests. If answering a new question requires a new function, the
  argument space was drawn too small.

- **Irreversible operations (writes, side-effecting operations)** — the argument
  MUST be closed by a declared schema. The set of shapes that can be committed is
  finite, stated, and checkable before the fact.

Openness is a liability on the write side and a requirement on the read side.
Same property, opposite sign, and reversibility is what sets the sign.

## Why it follows

Two things the core already says, taken together.

**1. The function set is closed per host.** A host that answers "this month's
summary" with `monthly_summary()`, then "last quarter's category share" with
`category_ratio()`, then "do I spend more at weekends" with `weekend_spend()`,
has a function set that grows with the questions someone thought to anticipate.
That set is closed at any single moment and unbounded over time — it satisfies
closedness in form while abandoning it in substance. The repair is not a longer
list. It is to move the expressiveness where the model already says openness
belongs: into the argument.

**2. Irreversibility — not scale — is what forces the confirm branch**
(`core/protocol.yaml`, `confirmation_format_shapes.operation.rule`). That is the
*runtime* response to irreversibility: gate it before it runs. This rule is the
*design-time* response: irreversibility also narrows what may be said at all. A
confirmation the human approves is worth little if the shape being approved was
never constrained in the first place.

## The failure mode it prevents

A capped read surface fails **silently**, and it fails silently *because* of
P1 (Read-Only for Humans): the human never writes Foresay, so the human never
sees the function set. They ask naturally, and the answer comes back "I can't do
that" — with no way to tell whether that is a design gap, a parse failure, or a
refusal.

This is strictly worse than the menu the protocol replaced. A menu at least
greys out the option it cannot offer; an absent function shows nothing at all.
Removing the human's *navigation cost* is the protocol's win. Removing the
human's *sight of the boundary* while leaving the boundary in place is not — it
converts a visible limit into an invisible one.

## Conformance question

> Does answering a new question of this kind require adding a function?

- Reversible side, answer yes → violation. The argument space is too small.
- Irreversible side, answer no → violation. The write shape is unconstrained.

## Worked example — the relational host

Reads take **one** function whose argument is an arbitrary pipeline. One suffices
because relational algebra is closed under composition: any further question is
another expression, never another verb. This is the concrete form of the claim in
`core/protocol.yaml` § `meta` — Foresay reaches what SQL reaches without the human
writing SQL. It reaches it by keeping the *reach* in the argument.

Writes take named operations with declared schemas (`extensions/relational/`
`INSERT` / `UPDATE` / `DELETE` and their parameters), each gated per
`confirmation_format_shapes.operation`.

In MP02's terms: the name layer stays closed on both sides; the tag layer is open
for reads and schema-bounded for writes.

## Honest boundary

**This rule presumes the host's reads compose.** Where they do not, it does not
apply. A document-structure host whose operations are `insert_footnote`,
`set_table_style`, `merge_cells` has no algebra to factor them into — they share
no composition law, and its function set legitimately grows with capability. The
discriminator is whether the host's read operations *form an algebra*, not
whether the author would prefer fewer functions. A host without one is not in
violation; it is a different kind of host.

**The rule constrains shape, not count.** Three read functions that still cannot
express a reasonable question have not satisfied it, and a host does not comply
by merging unrelated operations into one overloaded verb — that only moves the
enumeration into a `mode` parameter, where it is harder to see.

**Reversibility is a property of the host, not of the wording.** "Reversible"
here means the host can restore the prior state, not that the operation sounds
harmless. An append-only log makes *every* write irreversible in place, including
ones that read like corrections; hosts of that kind sit entirely on the closed
side of this rule.

## Provenance

Derived 2026-08-06 from a design discussion about an append-only ledger whose
write path is irreversible by construction, which is what made the two sides of
the asymmetry separable enough to state. The rule is host-agnostic; the ledger
is only where it became visible.

Named to avoid collision with core principle P1, "Read-Only for Humans", which
uses *read* in an unrelated sense (the human reads the confirmation). This rule's
axis is the operation's effect on the store, not the direction of the dialogue.
