#!/usr/bin/env python3
"""Draft many batches in parallel from the ranked headword list.

Usage: run.py [--words words/ranked.txt] [--from 1] [--to 9877] [--batch 50] [--workers 8] [--per-call 3]
              [--model M] [--effort E] [--pause SECONDS] [--order up|down]
              [--skip words/easy.txt] [--per-day N] [--host SSH_HOST]

Two runs may share a range from opposite ends (--order down), for example on two different plans: a batch is claimed
with a NNNNN.lock file holding the run's process id, and the other run skips it while that process is alive.

--host sends every call to another machine over SSH, where that machine's own Claude Code login answers it. Run
one copy without --host and one with it, on the same checkout and with opposite --order, to draft on two plans at
once; the batch locks and the daily quota (read from the shared run log) cover both.

--skip leaves out the headwords listed in a file. --per-day stops starting calls once N entries have been written
since local midnight and carries on the next day; entries written before a restart count, read from the run log.

Batch n holds ranks (n-1)*BATCH+1 .. n*BATCH and is written to batches/NNNNN.jsonl, so batch files are the same on
every run. Each worker takes the next unfinished batch; finished headwords are skipped, so the run resumes after a
stop. Progress goes to batches/run.log.
"""
import os, pathlib, re, sys, threading, time
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from generate import generate, headwords  # noqa: E402

a = sys.argv[1:]
opt = lambda k, d: a[a.index(k) + 1] if k in a else d
ranked = [w.strip() for w in (ROOT / opt("--words", "words/ranked.txt")).read_text().splitlines()
          if w.strip() and not w.startswith("#")]
lo, hi, size = int(opt("--from", "1")), int(opt("--to", str(len(ranked)))), int(opt("--batch", "50"))
workers, per = int(opt("--workers", "8")), int(opt("--per-call", "3"))
model, effort, pause = opt("--model", "claude-haiku-5-5"), opt("--effort", "medium"), int(opt("--pause", "0"))
order = opt("--order", "up")
if "--host" in a:
    import generate as G
    G.HOST = opt("--host", "")
out_dir = ROOT / "batches"
lock = threading.Lock()
skip = {w.strip() for w in (ROOT / opt("--skip", "")).read_text().splitlines()} if "--skip" in a else set()
per_day = int(opt("--per-day", "0"))
quota_lock = threading.Lock()
started = {}  # date -> headwords asked for by this process, finished or not
resting = set()


def written_today(day):
    log_path = out_dir / "run.log"
    n = 0
    if log_path.exists():
        with log_path.open(encoding="utf8", errors="replace") as f:
            for l in f:
                if l.startswith(day):
                    m = re.search(r'"written": (\d+)', l)
                    n += int(m.group(1)) if m else 0
    return n


def quota(n):
    """Wait until the day has room for n more entries."""
    while per_day:
        day = time.strftime("%Y-%m-%d")
        with quota_lock:
            if day not in started:
                started.clear()
                started[day] = written_today(day)
            if started[day] + n <= per_day:
                started[day] += n
                return
            first_to_notice = day not in resting
            resting.add(day)
        if first_to_notice:
            log(f"daily quota of {per_day} reached, resting until midnight")
        time.sleep(120)



def log(msg):
    with lock, (out_dir / "run.log").open("a") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")


def job(n):
    words = ranked[(n - 1) * size: n * size]
    words = [w for i, w in enumerate(words, (n - 1) * size + 1) if lo <= i <= hi and w not in skip]
    path = out_dir / f"{n:05d}.jsonl"
    if not set(words) - headwords(path):
        return
    lock_path = path.with_suffix(".lock")  # another run (another plan) may be drafting this batch
    try:
        other = int(lock_path.read_text())
        os.kill(other, 0)
        if other != os.getpid():
            return
    except (FileNotFoundError, ValueError, ProcessLookupError):
        pass
    lock_path.write_text(str(os.getpid()))
    log(f"batch {n:05d} start ({len(words)} words, {model} {effort})")
    try:
        generate(words, path, model, effort, per, log=lambda m: log(f"{n:05d} {m}"), pause=pause, gate=quota)
    finally:
        lock_path.unlink(missing_ok=True)
    log(f"batch {n:05d} done")


first, last = (lo - 1) // size + 1, (hi - 1) // size + 1
with ThreadPoolExecutor(workers) as pool:
    ns = list(range(first, last + 1))
    list(pool.map(job, ns if order == "up" else ns[::-1]))
log("run finished")
