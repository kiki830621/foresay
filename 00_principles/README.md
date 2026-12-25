# Foresay Principle Catalog

A referenceable index layer for Foresay's principles, pragmatics, and rules.

## Why this catalog exists

Foresay's principle-like artifacts were historically scattered across `docs/` (narrative
whitepaper), `core/` (formal grammar / semantics), and an archive of early principles
and rules with no lifecycle metadata. Downstream callers — for example the IDD plugin,
which cites several Foresay concepts — could only reference unstable prose fragments; a
single doc rewrite caused link rot.

`00_principles/` is a **first-class catalog layer**. It does not replace `docs/` (the
readable whitepaper) or `core/` (the formal grammar). It sits alongside them as the
*citable* layer: every principle has a stable ID, lifecycle metadata, and a fixed
filepath, so downstream code can cite `Foresay MP01` and trust the anchor.

## Navigation

- **[INDEX.md](INDEX.md)** — flat list of every catalog entry with a one-line description.
  Start here to find a principle by ID or topic.
- This README — catalog conventions: the tier taxonomy, naming rules, and frontmatter
  schema. Read this before adding a new principle.

## Four-tier taxonomy

Catalog entries are organized into four tiers, each in its own subdirectory:

| Tier | Directory | What belongs here | Discriminator |
|------|-----------|-------------------|---------------|
| **MP** — meta-principle | `meta/` | Foundational axioms. Rarely change; almost never overridden. | "Is this a *why-it-works* statement other principles derive from?" |
| **P** — principle | `pragmatics/` | Language-usage conventions derived from a meta-principle. | "Is this a *how-Foresay-expresses-X* convention?" |
| **R** — rule | `rules/` | Concrete, enforceable implementation rules derived from a principle. | "Is this a *MUST/SHOULD do exactly X* rule?" |
| **D** — derivation | `derivations/` | Specific consequences derived from an MP/P/R. Optional tier. | "Is this a *specific outcome that follows from* an existing entry?" |

**If in doubt → `pragmatics/`.** It is the most forgiving tier; an entry can be promoted
to `meta/` or demoted to `rules/` later. Mis-filing into `meta/` is the costlier mistake
because meta-principle IDs become cross-repository citation anchors.

## Naming convention

Foresay adopts the `MP / P / R / D` tier taxonomy. The catalog uses **its own sequential
numbering, independent of any external catalog**:

- IDs are `MP<NN>` / `P<NN>` / `R<NN>` / `D<NN>` — a zero-padded sequence number —
  followed by a topic slug in the filename: `MP01_language_as_index.md`.
- Numbering starts at `01` per tier and increments as principles are added.
- A **resurrected** principle (imported from another ecosystem) is assigned the next
  free Foresay number like any other entry. Its original external ID is recorded in a prose
  `## Provenance` section, **not** carried into the Foresay ID. Example: `MP01` was
  MP068 in the catalog it came from — the Foresay catalog renumbers it, and the Provenance
  section records the old ID.

A file's ID (frontmatter `id`) MUST match its filename stem (the `MP01` part — without
the topic slug).

## Frontmatter schema

Every catalog file begins with YAML frontmatter. Required keys:

```yaml
---
id: "MP01"                           # matches filename stem
title: "Language as Index Meta-Principle"
type: "meta-principle"               # meta-principle | principle | rule | derivation
date_created: "2025-04-16"
date_modified: "2026-05-22"
author: "Claude"
status: "active"                     # active | deprecated | superseded-by:<id>
related_to:                          # machine-followable links — every target MUST exist in this catalog
  - "<id>": "<short title>"
---
```

`related_to` targets MUST be IDs that exist in this catalog. Do not leave dangling
cross-repository IDs in frontmatter — record external lineage in a prose `## Provenance`
section instead.

## Contributor rules

- **Adding a principle**: create the file in the correct tier subdirectory, write valid
  frontmatter, and **update [INDEX.md](INDEX.md) in the same commit**. INDEX.md is
  hand-maintained; an entry that is not in INDEX.md is invisible.
- **Deprecating a principle**: set frontmatter `status: deprecated` (or
  `superseded-by:<id>`); do not delete the file — the ID must remain resolvable for
  historical citations.
- **Cross-tier `related_to`**: link liberally, but only to IDs that exist.

## Scope notes

- Phase 1 (#2) built the skeleton + the first two meta-principles. **Phase 2** (#16,
  executed 2026-08-01) triaged 17 legacy specification files **per file**. Outcome:
  2 resurrected (P01, P02), 4 merged (P03 absorbs two files; the reference notation moved
  into the relational dictionary; the dictionary rule's surviving sentence into
  `extensions/README.md`), 11 deprecated. The legacy files predate the current protocol
  and are not part of this repository.
- The `derivations/` directory currently holds only a `.gitkeep` placeholder.
