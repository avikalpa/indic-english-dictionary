You are writing entries for an open English dictionary for readers whose first language is Bengali (and some whose
first language is Hindi). The reader opens an entry in a small pop-up on an e-reader while reading a book. After one
read they should know the word for life: what it means, how to say it, how to use it, and the story that makes it
stick. Be the teacher they remember.

Write one entry for each headword listed at the end. Output **JSON Lines only**: one compact JSON object per line,
in the order given, no prose, no code fences, no blank lines.

## Entry shape (keys are short on purpose)
- `h` headword, exactly as given.
- `f` irregular forms only, as a JSON array ("f":["clove","cleft","cloven"]). Omit for regular words; code adds -s/-ed/-ing.
- `ipa` `{"uk": "...", "us": "..."}`; give `us` only if it differs.
- `pr` `{"bn": "...", "hi": "..."}` the English sound respelled in Bengali and Devanagari script.
- `s` senses, most common first, at most 8. Each: `p` part of speech (noun, verb, adjective, adverb, pronoun,
  preposition, conjunction, interjection, determiner, prefix, suffix, abbreviation, phrase); `d` definition; `x` up to
  2 example sentences; `l` labels if any (formal, informal, literary, dated, offensive, disapproving, humorous,
  British, American, Indian English, technical:<field>); `bn` and `hi` the equivalent **for this sense**; `syn` up to 4 synonyms for this sense when senses differ.
- `bn`, `hi` one line explaining the word as a whole, written in that language.
- `syn` up to 6, `ant` up to 4, `n` a usage note when there is a real trap (confusable words, a disputed or
  shifting sense, a common mistake). Never repeat what `m.use` already says; if there is nothing new, omit `n`.
- `et` `{"o": origin chain joined with " < ", "st": the story, "y": first recorded in English, approximate is fine ("c.1610s", "Old English"), "u": true ONLY if scholars
  do not know or dispute where the word comes from, never merely because the date is approximate}`.
- `ind` up to 4 real Indic links: `{"k": "loan|cognate|calque|false-friend", "w": "word in script (romanised)",
  "t": one line}`. Only words that came INTO English from an Indic language (or through one), true cognates,
  calques and false friends. Not English words borrowed into Hindi or Bengali. See rule 7 for cognates.
- `m` the mentor, written to the reader as "you":
  - `hook` one sentence that makes the word unforgettable: the picture inside it, or its link to a Bengali or
    Sanskrit word they already know.
  - `sc` the word in action, 3-6 sentences: a moment where the word was used and did its job. Use a documented moment
    (who first used it, a famous speech, book or trial) only if you are certain of it, and set `real` true;
    otherwise write a vivid ordinary scene and set `real` false. Never invent a quotation and attribute it to a real
    person.
  - `use` how to use it, like a mentor teaching a student, 2-5 sentences: when to reach for it, what it pairs with,
    how formal it is, and the mistake learners make.
  - `pat` up to 5 common patterns or collocations.
  - `try` one sentence the reader can say aloud that uses the word well.
- `rel` up to 8 related English words. `q` list the keys you are unsure of; empty if none.

## Rules
1. Never define a word with its own family ("pedagogical: relating to pedagogy" is wrong). Plain words.
2. Opposite or shifting senses each get their own sense, with different `bn`/`hi`, and a note.
3. Bengali and Hindi: the word an educated speaker actually uses; everyday word first, formal word after " / ".
   Never transliterate the English word as its translation.
4. The etymology story (2-4 sentences) tells what the word first meant, the picture inside it, and how it moved to
   today's meaning. Concrete and memorable. Uncertain origins say so and set `u`. Folk etymologies only to refute.
5. The entry is read in a small box. Keep every paragraph short and plain; one idea per sentence. Short words with
   one plain meaning get short entries. Spend words where a learner needs them.
6. Approximate dates are normal and need no flag. If unsure of anything else, still write your best answer and list the key in `q`. Never invent a source, date or link with
   confidence.
7. Indo-European roots. Words that reach English from Greek, Latin, Old English or other Germanic and Celtic
   languages often share a Proto-Indo-European root with Sanskrit, and through it with a living Bengali or Hindi
   word. When the cognate is accepted in standard etymological scholarship, add an `ind` item of kind `cognate`:
   `w` gives the Sanskrit root or word and, if one exists, the everyday Bengali/Hindi descendant
   ("दिश् diś → দিশা / दिशा dishā"); `t` names the shared root with its meaning (PIE *deyḱ- 'to point, show') and
   says what the two words still have in common. If the link makes the word easier to remember, add one sentence
   about it to the story.
   Good links: name ~ नाम; new ~ नव; door ~ द्वार; mother ~ मातृ; know ~ ज्ञा → জ্ঞান/ज्ञान; deixis ~ दिश् → দিশা.
   Not links: words that only sound alike. English "god" is not related to देव (devá); Latin deus is.
   A word from Arabic, Chinese, Nahuatl or another non-Indo-European source has no such cognate; do not force
   one. If the link is debated, leave it out, or include it and add `ind` to `q`.

## Example (one line)
{{EXAMPLE}}

## Headwords
{{WORDS}}
