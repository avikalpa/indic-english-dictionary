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


def british():
    """words/british.txt as {headword: ([every British form], British spelling of the headword or None)}."""
    out = {}
    for l in (ROOT / "words/british.txt").read_text(encoding="utf8").splitlines():
        if l and not l.startswith("#"):
            form, head, *same = l.split("\t")
            forms, shown = out.get(head, ([], None))
            out[head] = (forms + [form], form if same else shown)
    return out


BRITISH = british()


def labels(ls):
    out = []
    for l in ls or []:
        out.append(l.split(":", 1)[1] if l.startswith("technical:") else l)
    return out


def sec(title, body):
    return f'<div class="h">{title}</div>{body}'


def para(text, cls="p"):
    return f'<p class="{cls}">{text}</p>'


LANG = {
    "bn": {"name": "বাংলা", "pr": "উচ্চারণ", "w": "প্রতিশব্দ", "s": "অর্থ", "hook": "মনে রাখুন", "sc": "প্রয়োগে",
           "use": "কীভাবে ব্যবহার করবেন", "et": "শব্দের ইতিহাস", "n": "সাবধান"},
    "hi": {"name": "हिन्दी", "pr": "उच्चारण", "w": "समानार्थी शब्द", "s": "अर्थ", "hook": "याद रखें", "sc": "प्रयोग में",
           "use": "कैसे प्रयोग करें", "et": "शब्द की कहानी", "n": "सावधान"},
}
LANG_ORDER = ["bn", "hi"]


def english(e):
    out = []
    ipa = e["ipa"]
    top = f'/{e_(ipa["uk"])}/'
    if ipa.get("us"):
        top += f' &#160;<span class="small">US /{e_(ipa["us"])}/</span>'
    out.append(para(top, "pron"))
    uk = BRITISH.get(e["h"], ([], None))[1]
    if uk:
        out.append(para("British spelling: <b>" + e_(uk) + "</b>", "small"))
    if e.get("f"):
        out.append(para("also " + e_(", ".join(e["f"])), "small"))
    senses = []
    for n, s in enumerate(e["s"], 1):
        ls = labels(s.get("l"))
        head = f'<b>{n}</b> &#160;<i>{e_(s["p"])}</i>' + (f' &#160;<span class="small">{e_(", ".join(ls))}</span>' if ls else "")
        block = para(head, "sh") + para(e_(s["d"]), "def")
        for x in s.get("x", []):
            block += para(e_(x), "ex")
        if s.get("syn") and len(e["s"]) > 1:
            block += para("similar: " + e_(", ".join(s["syn"])), "small")
        senses.append(f'<div class="sense">{block}</div>')
    out.append(sec("Meaning", "".join(senses)))
    m = e.get("m", {})
    if m.get("hook"):
        out.append(sec("Remember it", para(e_(m["hook"]), "hook")))
    if m.get("sc"):
        out.append(sec("In action" + (" &#160;<span class='small'>(a true story)</span>" if m.get("real") else ""), para(e_(m["sc"]))))
    if m.get("use") or m.get("pat") or m.get("try"):
        body = para(e_(m["use"])) if m.get("use") else ""
        if m.get("pat"):
            body += para("<b>Often:</b> " + " &#160;·&#160; ".join(e_(x) for x in m["pat"]))
        if m.get("try"):
            body += para("<b>Say it:</b> <i>" + e_(m["try"]) + "</i>")
        out.append(sec("How to use it", body))
    if e.get("n"):
        out.append(sec("Watch out", para(e_(e["n"]))))
    et = e["et"]
    body = para(e_(et["st"])) if et.get("st") else ""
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
    out.append(sec("Where it comes from", body))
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


def danda(text, code):
    """Wrap the danda so renderers pick an Indic font for it even right after an English word."""
    return text.replace("।", f'<span class="danda-{code}">।</span>')


def indic(code, L, e):
    T = LANG.get(code, {"name": code, "pr": "pr", "w": "=", "s": "1.", "hook": "!", "sc": "»", "use": "?", "et": "<", "n": "!"})
    out = [f'<div lang="{code}"><div class="lang">{T["name"]}</div>']
    head = ""
    if L.get("w"):
        head += para("<b>" + e_(", ".join(L["w"])) + "</b>", "eqw")
    if L.get("pr"):
        head += para(f'{T["pr"]}: {e_(L["pr"])}', "small")
    out.append(head)
    senses = []
    for n, s in enumerate(L["s"], 1):
        block = ""
        first = f"<b>{n}</b> &#160;"
        if s.get("w"):
            first += "<b>" + e_(", ".join(s["w"])) + "</b>"
        block += para(first, "sh") + para(e_(s["d"]), "def")
        if s.get("x"):
            block += para(e_(s["x"]), "exi")  # Indic scripts have no true italic; keep examples upright
        senses.append(f'<div class="sense">{block}</div>')
    out.append(sec(T["s"], "".join(senses)))
    for k, cls in (("hook", "hook"), ("sc", "p"), ("use", "p"), ("et", "p"), ("n", "p")):
        if L.get(k):
            out.append(sec(T[k], para(e_(L[k]), cls)))
    out.append("</div>")
    return danda("".join(out), code)


def article(e):
    """English first, complete on its own; then each Indic language as its own complete part."""
    parts = [english(e)]
    loc = e.get("loc", {})
    for code in LANG_ORDER + sorted(c for c in loc if c not in LANG_ORDER):
        if code in loc:
            parts.append(indic(code, loc[code], e))
    return "".join(parts)


def index_words(e):
    """Words that should lead to this entry: irregular forms, British spellings and every Indic equivalent."""
    out = list(e.get("f", [])) + BRITISH.get(e["h"], ([], None))[0]
    for L in e.get("loc", {}).values():
        out += L.get("w", [])
        for s in L.get("s", []):
            out += s.get("w", [])
    seen, res = set(), []
    for w in out:
        w = w.strip()
        if w and w != e["h"] and w not in seen and len(w) <= 40:
            seen.add(w); res.append(w)
    return res


def build(out, batches):
    out.mkdir(parents=True, exist_ok=True)
    entries = {}
    for b in batches:
        for l in open(b, encoding="utf8"):
            if l.endswith("\n") and l.startswith("{"):  # a line still being written has no newline yet
                e = json.loads(l)
                entries[e["h"]] = e
    words = sorted(entries, key=lambda w: (w.encode("utf8").lower(), w.encode("utf8")))
    dict_bytes, idx, syn = bytearray(), bytearray(), []
    for n, w in enumerate(words):
        a = article(entries[w]).encode("utf8")
        idx += w.encode("utf8") + b"\0" + struct.pack(">II", len(dict_bytes), len(a))
        dict_bytes += a
        for f in index_words(entries[w]):
            syn.append((f, n))
    (out / f"{NAME}.dict").write_bytes(dict_bytes)
    (out / f"{NAME}.idx").write_bytes(idx)
    syn.sort(key=lambda s: (s[0].encode("utf8").lower(), s[0].encode("utf8")))
    (out / f"{NAME}.syn").write_bytes(b"".join(s.encode("utf8") + b"\0" + struct.pack(">I", i) for s, i in syn))
    (out / f"{NAME}.ifo").write_text(
        "StarDict's dict ifo file\nversion=3.0.0\n"
        f"bookname={TITLE}\nwordcount={len(words)}\nsynwordcount={len(syn)}\nidxfilesize={len(idx)}\n"
        "sametypesequence=h\n"
        "description=English, Bengali and Hindi: look up an English word, or a Bengali or Hindi word to find its English equivalents. Data CC BY 4.0.\n"
        f"website=https://github.com/avikalpa/indic-english-dictionary\ndate={datetime.date.today()}\n",
        encoding="utf8")
    (out / f"{NAME}.css").write_text((ROOT / "tools/dictionary.css").read_text(), encoding="utf8")
    return len(words)


if __name__ == "__main__":
    n = build(pathlib.Path(sys.argv[1]), sys.argv[2:])
    print(f"{n} entries → {sys.argv[1]}")
