#!/usr/bin/env python3
"""Give the words the main drafter could not write to a second model.

Usage: redo_failed.py [--model opencode/deepseek-v4.1-flash-free] [--per-call 1]

A word lands in batches/NNNNN.failed after three failed tries, most often because the main model refused it on
usage-policy grounds (some medical and microbiological terms) or because it is not an English word. This drafts each
such word with the second model into the same batch file. A word written there is taken off the .failed list. A
word the second model also fails goes to NNNNN.unwritten and stays on .failed, so neither drafter tries it again and
a person can look at it. Batches another run is drafting (a live NNNNN.lock) are left for a later pass.
"""
import os, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import generate as G

ROOT = pathlib.Path(__file__).resolve().parent.parent
a = sys.argv[1:]
opt = lambda k, d: a[a.index(k) + 1] if k in a else d
model, per = opt("--model", "opencode/deepseek-v4.1-flash-free"), int(opt("--per-call", "1"))
words_of = lambda p: [w for w in p.read_text().split()] if p.exists() else []

for failed in sorted((ROOT / "batches").glob("*.failed")):
    batch, lock, unwritten = failed.with_suffix(".jsonl"), failed.with_suffix(".lock"), failed.with_suffix(".unwritten")
    try:
        os.kill(int(lock.read_text()), 0)
        continue  # being drafted right now
    except (FileNotFoundError, ValueError, ProcessLookupError):
        pass
    todo = [w for w in dict.fromkeys(words_of(failed)) if w not in G.headwords(batch) and w not in words_of(unwritten)]
    if not todo:
        continue
    lock.write_text(str(os.getpid()))
    try:
        G.generate(todo, batch, model, "medium", per, log=lambda m: print(f"{batch.stem} {m}", flush=True),
                   failed_path=unwritten)
    finally:
        lock.unlink(missing_ok=True)
    left = [w for w in dict.fromkeys(words_of(failed)) if w not in G.headwords(batch)]
    if left:
        failed.write_text("".join(w + "\n" for w in left))
    else:
        failed.unlink()
    print(f"{batch.stem}: {len(todo) - len(left)} written, {len(left)} still unwritten", flush=True)
