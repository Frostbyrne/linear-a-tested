"""Experiment 2: context (PMI) test of sign values, leave-one-out value recovery, and value
proposals for unvalued Linear A signs.

Linear B syllable-bigram statistics (word types from DAMOS, '#' = word boundary) define
PMI(a,b) = log P(a,b) / (P(a,.) P(.,b)), with add-alpha smoothing.  PMI removes plain frequency, so a
sign is scored on WHO ITS NEIGHBOURS ARE and WHERE IN THE WORD IT STANDS, not on how common it is.

For a Linear A sign s and candidate value v:
    score(s=v) = sum over occurrences of s in Linear A words (>=2 signs, undamaged)
                 of PMI(left, v) + PMI(v, right)
where left/right are the neighbouring signs read with their standard LB values (or '#').  Neighbours
that are unvalued or s itself are skipped.

(a) Global: S(map) = sum_s score(s=map[s]); compared with uniform and frequency-stratified permutations.
(b) Leave-one-out recovery: for each valued sign with >= MINF occurrences, rank its true LB value
    among ALL candidate LB values by score.  Accuracy compared with a label-permutation null.
(c) Proposals: the same ranking for unvalued signs (A3xx, *18, *22, *34, *47, *49, *79, ...).
"""
import sys, os, json, random, collections, math, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_corpus, lb_value, D

SEED = 20261206
N_PERM = int(os.environ.get('N_PERM', 2000))
MINF = int(os.environ.get('MINF', 8))
ALPHA = 0.5


def lb_bigrams():
    big = collections.Counter()
    with open(D('linearb_words.tsv'), encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            syl = row['form'].split('-')
            if len(syl) < 2 or any(x.startswith('*') for x in syl):
                continue
            seq = ['#'] + syl + ['#']
            for a, b in zip(seq, seq[1:]):
                big[(a, b)] += 1
    return big


class PMI:
    def __init__(self, big):
        self.L = collections.Counter(); self.R = collections.Counter()
        for (a, b), n in big.items():
            self.L[a] += n; self.R[b] += n
        self.big = big; self.N = sum(big.values())
        self.vocab = sorted(set(self.L) | set(self.R))
        self.V = len(self.vocab)

    def __call__(self, a, b):
        n = self.big.get((a, b), 0) + ALPHA
        N = self.N + ALPHA * self.V * self.V
        pa = (self.L[a] + ALPHA * self.V) / N
        pb = (self.R[b] + ALPHA * self.V) / N
        return math.log((n / N) / (pa * pb))


def la_occurrences():
    """For every sign: list of (left_sign_or_#, right_sign_or_#) contexts."""
    occ = collections.defaultdict(list)
    for r in load_corpus():
        for t in r['tokens']:
            if t['t'] != 'word' or len(t['s']) < 2 or '?' in t['s']:
                continue
            seq = ['#'] + t['s'] + ['#']
            for i in range(1, len(seq) - 1):
                occ[seq[i]].append((seq[i - 1], seq[i + 1]))
    return occ


def main():
    rng = random.Random(SEED)
    pmi = PMI(lb_bigrams())
    occ = la_occurrences()
    values = [v for v in pmi.vocab if v != '#']
    valued = sorted(s for s in occ if s.startswith('AB') and lb_value(s) and lb_value(s) in pmi.L)
    truemap = {s: lb_value(s) for s in valued}

    def ctx_val(x, vmap):
        if x == '#': return '#'
        return vmap.get(x)

    def score(s, v, vmap):
        tot = 0.0
        for l, r in occ[s]:
            lv = ctx_val(l, vmap) if l != s else None
            rv = ctx_val(r, vmap) if r != s else None
            if lv is not None: tot += pmi(lv, v)
            if rv is not None: tot += pmi(v, rv)
        return tot

    # (a) global statistic
    def S(vmap):
        return sum(score(s, vmap[s], vmap) for s in valued)
    obs = S(truemap)
    freq = {s: len(occ[s]) for s in valued}
    order = sorted(valued, key=lambda s: -freq[s]); k = 5
    strata = [order[i * len(order) // k:(i + 1) * len(order) // k] for i in range(k)]
    res = {'n_valued_signs': len(valued), 'S_obs': obs, 'nulls': {}, 'seed': SEED, 'n_perm': N_PERM}
    for name in ['uniform', 'stratified']:
        arr = []
        for _ in range(N_PERM):
            vm = {}
            groups = [valued] if name == 'uniform' else strata
            for g in groups:
                vals = [truemap[s] for s in g]; rng.shuffle(vals); vm.update(zip(g, vals))
            arr.append(S(vm))
        mu = sum(arr) / len(arr); sd = (sum((x - mu) ** 2 for x in arr) / len(arr)) ** .5
        res['nulls'][name] = {'mean': mu, 'sd': sd, 'max': max(arr), 'z': (obs - mu) / sd,
                              'p': (sum(1 for x in arr if x >= obs) + 1) / (N_PERM + 1)}

    # (b) leave-one-out recovery among all LB values
    def ranks_for(vmap, signs):
        out = {}
        for s in signs:
            sc = sorted(((score(s, v, vmap), v) for v in values), reverse=True)
            out[s] = [v for _, v in sc]
        return out
    test = [s for s in valued if freq[s] >= MINF]
    rk = ranks_for(truemap, test)
    loo = []
    for s in test:
        r = rk[s].index(truemap[s]) + 1
        loo.append({'sign': s, 'value': truemap[s], 'n_occ': freq[s], 'rank': r, 'top5': rk[s][:5]})
    def summary(rows):
        n = len(rows)
        return {'n': n, 'top1': sum(r['rank'] == 1 for r in rows), 'top3': sum(r['rank'] <= 3 for r in rows),
                'top5': sum(r['rank'] <= 5 for r in rows),
                'mean_rank': sum(r['rank'] for r in rows) / n, 'chance_mean_rank': (len(values) + 1) / 2}
    res['loo'] = summary(loo); res['loo_rows'] = sorted(loo, key=lambda d: d['rank'])
    # null for LOO: permute the "true" labels (stratified) and score how often permuted labels rank as well
    null_top5 = []; null_mr = []
    for _ in range(min(N_PERM, 300)):
        vm = {}
        for g in strata:
            vals = [truemap[s] for s in g]; rng.shuffle(vals); vm.update(zip(g, vals))
        rk2 = ranks_for(vm, test)
        rows = [{'rank': rk2[s].index(vm[s]) + 1} for s in test]
        null_top5.append(sum(r['rank'] <= 5 for r in rows)); null_mr.append(sum(r['rank'] for r in rows) / len(rows))
    res['loo_null'] = {'n': len(null_top5), 'top5_mean': sum(null_top5) / len(null_top5), 'top5_max': max(null_top5),
                       'p_top5': (sum(1 for x in null_top5 if x >= res['loo']['top5']) + 1) / (len(null_top5) + 1),
                       'meanrank_mean': sum(null_mr) / len(null_mr), 'meanrank_min': min(null_mr),
                       'p_meanrank': (sum(1 for x in null_mr if x <= res['loo']['mean_rank']) + 1) / (len(null_mr) + 1)}

    # (c) proposals for unvalued signs
    unv = sorted((s for s in occ if s not in truemap and len(occ[s]) >= 4), key=lambda s: -len(occ[s]))
    rkU = ranks_for(truemap, unv)
    res['proposals'] = [{'sign': s, 'n_occ': len(occ[s]),
                         'top5': [(v, round(score(s, v, truemap), 2)) for v in rkU[s][:5]]} for s in unv]
    json.dump(res, open(D('..', 'results', 'exp2_context.json'), 'w'), indent=1, ensure_ascii=False)
    print(json.dumps({k: res[k] for k in ['n_valued_signs', 'S_obs', 'nulls', 'loo', 'loo_null']}, indent=1))
    for r in res['loo_rows']: print(r['sign'], r['value'], r['n_occ'], r['rank'], r['top5'])
    for p in res['proposals'][:15]: print(p)


if __name__ == '__main__':
    main()
