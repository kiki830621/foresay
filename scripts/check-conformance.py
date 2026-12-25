#!/usr/bin/env python3
"""Foresay core conformance check.

Asserts the structural invariant that issue #10 exposed: every terminal of
`workflow.branch` must NAME the shape it renders, and every named shape must
actually exist — in `core/protocol.yaml` and in `core/grammar.ebnf`.

WHY THIS EXISTS
---------------
v4.1.0 re-modeled the workflow as a dryrun + traceability gate. That introduced
a terminal (`clear_and_reversible`) whose product is NOT a confirmation, while
the only shape collection was name-scoped to confirmations and `workflow` never
named any collection at all. The gap was therefore structurally invisible: the
spec carried a normative MUST ("the run branch MUST end in a report") with no
artifact behind it, and nothing could notice. See issue #10.

The fix is not "add the missing node" — it is "make the linkage explicit so the
next omission is loud". That linkage is `workflow.renders`, and this script is
what makes it load-bearing.

HONEST BOUNDARY
---------------
C0-C4 check `core/protocol.yaml` and `core/grammar.ebnf` ONLY. C5 (version
coherence) additionally reads `VERSION` and the extension spec files listed
in VERSION_CARRIERS — it checks their version declarations and nothing else
about them.

The consistency of `docs/*.md` and `extensions/*` is NOT mechanised here. Those
are prose and per-host renderings; their only enforcement is a human reading
them during review. Do not read a green run as "the docs agree" — it does not
say that. A file that claims protection it has not mechanised is the shape of
the next bug.

The REVERSE direction is C4, added by issue #11. C1-C3 run workflow -> shape;
C4 runs shape -> workflow, so a shape that no terminal renders can no longer
sit in a collection unnoticed. What it does NOT check is whether a collection
holds the right *kind* of thing beyond that — a node with a `shape:` template
that is rendered satisfies C2 and C4 whatever its content says.

USAGE
-----
    python3 scripts/check-conformance.py          # exit 0 = pass, 1 = fail
"""

import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - environment problem, not a spec problem
    sys.exit("✗ PyYAML is required: pip install pyyaml")

ROOT = Path(__file__).resolve().parent.parent
PROTOCOL = ROOT / "core" / "protocol.yaml"
GRAMMAR = ROOT / "core" / "grammar.ebnf"

# C3's mapping is DELIBERATELY explicit data, not string inference.
# Adding a shape means adding a row here AND a production in grammar.ebnf.
# Forgetting either one turns this check red — which is the entire point.
# C4 scans every top-level key ending in this suffix. The suffix is
# load-bearing, not cosmetic: naming a collection `*_format_shapes` declares
# "everything in here is a shape, and every shape in here is rendered by some
# workflow terminal". Using the suffix rather than a hardcoded list means a
# collection added later is covered the day it appears.
SHAPE_COLLECTION_SUFFIX = "_format_shapes"

# C5: every file that declares a version must agree with VERSION. A per-file
# header maintained by remembering drifts every time VERSION moves and the
# editor isn't in that file — it happened six times in two issues (#15) before
# this list existed. The list is deliberately EXPLICIT, not a directory scan:
# a file may carry a historical version claim that must stay stale. Adding a
# new spec file with a version header means adding a row here.
# Each row: (path, header regex with one capture group, check meta.version?).
VERSION_CARRIERS = [
    ("core/protocol.yaml", r"^# Version:\s*(\S+)", True),
    ("core/grammar.ebnf", r"^\s*\*\s*Version:\s*(\S+)", False),
    ("extensions/relational/protocol.yaml", r"^# Version:\s*(\S+)", True),
    ("extensions/relational/grammar.ebnf", r"^\s*\*\s*Version:\s*(\S+)", False),
    ("extensions/relational/dictionary.yaml", r"^# Version:\s*(\S+)", False),
]

GRAMMAR_PRODUCTIONS = {
    "confirmation_format_shapes.read": "ReadConfirmation",
    "confirmation_format_shapes.operation": "OperationConfirmation",
    "confirmation_format_shapes.disambiguation": "Disambiguation",
    "report_format_shapes.operation": "OperationReport",
}


def resolve(doc, dotted):
    """Resolve a dotted path against a loaded YAML doc. Returns None if absent."""
    node = doc
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    return node


def as_paths(value):
    """A renders entry is one dotted path or a list of them."""
    if isinstance(value, str):
        return [value]
    if isinstance(value, list) and all(isinstance(v, str) for v in value):
        return list(value)
    return None


def main():
    failures = []

    doc = yaml.safe_load(PROTOCOL.read_text(encoding="utf-8"))
    grammar_text = GRAMMAR.read_text(encoding="utf-8")

    workflow = doc.get("workflow") or {}
    branch = workflow.get("branch") or {}
    renders = workflow.get("renders")

    # ---- C0: floor. Without this, `branch: {}` + `renders: {}` satisfies C1
    # vacuously and C2/C3 iterate nothing — a protocol that deleted its whole
    # workflow would pass. An empty check is not a passing check.
    if not branch:
        failures.append(
            "C0: `workflow.branch` is empty or missing. There is nothing to "
            "check, which is a failure, not a pass."
        )

    # ---- C1: branch and renders agree, both directions -------------------
    if renders is None:
        detail = (
            f"\n     branch terminals with no renders entry: {sorted(branch)}"
            if branch
            else ""
        )
        failures.append(
            "C1: `workflow.renders` is missing entirely. The workflow names no "
            "shape collection, so a terminal can require an artifact that does "
            "not exist and nothing notices. That is issue #10." + detail
        )
        renders = {}
    else:
        missing = sorted(set(branch) - set(renders))
        extra = sorted(set(renders) - set(branch))
        if missing:
            failures.append(
                f"C1: branch terminals with no `renders` entry: {missing}"
            )
        if extra:
            failures.append(
                f"C1: `renders` entries with no matching branch terminal: {extra}"
            )

    # ---- C2: every named shape exists and carries a template -------------
    referenced = []
    for key in sorted(renders):
        paths = as_paths(renders[key])
        if paths is None:
            failures.append(
                f"C2: `workflow.renders.{key}` must be a dotted path string or "
                "a list of them."
            )
            continue
        if not paths:
            failures.append(
                f"C2: `workflow.renders.{key}` is empty — every terminal renders "
                "at least one shape."
            )
        for path in paths:
            referenced.append(path)
            node = resolve(doc, path)
            if node is None:
                failures.append(
                    f"C2: `workflow.renders.{key}` names `{path}`, which does "
                    "not exist in protocol.yaml."
                )
                continue
            shape = node.get("shape") if isinstance(node, dict) else None
            if not isinstance(shape, str) or not shape.strip():
                failures.append(
                    f"C2: `{path}` has no non-empty `shape:` template "
                    f"(named by `workflow.renders.{key}`)."
                )

    # ---- C3: every named shape has a grammar production ------------------
    for path in sorted(set(referenced)):
        production = GRAMMAR_PRODUCTIONS.get(path)
        if production is None:
            failures.append(
                f"C3: `{path}` has no entry in GRAMMAR_PRODUCTIONS. Add the "
                "mapping here and the production in core/grammar.ebnf — a shape "
                "the grammar cannot express is only half-specified."
            )
            continue
        # `\s*` not `\s+`: this file pads `::=` into a column, but an unpadded
        # `Name::=` is still a definition. Anchoring at ^ plus the escaped name
        # keeps a longer name (OperationReportExtra) from matching a shorter one.
        if not re.search(rf"^{re.escape(production)}\s*::=", grammar_text, re.M):
            failures.append(
                f"C3: `{path}` maps to production `{production}`, which is not "
                "defined in core/grammar.ebnf."
            )

    # ---- C4: every shape in a shapes collection is rendered by some terminal.
    # The reverse of C1-C3. Without it, an entry can sit in a collection named
    # for shapes while being neither a shape nor rendered by anything, and
    # nothing notices — which is what `residue` did until #11.
    rendered = set(referenced)
    for coll_name in sorted(doc):
        if not coll_name.endswith(SHAPE_COLLECTION_SUFFIX):
            continue
        coll = doc[coll_name]
        if not isinstance(coll, dict):
            failures.append(
                f"C4: `{coll_name}` ends in `{SHAPE_COLLECTION_SUFFIX}` but is "
                "not a mapping of shapes."
            )
            continue
        for entry in sorted(coll):
            path = f"{coll_name}.{entry}"
            if path not in rendered:
                failures.append(
                    f"C4: `{path}` sits in a `*{SHAPE_COLLECTION_SUFFIX}` "
                    "collection, but no workflow terminal renders it. Either a "
                    "terminal must name it in `workflow.renders`, or it is not a "
                    "shape and does not belong in a collection named for shapes."
                )

    # ---- C5: version coherence. VERSION is the single source of truth; ----
    # every header and meta.version must equal it.
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    for rel, pattern, check_meta in VERSION_CARRIERS:
        path = ROOT / rel
        if not path.exists():
            failures.append(f"C5: `{rel}` is listed in VERSION_CARRIERS but does not exist.")
            continue
        text = path.read_text(encoding="utf-8")
        m = re.search(pattern, text, re.M)
        if m is None:
            failures.append(f"C5: `{rel}` has no version header matching its pattern.")
        elif m.group(1) != version:
            failures.append(
                f"C5: `{rel}` header says {m.group(1)}, VERSION says {version}."
            )
        if check_meta:
            meta_v = str((yaml.safe_load(text).get("meta") or {}).get("version"))
            if meta_v != version:
                failures.append(
                    f"C5: `{rel}` meta.version says {meta_v}, VERSION says {version}."
                )

    if failures:
        print("✗ foresay conformance: FAIL\n")
        for f in failures:
            print(f"  - {f}")
        print(
            f"\n  {len(failures)} failure(s). Scope: core/ linkage (C0-C4) + "
            "version coherence across spec files (C5); docs/ prose is not mechanised."
        )
        return 1

    print(
        f"✓ foresay conformance: PASS "
        f"({len(branch)} workflow terminals, {len(set(referenced))} shapes linked, "
        f"{len(VERSION_CARRIERS)} version carriers at {version})"
    )
    print(
        "  Scope: core/ linkage (C0-C4) + version coherence (C5). "
        "docs/ prose consistency is NOT checked here."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
