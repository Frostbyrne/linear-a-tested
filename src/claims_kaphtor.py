"""Extract kaphtor (Tom di Mino) sign values + lexicon into data/claims/dimino_kaphtor_2026.json.
Usage: python3 -I claims_kaphtor.py <repo_dir> <lexicon.json> <out.json>
Reads data only; never imports or executes anything from the repo."""
import json, sys, re

SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")

def norm(w):
    if w is None:
        return None
    return w.translate(SUB).lower()

repo, lexf, out = sys.argv[1:4]
sv = json.load(open(f"{repo}/data/linear-a/sign_values.json"))
lex = json.load(open(lexf))

sign_values, detail = {}, {}
for name, r in sv["signs"].items():
    p = r.get("primary")
    if p:
        val = (p.get("consonant") or "") + (p.get("vowel") or "")
        conf = p.get("confidence")
    else:
        val = (r.get("consonant") or "") + (r.get("vowel") or "")
        conf = r.get("confidence")
    if r.get("reading"):
        reading = r["reading"]
        if r.get("sign_type") == "vc_syllable":
            val = reading.lower()
    else:
        reading = None
    lb = r.get("linear_b") or {}
    lbv = lb.get("value") if isinstance(lb, dict) else None
    key = norm(name)
    sign_values[key] = val
    detail[key] = {
        "ab_number": r.get("ab_number"),
        "value": val,
        "reading_field": reading,
        "confidence": conf,
        "linear_b_value": lbv,
        "differs_from_linear_b": (lbv is not None and norm(lbv).replace("2", "").replace("3", "") != val.lower()) or lbv is None,
        "alternates": r.get("alternates"),
    }

prop = sv["resolution_summary"]["proposed"]
proposed = {k: [e["entry"] if isinstance(e, dict) else e for e in v]
            for k, v in prop.items() if isinstance(v, list)}
resolved = {k: sv["resolution_summary"][k] for k in ("phonemic", "logograms", "fractions")}

lexicon = []
for e in lex["entries"]:
    cog = e.get("cognates")
    lexicon.append({
        "la": norm(e["word"]),
        "target": e.get("reading"),
        "gloss": e.get("meaning"),
        "root": e.get("root"),
        "language_layer": e.get("language_layer"),
        "tier": e.get("confidence"),
        "confidence_score": e.get("confidence_score"),
        "tags": e.get("tags"),
        "attestations": e.get("attestations"),
        "source": e.get("source"),
        "cognates": cog,
    })

rec = {
    "claim": "Linear A is a Central (Northwest) Semitic language; 'kaphtor' decipherment by Tom di Mino",
    "citation": "di Mino, T. (2026). kaphtor: a decipherment of Linear A as Central Semitic. Plasma AI, GitHub repository plasma-ai/kaphtor. Reported in GreekReporter 30 Jul 2026 and 13 Aug 2026.",
    "url": "https://github.com/plasma-ai/kaphtor",
    "press": ["https://greekreporter.com/2026/07/30/ai-engineer-claim-decipher-linear-a/",
              "https://greekreporter.com/2026/08/13/ai-engineer-claim-linear-a-minoans-semitic-language/"],
    "language": "Central Semitic (with Hurrian, Egyptian, Anatolian loan layers)",
    "licence": "data CC BY 4.0, code Apache-2.0; corpus layer builds on SigLA (CC BY-NC-SA 4.0) and lineara.xyz (no licence)",
    "snapshot": "git ced06715be29c18ffaa8f2ae7f49010c63763d36; lexicon.json sha256 b56eb4d5...",
    "sign_values": sign_values,
    "sign_values_detail": detail,
    "proposed_values_headline": proposed,
    "resolved_values_headline": resolved,
    "lexicon": lexicon,
    "notes": ("Snapshot of repo HEAD ced0671 (2026-12-06). Press (Jul/Aug 2026) cited 40 sign values and a 408-word lexicon; "
              "the repo now has 42 values (5 resolved + 37 proposed, plus 14 fraction values) and 797 lexicon entries "
              "(19 CONFIRMED, 79 PROBABLE, 294 CANDIDATE, 405 SPECULATIVE). sign_values gives di Mino's primary value for every "
              "syllabogram (Linear B values retained for most; j written y). proposed_values_headline is the author's own list of "
              "non-Linear-B proposals. Lexicon 'target' is the phonetic reconstruction; 'tier' is the author's confidence. "
              "Includes personal names (tags) and non-Semitic layers; filter by language_layer/tier for tests."),
}
json.dump(rec, open(out, "w"), ensure_ascii=False, indent=1)
print(len(sign_values), "signs;", len(lexicon), "lexicon entries;",
      sum(len(v) for v in proposed.values()), "proposed headline values")
