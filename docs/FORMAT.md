# Batches and builds

- **Word list.** `words/` holds the headword list in batches, each about 400 headwords (a finished entry averages about 1.9 KB, roughly 700 tokens, because Bengali and Devanagari text is token-heavy), ordered so that a batch mixes
  difficulty. A batch is sized so its finished entries are about 300,000 tokens: a reviewer with a 1M-token context
  can read the whole batch plus the style guide and still have room to rewrite.
- **Generation.** Each call writes 20 headwords; a batch is about 12 calls. Output is JSON Lines, one entry per line,
  matching `schema/entry.schema.json`, compact (no indentation).
- **Validation (code, no model).** Every line must parse and match the schema. Code also flags: a definition that
  contains the headword's stem; a sense with no Bengali or Hindi equivalent; an empty story for a word marked
  difficult; `u` set without the story saying so. Flags go into the batch's review list.
- **Review.** The reviewer reads the batch and its flags, and returns replacement lines for entries it changes, plus a
  short note per change. Accepted replacements are applied by code; nothing is edited by hand.
- **Builds.** Exporters turn the reviewed batches into StarDict (GoldenDict, KOReader), with the forms in `f` and
  regular inflections in the synonym file, and later Yomitan, Kindle and Kobo formats. Builds are reproducible from
  the batch files alone.
