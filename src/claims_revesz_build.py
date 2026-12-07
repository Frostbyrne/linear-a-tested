"""Build data/claims/revesz_2017_west_ugric.json from parsed Table 13 rows (stdin) + hand-transcribed Table 12.
Usage: python3 -I claims_revesz_parse.py ... | python3 -I claims_revesz_build.py <out.json>"""
import sys, json
rows = json.load(sys.stdin)
out = []
for r in rows:
    g = r["gloss"] or ""
    if g in ("Meaning",) or not r["la"] and g in ("(sun god)",):
        continue
    if g in ("(indefinite", "case)"):
        r["gloss"] = "IMP. mood (indefinite case)"
    if g == "(father)":
        r["gloss"] = "ancestor (father)"
    if g == "god":
        r["gloss"] = "god (sun god)"; r["target"] += "; istenHungarian (god)"
    if g == "star" and "Sun" in r["target"]:
        r["target"] = r["target"].split("; Sun")[0].replace("Sun", "").strip()
    if g == "shine":
        r["target"] = "cf. light"
    if g == "shine-IMP":
        r["gloss"] = "shine-IMP 3rd SG"
    if r["revesz_translit"].startswith("cf."):
        r["target"] = r["revesz_translit"]; r["revesz_translit"] = ""
    out.append({"la": r["la"], "target": r["target"], "gloss": r["gloss"],
                "revesz_translit": r["revesz_translit"] or None,
                "sign_ids_from_pdf_glyphs": r["sign_ids"],
                "source_table": "Table 13, pp. 323-326"})

# Table 12 (p. 320), transcribed by hand from pdftotext -layout; keys = GORILA numbers as printed.
grid = {"AB712?": "a (printed '712')", "AB55": "e", "AB13": "i", "AB17": "j(i)", "AB26": "u", "AB29": "u",
        "A344": "ai/aj", "AB24": "je", "A363": "je", "AB06": "ji", "A314": "ju",
        "AB44": "ka", "AB60": "xa (k/g/x row, a)", "AB57": "ke", "AB67": "ki", "AB28": "ku",
        "AB73": "mi", "AB23": "mu",
        "AB37": "na (also printed in ti cell with a Linear B glyph; conflict in source)", "AB45": "na",
        "AB27": "ne", "AB30": "ni", "AB34": "in (n row, i col; dictionary writes 'in')", "A310": "in",
        "AB41": "ŋ (n row, palatal col)", "AB81": "ŋ (n row, palatal col)", "AB80": "nu",
        "AB10": "pa", "AB54": "wa", "AB08": "fe/pe", "AB40": "wi/pi", "A302": "pj (printed '344' but glyph is A302)",
        "AB69": "pu", "A648": "pu",
        "AB38": "la/al", "AB39": "le", "AB50": "li", "AB53": "ri", "AB77": "λ (palatal l)", "AB78": "λ (palatal l)", "AB59": "lu",
        "AB56": "za/sa", "AB04": "se", "AB07": "es/se", "A301": "ʃe", "AB47": "zi", "AB58": "su (sa in se-sa 'grow')", "AB122": "su",
        "AB31": "ta", "AB16": "te", "AB03": "ɟ (t row, palatal col)", "AB01": "tu"}
simple = {k: v.split(" ")[0] for k, v in grid.items()}
rec = {
 "claim": "Minoan is a West-Ugric (Uralic) language related to Hungarian and Hattic; Linear A read with a new phonetic grid derived by feature-based similarity to Carian, Old Hungarian, Cypriot and Cretan Hieroglyphic signs.",
 "citation": "Revesz, P. Z. (2017). Establishing the West-Ugric Language Family with Minoan, Hattic and Hungarian by a Decipherment of Linear A. WSEAS Transactions on Information Science and Applications 14: 306-335 (E-ISSN 2224-3402).",
 "url": "https://wseas.com/journals/isa/2017/a605909-068.pdf",
 "language": "Minoan as West-Ugric (Uralic)",
 "sign_values": simple,
 "sign_values_annotated": grid,
 "lexicon": out,
 "notes": ("sign_values from Table 12 (p. 320), transcribed by hand from pdftotext layout output, keyed by the GORILA number printed "
           "in each grid cell; most values DIFFER from Linear B (e.g. AB08 a->fe, AB31 sa->ta, AB60 ra->xa, AB13 me->i, AB06 na->ji). "
           "Grid uses only vowels a,e,i,u (no o) and consonant classes (k/g/x, p/f/w/v, r/l, s/ʃ/z, t/d); value letters chosen as in "
           "Revesz's own transliterations in Table 13. Lexicon from Table 13: 'la' is the standard Linear-B-value transliteration computed "
           "from the Unicode Linear A code points in the PDF text (so e.g. a-sa-sa-ra-me 'chief queen' = Revesz fe-ta-ta-xa-i); "
           "'revesz_translit' is Revesz's own reading. Known source inconsistencies: AB37 glyph is read 'na' in the dictionary while 'ti' "
           "is written with the Linear B B037 glyph; the 'pj' sign is labelled 344 but encoded as A302 (also the OIL logogram); AB58 read "
           "su and sa. Row-meaning continuation lines were re-attached by hand (IMP. mood (indefinite case), ancestor (father)). "
           "Translations of 28 inscriptions (Figs. 3-7) not extracted. Not obtained: Revesz's later papers (e.g. 2016 Cretan Script Family "
           "tree, 2017 'Minoan and Finno-Ugric regular sound changes'); core.ac.uk copies are behind a bot challenge.")
}
json.dump(rec, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
print(len(out), "lexicon rows;", len(simple), "sign values")
