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

```json
{"h":"cleave","f":["cleft","clove","cloven","cleaved"],"ipa":{"uk":"kliːv"},"pr":{"bn":"ক্লিভ","hi":"क्लीव"},
 "s":[{"p":"verb","d":"To split something apart with a heavy, sharp blow, or along its natural grain.",
       "bn":"চিরে ফেলা","hi":"चीरना, फाड़ना", "x":["He cleaved the log with a single swing of the axe."]},
      {"p":"verb","d":"To stick closely to someone or something, or to stay faithful to it.",
       "bn":"আঁকড়ে থাকা","hi":"चिपके रहना", "l":["literary"], "x":["She cleaved to her old beliefs."]}],
 "et":{"o":"(split) Old English clēofan; (stick) Old English clifian",
       "st":"English once had two separate verbs, one for splitting wood and one for sticking fast. Sound changes pushed them together until they were spelled and said alike, leaving one word that means both pulling apart and holding together.",
       "y":"Old English","u":false}, "...": "..."}
```

Full examples: [`examples/entries.jsonl`](examples/entries.jsonl).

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
| `tools/generate.py` | drafts entries for a word list, 20 per call |
| `tools/validate.py` | schema and style checks for a batch |
| `batches/` | the entries, as JSON Lines |
| `words/` | headword lists |

## Licence

- **Dictionary data** (`batches/`, `examples/`, built dictionaries): [CC BY 4.0](LICENSE-DATA). Use it for anything,
  including commercially, with attribution: *Indic-English Dictionary, https://github.com/avikalpa/indic-english-dictionary*.
- **Code, schema and documentation**: [MIT](LICENSE).
