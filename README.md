# Indic-English Dictionary

**Look a word up on your e-reader and get it in plain English, বাংলা and हिन्दी, sense by sense, with a story
that makes it stick.**

Lookups break the flow of reading. English-only dictionaries go in circles (*pedagogical: relating to pedagogy*).
Bilingual ones hand you five Bengali or Hindi words without saying which sense fits the sentence in front of you,
or simply transliterate the English.

This is an open, offline English dictionary for readers whose first language is Bengali or Hindi, built for
KOReader, Kobo and GoldenDict. Each entry gives plain English definitions that never explain a word with its own
family, Bengali and Hindi equivalents **for each sense** (a word with two opposite meanings gets two different
translations), the pronunciation in IPA and respelled in Bengali and Devanagari, examples, a usage note where there
is a trap, and the word's history told as a short story. Where a word has a real Indic connection (a loan, a deep
cognate, a false friend), the entry says so.

## What a lookup shows

Abridged from the real entry in [`examples/entries.jsonl`](examples/entries.jsonl):

> **pedagogical** /ˌpɛdəˈɡɒdʒɪkl/ *adjective*
>
> 1. Connected with teaching and how it is done: the methods, aims and theory of helping people learn.
>    *The school is trying new pedagogical methods in its science classes.*
> 2. *(disapproving)* Behaving like a teacher who lectures or corrects people when it is not wanted.
>    *His pedagogical tone annoyed the other guests.*
>
> **The story.** In ancient Athens a *paidagōgós* was not a teacher at all: he was a household slave who walked a
> boy to school, carried his things and kept an eye on his behaviour. Over centuries the escort became the teacher,
> and the word moved with him.
>
> **Indic link.** Greek *agōgós* "leader" and Sanskrit **अज् aj** "to drive" share the root *\*h₂eǵ-*.
>
> **বাংলা** পেডাগজিকাল · 1. শিক্ষণপদ্ধতিগত, শিক্ষাদান-সংক্রান্ত · 2. জ্ঞান-দেওয়া, মাস্টারি-সুলভ (নিন্দার্থে)
>
> **हिन्दी** पेडागॉजिकल · 1. शिक्षणशास्त्रीय, शिक्षण-संबंधी · 2. उपदेशात्मक (नकारात्मक अर्थ में)

The full entry also carries a memory hook, a scene, usage patterns and the whole teaching retold in Bengali and in
Hindi.

## An entry

Every entry has three complete parts, read in order:

1. **English**: meanings with examples, a memory hook, the word in action, how to use it, traps, and the story of the
   word with its Indo-European links to Sanskrit, Bengali and Hindi (deixis shares its root with দিশা / दिशा).
2. **বাংলা**: the same teaching retold in Bengali for a Bengali reader, with the Bengali equivalent words.
3. **हिन्दी**: the same in Hindi.

Any part may mix English, Sanskrit, Greek or Latin words where that helps. Bengali and Hindi equivalents are indexed,
so looking up a Bengali or Hindi word finds the English entries that translate it. More Indic languages can be added
as further parts (`loc.<language code>`) without changing the English part.

Full example: [`examples/entries.jsonl`](examples/entries.jsonl).

## Using it on KOReader, Kobo and GoldenDict

```sh
python3 tools/build_stardict.py build batches/*.jsonl         # writes build/indic-english.{ifo,idx,dict,syn,css}
tools/install.sh build --goldendict ~/dict/indic-english      # GoldenDict: then Rescan
tools/install.sh build --koreader kobo                        # an e-reader reachable over SSH
```

To keep several readers current while entries are still being added, run `tools/release.sh` from a timer: it installs
into GoldenDict, copies a compressed build to KOReader over SSH, and can publish a
signed list a Kobo can check for updates, beside the files on the `downloads` branch. Its settings are described at the top of the
script. The newest built files are on the [`downloads`](https://github.com/avikalpa/indic-english-dictionary/tree/downloads)
branch; unpack the archive into KOReader's `data/dict/`, or into a folder GoldenDict scans.

KOReader keeps StarDict folders in `.adds/koreader/data/dict/` on a Kobo; the installer copies there, checks the
copy by SHA-256 and only then replaces the old one, because overwriting files on an e-reader's FAT partition over a
flaky link can leave them empty. Over USB, copy the `build/` files into `.adds/koreader/data/dict/indic-english/`.

## Status

Early. The headword list is 43,168 English lemmas in frequency order: 29,633 in the first stage, drafted in full, and
13,535 rarer words in the second. Words that would not stop a reader
(`words/easy.txt`) are left out, and the rest are drafted a few thousand a day. Entries are machine-drafted and validated, and batch review has not started yet, so treat what is in
`batches/` as drafts.

## How it is made

Entries are **drafted by a large language model** from the instructions in [`prompts/generate.md`](prompts/generate.md)
and the [style guide](docs/STYLE.md), without copying any existing dictionary. Every line is checked by code against
[`schema/entry.schema.json`](schema/entry.schema.json) and a set of style rules, then **reviewed in batches** by a
second model and by people. Entries the model was unsure of carry their doubts in a `q` field so review can start
there. Batch layout and the review loop: [`docs/FORMAT.md`](docs/FORMAT.md).

Machine-drafted reference text can be wrong. Corrections are welcome as issues or pull requests; please cite a source
for factual fixes.

## Layout

| path | what |
|---|---|
| `schema/` | the entry schema (JSON Schema 2020-12) |
| `docs/STYLE.md` | how an entry is written |
| `docs/FORMAT.md` | word lists, batches, review, builds |
| `prompts/` | the generation instructions |
| `AGENTS.md` | how a reviewing model checks a batch and returns a patch |
| `tools/run.py`, `tools/generate.py` | draft batches from the ranked word list |
| `tools/apply_patch.py` | applies a review patch |
| `tools/validate.py` | schema and style checks for a batch |
| `batches/` | the entries, as JSON Lines |
| `words/` | headword lists, and `british.txt`, the British spellings that lead to each entry (`ranked.txt` is CC BY-SA 4.0, derived from wordfreq) |

## Licence

- **Dictionary data** (`batches/`, `examples/`, built dictionaries): [CC BY 4.0](LICENSE-DATA). Use it for anything,
  including commercially, with attribution: *Indic-English Dictionary, https://github.com/avikalpa/indic-english-dictionary*.
- **Code, schema and documentation**: [MIT](LICENSE).
- **`words/ranked.txt` and `words/british.txt`**: CC BY-SA 4.0, because their order and forms come from [wordfreq](https://github.com/rspeer/wordfreq)'s
  frequency data. The entries themselves are not derived from it.
