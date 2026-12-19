# Batches and builds

- **Word list.** `words/ranked.txt` ranks about 43,200 headwords by frequency in modern English (inflected forms
  folded into their lemma). Batch *n* is ranks (n−1)·50+1 to n·50 and lives in `batches/NNNNN.jsonl`, so batch files
  are stable across runs. A finished entry is about 11 KB, mostly Bengali and Devanagari text, so 50 entries are about
  300,000 tokens: a reviewer with a 1M-token context can read a whole batch plus the style guide and rewrite it.
  `words/extra.txt` holds hand-picked words outside the ranked list, drafted into `batches/extra.jsonl`.
- **Generation.** `tools/run.py` drafts batches in parallel; each call writes 3 headwords (about 16,000 output
  tokens each, most of it the model thinking). A run resumes where it stopped. Output is JSON Lines, one compact entry
  per line, matching `schema/entry.schema.json`; a word that fails three tries (a schema error, or the model refusing
  it) is listed in `NNNNN.failed`. `tools/redo_failed.py` gives those words to a second model (OpenCode's free
  DeepSeek Flash by default) and takes each one it writes off the list. A word both models fail goes to
  `NNNNN.unwritten` for a person to look at.
- **Validation (code, no model).** Every line must parse and match the schema. Code also flags: a definition that
  contains the headword's stem; a sense with no Bengali or Hindi equivalent; an empty story for a word marked
  difficult; `u` set without the story saying so. Flags go into the batch's review list.
- **Review.** See [`AGENTS.md`](../AGENTS.md). The reviewer reads the batch and its flags, and returns replacement lines
  for entries it changes, plus a short note per change. `tools/apply_patch.py` applies them; nothing is edited by
  hand.
- **Builds.** Exporters turn the reviewed batches into StarDict (GoldenDict, KOReader), with the forms in `f` and
  regular inflections in the synonym file, and later Yomitan, Kindle and Kobo formats. Builds are reproducible from
  the batch files alone.
