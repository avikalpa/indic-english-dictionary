#!/usr/bin/env python3
"""Sort out the headwords a fluent reader never looks up, so drafting is spent on the ones they do.

Usage: find_easy.py [--words words/ranked.txt] [--out words/easy.txt] [--per-call 250] [--workers 4] [--only FROM-TO]

Has the model grade undrafted headwords from 1 (learned in school) to 4 (would stop most readers). Grades 1 and 2 go to words/easy.txt, which run.py --skip leaves out. Nothing is deleted from the ranked
list: take a word out of easy.txt and the next run drafts it. Every grade is kept in OUT's .seen file, so a
stopped run resumes and the cut can be moved without asking again.
"""
import pathlib, re, sys, threading
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import generate as g  # noqa: E402

RULES = """You grade English headwords for a dictionary. Its reader is an educated Bengali or Hindi speaker who reads
English newspapers and novels comfortably and taps a word only when it stops them.

You get one headword per line. Grade EVERY word, in order, one per line, as `word grade`, nothing else. Grades:

1  Learned in school. Everyday objects, food, animals, body, family, jobs, numbers, school and office words, plain
   verbs and adjectives, and obvious derivatives or compounds of them: seventeen, pumpkin, dentist, sandwich,
   happily, roommate, homemade.
2  Known to this reader in every sense they will meet, and they could explain it: tornado, boycott, injustice,
   vocabulary, undergraduate, unpleasant, shotgun.
3  Might stop them, or they know it only roughly: abstract, literary, formal or precise words (arbitrary, reluctant,
   providence, vague, fragile, haunt), idiomatic and informal words (woo, whoa), and any word whose second meaning
   could stop a reader even if the first is easy (bark, bolt, slate, hatch, temper, cone, scroll, spit).
4  Would stop most such readers: rare, literary, technical.

Judge each word on its own. Between 2 and 3 choose 3: a hard word graded too low goes missing when someone needs it."""


def main():
    a = sys.argv[1:]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    read = lambda p: [w.strip() for w in p.read_text().splitlines() if w.strip() and w[0] != "#"] if p.exists() else []
    ranked = read(ROOT / opt("--words", "words/ranked.txt"))
    out = ROOT / opt("--out", "words/easy.txt")
    seen_path = out.with_suffix(".seen")
    per = int(opt("--per-call", "250"))
    lo, hi = map(int, opt("--only", f"1-{len(ranked)}").split("-"))
    have = {l.split()[0] for l in read(seen_path)}
    for p in (ROOT / "batches").glob("*[0-9].jsonl"):
        have |= g.headwords(p)
    todo = [w for w in ranked[lo - 1:hi] if w not in have]
    lock = threading.Lock()

    def job(chunk):
        text, info = g.call("\n".join(chunk), "claude-haiku-5-5", "medium", system=RULES)
        grade = {w: int(n) for w, n in re.findall(r"(?m)^\W*([a-z]+)\W+([1-4])\b", text)}
        easy = [w for w in chunk if grade.get(w, 4) <= 2]
        missed = [w for w in chunk if w not in grade]  # not graded: kept for drafting
        with lock:
            with out.open("a") as f:
                f.write("".join(w + "\n" for w in easy))
            with seen_path.open("a") as f:
                f.write("".join(f"{w} {grade.get(w, 0)}\n" for w in chunk))
        print(len(chunk), "sorted,", len(easy), "easy,", len(missed), "ungraded, out", info.get("out"), "$%.4f" % (info.get("cost_usd") or 0), flush=True)

    with ThreadPoolExecutor(int(opt("--workers", "4"))) as pool:
        list(pool.map(job, [todo[i:i + per] for i in range(0, len(todo), per)]))


if __name__ == "__main__":
    main()
