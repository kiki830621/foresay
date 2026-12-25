# Ambiguity: What a Grammar Can and Cannot Eliminate

The theory Foresay stands on. The question this document answers: *is there a
grammar that minimizes ambiguity?* The answer has a definite shape — ambiguity
comes in three layers, a grammar can eliminate exactly one of them, and for
the other two its real job is different: **not elimination, but localization**.

> Provenance: distilled from a design discussion on 2026-07-29, prompted by
> using the relational pipeline format as a *descriptive* notation (rendering
> a system's injection semantics as reviewable paths) and asking why the
> notation resisted misreading.

## 1. The three layers

| Layer | The ambiguity | Can a grammar eliminate it? | Foresay's answer |
|---|---|---|---|
| **Syntactic** | One string, two parse trees | **Yes — to zero.** A solved problem for designed languages | `grammar.ebnf` (pipeline chain, explicit order, parenthesized args) |
| **Semantic** | One tree, but what does a symbol *do*? | Not by grammar — **by grounding** | `semantics.md` — formal semantics by citation ([concept §4.4](concept.md)): a symbol means what the host executes |
| **Pragmatic / referential** | What does an argument *refer to*? ("high-value customers") | **No — in principle.** Reference depends on world, context, intent | The confirmation loop + D1–D5; what cannot be operationalized at all is marked as residue ([concept §4.6](concept.md)) |

Any language rich enough to talk about the open world inherits the world's
ambiguity in its referring terms. That is why the third row can never be
grammar-work: it is protocol-work.

## 2. Syntactic ambiguity is fully eliminable — a worked example

Grammar: `E ::= E '+' E | E '*' E | number`. The string `1 + 2 * 3`:

```
Reading A: (1 + 2) * 3 = 9          Reading B: 1 + (2 * 3) = 7

      *                                   +
     / \                                 / \
    +   3                               1   *
   / \                                     / \
  1   2                                   2   3
```

One string, two trees — ambiguous. But rewrite the grammar in precedence
layers:

```
E ::= E '+' T | T        (additive layer)
T ::= T '*' F | F        (multiplicative layer)
F ::= number
```

Same language, one tree per string, ambiguity zero. **This class of ambiguity
is a defect of the grammar, not of the language** — and nearly all ambiguity
in programming languages is of this class (the dangling `else` is the other
textbook case).

Two engineering facts complete the picture:

- **Deterministic context-free languages are never inherently ambiguous** —
  every DCFL has an unambiguous grammar (the LR(k) grammar derived from its
  deterministic pushdown automaton). Designed notations live inside DCFL
  (usually inside LL(1)), so zero syntactic ambiguity is *constructible*.
- **Whether an arbitrary CFG is ambiguous is undecidable** (by reduction from
  the Post Correspondence Problem). So do not write a grammar and then try to
  check it; **stay inside a decidable-by-construction class** — an LL/LR
  parser generator's conflict check is a machine-issued certificate of
  unambiguity.

## 3. The boundary theorem: inherent ambiguity

There exist context-free languages for which **every** grammar is ambiguous
(Parikh, 1961). Ambiguity is then a property of the *language*, not of any
particular grammar. The classic witness:

```
L = { aⁱ bʲ cᵏ  :  i = j  or  j = k }

aabbc   ∈ L   (because a = b : 2 = 2)
abbcc   ∈ L   (because b = c : 2 = 2)
aabbcc  ∈ L   (for BOTH reasons)
```

Why no grammar escapes: a CFG's only way to enforce "equal counts" is
**recursive pairing** — as in `S ::= aSb | ε` for `{aⁿbⁿ}`, where the pairing
is carried by the *shape* of the derivation. So any grammar for `L` contains
an a–b pairing module and a structurally different b–c pairing module. The
doubly-qualified strings `aⁿbⁿcⁿ` are derivable by both modules — two trees.
The only escape would be a single module verifying `i = j` **and** `j = k`
at once, but that amounts to recognizing `{aⁿbⁿcⁿ}`, which is not
context-free (stack intuition: push the a's, spend the stack pairing them
with the b's — nothing is left to pair with the c's). So the two-certificate
predicament holds for *every* grammar. The rigorous proof uses **Ogden's
lemma** (1968), a pumping lemma with marked positions, introduced for exactly
this purpose.

A remarkable alternative proof route (Flajolet, 1987): by the
Chomsky–Schützenberger theorem, an *unambiguous* CFG has an **algebraic**
generating function `f(z) = Σ ℓₙ zⁿ` (ℓₙ = number of length-n strings).
Show a language's counting sequence has a transcendental generating function,
and you have proved inherent ambiguity — analytically, with no combinatorial
pumping at all.

## 4. The repair is linguistic, not grammatical

The shape of inherent ambiguity is always the same: **a union whose branches
overlap — one string carrying two reasons for membership**. The repair is
therefore not a cleverer grammar but a change to the language: put the reason
on the string's surface.

```
L' = { aⁿ bⁿ cᵏ d }  ∪  { e aⁱ bʲ cʲ }
       (i=j strings end in d)   (j=k strings start with e)
```

The overlap is now empty; an unambiguous grammar exists trivially.

Natural language sits on the wrong side of this repair. It is saturated with
union-overlap — one sentence grammatical for several structural reasons:

> 咬死了獵人的狗
> — "bit-dead the hunter's dog": either *(bit dead) (the hunter's dog)* —
> the dog died — or *((bit dead the hunter)'s) dog* — the hunter died.

No grammar of Chinese (or English) removes this; only rewording the sentence
does — which is the `d`/`e` marker move performed by a speaker. **Natural
language ambiguity is inherent, not a fixable defect.** This is the
theorem-grade justification for a designed notation: the pipeline's explicit
order, parentheses, and closed-set verbs are precisely the marker move,
applied systematically — every string wears its structural reason on its
surface, so every string has exactly one reading.

## 5. The design principle: localize, don't eliminate

Putting the three layers together, the real design target for a
minimal-ambiguity notation is:

> **Zero ambiguity in the skeleton; all residual ambiguity corralled into
> typed, loop-addressable slots.**

**Which grammar carries this target** (scope added 2026-08-01, #13). "The
skeleton" means a **host extension grammar's confirmation-format statements**
— in the relational grammar, `ArrowStatement` / `TransformStatement` /
`OperationStatement`, each keyword-marked from its first tokens. Two things
that look like counterexamples are outside the claim, and each is outside for
a stated reason:

- **The core envelope** (`core/grammar.ebnf`) is abstract — its `Argument`
  placeholders are open, so it deliberately does not pin a unique parse and
  says so in its own header. Normativity is split (concept §4.5): the core is
  normative for the envelope's *structure*, the host grammar for the host's
  *operations* — and unambiguous parsing is a property of the concrete layer.
- **A host grammar's input alternatives** (relational's
  `NaturalLanguageStatement`) are the channel the human speaks into, not a
  rendered skeleton. Natural language is the ambiguity the protocol exists to
  process; only what the AI *renders back* carries the zero-ambiguity target.

The claim, so scoped, is a real obligation on every host extension — and one
this repo currently keeps by construction and review, not mechanically: no
parser toolchain checks the host grammar for conflicts. That gap is stated
rather than hidden; it becomes worth closing when a second host extension
exists.

A grammar cannot remove referential ambiguity, but it can confine it: the
operation chain (closed set, explicit order) is certain; the argument
positions (the open frontier, [concept §4.2](concept.md)) are the *only*
places ambiguity can occur. That is what makes disambiguation tractable —
the confirmation loop knows exactly where to aim, and D1–D5 inspect slots,
not sentences. §4.3's seam analysis is the fine structure of this principle:
the closed operation domain even converts vagueness into menu-shaped
ambiguity, while open-argument vagueness stays vague and is negotiated.

So "the grammar that minimizes ambiguity" is not a grammar. It is a stack:

| Layer | Instrument | Foresay component |
|---|---|---|
| Syntactic | eliminated by the grammar | `grammar.ebnf` + dictionary discipline |
| Semantic | grounded by citation | `semantics.md` per extension |
| Referential | converged by the loop | confirmation protocol, D1–D5 |
| Irreducible remainder | marked, never dropped | residue ([concept §4.6](concept.md)) |

Remove any layer and ambiguity leaks back in through it.

## References

- Parikh, R. (1961/1966). On context-free languages — inherent ambiguity of
  `{aⁱbʲcᵏ : i=j ∨ j=k}`.
- Ogden, W. (1968). A helpful result for proving inherent ambiguity.
- Cantor, D. G. (1962). On the ambiguity problem of Backus systems —
  undecidability of CFG ambiguity.
- Chomsky, N., & Schützenberger, M. P. (1963). The algebraic theory of
  context-free languages.
- Flajolet, P. (1987). Analytic models and ambiguity of context-free
  languages.
