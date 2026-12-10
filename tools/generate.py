#!/usr/bin/env python3
"""Draft entries for a word list with the Claude Code CLI, a few headwords per call.

Usage: generate.py WORDS.txt OUT.jsonl [--model claude-haiku-5-5] [--effort medium] [--per-call 3]

Appends schema-valid entries to OUT.jsonl and skips headwords already there, so a run can be stopped and restarted.
A headword that fails twice is written to OUT.failed and left for a later run. Usage per call goes to
OUT.usage.jsonl. A failed call (a usage limit, a network error) is retried after a growing pause, never dropped.
"""
import json, pathlib, re, subprocess, sys, time
import jsonschema

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPLATE = (ROOT / "prompts/generate.md").read_text()
EXAMPLE = (ROOT / "examples/entries.jsonl").read_text().splitlines()[0]
V = jsonschema.Draft202012Validator(json.loads((ROOT / "schema/entry.schema.json").read_text()))


def repair(e):
    """Fix the two harmless overruns the drafter makes on words with many senses: a list longer than the schema
    allows (lists are ordered most useful first, so the tail is cut) and a stray key the schema does not know.
    Anything else is left for the validator to reject."""
    for _ in range(5):
        errs = list(V.iter_errors(e))
        fixed = False
        for x in errs:
            parent = x.instance
            if x.validator == "maxItems" and isinstance(parent, list):
                del parent[x.validator_value:]; fixed = True
            elif x.validator == "additionalProperties" and isinstance(parent, dict):
                for k in [k for k in parent if k not in x.schema.get("properties", {})
                          and not any(re.match(pp, k) for pp in x.schema.get("patternProperties", {}))]:
                    del parent[k]; fixed = True
        if not fixed:
            break
    return e


def headwords(path):
    if not path.exists():
        return set()
    out = set()
    for l in path.read_text(encoding="utf8").splitlines():
        if l.strip().startswith("{"):
            out.add(json.loads(l)["h"])
    return out


def call(prompt, model, effort, log=print):
    """One CLI call. Returns the parsed result, waiting out failures (2 min, doubling, at most 30 min a wait)."""
    wait = 120
    while True:
        r = subprocess.run(["claude", "-p", "--model", model, "--effort", effort, "--output-format", "json",
                            "--tools", "", "--system-prompt", "You write dictionary entries as JSON Lines."],
                           input=prompt, capture_output=True, text=True, cwd="/tmp")
        try:
            res = json.loads(r.stdout)
            if not res.get("is_error") and res.get("result"):
                return res
            why = str(res.get("result") or res.get("subtype"))[:200]
        except json.JSONDecodeError:
            why = (r.stderr or r.stdout)[-200:]
        log(f"call failed, retrying in {wait}s: {why.strip()}")
        time.sleep(wait)
        wait = min(wait * 2, 1800)


def generate(words, out_path, model="claude-haiku-5-5", effort="medium", per=3, log=print):
    out_path = pathlib.Path(out_path)
    failed_path = out_path.with_suffix(".failed")
    done = headwords(out_path) | {w for w in (failed_path.read_text().split() if failed_path.exists() else [])}
    todo = [w for w in words if w not in done]
    tries = {}
    while todo:
        chunk, todo = todo[:per], todo[per:]
        prompt = TEMPLATE.replace("{{EXAMPLE}}", EXAMPLE).replace("{{WORDS}}", "\n".join(chunk))
        t = time.time()
        res = call(prompt, model, effort, log)
        good = []
        for l in res["result"].splitlines():  # keep only schema-valid entries for the words we asked for
            if not l.strip().startswith("{"):
                continue
            try:
                e = json.loads(l)
            except json.JSONDecodeError:
                continue
            if e.get("h") not in chunk or e["h"] in {g["h"] for g in good}:
                continue
            errs = [f"{'/'.join(map(str, x.path))}: {x.message[:100]}" for x in V.iter_errors(repair(e))]
            if errs:  # kept for diagnosing what the drafter gets wrong; the word is redrafted
                with out_path.with_suffix(".rejects.jsonl").open("a", encoding="utf8") as f:
                    f.write(json.dumps({"h": e["h"], "errors": errs[:5]}, ensure_ascii=False) + "\n")
                continue
            good.append(e)
        with out_path.open("a", encoding="utf8") as f:
            for e in good:
                f.write(json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n")
        got = {e["h"] for e in good}
        for w in chunk:
            if w in got:
                continue
            tries[w] = tries.get(w, 0) + 1
            if tries[w] < 2:
                todo.append(w)
            else:
                with failed_path.open("a") as f:
                    f.write(w + "\n")
        u = res.get("usage", {})
        rec = {"words": chunk, "written": len(good), "secs": round(time.time() - t), "model": model, "effort": effort,
               "in": u.get("input_tokens"), "cache_read": u.get("cache_read_input_tokens"),
               "cache_write": u.get("cache_creation_input_tokens"), "out": u.get("output_tokens"),
               "cost_usd": res.get("total_cost_usd")}
        with out_path.with_suffix(".usage.jsonl").open("a") as f:
            f.write(json.dumps(rec) + "\n")
        log(json.dumps(rec))


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    ws = [w.strip() for w in pathlib.Path(a[0]).read_text().splitlines() if w.strip()]
    generate(ws, a[1], opt("--model", "claude-haiku-5-5"), opt("--effort", "medium"), int(opt("--per-call", "3")),
             log=lambda m: print(m, flush=True))
