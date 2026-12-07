# Pre-registration: affiliation tribunal protocol (frozen before any Linear A lexicon test)

Frozen: 2026-12-07 (UTC), commit containing this file. Calibration was done ONLY on the Linear B
positive control (results/exp3_LB_control*.json). No Linear A result had been computed with
exp3_tribunal.py when this was written.

## Primary protocol "P4"
- Matching: exact reduced-syllable identity (src/aegean_spell.py), corpus word types with >= 4 syllables,
  undamaged, all signs valued under the value map being tested.
- Null: analytic phonotactic pseudo-lexicon from the lexicon's own syllable TRIGRAM chain, with the same
  size and length histogram (exp3_tribunal.analytic_null, NGRAM=3).
- Decision rule: a language "passes" only if p < 0.05 / (number of lexicons tested) AND its z exceeds the
  largest z among the unrelated-language control panel for the same corpus and value map.
- Calibration on Linear B (full DAMOS corpus): Greek z = 8.1 (p ~ 1e-13); all 18 other lexicons |z| <= 2.1.

## Secondary / descriptive
- minsyl = 3 and bigram nulls are reported but are NOT used for decisions (they produced false
  positives for unrelated languages on Linear B: Basque z=5.1, Nahuatl 4.3, Tamil 4.0).
- Skeleton (consonant-root) matching is reported but NOT used for decisions: on Linear B it fails to
  detect Greek at all (z = -5.4).

## Value maps to be tested on Linear A
1. standard Linear B values; 2. Di Mino 2026 (kaphtor) map; 3. Revesz 2017 map; 4. any other claim map
in data/claims/ with explicit sign values. Each against every lexicon in data/lexicons/.

## Power analysis (to be run alongside)
Linear B subsampled to the Linear A valued-token count, with 0/10/20/30/50% of sign values scrambled,
20 replicates each: the fraction of replicates in which Greek passes P4 = the power the Linear A corpus
would have to detect a true relative with a lexicon of that quality.

## Addendum (2026-12-07): deviations after the freeze, all disclosed
1. Two lexicons were added after the freeze, Luwian (57 entries) and Hurrian (17), both from Wiktionary. Sumerogram and
   Akkadogram entries were also removed from the Hittite lexicon (313 → 297). The Bonferroni divisor is therefore 21, not 19.
   A local run on Linear A with the original 19 lexicons, made before this change, reached the same decision: no language passes for
   any value map.
2. Power analyses for corpus size (2×–20×) and lexicon size (300–10,000 entries) were added after the freeze, as
   exploratory extensions. They use the same decision rule.
3. Linear A sexed animal signs (*21F, *22M and similar) are treated as logograms, not syllabograms, and the AB21/AB22 correction
   (Tsirkas 2026) was applied before any tribunal run on Linear A.
4. The false-positive figures quoted above (Basque 5.1, Nahuatl 4.3, Tamil 4.0, Greek skeleton −5.4) come from the pre-freeze
   **bigram** null run, restored as `results/exp3_LB_control_bigram_m3_prefreeze.json`. Under the trigram null the
   corresponding minsyl=3 values are Hungarian 8.8, Sanskrit 6.8, Tamil 6.1, Basque 4.5 (exact), and Greek skeleton −1.0. The conclusion is
   unchanged: minsyl=3 and skeleton modes are not specific.
5. Claim value maps were added after the freeze (commit 7aad4da). Claimed phonemic values are concatenated and re-spelled with
   `aegean_spell.spell()`, the same rules applied to lexicons.
6. After an independent code review (2026-12-07), `reduce_translit` was changed so that the diphthong signs (ai, au, a3, ra3)
   and the absent CV combinations (zu → su, ...) are reduced exactly as `spell()` writes them; previously such words could
   never match. All tribunal results were re-run. The Monte-Carlo check (`--R`) now uses the same n-gram order as the analytic null.
7. Sensitivity analysis added after the review: a leave-one-out null (`NULL_LOO=1`) was run for the 13 small lexicons
   (`results/exp3_loo_*.json`). It is anti-conservative: on Linear B (Greek) it lets single chance matches with Hittite and Old Persian
   pass. On Linear A there are no exact 4+-syllable matches with any small lexicon under any value map, so no decision
   changes. `results/exp3_LA_matches_needed.json` (minimum matches for significance, computed over non-matching words) is kept for
   reference only.
