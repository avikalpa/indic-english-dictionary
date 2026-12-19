#!/usr/bin/env python3
"""Draft entries for a word list with the Claude Code CLI, a few headwords per call.

Usage: generate.py WORDS.txt OUT.jsonl [--model claude-haiku-5-5|gpt-6.1-terra] [--effort medium] [--per-call 3]
                   [--pause SECONDS]

A model name starting with "claude" runs through the Claude Code CLI, a provider/model name such as
opencode/deepseek-v4.1-flash-free through the OpenCode CLI, anything else through the Codex CLI.
--pause waits after each call, to keep a run inside a share of a plan's usage window.

Appends schema-valid entries to OUT.jsonl and skips headwords already there, so a run can be stopped and restarted.
A headword that fails three times is written to OUT.failed and left for a later run. Usage per call goes to
OUT.usage.jsonl. A failed call (a usage limit, a network error) is retried after a growing pause, never dropped.
"""
import json, os, pathlib, re, shlex, shutil, subprocess, sys, tempfile, time
import jsonschema

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPLATE = (ROOT / "prompts/generate.md").read_text()
EXAMPLE = (ROOT / "examples/entries.jsonl").read_text().splitlines()[0]
# The instructions are identical for every call, so they go in the system prompt, where the prompt cache can reuse
# them across calls; only the headwords travel in the message.
SYSTEM = TEMPLATE.replace("{{EXAMPLE}}", EXAMPLE).replace("{{WORDS}}", "(listed in the message)")
V = jsonschema.Draft202012Validator(json.loads((ROOT / "schema/entry.schema.json").read_text()))


def read_entry(line):
    """Parse one entry, forgiving the drafter's brace slips. A brace too many in the middle closes the entry early and
    leaves the rest of it (`,"et":...`) outside, so that brace is dropped and the line read again; anything else after
    a complete entry is ignored. The schema check still decides whether the result is kept."""
    for _ in range(6):
        e, end = json.JSONDecoder().raw_decode(line)
        rest = line[end:].lstrip()
        if not re.match(r',\s*"', rest):
            break
        line = line[:end - 1] + rest
    if not isinstance(e, dict):
        raise json.JSONDecodeError("not an object", line, 0)
    return e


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


CODEX = pathlib.Path.home() / ".ygg/ynpm/bin/codex"
OPENCODE = shutil.which("opencode") or "opencode"
# CLAUDE_HOST names an SSH host whose own Claude Code login drafts the entries, to spread the work over two plans.
HOST = os.environ.get("CLAUDE_HOST", "")


def run_once(prompt, model, effort, system=SYSTEM):
    """One drafting call. Returns (text, usage record) or (None, reason)."""
    if model.startswith("claude"):
        # project settings only: the user's global memory files would otherwise ride along on every call
        cmd = ["claude", "-p", "--model", model, "--effort", effort, "--output-format", "json",
               "--tools", "", "--strict-mcp-config", "--setting-sources", "project", "--system-prompt", system]
        if HOST:  # another machine, signed in to another account; the prompt still goes over stdin
            cmd = ["ssh", "-o", "BatchMode=yes", "-o", "ServerAliveInterval=30", HOST,
                   "cd /tmp && exec " + " ".join(map(shlex.quote, cmd))]
        r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd="/tmp")
        try:
            res = json.loads(r.stdout)
        except json.JSONDecodeError:
            return None, (r.stderr or r.stdout)[-200:]
        if res.get("is_error") or not res.get("result"):
            return None, str(res.get("result") or res.get("subtype"))[:200]
        u = res.get("usage", {})
        return res["result"], {"in": u.get("input_tokens"), "cache_read": u.get("cache_read_input_tokens"),
                               "cache_write": u.get("cache_creation_input_tokens"), "out": u.get("output_tokens"),
                               "cost_usd": res.get("total_cost_usd")}
    if "/" in model:  # OpenCode: run in an empty directory, so its agent has nothing to read or change
        tmp = tempfile.mkdtemp()
        r = subprocess.run([OPENCODE, "run", "--archived", "--format", "json", "-m", model,
                            system + "\n\n" + prompt + "\n\nReply with only the JSON Lines, nothing else."],
                           stdin=subprocess.DEVNULL, capture_output=True, text=True, cwd=tmp)
        shutil.rmtree(tmp, ignore_errors=True)
        text, tokens = "", {}
        for l in r.stdout.splitlines():
            try:
                ev = json.loads(l)
            except json.JSONDecodeError:
                continue
            part = ev.get("part", {})
            if ev.get("type") == "text":
                text += part.get("text", "")
            elif ev.get("type") == "step_finish":
                tokens = part.get("tokens", {})
        if r.returncode or not text.strip():
            return None, (r.stderr or r.stdout)[-200:]
        return text, {"in": tokens.get("input"), "out": tokens.get("output"), "cost_usd": 0}
    out = pathlib.Path(tempfile.mkdtemp()) / "last.txt"
    r = subprocess.run([str(CODEX), "exec", "--skip-git-repo-check", "--dangerously-bypass-approvals-and-sandbox",
                        "-m", model, "-c", f'model_reasoning_effort="{effort}"', "--output-last-message", str(out),
                        system + "\n\n" + prompt + "\n\nReply with only the JSON Lines, nothing else."],
                       stdin=subprocess.DEVNULL, capture_output=True, text=True, cwd=out.parent)
    m = re.search(r"tokens used\s*([\d,]+)", r.stdout + r.stderr)
    text = out.read_text(encoding="utf8") if out.exists() else ""
    shutil.rmtree(out.parent, ignore_errors=True)
    if r.returncode or not text.strip():
        return None, (r.stderr or r.stdout)[-200:]
    return text, {"tokens": int(m.group(1).replace(",", "")) if m else None}


def until_reset(msg):
    """Seconds until the reset time in a usage-limit message such as "resets 7:30pm", plus a minute."""
    m = re.search(r"resets (\d{1,2})(?::(\d\d))?\s*(am|pm)", msg, re.I)
    if not m:
        return None
    h = int(m.group(1)) % 12 + (12 if m.group(3).lower() == "pm" else 0)
    now = time.localtime()
    target = time.mktime((now.tm_year, now.tm_mon, now.tm_mday, h, int(m.group(2) or 0), 0, 0, 0, -1))
    if target <= time.time() - 3600:  # an early-morning reset named late in the evening is tomorrow's
        target += 86400
    return max(int(target - time.time()), 0) + 60


def call(prompt, model, effort, log=print, system=SYSTEM):
    """One call, waiting out failures (2 min, doubling, at most 30 min a wait)."""
    wait = 120
    while True:
        text, info = run_once(prompt, model, effort, system)
        if text is not None:
            return text, info
        if re.search(r"can.t help with this|legal/aup", str(info)):
            # A usage-policy refusal gives the same answer every time it is asked. Hand back nothing, so the words
            # count as a failed try and end up in the .failed file instead of holding a worker forever.
            log(f"refused by the model's usage policy, not retrying: {str(info).strip()[:120]}")
            return "", {"refused": True}
        secs = until_reset(str(info))
        if secs:  # a usage limit names its reset time: sleep until just after it, then carry on
            log(f"usage limit, sleeping {secs}s until the reset: {str(info).strip()}")
            time.sleep(secs)
            wait = 120
            continue
        log(f"call failed, retrying in {wait}s: {str(info).strip()}")
        time.sleep(wait)
        wait = min(wait * 2, 1800)


def generate(words, out_path, model="claude-haiku-5-5", effort="medium", per=3, log=print, pause=0, gate=None,
             failed_path=None):
    out_path = pathlib.Path(out_path)
    failed_path = pathlib.Path(failed_path) if failed_path else out_path.with_suffix(".failed")
    done = headwords(out_path) | {w for w in (failed_path.read_text().split() if failed_path.exists() else [])}
    todo = [w for w in words if w not in done]
    tries = {}
    while todo:
        chunk, todo = todo[:per], todo[per:]
        if gate:
            gate(len(chunk))  # blocks while the day's quota is used up
        prompt = "Write the entries, one JSON line each, for these headwords:\n" + "\n".join(chunk)
        t = time.time()
        text, info = call(prompt, model, effort, log)
        good = []
        for l in text.splitlines():  # keep only schema-valid entries for the words we asked for
            if not l.strip().startswith("{"):
                continue
            try:
                e = read_entry(l.strip())
            except json.JSONDecodeError as x:
                with out_path.with_suffix(".rejects.jsonl").open("a", encoding="utf8") as f:
                    f.write(json.dumps({"h": None, "model": model, "errors": [f"not JSON: {x}"[:150]]}) + "\n")
                continue
            if e.get("h") not in chunk or e["h"] in {g["h"] for g in good}:
                continue
            errs = [f"{'/'.join(map(str, x.path))}: {x.message[:100]}" for x in V.iter_errors(repair(e))]
            if errs:  # kept for diagnosing what the drafter gets wrong; the word is redrafted
                with out_path.with_suffix(".rejects.jsonl").open("a", encoding="utf8") as f:
                    f.write(json.dumps({"h": e["h"], "model": model, "errors": errs[:5]}, ensure_ascii=False) + "\n")
                continue
            good.append(e)
        with out_path.open("a", encoding="utf8") as f:
            for e in good:
                f.write(json.dumps(e, ensure_ascii=False, separators=(",", ":")) + "\n")
        got = {e["h"] for e in good}
        if len(got) < len(chunk):  # keep the raw reply, to see why words went missing without a schema error
            with out_path.with_suffix(".raw.txt").open("a", encoding="utf8") as f:
                f.write(f"=== {chunk} {time.strftime('%Y-%m-%d %H:%M:%S')}\n{text}\n")
        for w in chunk:
            if w in got:
                continue
            tries[w] = tries.get(w, 0) + 1
            if tries[w] < 3:
                todo.append(w)
            else:
                with failed_path.open("a") as f:
                    f.write(w + "\n")
        rec = {"words": chunk, "written": len(good), "secs": round(time.time() - t), "model": model, "effort": effort,
               **info}
        with out_path.with_suffix(".usage.jsonl").open("a") as f:
            f.write(json.dumps(rec) + "\n")
        log(json.dumps(rec))
        time.sleep(pause)


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    ws = [w.strip() for w in pathlib.Path(a[0]).read_text().splitlines() if w.strip()]
    generate(ws, a[1], opt("--model", "claude-haiku-5-5"), opt("--effort", "medium"), int(opt("--per-call", "3")),
             log=lambda m: print(m, flush=True), pause=int(opt("--pause", "0")))
