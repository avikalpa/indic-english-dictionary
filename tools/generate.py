#!/usr/bin/env python3
"""Generate entries for a word list with the Claude Code CLI, 20 headwords per call.

Usage: generate.py WORDS.txt OUT.jsonl [--model claude-haiku-5-5] [--effort medium] [--per-call 20]
Appends to OUT.jsonl, skips headwords already present, and logs usage per call to OUT.usage.jsonl.
"""
import json, subprocess, sys, pathlib, time
import jsonschema

ROOT = pathlib.Path(__file__).resolve().parent.parent
a = sys.argv[1:]
opt = lambda k, d: a[a.index(k) + 1] if k in a else d
words_path, out_path = pathlib.Path(a[0]), pathlib.Path(a[1])
model, effort, per = opt("--model", "claude-haiku-5-5"), opt("--effort", "medium"), int(opt("--per-call", "20"))

template = (ROOT / "prompts/generate.md").read_text()
V = jsonschema.Draft202012Validator(json.loads((ROOT / "schema/entry.schema.json").read_text()))
example = (ROOT / "examples/entries.jsonl").read_text().splitlines()[0]
words = [w.strip() for w in words_path.read_text().splitlines() if w.strip()]
done = set()
if out_path.exists():
    done = {json.loads(l)["h"] for l in out_path.read_text().splitlines() if l.strip().startswith("{")}
todo = [w for w in words if w not in done]

retried = {}
i = 0
while i < len(todo):
    chunk = todo[i:i + per]
    prompt = template.replace("{{EXAMPLE}}", example).replace("{{WORDS}}", "\n".join(chunk))
    t = time.time()
    r = subprocess.run(["claude", "-p", "--model", model, "--effort", effort, "--output-format", "json",
                        "--tools", "", "--system-prompt", "You write dictionary entries as JSON Lines."],
                       input=prompt, capture_output=True, text=True, cwd="/tmp")
    try:
        res = json.loads(r.stdout)
    except json.JSONDecodeError:
        print("call failed:", r.stderr[-400:], file=sys.stderr); sys.exit(2)
    lines = [l for l in res.get("result", "").splitlines() if l.strip().startswith("{")]
    good = []
    for l in lines:  # keep only schema-valid entries for words we asked for; the rest are retried below
        try:
            e = json.loads(l)
        except json.JSONDecodeError:
            continue
        if e.get("h") in chunk and V.is_valid(e):
            good.append(json.dumps(e, ensure_ascii=False, separators=(",", ":")))
    got = {json.loads(l)["h"] for l in good}
    retry = [w for w in chunk if w not in got]
    if retry and not retried.get(tuple(retry)):
        retried[tuple(retry)] = True
        todo.extend(retry)
    with out_path.open("a", encoding="utf8") as f:
        for l in good:
            f.write(l + "\n")
    u = res.get("usage", {})
    rec = {"words": len(chunk), "written": len(good), "retry": retry, "secs": round(time.time() - t), "model": model,
           "effort": effort, "in": u.get("input_tokens"), "cache_read": u.get("cache_read_input_tokens"),
           "cache_write": u.get("cache_creation_input_tokens"), "out": u.get("output_tokens"),
           "cost_usd": res.get("total_cost_usd")}
    with out_path.with_suffix(".usage.jsonl").open("a") as f:
        f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec), flush=True)
    i += per
