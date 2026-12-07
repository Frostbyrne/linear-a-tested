# Linear B word-form list: provenance and caveats

Built 2026-12-06 by `src/build_linearb_words.py`. To rebuild:
`nice -n 19 python3 -I src/build_linearb_words.py /home/frost/undeciphered`

## Outputs
- `data/linearb_words.tsv`: one row per distinct complete word form (4,823 rows; 4,796 have at least one unrestored token).
- `data/linearb_fragments.tsv`: 611 sign groups broken by a lacuna (`-jo`, `a-`, `ka-ra-`...), 1,073 tokens. These are not counted in the main file.

### Columns (linearb_words.tsv)
| column | meaning |
|---|---|
| form | lowercase hyphenated transliteration in DAMOS values (a2, a3, au, dwe, dwo, nwa, pte, pu2, ra2, ra3, ro2, ta2, twe, two; unvalued signs as `*18 *19 *22 *34 *35 *47 *49 *56 *63 *64 *65 *79 *82 *83 *86 *92`). DAMOS writes `*65`, not `ju`. No `pa3` occurs in the corpus words. |
| count | corpus tokens of this exact form, **excluding** tokens with editorially restored signs. Includes underdotted (uncertain) readings, words next to a lacuna, and erased words; see the flag columns |
| category | anthroponym / toponym / theonym / common / unknown. Several values joined with `\|` when the sources disagree or there are homographs, e.g. `anthroponym\|toponym` |
| source | `DAMOS(OSF:g3fs2 snapshot 2026-08-13)` |
| n_docs | number of distinct DAMOS items with at least one counted token |
| n_signs | number of signs |
| n_all_incl_restored | count plus tokens that have restored signs |
| n_restored | tokens with signs supplied in brackets, e.g. `ko-]wa`, `o-na[-to` |
| n_uncertain_reading | tokens with at least one underdotted sign |
| n_at_lacuna_edge | tokens touching `[` or `]` with no hyphen. The word may be incomplete, e.g. `]e-ri-ta-ri-jo[` |
| n_erased | tokens inside `⟦ ⟧` |
| n_query | tokens marked `?` by the editor |
| sites | tokens per site (KN, PY, TH, MY, TI, KH, MI, ...) |
| docs_sample | up to 5 DAMOS short headings |
| category_source | where the category came from: `lexicon.translation`, `lexicon.Docs2-interp`, `kaikki.<pos>` or `manual` |
| gloss | short gloss from the lexicon or Wiktionary, if any |

## Summary numbers
- Corpus: 5,932 DAMOS items, of which 42 have no text. Items per site: KN 4228, PY 1004, TH 438, MY 107, TI 72, KH 53, and 15 other sites with ≤6 items each.
- Tokens counted: **14,266**. Distinct forms: **4,796**, of which 3,125 are hapax. Tokens by site: PY 6573, KN 6418, TH 795, MY 342, TI 54, KH 49.
- Flagged tokens: 2,667 uncertain readings, 3,555 at a lacuna edge, 859 restored (excluded from `count`), 55 erased.
- Categories, counting each form once:
  - Single categories: anthroponym 1285, toponym 265, theonym 21, common 698.
  - Mixed categories: 191 forms.
  - **unknown: 2336**.
  - In total, 1,762 forms (4,353 tokens) carry at least one name category.
- Single-sign words: 64 forms, 1,772 tokens (e.g. `o` 305, `pa`, `ki`, `pe`). These are mostly abbreviations or adjuncts. They are kept, but you should filter on `n_signs >= 2` for most comparisons.

## Sources
1. **DĀMOS (Database of Mycenaean at Oslo)**, Univ. of Oslo, https://damos.hf.uio.no/ . Content licence: **CC BY-NC-SA 4.0**, as stated on the site footer and on /about/database/. Cite as: Aurora, F. (2015), *DĀMOS (Database of Mycenaean at Oslo). Annotating a fragmentarily attested language*, Procedia – Social and Behavioral Sciences 198, 21–31, doi:10.1016/j.sbspro.2015.07.415.
   - The copy used here is a frozen dump of the DAMOS `ajaxitem/<id>/` JSON records (5,932 records, ids 1–6096), deposited by C. D. Dahl on OSF: https://osf.io/g3fs2/ (`LinearB/DAMOS_raw/DAMOS_raw.zip`, timestamps 2026-08-13).
   - The OSF deposit is redistributed "subject to the terms of the original source", i.e. CC BY-NC-SA. Local copy: `raw/damos_osf/` (zip, SHA256 in `SHA256`, extracted `items/`).
   - I checked that the live endpoint `https://damos.hf.uio.no/ajaxitem/1/` returns the same structure. The live site exposes no lemma or onomastic annotation through this endpoint.
   - **Consequence: the derived TSV is CC BY-NC-SA 4.0 (non-commercial, share-alike, attribution).**
2. **linearb.xyz** (github.com/mwenge/linearb.xyz, commit in `raw/linearb_xyz/COMMIT`). Only `lexicon.js` is used, and only for categories and glosses: 5,499 entries.
   - The glosses ("personal name", "place name"...) appear to come from a Tselentis-style Linear B lexicon. The `interpretations` field quotes the Ventris & Chadwick *Documents* (Docs2) glossary ("anthroponym", "toponym").
   - **No licence is stated in the repo.** The underlying lexicon texts are copyrighted works. Treat the category labels as research annotations, not as redistributable data.
   - The repo's `LinearBInscriptions.js` (5,889 inscriptions) is itself evidently derived from DAMOS: same labels and fields. It served as an independent tokenizer cross-check. Its clean word tokens agree with ours to within ±1 per form (e.g. pa-i-to 47/47, pa-ro 272/271). All other differences are numerals, logograms and Latin editorial words, which we exclude.
3. **Wiktionary via kaikki.org**: Mycenaean Greek, 568 entries, extracted 2026-10-30 from the enwiktionary dump of 2026-10-01. Licence: CC BY-SA 4.0 / GFDL. Local copy: `raw/kaikki_gmy/`. Only a small supplement to the categories (41 proper names).
4. **Manual corrections** (category_source=`manual`):
   - `pu-ro` → toponym (Pylos). The lexicon says "personal name".
   - `a-mi-ni-so` → toponym (Amnisos). The lexicon says personal name, but Docs2 says toponym.

## Tokenization rules
- Lines are split on whitespace, `,` (word divider) and `/`.
- Dropped:
  - line labels and editorial abbreviations (anything containing `.`: `.1`, `sup. mut.`, `vac.`, `vest.`, `lat. inf.`)
  - logograms and adjunct notation (any uppercase letter: `OVIS:m`, `*146`, `TELA;x+TE`), `sigillum=X`, numerals
  - lowercase Latin editorial words that are not valid syllable strings (vacat, deest, supra, qs, sigillum, vestigia, pars, sine, regulis, fragmentum, reliqua, angustum, separatum, graffito, mutila...); the full list is printed by the script
- Underdots, half-brackets `⌞⌟⌜⌝`, quotes (small or superscript writing such as `'me-no'`) and `?` are removed, and flags are recorded.
- Words with `•` (unreadable sign) or a leading or trailing hyphen go to the fragments file.

## Caveats and gaps
- **Category coverage is the main weakness.** 2,336 forms (4,873 tokens) are `unknown`.
  - Most of these are probably personal names, because Mycenaean hapax are mostly anthroponyms. Do not treat `unknown` as "not a name".
  - DAMOS has morphological and lexical annotation online, but it is not in the dump and not available through any public endpoint I found.
  - Aura Jorro's DMic, the authoritative source, is not open.
- Lexicon labels are noisy: whole-entry glosses, homographs, and Docs2 text bleeding across entries. Only the first ~60 characters of each Docs2 interpretation are scanned. Expect errors like the two corrected above. Ethnics are mapped to `toponym`.
- Ambiguous categories are kept as `a|b`. Note that `common` includes month names, occupational terms and so on.
- Joins, duplicates and doublets (e.g. "(= 396)" items) follow DAMOS's item list. A few fragments may be counted twice if DAMOS keeps them as separate items.
- The snapshot is from 2026-08. DAMOS is updated continuously.
- Inscribed stirrup jars and other vases from many sites are included. Sites with few items (MI, HV, MA, etc.) contribute little.
- Erasures are counted in `count` and flagged in `n_erased`. Remove them if you need only final scribal text.
