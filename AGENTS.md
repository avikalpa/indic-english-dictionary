# Reviewing and improving the dictionary

This file is for a model (or a person) asked to review entries and make them better. Entries are first drafted by a
smaller model at volume; review is where they become trustworthy. Quality matters more than speed: a reader should
finish an entry and know the word for life, and should never be taught something false.

Read first: [`docs/STYLE.md`](docs/STYLE.md) (how an entry is written), [`prompts/generate.md`](prompts/generate.md)
(what the drafter was told), [`schema/entry.schema.json`](schema/entry.schema.json) (the format), and the worked
example in [`examples/entries.jsonl`](examples/entries.jsonl).

## The unit of work: one batch

`batches/NNNNN.jsonl` holds 50 entries, one JSON object per line. Batch *n* holds headwords ranked (n−1)·50+1 to
n·50 by frequency in [`words/ranked.txt`](words/ranked.txt), so low numbers are everyday words and high numbers are
rarer ones. A batch is about 300,000 tokens, sized to be read whole with room to rewrite. `batches/extra.jsonl` holds
hand-picked words outside the ranked range. [`batches/REVIEW.md`](batches/REVIEW.md) records which batches have been
reviewed; take the lowest unreviewed one unless told otherwise.

Before reading, run `python3 tools/validate.py batches/NNNNN.jsonl` if you have a shell. It lists schema problems,
style flags found by code, and the drafter's own self-audit flags.

## What to check, most important first

1. **Facts that can be false.** Etymology chains and dates (`et`), Indo-European cognates (`ind`, rule 4 of the
   prompt: accepted in standard scholarship, not lookalikes), and any scene marked `"real": true` in `m.sc`. A
   "true story" must be documented; if you cannot vouch for it, rewrite it as an ordinary scene and set `real` to
   false. A quotation attributed to a real person must be real, or it goes.
2. **The Bengali and Hindi parts (`loc.bn`, `loc.hi`).** Are the equivalent words (`w`, and `w` per sense) what an
   educated speaker would actually say, most natural first? Never a transliteration of the English. Is the prose
   natural চলিত বাংলা and standard Hindi, retold rather than translated line by line? Does each sense line up with
   the English sense of the same number?
3. **Meanings.** All senses a reader meets, most common first; no definition uses the headword's own family;
   opposite or shifting senses split, each with its own equivalents.
4. **Teaching.** Does the hook actually help memory? Is the scene vivid and short? Does `use` warn about the real
   mistake learners make? The entry is read in a small pop-up box: short paragraphs, one idea per sentence.
5. **Self-audit flags (`q`).** Each flag is the drafter's specific doubt about one field. Check it, fix the field if
   needed, and **remove the flag**. A reviewed entry normally has `"q": []`. Add a flag yourself only when a doubt
   genuinely needs a human with a source you lack; say exactly what to check.

Rewrite freely when an entry is weak; do not polish what is already good. Do not change the format: a change to the
schema also needs the exporter (`tools/build_stardict.py`) and the prompt changed, in a separate change.

## Returning your work

### In a chat (no shell)

Reply with a patch: for each entry you change, its **complete replacement line**, followed by a one-line note saying
what changed and why (with a source for factual fixes). Unchanged entries are left out. Example:

    === batches/00012.jsonl
    {"h":"sanguine","ipa":"/ˈsæŋɡwɪn/",…complete entry on one line…,"q":[]}
    note: sanguine: et.y 14th c. (was 1500s); removed the Hindi word रक्तिम, which means reddish, not hopeful.
    DELETE fro
    note: fro: kept only inside "to and fro"; merged into the entry for "to".

Lines starting with `{` must be whole, valid JSON on a single line; do not abbreviate. `DELETE headword` removes an
entry. A `=== batches/…` line names the batch for entries that are new. Finish with a short summary: entries
changed, flags cleared, anything you were unsure of.

The maintainer saves the reply to a file and applies it with `python3 tools/apply_patch.py reply.txt`, which
replaces entries by headword and rejects lines that fail the schema.

### In a shell

1. Edit entries by writing a patch file in the format above and running `python3 tools/apply_patch.py FILE`. Do not
   hand-edit long JSON lines in place.
2. `python3 tools/validate.py batches/NNNNN.jsonl` must report no invalid lines.
3. Build and look: `python3 tools/build_stardict.py /tmp/build batches/*.jsonl` (open the result in GoldenDict, or
   render one article to check it fits a small box).
4. Mark the batch reviewed in `batches/REVIEW.md`.
5. Commit with a message that says what was wrong and what you changed, as prose, for example "Batch 12: fix four
   etymology dates and replace literary Bengali equivalents with everyday words". One commit per batch. Push.

Keep commit messages and files about the dictionary itself: no machine names, local paths or personal details.

## Improving the process

If the same mistake recurs across a batch, fix it at the source as well: a sentence in `prompts/generate.md`, a
style rule in `docs/STYLE.md`, or a check in `tools/validate.py`, in its own commit, so later batches are drafted
better. Say in the commit which mistake it prevents.
