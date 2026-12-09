#!/usr/bin/env python3
"""Build a StarDict dictionary (HTML articles) from JSON Lines batches.

Usage: build_stardict.py OUT_DIR BATCH.jsonl [BATCH.jsonl ...]
Writes OUT_DIR/indic-english.{ifo,idx,dict,syn} and indic-english.css. KOReader and GoldenDict read these
directly; KOReader picks up the .css because it shares the dictionary's base name.
"""
import html, json, pathlib, struct, sys, datetime

NAME = "indic-english"
TITLE = "Indic-English Dictionary"
ROOT = pathlib.Path(__file__).resolve().parent.parent
e_ = html.escape

LABEL = {"technical": "", "formal": "formal", "informal": "informal", "literary": "literary"}


def labels(ls):
    out = []
    for l in ls or []:
        out.append(l.split(":", 1)[1] if l.startswith("technical:") else l)
    return out


def sec(title, body):
    return f'<div class="h">{title}</div>{body}'


def para(text, cls="p"):
    return f'<p class="{cls}">{text}</p>'


def article(e):
    """One entry as HTML: short, separately headed sections, Bengali first, Hindi gathered at the end."""
    out = []
    ipa = e["ipa"]
    top = f'/{e_(ipa["uk"])}/'
    if ipa.get("us"):
        top += f' &#160;<span class="small">US /{e_(ipa["us"])}/</span>'
    if e.get("pr", {}).get("bn"):
        top += f' &#160;·&#160; {e_(e["pr"]["bn"])}'
    out.append(para(top, "pron"))
    if e.get("f"):
        out.append(para("also " + e_(", ".join(e["f"])), "small"))

    senses = []
    for n, s in enumerate(e["s"], 1):
        ls = labels(s.get("l"))
        head = f'<b>{n}</b> &#160;<i>{e_(s["p"])}</i>' + (f' &#160;<span class="small">{e_(", ".join(ls))}</span>' if ls else "")
        block = para(head, "sh") + para(e_(s["d"]), "def")
        if s.get("bn"):
            block += para(e_(s["bn"]), "bn")
        for x in s.get("x", []):
            block += para(e_(x), "ex")
        if s.get("syn") and len(e["s"]) > 1:
            block += para("similar: " + e_(", ".join(s["syn"])), "small")
        senses.append(f'<div class="sense">{block}</div>')
    out.append(sec("Meaning · অর্থ", "".join(senses)))

    m = e.get("m", {})
    if m.get("hook"):
        out.append(sec("Remember it · মনে রাখো", para(e_(m["hook"]), "hook")))
    if m.get("sc"):
        out.append(sec("In action · প্রয়োগে" + (" &#160;<span class='small'>(a true story)</span>" if m.get("real") else ""),
                       para(e_(m["sc"]))))
    if m.get("use") or m.get("pat") or m.get("try"):
        body = para(e_(m["use"])) if m.get("use") else ""
        if m.get("pat"):
            body += para("<b>Often:</b> " + " &#160;·&#160; ".join(e_(x) for x in m["pat"]))
        if m.get("try"):
            body += para("<b>Say it:</b> <i>" + e_(m["try"]) + "</i>")
        out.append(sec("How to use it · ব্যবহার", body))
    if e.get("n"):
        out.append(sec("Watch out · সাবধান", para(e_(e["n"]))))

    et = e["et"]
    body = para(e_(et["st"]))
    chain = e_(et["o"])
    if et.get("y"):
        chain += f" &#160;·&#160; first recorded {e_(et['y'])}"
    if et.get("u"):
        chain += " &#160;·&#160; <i>origin uncertain</i>"
    body += para(chain, "small")
    kind = {"loan": "Came from India", "cognate": "Same ancient root", "calque": "Translated from",
            "false-friend": "False friend"}
    for i in e.get("ind", []):
        body += para(f'<b>{kind.get(i["k"], i["k"])}:</b> {e_(i["w"])}', "indw") + para(e_(i["t"]), "small")
    out.append(sec("Where it comes from · উৎস", body))

    if e.get("bn"):
        out.append(sec("বাংলায়", para(e_(e["bn"]), "bn")))
    hi = []
    if e.get("hi"):
        hi.append(para(e_(e["hi"]), "hi"))
    if e.get("pr", {}).get("hi"):
        hi.append(para("उच्चारण: " + e_(e["pr"]["hi"]), "hi"))
    for n, s in enumerate(e["s"], 1):
        if s.get("hi"):
            hi.append(para(f"{n}. " + e_(s["hi"]), "hi"))
    if hi:
        out.append(sec("हिन्दी में", "".join(hi)))

    tail = []
    if e.get("syn"):
        tail.append("<b>Similar:</b> " + e_(", ".join(e["syn"])))
    if e.get("ant"):
        tail.append("<b>Opposite:</b> " + e_(", ".join(e["ant"])))
    if e.get("rel"):
        tail.append("<b>See also:</b> " + ", ".join(f'<a href="bword://{e_(r)}">{e_(r)}</a>' for r in e["rel"]))
    if tail:
        out.append(sec("Related words", "".join(para(x) for x in tail)))
    return "".join(out)


def build(out, batches):
    out.mkdir(parents=True, exist_ok=True)
    entries = {}
    for b in batches:
        for l in open(b, encoding="utf8"):
            if l.strip():
                e = json.loads(l)
                entries[e["h"]] = e
    words = sorted(entries, key=lambda w: (w.encode("utf8").lower(), w.encode("utf8")))
    dict_bytes, idx, syn = bytearray(), bytearray(), []
    for n, w in enumerate(words):
        a = article(entries[w]).encode("utf8")
        idx += w.encode("utf8") + b"\0" + struct.pack(">II", len(dict_bytes), len(a))
        dict_bytes += a
        for f in entries[w].get("f", []):
            if f != w:
                syn.append((f, n))
    (out / f"{NAME}.dict").write_bytes(dict_bytes)
    (out / f"{NAME}.idx").write_bytes(idx)
    syn.sort(key=lambda s: (s[0].encode("utf8").lower(), s[0].encode("utf8")))
    (out / f"{NAME}.syn").write_bytes(b"".join(s.encode("utf8") + b"\0" + struct.pack(">I", i) for s, i in syn))
    (out / f"{NAME}.ifo").write_text(
        "StarDict's dict ifo file\nversion=3.0.0\n"
        f"bookname={TITLE}\nwordcount={len(words)}\nsynwordcount={len(syn)}\nidxfilesize={len(idx)}\n"
        "sametypesequence=h\n"
        "description=English for Bengali and Hindi readers. Data CC BY 4.0.\n"
        f"website=https://github.com/avikalpa/indic-english-dictionary\ndate={datetime.date.today()}\n",
        encoding="utf8")
    (out / f"{NAME}.css").write_text((ROOT / "tools/dictionary.css").read_text(), encoding="utf8")
    return len(words)


if __name__ == "__main__":
    n = build(pathlib.Path(sys.argv[1]), sys.argv[2:])
    print(f"{n} entries → {sys.argv[1]}")
