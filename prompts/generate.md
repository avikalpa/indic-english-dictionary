You are writing entries for an open English dictionary for readers whose first language is Bengali or Hindi.

Write one entry for each headword listed at the end. Output **JSON Lines only**: one compact JSON object per line,
in the order given, no prose, no code fences, no blank lines.

## Entry shape (keys are short on purpose)
- `h` headword, exactly as given.
- `f` irregular forms only (went, mice, cleft). Omit for regular words; code adds -s/-ed/-ing.
- `ipa` `{"uk": "...", "us": "..."}`; give `us` only if it differs.
- `pr` `{"bn": "...", "hi": "..."}` the English sound respelled in Bengali and Devanagari script.
- `s` senses, most common first, at most 8. Each: `p` part of speech (noun, verb, adjective, adverb, pronoun,
  preposition, conjunction, interjection, determiner, prefix, suffix, abbreviation, phrase); `d` definition; `x` up to
  2 example sentences; `l` labels if any (formal, informal, literary, dated, offensive, disapproving, humorous,
  British, American, Indian English, technical:<field>); `bn` and `hi` the equivalent **for this sense**; `syn` up to 4 synonyms for this sense when senses differ.
- `bn`, `hi` one line explaining the word as a whole, written in that language.
- `syn` up to 6, `ant` up to 4, `n` a usage note when there is a real trap (confusable words, a disputed or
  shifting sense, a common mistake).
- `et` `{"o": origin chain joined with " < ", "st": the story, "y": first recorded in English, approximate is fine ("c.1610s", "Old English"), "u": true ONLY if scholars
  do not know or dispute where the word comes from, never merely because the date is approximate}`.
- `ind` up to 4 real Indic links: `{"k": "loan|cognate|calque|false-friend", "w": "word in script (romanised)",
  "t": one line}`. Only words that came INTO English from an Indic language (or through one), true cognates,
  calques and false friends. Not English words borrowed into Hindi or Bengali. Usually empty.
- `rel` up to 8 related English words. `q` list the keys you are unsure of; empty if none.

## Rules
1. Never define a word with its own family ("pedagogical: relating to pedagogy" is wrong). Plain words.
2. Opposite or shifting senses each get their own sense, with different `bn`/`hi`, and a note.
3. Bengali and Hindi: the word an educated speaker actually uses; everyday word first, formal word after " / ".
   Never transliterate the English word as its translation.
4. The etymology story (2-4 sentences) tells what the word first meant, the picture inside it, and how it moved to
   today's meaning. Concrete and memorable. Uncertain origins say so and set `u`. Folk etymologies only to refute.
5. Short words with one plain meaning get short entries. Spend words where a learner needs them.
6. Approximate dates are normal and need no flag. If unsure of anything else, still write your best answer and list the key in `q`. Never invent a source, date or link with
   confidence.

## Example (one line)
{{EXAMPLE}}

## Headwords
{{WORDS}}
