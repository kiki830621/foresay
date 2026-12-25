---
id: "MP02"
title: "Canonical Invocation Form"
type: "meta-principle"
date_created: "2026-05-22"
date_modified: "2026-07-31"
author: "Claude"
status: "active"
related_to:
  - "MP01": "Language as Index Meta-Principle"
---

# MP02: CANONICAL INVOCATION FORM

## Summary

Verb-as-index ([MP01](MP01_language_as_index.md)) is the axiom: language indexes
operations. This principle specifies the **concrete syntax** of that index at the
skill / command invocation layer — the canonical form a human types to invoke a verb:

```
/namespace-verb[-supp] [tag1] [tag2] ...
```

MP01 is the *why* (language indexes operations). This principle is the *how* (the exact
grammar of the index). Across four projects in this ecosystem — Spectra, the IDD plugin,
the `che-*` MCP servers, and Foresay itself — invocation naming independently converged on
this form. This principle formalizes the convergence so future skill/command design can
cite it rather than reverse-engineer it.

## The two layers

An invocation has a **name layer** (closed, identifier-like) and a **tag layer** (open,
argument-like):

| Layer | Structure | Linnaean analogue | Example |
|-------|-----------|-------------------|---------|
| **Name layer** | `namespace-verb[-supp]` — 1–3 closed identifier tokens joined by `-` | Genus–species(–subspecies); binomial / trinomial | `spectra-discuss`, `idd-plan`, `idd-all-chain` |
| **Tag layer** | space-separated open arguments | qualifiers (`var.`, `cf.`, `s.l.`) | `#42 --pr`, `--cwd /path`, `owner/repo#1` |

## Name layer rules

1. **Closed identifier tokens** — every token is lowercase ASCII with `[-_]`-safe
   characters only; no spaces, no slashes.
2. **Stable namespace prefix** — one token identifying the owning system
   (`spectra-`, `idd-`, `mcp-`, `che-`).
3. **Verb second** — the `verb` token is a verb (`discuss`, `apply`, `verify`, `close`),
   not a noun — per the [MP01](MP01_language_as_index.md) verb-as-index axiom.
4. **Optional `-supp`** — a third token that *modifies the verb's usage*, not a new verb
   (`all-chain` = the `all` verb in `chain` mode, **not** `all` plus a new verb `chain`).
5. **Maximum 3 tokens** — exceeding three is a design signal that the verb is sliced too
   finely; refactor, or split into a sub-skill.

## Tag layer rules

1. **Space-separated tokens** — `#42 --pr`, never `#42--pr`.
2. **Open vocabulary** — tags need no declared schema; issue refs (`#42`), flags
   (`--pr`), cross-repo refs (`owner/repo#1`), and named args (`--cwd /path`) coexist.
3. **Order-insensitive within a rule** — `/idd-plan #42 --pr` ≡ `/idd-plan --pr #42`,
   unless an individual skill defines its own ordering constraint.
4. **No nested invocation** — a tag may not itself be `/another-skill ...`; chaining is
   done by an explicit sub-skill call, not by embedding.

## Why Linnaean binomial nomenclature fits

| Property | Linnaean nomenclature | This canonical form |
|----------|----------------------|---------------------|
| Stable identification | binomial (*Genus species*) is the universal scientific name | `namespace-verb` is the universal skill identifier |
| Hierarchy | Kingdom → Phylum → … → Species | system → namespace → verb |
| Subspecies | trinomial (*Felis catus catus*) | `-supp` modifier (`idd-all-chain`) |
| Qualifier system | `cf.`, `var.`, `s.l.` | tags / flags / refs |
| Cross-reference stability | the binomial is stable even when family-level taxonomy is revised | the canonical form is stable even when a skill's internals change |

## Positive examples

```
/spectra-discuss
   namespace: spectra | verb: discuss | (no supp)
   tags: (none — bare invocation)

/spectra-apply <change-name>
   namespace: spectra | verb: apply | tag: <change-name>

/idd-plan #42
   namespace: idd | verb: plan | tag: #42

/idd-all-chain #1 #2 #3 --pr cluster-pr --cwd /path/to/repo
   namespace: idd | verb: all | supp: chain
   tags: #1 #2 #3 --pr cluster-pr --cwd /path/to/repo
```

A plugin-qualified form (`/issue-driven-dev:idd-all-chain ...`) prefixes the canonical
form with `<plugin>:` for platform-level addressing — see Open Question 2.

## Negative examples (violations)

```
❌ /idd_plan #42        — underscore instead of dash in name layer (rule 1)
❌ /idd_all-chain       — mixed _ and - (consistency)
❌ /IDD-Plan #42        — uppercase (rule 1)
❌ /implement-issue-42  — issue number embedded in the name layer (should be a tag)
❌ /diagnose-and-plan   — two verbs (rule 3; each verb is its own skill)
❌ /idd-plan-with-pr    — a flag baked into the name (--pr belongs in the tag layer)
❌ /idd-all-chain-fast  — an adjective in supp position (supp modifies verb *usage*, not mode)
```

## Open Questions (deferred)

> Per #3 — these four questions were surfaced during the spec's drafting and are
> **intentionally not decided** in this revision. Each carries a recommended direction;
> a future revision (or downstream discussion) resolves them.

1. **`--with-skill` flag layer** — are flags like `--with-skill perspective-writer`
   tags (open vocabulary) or reserved name-layer modifiers?
   *Recommended*: tag — this principle does not regulate flag semantics; individual
   skills define them.

2. **Plugin-qualified prefix** — is `/issue-driven-dev:idd-plan` a two-segment namespace
   (`issue-driven-dev:idd`) or a distinct addressing layer?
   *Recommended*: `<plugin>:<namespace>-<verb>` as a whole is the *fully-qualified*
   canonical form; the `<plugin>:` part is platform-level addressing, and the core
   grammar `namespace-verb[-supp]` is preserved unchanged.

3. **Verb part-of-speech enforcement** — must the verb token be an imperative verb?
   `discuss` / `apply` / `verify` are verbs; `status` / `info` / `list` are
   noun-ish imperatives.
   *Recommended*: verb MUST be a verb (`list` is an acceptable imperative; `info` is
   not — rename to `show` or `describe`).

4. **Cross-namespace citation syntax** — when a Foresay principle cites the IDD plugin's
   `idd-plan` skill, write `IDD:idd-plan` or `issue-driven-dev:idd-plan`?
   *Recommended*: cross-namespace citations use the plugin-qualified form.

## Related Principles

- **[MP01](MP01_language_as_index.md): Language as Index Meta-Principle** — the axiom
  this principle realizes. MP01 establishes that language indexes operations; this
  principle specifies the exact invocation-layer grammar of that index.

## Provenance

Authored 2026-05-22 as a native principle of this project (then named NSQL). The
canonical form was first observed as an emergent convention across the Spectra,
IDD-plugin, `che-*` MCP, and NSQL-era Foresay projects; the supporting design discussion
(Linnaean binomial mapping, name/tag two-layer split) took place 2026-05-21. Filed as #3
and transcribed into this catalog file as part of #2 (catalog skeleton landing).
