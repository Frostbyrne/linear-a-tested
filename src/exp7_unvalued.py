"""Experiment 7: can Linear B onomastics assign values to Linear A signs that have no agreed value?

For an unvalued sign s and candidate value v (every Linear B syllabic value), read every undamaged
Linear A word containing s with standard values elsewhere and v for s; count distinct words that become
attested Linear B forms (DAMOS, >= 2 signs) -> M(s, v).  Null: the distribution of M(s, .) over all
candidate values (a value chosen at random).  Statistic: max_v M(s, v); its p-value = probability that the
best of |V| random-value draws reaches it, estimated by assigning each word's s-slot a random value
per draw is NOT equivalent, so we use the exact rank logic below plus a calibration on VALUED signs:

Calibration (held-out): pretend each valued sign with >= 3 word types is unvalued, run the identical
procedure, and record whether the true LB value is (a) the unique argmax, (b) in the argmax set.
This gives the method's accuracy when it makes a call, which is what a proposal for an unvalued
sign inherits.
"""
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_corpus, lb_value, load_lb_forms, D


def main():
    lb = set(load_lb_forms(min_signs=2))
    values = sorted({f2 for f in lb for f2 in f.split('-') if not f2.startswith('*')})
    words = set()
    for r in load_corpus():
        for t in r['tokens']:
            if t['t'] == 'word' and '?' not in t['s'] and len(t['s']) >= 2:
                words.add(tuple(t['s']))

    def scores(s, known):
        """M(s, v) for all v; words must have every other sign valued."""
        ws = [w for w in words if s in w and all(x == s or x in known for x in w)]
        out = {}
        for v in values:
            m = set()
            for w in ws:
                f = '-'.join(v if x == s else known[x] for x in w)
                if f in lb: m.add(w)
            out[v] = m
        return ws, out

    std = {}
    for w in words:
        for x in w:
            if lb_value(x): std[x] = lb_value(x)

    def call(sc):
        best = max(len(m) for m in sc.values())
        arg = [v for v, m in sc.items() if len(m) == best]
        # p: chance that a random value gets >= best matches (per-sign empirical), Bonferroni-free rank info
        p_rand = sum(1 for m in sc.values() if len(m) >= best) / len(sc)
        return best, arg, p_rand

    # calibration on valued signs
    calib = []
    for s in sorted(std):
        known = {k: v for k, v in std.items() if k != s}
        ws, sc = scores(s, known)
        if len(ws) < 3: continue
        best, arg, p = call(sc)
        if best == 0: continue
        calib.append({'sign': s, 'true': std[s], 'n_words': len(ws), 'best': best, 'argmax': arg,
                      'true_matches': len(sc.get(std[s], ())), 'unique_correct': arg == [std[s]], 'in_argmax': std[s] in arg})
    made = [c for c in calib if len(c['argmax']) == 1]
    res = {'calibration': {'signs_tested': len(calib), 'unique_calls': len(made),
                           'unique_calls_correct': sum(c['unique_correct'] for c in made),
                           'calls_with_best_ge2': sum(1 for c in made if c['best'] >= 2),
                           'calls_with_best_ge2_correct': sum(1 for c in made if c['best'] >= 2 and c['unique_correct']),
                           'rows': calib}}
    # unvalued signs
    unval = sorted({x for w in words for x in w if x not in std})
    props = []
    for s in unval:
        ws, sc = scores(s, std)
        if not ws: continue
        best, arg, p = call(sc)
        props.append({'sign': s, 'n_readable_words': len(ws), 'best': best, 'argmax': arg if best else [],
                      'matches': {v: ['-'.join(v if x == s else std[x] for x in w) for w in sorted(sc[v])] for v in arg} if best else {}})
    res['unvalued'] = sorted(props, key=lambda d: -d['best'])
    json.dump(res, open(D('..', 'results', 'exp7_unvalued.json'), 'w'), indent=1)
    c = res['calibration']
    print({k: v for k, v in c.items() if k != 'rows'})
    for r in c['rows']:
        if len(r['argmax']) == 1: print('  calib', r['sign'], r['true'], r['best'], r['argmax'], r['true_matches'])
    for p in res['unvalued'][:15]: print(p['sign'], p['n_readable_words'], p['best'], p['argmax'][:6], list(p['matches'].values())[:2])


if __name__ == '__main__':
    main()
