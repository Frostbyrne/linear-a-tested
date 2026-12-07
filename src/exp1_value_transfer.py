"""Experiment 1: Are the Linear B phonetic values of the shared AB signs supported by Linear A itself?

Statistic: number of distinct Linear A word types (>= 2 signs, undamaged, all signs carrying an LB
value) whose LB-value transliteration is an attested Linear B word form (DAMOS).  Separately for
types of length >= 3 (much less likely to match by chance).

Nulls (sign identity -> value map randomised, everything else fixed):
  uniform     : random bijection of the values among the valued AB signs used in Linear A words
  stratified  : values permuted only within 5 frequency strata of Linear A sign frequency
                (keeps "frequent sign <-> frequent value" alignment, so it is the conservative null)

Per-sign test: for each sign s, count matches among types containing s under the true map, then
re-count after swapping s's value with each other sign's value (bijection kept).  p_s is the rank of
the true value among all alternatives.  Benjamini-Hochberg across signs.

Pre-registered expectation (written before running): if the transferred values are broadly right we
expect M >> null under both nulls; per-sign power will only exist for the ~25 most frequent signs.
"""
import sys, os, json, random, collections, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import la_words, lb_value, load_lb_forms, D

SEED = 20261206
N_PERM = int(os.environ.get('N_PERM', 20000))


def main():
    rng = random.Random(SEED)
    words = la_words()
    types = collections.Counter(s for _, _, s in words)
    lb = load_lb_forms(min_signs=2)
    lbset = set(lb)
    signs = sorted({x for s in types for x in s})
    truemap = {s: lb_value(s) for s in signs}
    freq = collections.Counter(x for s, n in types.items() for x in s)

    def matches(vmap, subset=None):
        m2 = m3 = 0
        hit = []
        for t in (subset if subset is not None else types):
            if '-'.join(vmap[x] for x in t) in lbset:
                if len(t) >= 3: m3 += 1
                else: m2 += 1
                hit.append(t)
        return m2, m3, hit

    m2, m3, hits = matches(truemap)
    obs = {'M_all': m2 + m3, 'M_ge3': m3, 'M_2': m2}

    # strata by Linear A frequency
    order = sorted(signs, key=lambda s: -freq[s])
    k = 5
    strata = [order[i * len(order) // k:(i + 1) * len(order) // k] for i in range(k)]

    def perm_uniform():
        vals = [truemap[s] for s in signs]; rng.shuffle(vals)
        return dict(zip(signs, vals))

    def perm_strat():
        vm = {}
        for st in strata:
            vals = [truemap[s] for s in st]; rng.shuffle(vals)
            vm.update(zip(st, vals))
        return vm

    res = {'n_word_tokens': len(words), 'n_types': len(types), 'n_signs': len(signs),
           'n_lb_forms': len(lbset), 'observed': obs, 'n_perm': N_PERM, 'seed': SEED, 'nulls': {}}
    for name, fn in [('uniform', perm_uniform), ('stratified', perm_strat)]:
        dist = {'M_all': [], 'M_ge3': []}
        for _ in range(N_PERM):
            a, b, _ = matches(fn())
            dist['M_all'].append(a + b); dist['M_ge3'].append(b)
        out = {}
        for key, arr in dist.items():
            mu = sum(arr) / len(arr); sd = (sum((x - mu) ** 2 for x in arr) / len(arr)) ** .5
            ge = sum(1 for x in arr if x >= obs[key])
            out[key] = {'mean': mu, 'sd': sd, 'max': max(arr), 'p': (ge + 1) / (N_PERM + 1),
                        'z': (obs[key] - mu) / sd if sd else None}
        res['nulls'][name] = out

    # per-sign leave-one-sign-out value swap test
    persign = []
    for s in signs:
        sub = [t for t in types if s in t]
        if not sub:
            continue
        a, b, _ = matches(truemap, sub)
        true_m = a + b
        alt = []
        for o in signs:
            if o == s: continue
            vm = dict(truemap); vm[s], vm[o] = truemap[o], truemap[s]
            sub2 = [t for t in types if s in t or o in t]
            a2, b2, _ = matches(vm, sub2)
            a1, b1, _ = matches(truemap, sub2)
            alt.append((a2 + b2) - (a1 + b1))   # change in total matches caused by the swap
        worse_or_equal = sum(1 for d in alt if d >= 0)  # swaps that do not lose matches
        p = (worse_or_equal + 1) / (len(alt) + 1)
        persign.append({'sign': s, 'value': truemap[s], 'la_freq': freq[s], 'n_types': len(sub),
                        'matches_true': true_m, 'p_swap': p,
                        'mean_delta_swap': sum(alt) / len(alt)})
    # BH
    ps = sorted(range(len(persign)), key=lambda i: persign[i]['p_swap'])
    m = len(ps); prev = 1.0
    for rank in range(m, 0, -1):
        i = ps[rank - 1]
        q = min(prev, persign[i]['p_swap'] * m / rank); persign[i]['q_bh'] = q; prev = q
    res['per_sign'] = sorted(persign, key=lambda d: d['p_swap'])
    res['matches'] = sorted([{'la': '-'.join(truemap[x] for x in t), 'la_tokens': types[t],
                              'lb_count': int(lb['-'.join(truemap[x] for x in t)]['count']),
                              'lb_category': lb['-'.join(truemap[x] for x in t)]['category'],
                              'lb_sites': lb['-'.join(truemap[x] for x in t)]['sites']}
                             for t in hits], key=lambda d: (-len(d['la']), d['la']))
    os.makedirs(D('..', 'results'), exist_ok=True)
    json.dump(res, open(D('..', 'results', 'exp1_value_transfer.json'), 'w'), indent=1, ensure_ascii=False)
    print(json.dumps({k: res[k] for k in ['n_types', 'n_signs', 'observed', 'nulls']}, indent=1))
    print('signs with q<0.05:', [(d['sign'], d['value'], round(d['p_swap'], 4)) for d in res['per_sign'] if d['q_bh'] < 0.05])


if __name__ == '__main__':
    main()
