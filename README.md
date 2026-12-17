# Linear A, tested

**Can the language of Minoan Linear A be identified by comparing its words with candidate languages?
With the surviving corpus, no — and we can show how much text it would take.**

Write-up: **https://frostbyrne.github.io/linear-a-tested/**

This repository is a reproducible framework that holds Linear A decipherment claims to statistical controls,
calibrated on Linear B, where the answer (Greek) is known.

## Headline results

| # | Result | Evidence |
|---|--------|----------|
| 1 | Linear B sound values carry over to Linear A. This independently replicates Zolden 2026. | 11 Linear A words of 3+ signs match attested Linear B words, against ≈1.7 expected under frequency-preserving random value maps (z≈7, p<5e-5). Context alone also recovers known values well above chance (leave-one-out, p≈0.003). |
| 2 | A pre-registered vocabulary-matching test finds Greek in Linear B decisively. Its specificity is calibrated against 20 unrelated lexicons. | Greek z≈8.4; every control \|z\|≤2.2 ([PREREGISTRATION.md](PREREGISTRATION.md)). |
| 3 | At Linear A's size, the same test finds Greek in only 7 of 20 trials, even with perfect sign values. With 20% wrong values it finds it in 0 of 20. 80% power needs about 5× more readable text with perfect values, or roughly 10–20× with 20% wrong values (16/20 at 10×, 17/20 at 20×). | Power analysis on Linear B samples matched to the readable Linear A corpus. Control false positives: 2 in 1,820 tests. |
| 3b | Lexicon size is a second bottleneck. With a random 3,000-entry Greek lexicon, even the whole Linear B corpus does not reveal Greek, and with 10,000 entries it does so in 2 of 10 trials. Open lexicons for Hittite, Luwian, Hurrian, Akkadian and Etruscan have 17 to 560 entries. | `results/exp3_lexsize_*.json` |
| 4 | No language passes for Linear A, under the standard values, Di Mino's 2026 Semitic values, or Revesz's 2017 Ugric values. Linear A has no exact match of 4+ syllables with any of the 13 small ancient lexicons (Akkadian, Aramaic, Hittite, Luwian, Hurrian, Etruscan, ...) under any of the three maps. For lexicons that small, no verdict is possible either way. A leave-one-out null flags Hittite and Old Persian on Greek Linear B from one chance match each. | `results/exp3_LA_*_m4.json`, `results/exp3_loo_*.json` |
| 5 | Lenient methods manufacture false affiliations. This covers 3-syllable matching, bigram nulls and consonant-root (skeleton) matching. | On Linear B, which is Greek, 3-syllable matching flags Hungarian, Sanskrit and Tamil. Skeleton matching makes it look Semitic (Aramaic z≈6, Akkadian 5), and more Basque (8.9), while Greek scores −1. Under Di Mino's map, skeleton matching makes several Semitic lexicons "significant", but Basque scores higher than all of them. |

**Bottom line:** under **unanchored bare-form lexical matching** (comparing readable Linear A words with whole
dictionaries, the design most published claims rely on), the corpus cannot currently support any language
affiliation (Semitic, Anatolian, Greek, Uralic or other) statistically. We have **not** tested anchored designs,
i.e. lexical tests restricted to words whose meaning is fixed in advance by logograms, arithmetic or context (such as
the kaphtor project's Tests D, I, J and K). Our results say nothing for or against them. Such designs can in
principle have far more power, provided the anchors are chosen before the data are seen, multiple comparisons
across tests are controlled, and the Linear B calibration is shown to transfer to Linear A. Beyond lexical
matching, a real advance needs more text (new finds) or other evidence such as bilinguals, metrology or onomastics
in Linear B records.
(Narrowed 2026-12-17 after discussion on [plasma-ai/kaphtor#3](https://github.com/plasma-ai/kaphtor/issues/3); the
earlier wording said "any lexical decipherment", which over-generalised from the tests we ran.)

Companion project: [Proto-Elamite, tested](https://github.com/Frostbyrne/proto-elamite-tested). It tests which signs go with which numeral system on held-out tablets.

## Corrections

**2026-12-07: claimed sign values were re-spelled across sign boundaries (fixed).** Reported by the author of
kaphtor on [plasma-ai/kaphtor#3](https://github.com/plasma-ai/kaphtor/issues/3). For *claimed* value maps (Di Mino,
Revesz), `exp3_tribunal.py` joined a word's values with no separator and re-spelled the whole string. Vowels then
merged across sign boundaries (`ma-ri-re-i` became `ma-ri-re`, `ka-ri-*310-i` became 3 syllables), and some words fell
below the 4-syllable cut. The standard (Linear B) map and the Linear B control were never affected. Two signs
(`*21f`, `*28b`) and `*118` were also dropped from Di Mino's map by a digit-only filter.

Fix: each claimed sign is now spelled on its own, and sign-final consonants (e.g. `*310 = in`) carry onto the next
sign (`src/exp3_tribunal.py: respell_signs, claim_types`). The three dropped signs are kept, including in
multi-sign groups the corpus classes as logograms. All claimed-map results were regenerated.

What changed:
- **The decisions did not change.** Under the pre-registered ≥4-syllable test, no language passes for Linear A under
  Di Mino's or Revesz's map, as before.
- **Di Mino's map:** readable ≥4-syllable word types went from 166 to 180. The one Basque match cited in the
  limitations as "Basque z = 6.3" (`a-na-ki-ta`, Basque *anarkista*) was an artifact of the bug and is gone (K = 0).
- **Revesz's map:** readable ≥4-syllable types went from 73 to 76. No exact matches, before or after.
- **New arms, as committed on kaphtor#3** (`results/corrected_2026-12-07/`):
  - a strict arm (only values identical to Linear B), a tier arm (values the author rates ≥ 0.7, plus Linear B
    values) and the full map;
  - 2- and 3-syllable cut-offs;
  - a larger Semitic lexicon of 9,651 forms (10,416 in v1.0.2; see below) built from kaphtor's CC BY 4.0 `semitic_roots.json`
    (`data/lexicons_extra/SemiticRootsKaphtor.tsv`; not one of the 21 pre-registered lexicons).

  At ≥4 syllables, the Semitic-roots lexicon has 1 match (`ku-pa-na-tu`, Akkadian *gubnatu*) against 0.30
  expected (p = 0.28) under the full and tier maps, and 0 under the strict map. No lexicon reaches p < 0.01 there.
  At 2 and 3 syllables, many unrelated lexicons beat the null: 16–17 of 22 at p < 0.01 at 2 syllables, with Greek
  and Hungarian highest. Semitic ranks 15th–16th of 22 by z at 2 syllables and 9th–11th of 15 at 3, so short-word
  matching shows no Semitic-specific signal. It mainly shows that the pseudo-lexicon null is too lenient for short
  words.
- **v1.0.3, same day: the Semitic-roots extractor was ingesting editorial text (fixed).** Also reported on kaphtor#3.
  In v1.0.2, 525 lexicon rows kept editorial markers (`=`, parentheses, `:`, `V` placeholders), e.g. `=ab-nV` and
  `=ka:`. Editorial words, dialect labels and scholar names were also taken as Semitic forms (`Akkadogram`,
  `Ancient`, `Bonechi`, `AHw.`, `Amarna:`).

  Fix (`src/build_semitic_roots_lexicon.py`, tests in `tests/`):
  - citation and comment parentheses are stripped, but optional letters are kept (`(ʾa-)dām` → `ʾa-dām`);
  - tokens with capitals, periods, digits, `=`, `:` or `V` placeholders are dropped;
  - English words are dropped, using a stoplist and a vocabulary learned from the file's own English glosses.

  The lexicon now has 9,651 forms, 745 of them with 4+ syllables. Re-run results: the 4-syllable Semitic count is
  unchanged (1 match, *gubnatu*, p = 0.28; 0 in the strict arm). At 2–3 syllables the Semitic-roots lexicon still
  ranks 9th–16th, while Greek and Hungarian stay highest. No conclusion changed. The LICENSE now lists the derived
  lexicon under CC BY 4.0, and `.zenodo.json` declares the archive's mixed licences instead of MIT only.
- **Skeleton-mode asymmetry (also raised on kaphtor#3): confirmed, not yet changed.** Lexicon skeletons keep every
  consonant of the source word, while corpus skeletons come from Aegean spellings that drop final and
  pre-consonantal consonants. Only one extra final consonant is tolerated, so skeleton matching under-counts.
  Skeleton mode is descriptive only and is never used for a decision.

## Repository map

- `src/corpus.py` — canonical corpus from lineara.xyz. Sign identities come from Unicode, and the AB21/AB22
  correction is applied (Tsirkas 2026).
- `src/exp1_value_transfer.py` — Linear B value-transfer permutation test.
- `src/exp2_context.py` — context (PMI) test, leave-one-out value recovery, and calibrated proposals for unvalued signs.
- `src/aegean_spell.py` — renders any romanized word in Linear-B-style CV spelling, using one rule set for all languages.
- `src/exp3_tribunal.py` — the affiliation tribunal: exact analytic phonotactic null, positive control, power analysis, and
  claim value maps.
- `src/exp4_knossos.py` — tests whether the Linear A/B shared forms are enriched at Knossos.
- `src/exp5_kuro.py` — KU-RO arithmetic audit and a fraction-value test.
- `src/exp7_unvalued.py` — assigns values to unvalued signs by Linear B name matching. On signs with known values it is right in only 3 of 28 calls, so it is reported as a negative result.
- `src/exp8_commodity.py` — tests which words are tied to which commodities. The known SA-RA2/grain association is recovered, and nothing new survives.
- `src/exp9_anneal.py` — simulated-annealing decipherment that treats the script as a cipher. It fails its positive control: on Linear B it does not recover the known values even with a Greek lexicon, and on Linear A its restarts disagree.
- `src/exp6_morphology.py` — edge-alternation test. It failed its positive control and is reported only as a negative.
- `src/report.py` — builds `docs/index.html` from `results/`.
- `data/` — corpus, Linear B word list, encoded lexicons, and the claim value maps with citations (`data/claims/`).
- `.github/workflows/experiments.yml` — reruns everything on GitHub Actions.

## Reproduce

```bash
python -I src/corpus.py
N_PERM=20000 python -I src/exp1_value_transfer.py
N_PERM=1000  python -I src/exp2_context.py
NGRAM=3 python -I src/exp3_tribunal.py --corpus LB --minsyl 4 --out results/lb.json       # positive control
NGRAM=3 python -I src/exp3_tribunal.py --corpus LA --map data/claims/dimino_kaphtor_2026.json --minsyl 4 --out results/dm.json
NGRAM=3 python -I src/exp3_tribunal.py --corpus LBs --mult 1 --scramble 0 --reps 20 --minsyl 4 --out results/power.json
python -I src/report.py
```

The code uses only the Python standard library (3.10+). Every random process is seeded.

## Testing your own decipherment

Put a JSON with `sign_values` (keys are AB/A numbers such as `AB08` or `*301`, or Linear B value names) into
`data/claims/`, and a lexicon (`source<TAB>spelling`, generated by `src/build_lexicons.py`) into `data/lexicons/`.
Then run `exp3_tribunal.py --map your.json`. A claim deserves attention only if its language passes the
pre-registered rule and beats the control panel, and the power analysis shows the corpus could have detected it.

## Credits and licences

The corpus derives from GORILA (Godart & Olivier) via lineara.xyz. Linear B data comes from DĀMOS (F. Aurora, CC BY-NC-SA 4.0)
and the lexicons from Wiktionary via kaikki.org (CC BY-SA 4.0). The AB21/22 correction is from C. Tsirkas, and the value-transfer and
onomastic tests replicate Zolden & Claude 2026 (DecipherLinearA). The claims tested are T. Di Mino's *kaphtor* (2026, CC BY 4.0) and
P. Revesz (2017, WSEAS Trans. Inf. Sci. Appl. 14). Code is MIT and data keeps its source licences; see [LICENSE](LICENSE). Built with AI assistance (Claude).
Cite via [CITATION.cff](CITATION.cff). The repository is permanently archived by Software Heritage as [swh:1:snp:eee98c298127d8708537995fe483907d09f7f119](https://archive.softwareheritage.org/swh:1:snp:eee98c298127d8708537995fe483907d09f7f119).
