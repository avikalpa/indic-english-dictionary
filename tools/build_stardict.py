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


def article(e):
    p = []
    ipa = e["ipa"]
    pron = f'/{e_(ipa["uk"])}/' + (f' <span class="us">US /{e_(ipa["us"])}/</span>' if ipa.get("us") else "")
    if e.get("pr"):
        pron += f' &#160;·&#160; <span class="bn">{e_(e["pr"]["bn"])}</span> &#160;·&#160; {e_(e["pr"]["hi"])}'
    p.append(f'<div class="pron">{pron}</div>')
    if e.get("f"):
        p.append(f'<div class="forms">{e_(", ".join(e["f"]))}</div>')
    if e.get("bn") or e.get("hi"):
        p.append(f'<div class="gist"><span class="bn">{e_(e.get("bn",""))}</span><br/>{e_(e.get("hi",""))}</div>')
    p.append('<ol class="senses">')
    for s in e["s"]:
        head = f'<span class="pos">{e_(s["p"])}</span>'
        ls = labels(s.get("l"))
        if ls:
            head += " " + " ".join(f'<span class="lab">{e_(l)}</span>' for l in ls)
        li = f'<li>{head} {e_(s["d"])}'
        eq = []
        if s.get("bn"):
            eq.append(f'<span class="tag">বাং</span> <span class="bn">{e_(s["bn"])}</span>')
        if s.get("hi"):
            eq.append(f'<span class="tag">हि</span> {e_(s["hi"])}')
        if eq:
            li += f'<div class="eq">{"<br/>".join(eq)}</div>'
        for x in s.get("x", []):
            li += f'<div class="ex">{e_(x)}</div>'
        if s.get("syn") and len(e["s"]) > 1:  # one sense: the word-level list already says it
            li += f'<div class="syn">≈ {e_(", ".join(s["syn"]))}</div>'
        p.append(li + "</li>")
    p.append("</ol>")
    if e.get("syn") or e.get("ant"):
        bits = []
        if e.get("syn") and not (len(e["s"]) > 1 and all(s.get("syn") for s in e["s"])):
            bits.append(f'<b>Similar</b> {e_(", ".join(e["syn"]))}')
        if e.get("ant"):
            bits.append(f'<b>Opposite</b> {e_(", ".join(e["ant"]))}')
        p.append(f'<div class="syn">{" &#160; ".join(bits)}</div>')
    if e.get("n"):
        p.append(f'<div class="note"><b>Note</b> {e_(e["n"])}</div>')
    et = e["et"]
    p.append('<div class="sec">Story of the word</div>')
    p.append(f'<div class="story">{e_(et["st"])}</div>')
    chain = e_(et["o"])
    if et.get("y"):
        chain += f' &#160;·&#160; first recorded {e_(et["y"])}'
    if et.get("u"):
        chain += ' &#160;·&#160; <i>origin uncertain</i>'
    p.append(f'<div class="chain">{chain}</div>')
    if e.get("ind"):
        p.append('<div class="sec">Indic connection</div>')
        kind = {"loan": "from India", "cognate": "shared root", "calque": "translated", "false-friend": "false friend"}
        for i in e["ind"]:
            p.append(f'<div class="ind"><span class="lab">{e_(kind.get(i["k"], i["k"]))}</span> '
                     f'<span class="iw">{e_(i["w"])}</span><br/>{e_(i["t"])}</div>')
    if e.get("rel"):
        links = ", ".join(f'<a href="bword://{e_(r)}">{e_(r)}</a>' for r in e["rel"])
        p.append(f'<div class="rel"><b>See also</b> {links}</div>')
    return "".join(p)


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
