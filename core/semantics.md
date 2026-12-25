# Foresay Core — Formal Semantics by Citation

> The model behind `docs/concept.md` §4.4. Version: see `../VERSION`.

## The principle

Foresay's **function** core is closed and formally specifiable (`concept.md`
§4.2). But Foresay does **not** invent a semantics. Every operation it renders
acts on a host system that *already has* a precise semantics — relational
algebra for a relational store, POSIX for a filesystem, a defined operation
set for a mail client.

Foresay's semantics is therefore a **thin citation**: a mapping from each Foresay
construct to an operation in the host's own, pre-existing semantics.

```
Foresay construct        ⟼   host operation  (already formally defined elsewhere)
```

Foresay does not define meaning; it *cites* it. This keeps "a formal semantics
for Foresay" a bounded mapping exercise, not an open research effort.

## Naming this principle: verb-as-index

**verb-as-index**: a Foresay `function` does not invent semantics — it **indexes**
into the host's existing operation table. The verb is the index key; the host
operation is the value. The thin citation above is this principle's mechanism;
the closed operation set (`concept.md` §4.2) is its enabling condition — a verb
can only be an index if the space it indexes into is finite and enumerable.
Downstream, it is why a vague verb resolves to a *discrete pick* from a menu
rather than a free interpretation (`concept.md` §4.3).

The principle catalog frames this discipline as inherited from SQL —
`SELECT` / `UPDATE` / `DELETE` index relational-algebra operations the same
way — a design lineage the authors claim, not a recovered fact. The full
statement, with provenance, is catalogued as
[`Foresay MP01`](../00_principles/meta/MP01_language_as_index.md)
(§ SQL Inheritance); its invocation-layer syntax is
[`Foresay MP02`](../00_principles/meta/MP02_canonical_invocation_form.md).

## What an extension must supply

Each extension provides a `semantics.md` that, for every operation in its
`grammar.ebnf`, names:

1. **the host operation** it denotes;
2. **the host's specification** of that operation — a citation (a standard,
   an algebra, a man page), not a fresh definition;
3. any **pre/post-conditions** the confirmation must make visible (e.g. an
   affected-row count, a reversibility flag).

The canonical instance: `../extensions/relational/semantics.md`.

## Why this is sound

- The function set is closed per host (§4.2) → the citation table is finite.
- The host's semantics already exists and is authoritative → Foresay inherits
  rigor without re-deriving it.
- A new host operation is added by *extending the citation table* in a new
  version — versioned formal extension (§4.5), not organic drift.

## What this document does NOT cover

This model covers the **function** side only. Argument resolution — binding a
human concept ("high-value") to a concrete host value — has no closed
semantics; it is resolved by the confirmation loop (`core/protocol.yaml`).

What cannot be operationalized at all — the *purpose* or horizon of a request
— is marked as **residue**, never silently dropped. See the top-level `residue`
node in `core/protocol.yaml` (§4.6). It is a rule about shapes rather than a
shape, which is why it sits beside the shape collections rather than in one.
