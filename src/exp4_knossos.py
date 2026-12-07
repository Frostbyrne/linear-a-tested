"""Experiment 4: Are Linear A word forms that recur in Linear B concentrated at Knossos?

If Linear A is the script of a Minoan (non-Greek) language, Linear B scribes at Knossos (Crete) should
record more Minoan personal and place names than scribes on the mainland (Pylos, Thebes, Mycenae).

Statistic: among Linear B forms (>= 2 signs) that equal a Linear A word read with standard values,
the share of their Linear B tokens written at Knossos (KN).
Null A (value permutation): same pipeline under random value maps (frequency-stratified) -> matches
  are chance look-alikes; their KN share reflects only the KN/PY composition of short forms.
Null B (form resampling): random Linear B forms with the same sign-length distribution.
"""
import sys, os, json, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import la_words, lb_value, load_lb_forms, D

SEED = 20261206
N = int(os.environ.get('N_PERM', 5000))


def site_counts(row):
    c = {}
    for part in (row['sites'] or '').split(';'):
        if ':' in part:
            k, v = part.split(':'); c[k] = int(v)
    return c


def main():
    rng = random.Random(SEED)
    words = la_words()
    types = collections.Counter(s for _, _, s in words)
    lb = load_lb_forms(min_signs=2)
    sc = {f: site_counts(r) for f, r in lb.items()}
    signs = sorted({x for t in types for x in t})
    truemap = {s: lb_value(s) for s in signs}
    freq = collections.Counter(x for t in types for x in t)
    order = sorted(signs, key=lambda s: -freq[s]); k = 5
    strata = [order[i * len(order) // k:(i + 1) * len(order) // k] for i in range(k)]

    def matched(vm):
        return {'-'.join(vm[x] for x in t) for t in types} & set(lb)

    def kn_share(forms):
        kn = sum(sc[f].get('KN', 0) for f in forms); tot = sum(sum(sc[f].values()) for f in forms)
        return kn / tot if tot else float('nan'), kn, tot

    def kn_form_share(forms):
        return sum(1 for f in forms if sc[f].get('KN', 0) > 0 and sum(v for s, v in sc[f].items() if s != 'KN') == 0) / max(1, len(forms))

    obs = matched(truemap)
    o_tok, o_kn, o_tot = kn_share(obs)
    res = {'n_matched': len(obs), 'kn_token_share': o_tok, 'kn_tokens': o_kn, 'tokens': o_tot,
           'kn_only_form_share': kn_form_share(obs), 'matched': sorted(obs)}
    # baseline: all LB forms
    allf = list(lb)
    res['baseline_all_lb_kn_token_share'] = kn_share(allf)[0]
    res['baseline_all_lb_kn_only_form_share'] = kn_form_share(allf)

    # Null A
    arrA = []; arrA_f = []
    for _ in range(N):
        vm = {}
        for g in strata:
            v = [truemap[s] for s in g]; rng.shuffle(v); vm.update(zip(g, v))
        m = matched(vm)
        if m:
            arrA.append(kn_share(m)[0]); arrA_f.append(kn_form_share(m))
    # Null B: length-matched random LB forms
    bylen = collections.defaultdict(list)
    for f in allf: bylen[f.count('-') + 1].append(f)
    lens = [f.count('-') + 1 for f in obs]
    arrB = []; arrB_f = []
    for _ in range(N):
        samp = [rng.choice(bylen[L]) for L in lens]
        arrB.append(kn_share(samp)[0]); arrB_f.append(kn_form_share(samp))
    for name, arr, arrf in [('value_perm', arrA, arrA_f), ('length_matched_forms', arrB, arrB_f)]:
        res[name] = {'n': len(arr), 'kn_token_share_mean': sum(arr) / len(arr),
                     'p_token_share': (sum(1 for x in arr if x >= o_tok) + 1) / (len(arr) + 1),
                     'kn_only_form_share_mean': sum(arrf) / len(arrf),
                     'p_kn_only_form_share': (sum(1 for x in arrf if x >= res['kn_only_form_share']) + 1) / (len(arrf) + 1)}
    json.dump(res, open(D('..', 'results', 'exp4_knossos.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != 'matched'}, indent=1))


if __name__ == '__main__':
    main()
