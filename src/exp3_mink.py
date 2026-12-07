"""For each (value map, lexicon), the minimum number of exact >=4-syllable matches Linear A would need for the
lexicon to clear the Bonferroni threshold of the pre-registered rule (first condition only).  Makes explicit
how demanding the test is for small lexicons (review finding, 2026-12-07)."""
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from exp3_tribunal import (load_lexicon, lex_keys, reduce_types, units, analytic_null, la_types, standard_map,
                           claim_map, ROOT)
from aegean_spell import spell

THR = 0.05 / 21


def main():
    langs = sorted(f[:-4] for f in os.listdir(os.path.join(ROOT, 'data', 'lexicons')))
    maps = {'standard': None, 'dimino_kaphtor_2026': 'data/claims/dimino_kaphtor_2026.json'}
    out = {}
    for name, path in maps.items():
        if path is None:
            types = la_types(standard_map(), 4)
        else:
            raw = la_types(claim_map(os.path.join(ROOT, path)), 4, sep='')
            types = collections.Counter({spell(w): n for w, n in raw.items() if spell(w)})
        cset = sorted(k for k in reduce_types(types, 'exact') if k and len(units(k, 'exact')) >= 4)
        rows = {}
        for lang in langs:
            keys = lex_keys(load_lexicon(lang), 'exact')
            n4 = sum(1 for k in keys if len(k.split('-')) >= 4)
            pk, mu, sd, pmf = analytic_null(keys, 'exact', cset)
            tail = 0.0; need = None
            for K in range(len(pmf) - 1, -1, -1):
                tail += pmf[K]
                if tail >= THR:
                    need = K + 1 if K + 1 < len(pmf) else None; break
            if n4 == 0: need = None   # no long entries: cannot match at all
            rows[lang] = {'lexicon_entries_ge4': n4, 'null_mean': mu, 'matches_needed': need}
            print(name, lang, n4, round(mu, 2), need, flush=True)
        out[name] = {'corpus_types_ge4': len(cset), 'lexicons': rows}
    json.dump(out, open(os.path.join(ROOT, 'results', 'exp3_LA_matches_needed.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
