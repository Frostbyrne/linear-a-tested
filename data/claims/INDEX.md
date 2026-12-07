# Linear A decipherment claims (machine-readable)

Collected 2026-12-06. Each JSON has the fields claim, citation, url, language, sign_values, lexicon and notes. `la` is a lowercase, hyphenated transliteration using Linear B values. Raw downloads are in `raw/claims/<name>/`. The extractors are `src/claims_kaphtor.py`, `src/claims_revesz_parse.py` and `src/claims_revesz_build.py`.

| File | Claim | Sign values | Lexicon | Source quality |
|---|---|---|---|---|
| dimino_kaphtor_2026.json | di Mino: Central Semitic | 86 syllabograms (primary values) + 48 headline non-LB proposals (16 phonemic, 21 logogram, 11 fraction) | 797 (19 CONFIRMED / 79 PROBABLE / 294 CANDIDATE / 405 SPECULATIVE) | Primary: repo HEAD ced0671; data CC BY 4.0, code Apache-2.0 |
| revesz_2017_west_ugric.json | Revesz: Minoan = West-Ugric (Uralic) | 52 (Table 12 grid; mostly differ from LB) | 120 (Table 13) | Primary: WSEAS open-access PDF; grid transcribed by hand |
| vallance_janke_2025_anatolian_protogreek.json | Vallance Janke 2025: libation texts are Anatolian proto-Greek | *301 = no | 73 | Primary: XJTLU-hosted monograph PDF |
| finkelberg_1990_luwian.json | Finkelberg: libation formula is Anatolian/Luwian (includes Palmer's tanuati) | none (LB values) | 21 (mostly morphemes and particles) | Primary: Minos open-access PDF |
| gordon_1966_via_kaphtor.json | Gordon: Northwest Semitic | none | 12 | SECONDARY (kaphtor's first_proposed_by) |
| misc_earlier_via_kaphtor.json | Woudhuizen 2016, Peruzzi 1958, Steiner 1992 | none | 4 | SECONDARY |
| corpus_correction_ab21_ab22.json | Tsirkas: AB21/AB22 inversion in the Douros/lineara.xyz corpus (14 docs, 18 sites) | n/a | n/a | Primary: repo data/divergences.json D4 |

## Caveat: our corpus is affected
`data/lineara.json` (lineara.xyz format) has the uncorrected readings at all checked D4 sites, for example HT20 `*21M` and ZA9 `*22F`×2. The bundled corpora in pyaegean and linearaworkbench have them too. Fix this before any livestock or AB21/AB22 statistics.

## Not obtained
- Nepal & Perono Cacciafoco 2024 (Information 15(2):73, doi:10.3390/info15020073): MDPI returns 403 to automated requests. Needs a manual download.
- Petrosyan 2026: only a GreekReporter guest essay (15 Jan 2026). It makes no explicit sign-value or word claims, so there is nothing to test.
- Gordon 1966 and Best (1972 onward), primary texts: not accessed (books). The Gordon list is secondary only.
- Facchetti & Negri (Creta Minoica 2003, Tyrsenian): book, not accessed.
- Palmer 1958 (TPS, paywalled): only the reading Finkelberg cites.
- Revesz's other papers: core.ac.uk copies sit behind a bot challenge.
