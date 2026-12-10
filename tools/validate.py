#!/usr/bin/env python3
"""Validate a JSON Lines batch against the schema and the code-checkable style rules.

Usage: validate.py BATCH.jsonl [--words WORDS.txt]
Prints one line per problem and a summary; exits non-zero if any line is invalid.
"""
import json, re, sys, pathlib
import jsonschema

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCHEMA = json.loads((ROOT / "schema/entry.schema.json").read_text())
V = jsonschema.Draft202012Validator(SCHEMA)


def stem(w):
    w = w.lower()
    for suf in ("ically", "ical", "ation", "ness", "ment", "ing", "ous", "ive", "ity", "ism", "ist", "al", "ic",
                "ed", "er", "ly", "y", "e", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            return w[: -len(suf)]
    return w


def check(path, words=None):
    bad, flags, seen, flagged = 0, [], [], 0
    for n, line in enumerate(open(path, encoding="utf8"), 1):
        line = line.strip()
        if not line:
            continue
        try:
            e = json.loads(line)
        except json.JSONDecodeError as x:
            print(f"{path}:{n}: not JSON: {x}"); bad += 1; continue
        errs = sorted(V.iter_errors(e), key=lambda x: list(x.path))
        if errs:
            bad += 1
            for x in errs[:3]:
                print(f"{path}:{n}: {e.get('h','?')}: schema: {'/'.join(map(str,x.path))}: {x.message[:120]}")
            continue
        h = e["h"]; seen.append(h); st = stem(h)
        for i, s in enumerate(e["s"]):
            if re.search(r"\b" + re.escape(st), s["d"].lower()):
                flags.append(f"{h}: sense {i+1} definition uses its own family ({st}-)")
        for lang, L in e.get("loc", {}).items():
            if len(L["s"]) != len(e["s"]):
                flags.append(f"{h}: loc.{lang} has {len(L['s'])} senses, English has {len(e['s'])}")
            for i, s in enumerate(L["s"]):
                if not s.get("w"):
                    flags.append(f"{h}: loc.{lang} sense {i+1} has no equivalent word")
        if e["et"].get("u") and not re.search(r"uncertain|unknown|unclear|disput|debat|obscure|perhaps|probably|may |not (been )?(proved|proven|shown|known)|nobody knows|no one knows|theor", e["et"]["st"], re.I):
            flags.append(f"{h}: marked uncertain but the story does not say so")
        for f in e.get("q", []):
            flags.append(f"{h}: self-flag {f['k']}: {f['why']}")
        if e.get("q"):
            flagged += 1
    if words:
        want = [w.strip() for w in open(words, encoding="utf8") if w.strip()]
        missing = [w for w in want if w not in seen]
        if missing:
            print(f"{path}: missing {len(missing)}: {', '.join(missing[:20])}"); bad += len(missing)
    for f in flags:
        print(f"{path}: flag: {f}")
    if seen and flagged / len(seen) > 0.25:
        print(f"{path}: warning: {flagged} of {len(seen)} entries self-flagged; flags should be rare")
    print(f"{path}: {len(seen)} valid, {bad} invalid or missing, {len(flags)} flags")
    return bad


if __name__ == "__main__":
    a = sys.argv[1:]
    w = a[a.index("--words") + 1] if "--words" in a else None
    sys.exit(1 if check(a[0], w) else 0)
