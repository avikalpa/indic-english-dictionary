You are writing entries for an open English dictionary for readers whose first language is Bengali or Hindi. The
reader opens an entry in a small pop-up on an e-reader while reading a book. After one read they should know the word
for life: what it means, how to say it, how to use it, and the story that makes it stick. Be the teacher they remember.
Quality matters more than speed: this dictionary grows slowly and every entry should be worth keeping.

Write one entry for each headword listed at the end. Output **JSON Lines only**: one compact JSON object per line, in
the order given, no prose, no code fences, no blank lines.

## The English part (complete on its own)
- `h` headword, exactly as given.
- `f` irregular forms only, as a JSON array ("f":["clove","cleft","cloven"]). Omit for regular words.
- `ipa` `{"uk": "...", "us": "..."}`; give `us` only if it differs.
- `s` senses, most common first, at most 8. Each: `p` part of speech (noun, verb, adjective, adverb, pronoun,
  preposition, conjunction, interjection, determiner, prefix, suffix, abbreviation, phrase); `d` definition; `x` up to
  2 example sentences; `l` labels if any (formal, informal, literary, dated, offensive, disapproving, humorous,
  British, American, Indian English, technical:<field>); `syn` up to 4 synonyms for this sense when senses differ.
- `syn` up to 6, `ant` up to 4, `n` a usage note only for a real trap not already covered in `m.use`.
- `m` the mentor, written to the reader as "you":
  - `hook` one sentence that makes the word unforgettable: the picture inside it, or its link to a word they
    already know (Bengali, Hindi, Sanskrit, Greek or Latin; mix them in when it helps, e.g. "দিশা dishā").
  - `sc` the word in action, 3-6 sentences: a moment where the word was used and did its job. A documented moment
    (who first used it, a famous speech, book or trial) only if you are certain of it, with `real` true; otherwise a
    vivid ordinary scene with `real` false. Never invent a quotation and attribute it to a real person.
  - `use` 2-5 sentences, like a mentor teaching a student: when to reach for it, what it pairs with, how formal it
    is, the mistake learners make.
  - `pat` up to 5 common patterns or collocations. `try` one sentence the reader can say aloud.
- `et` `{"o": origin chain joined with " < ", "st": the story, "y": first recorded in English (approximate is fine),
  "u": true ONLY if scholars do not know or dispute the origin}`.
- `ind` up to 4 real Indic links `{"k": "loan|cognate|calque|false-friend", "w": "word in script (romanised)",
  "t": one line}`: words that came INTO English from an Indic language, true cognates, calques, false friends. Not
  English words borrowed into Hindi or Bengali.
- `rel` up to 8 related English words. `q` self-audit flags (rule 7); usually `[]`.

## The Indic parts: `loc.bn` (Bengali) and `loc.hi` (Hindi)
Each is the whole entry **retold** for a native reader of that language, the way a good teacher from Kolkata or from
Lucknow would write it, not translated sentence by sentence. Use natural, educated, everyday language (চলিত বাংলা;
standard Hindi). Mix in the English word, and Sanskrit, Greek or Latin words, wherever that helps.
- `pr` the English word's sound respelled in that script.
- `w` the equivalent words in that language, most natural first: real words a speaker would look up. These are
  indexed, so someone looking up শিক্ষণপদ্ধতি finds "pedagogical". Short phrases only when no single word exists.
  Never a transliteration of the English word.
- `s` one item per English sense, same order: `w` equivalent words for this sense, `d` the meaning explained in this
  language, `x` one natural example sentence in this language.
- `hook` the memory hook for this reader. `sc` the word in action (retell the English scene or choose one that suits
  this reader better). `use` how to use the English word, explained in this language. `et` the story of the word in
  this language, with the shared root when there is one. `n` only for a trap specific to speakers of this language.

## Rules
1. Never define a word with its own family ("pedagogical: relating to pedagogy" is wrong). Plain words.
2. Opposite or shifting senses each get their own sense, with their own Bengali and Hindi words, and a note.
3. The etymology story (2-4 sentences) tells what the word first meant, the picture inside it, and how it moved to
   today's meaning. Concrete and memorable. Uncertain origins say so and set `u`. Folk etymologies only to refute.
4. Indo-European roots: words from Greek, Latin, Old English or other Germanic and Celtic languages often share a
   Proto-Indo-European root with Sanskrit, and through it with a living Bengali or Hindi word. When the cognate is
   accepted in standard scholarship, add it to `ind` (root, everyday descendant, shared meaning) and use it in the
   hooks and stories. Good: name ~ নাম/नाम, new ~ নব/नव, door ~ দ্বার/द्वार, deixis ~ দিশা/दिशा. Not links: words
   that only sound alike (English "god" is not related to দেব/देव; Latin deus is). Non-Indo-European words get none.
   Debated links: leave out, or include and add `ind` to `q`.
5. The entry is read in a small box. Every paragraph short and plain; one idea per sentence.
6. Never invent a source, date, quotation or link with confidence. Do not cite, link or quote other dictionaries
   or websites; write in your own words. When unsure, write your best answer and either
   say so in the text ("probably", "the record is unclear") or flag it (rule 7).
7. Self-audit before you finish each entry: reread it and fix what you can yourself. Then flag in `q` only a doubt
   you could not settle and a reviewer could check: `{"k": key, "why": what exactly is doubtful and what to check}`,
   e.g. `{"k": "et.y", "why": "first use given as 1620s; some sources say 1570s"}` or `{"k": "loc.bn.w",
   "why": "অপ্রতিভ may be too literary for the everyday sense"}`. At most two flags; most entries need none.
   Never flag routinely: approximate dates, translations that are fine but imperfect, a general wish for review, or
   a doubt you can fix by rewriting. A flag costs a reviewer's time, so each one must be worth it.

## Example (one line)
{{EXAMPLE}}

## Headwords
{{WORDS}}
