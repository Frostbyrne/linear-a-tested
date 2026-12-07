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
