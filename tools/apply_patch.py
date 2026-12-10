#!/usr/bin/env python3
"""Apply a review patch: replacement entry lines pasted from a chat reply, or written to a file.

Usage: apply_patch.py PATCH.txt [--dry-run]

A patch is plain text. Every line that starts with "{" is a complete entry; it replaces the entry with the same
headword wherever it is in batches/, or, if no batch has that headword, is appended to the batch named by the most
recent "=== batches/NNNNN.jsonl" line. "DELETE headword" removes an entry. Every other line (notes, prose) is ignored.
Entries that fail the schema are reported and not applied; the rest are.
"""
import json, pathlib, re, sys
import jsonschema

ROOT = pathlib.Path(__file__).resolve().parent.parent
V = jsonschema.Draft202012Validator(json.loads((ROOT / "schema/entry.schema.json").read_text()))
dry = "--dry-run" in sys.argv

files = {p: p.read_text(encoding="utf8").splitlines() for p in sorted((ROOT / "batches").glob("*.jsonl"))}
where = {}
for p, lines in files.items():
    for i, l in enumerate(lines):
        if l.startswith("{"):
            where[json.loads(l)["h"]] = (p, i)

target, changed, bad = None, set(), 0
for raw in pathlib.Path(sys.argv[1]).read_text(encoding="utf8").splitlines():
    line = raw.strip().strip("`")
    m = re.match(r"^=+\s*(batches/\S+\.jsonl)", line)
    if m:
        target = ROOT / m.group(1)
        files.setdefault(target, [])
        continue
    m = re.match(r"^DELETE\s+(.+)$", line)
    if m and m.group(1) in where:
        p, i = where.pop(m.group(1))
        files[p][i] = ""
        changed.add(p); print(f"deleted {m.group(1)} from {p.name}")
        continue
    if not line.startswith("{"):
        continue
    try:
        e = json.loads(line)
    except json.JSONDecodeError as x:
        print(f"not JSON, skipped: {line[:60]}… ({x})"); bad += 1; continue
    errs = list(V.iter_errors(e))
    if errs:
        print(f"{e.get('h','?')}: fails schema, skipped: {'/'.join(map(str, errs[0].path))}: {errs[0].message[:100]}")
        bad += 1; continue
    out = json.dumps(e, ensure_ascii=False, separators=(",", ":"))
    if e["h"] in where:
        p, i = where[e["h"]]
        files[p][i] = out; print(f"replaced {e['h']} in {p.name}")
    elif target:
        files[target].append(out); where[e["h"]] = (target, len(files[target]) - 1); p = target
        print(f"added {e['h']} to {target.name}")
    else:
        print(f"{e['h']}: no batch has it and no '=== batches/…' line names one, skipped"); bad += 1; continue
    changed.add(p)

if not dry:
    for p in changed:
        p.write_text("".join(l + "\n" for l in files[p] if l), encoding="utf8")
print(f"{len(changed)} batch files {'would change' if dry else 'changed'}, {bad} problems")
sys.exit(1 if bad else 0)
