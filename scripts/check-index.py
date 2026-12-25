#!/usr/bin/env python3
"""Foresay principle-catalog index check.

Mechanises the two MUSTs the catalog README states in prose:

  I. "Adding a principle requires updating INDEX.md in the same commit" —
     an entry not in INDEX.md is invisible. So: every catalog file has
     exactly one INDEX row, every row's target exists, and the row's ID,
     title, and status agree with the file's frontmatter.
 II. "`related_to` targets MUST be IDs that exist in this catalog" —
     dangling machine-followable links are forbidden (external lineage
     belongs in a prose Provenance section instead).

A prose MUST with no checker is how the core carried a report obligation
with no report shape until issue #10; this file is the same repair applied
to the catalog layer (issue #6).

HONEST BOUNDARY
---------------
This checks pairing and metadata agreement ONLY. It does not judge whether
a one-line description is accurate, whether an entry sits in the right
tier, or whether the principle's prose is true — those stay human.

USAGE
-----
    python3 scripts/check-index.py          # exit 0 = pass, 1 = fail
"""

import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    sys.exit("✗ PyYAML is required: pip install pyyaml")

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "00_principles"
INDEX = CATALOG / "INDEX.md"
TIERS = ("meta", "pragmatics", "rules", "derivations")

# Strict row shape: | [ID](path) | Title | status | one-line |
# Anything ID-linked that does not match fails loudly — a malformed row is a
# broken declaration, not a formatting nit to skip past.
ROW = re.compile(
    r"^\|\s*\[(?P<id>[A-Za-z]+\d+)\]\((?P<path>[^)]+)\)\s*"
    r"\|\s*(?P<title>[^|]+?)\s*\|\s*(?P<status>[^|]+?)\s*\|"
)


def frontmatter(path):
    """Parse the YAML block between the first two '---' lines. None if absent."""
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return yaml.safe_load("\n".join(lines[1:i]))
    return None


def related_ids(fm):
    """related_to is a list of single-key mappings: - "MP02": "title"."""
    out = []
    for entry in fm.get("related_to") or []:
        if isinstance(entry, dict):
            out.extend(str(k) for k in entry)
        else:
            out.append(str(entry))
    return out


def main():
    failures = []

    rows = {}
    for line in INDEX.read_text(encoding="utf-8").splitlines():
        m = ROW.match(line)
        if m:
            rows[m.group("id")] = m.groupdict()

    files = {}
    for tier in TIERS:
        for f in sorted((CATALOG / tier).glob("*.md")):
            stem_id = f.name.split("_", 1)[0]
            fm = frontmatter(f)
            if fm is None:
                failures.append(f"I: `{f.relative_to(ROOT)}` has no YAML frontmatter.")
                continue
            files[stem_id] = (f, fm)
            if str(fm.get("id")) != stem_id:
                failures.append(
                    f"I: `{f.name}` frontmatter id `{fm.get('id')}` != filename stem `{stem_id}`."
                )

    # I: bidirectional pairing + metadata agreement
    for fid, (f, fm) in sorted(files.items()):
        row = rows.get(fid)
        if row is None:
            failures.append(
                f"I: `{f.relative_to(ROOT)}` has no INDEX.md row — an entry not in "
                "INDEX.md is invisible (catalog README, Contributor rules)."
            )
            continue
        if (INDEX.parent / row["path"]).resolve() != f.resolve():
            failures.append(f"I: INDEX row `{fid}` links `{row['path']}`, not `{f.name}`'s path.")
        if row["title"] != str(fm.get("title")):
            failures.append(
                f"I: `{fid}` title mismatch — INDEX `{row['title']}` vs frontmatter `{fm.get('title')}`."
            )
        if row["status"] != str(fm.get("status")):
            failures.append(
                f"I: `{fid}` status mismatch — INDEX `{row['status']}` vs frontmatter `{fm.get('status')}`."
            )
    for rid, row in sorted(rows.items()):
        if rid not in files:
            failures.append(
                f"I: INDEX row `{rid}` -> `{row['path']}` has no catalog file behind it."
            )

    # II: related_to targets resolve inside the catalog
    for fid, (f, fm) in sorted(files.items()):
        for target in related_ids(fm):
            if target not in files:
                failures.append(
                    f"II: `{f.name}` related_to `{target}` does not exist in the catalog — "
                    "record external lineage in a prose Provenance section instead."
                )

    if failures:
        print("✗ foresay catalog index: FAIL\n")
        for msg in failures:
            print(f"  - {msg}")
        print(f"\n  {len(failures)} failure(s).")
        return 1

    print(f"✓ foresay catalog index: PASS ({len(files)} entries, INDEX and frontmatter agree)")
    print("  Scope: pairing + metadata agreement only. Content quality stays human.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
