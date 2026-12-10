# Indic-English Dictionary

An open English dictionary written for readers whose first language is Bengali or Hindi.

Each entry gives plain English definitions that never explain a word with its own family, Bengali and Hindi
equivalents **for each sense** (so a word with two opposite meanings gets two different translations), the
pronunciation in IPA and respelled in Bengali and Devanagari script, examples, a usage note where there is a trap,
and the word's history told as a short story you can remember. Where a word has a real Indic connection (a loan from
Hindi or Sanskrit, a deep cognate, a false friend), the entry says so.

The dictionary is built for e-readers and desktop lookup: StarDict for KOReader and GoldenDict first, other formats
later.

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
| `words/` | headword lists (`ranked.txt` is CC BY-SA 4.0, derived from wordfreq) |

## Licence

- **Dictionary data** (`batches/`, `examples/`, built dictionaries): [CC BY 4.0](LICENSE-DATA). Use it for anything,
  including commercially, with attribution: *Indic-English Dictionary, https://github.com/avikalpa/indic-english-dictionary*.
- **Code, schema and documentation**: [MIT](LICENSE).
- **`words/ranked.txt`**: CC BY-SA 4.0, because its order comes from [wordfreq](https://github.com/rspeer/wordfreq)'s
  frequency data. The entries themselves are not derived from it.
