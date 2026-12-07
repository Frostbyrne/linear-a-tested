"""Experiment 9: unsupervised decipherment by simulated annealing (the 'treat it as a cipher' route).

Unknown: a bijection from the corpus's sign IDs to syllable values.  Objective: log-likelihood of every
corpus word token (>= 2 signs) under a smoothed syllable-trigram model of a candidate-language lexicon
(rendered in Aegean spelling).  Search: simulated annealing over value swaps, several random restarts.

Positive control: Linear B with its values hidden (signs relabelled), Greek lexicon.  Accuracy = share
of sign TOKENS whose recovered value equals the true one.  Run at full Linear B size and at Linear A size.
On Linear A: agreement between restarts (does the search find a consistent key?) and agreement of the
recovered key with the standard Linear B values.
"""
import sys, os, json, math, random, collections, csv, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_corpus, lb_value, D
from aegean_spell import reduce_translit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class LM:
    def __init__(self, lang, k=0.1):
        seqs = []
        for line in open(os.path.join(ROOT, 'data', 'lexicons', lang + '.tsv'), encoding='utf-8').readlines()[1:]:
            sp = line.rstrip('\n').split('\t')[1]
            seqs.append(sp.split('-'))
        self.V = sorted({x for q in seqs for x in q})
        self.t3 = collections.Counter(); self.t2 = collections.Counter(); self.c2 = collections.Counter(); self.c1 = collections.Counter()
        self.u = collections.Counter()
        for q in seqs:
            u = ['^', '^'] + q + ['$']
            for i in range(2, len(u)):
                self.t3[(u[i-2], u[i-1], u[i])] += 1; self.c2[(u[i-2], u[i-1])] += 1
                self.t2[(u[i-1], u[i])] += 1; self.c1[u[i-1]] += 1; self.u[u[i]] += 1
        self.N = sum(self.u.values()); self.nv = len(self.V) + 1; self.k = k
        self.cache = {}

    def lp(self, a, b, c):
        key = (a, b, c)
        if key in self.cache: return self.cache[key]
        pu = (self.u[c] + self.k) / (self.N + self.k * self.nv)
        p2 = (self.t2[(b, c)] + 2 * pu) / (self.c1[b] + 2)
        p3 = (self.t3[key] + 2 * p2) / (self.c2[(a, b)] + 2)
        v = math.log(p3); self.cache[key] = v
        return v

    def word(self, sy):
        u = ['^', '^'] + sy + ['$']
        return sum(self.lp(u[i-2], u[i-1], u[i]) for i in range(2, len(u)))


def anneal(words, signs, values, lm, rng, iters, T0=3.0):
    """words: list of (tuple_of_sign_ids, count). Returns best map."""
    vals = values[:]; rng.shuffle(vals)
    m = dict(zip(signs, vals[:len(signs)]))
    spare = vals[len(signs):]
    occ = collections.defaultdict(list)
    for i, (w, n) in enumerate(words):
        for s in set(w): occ[s].append(i)
    def wscore(i):
        w, n = words[i]
        return n * lm.word([m[s] for s in w])
    ws = [wscore(i) for i in range(len(words))]
    cur = sum(ws); best = cur; bestm = dict(m)
    for it in range(iters):
        T = T0 * (1 - it / iters) + 1e-3
        a = rng.choice(signs)
        if spare and rng.random() < 0.3:
            j = rng.randrange(len(spare)); old = m[a]; m[a] = spare[j]
            idx = occ[a]; new = [wscore(i) for i in idx]; d = sum(new) - sum(ws[i] for i in idx)
            if d >= 0 or rng.random() < math.exp(d / T):
                spare[j] = old; cur += d
                for i, v in zip(idx, new): ws[i] = v
            else:
                m[a] = old
        else:
            b = rng.choice(signs)
            if a == b: continue
            m[a], m[b] = m[b], m[a]
            idx = sorted(set(occ[a]) | set(occ[b])); new = [wscore(i) for i in idx]
            d = sum(new) - sum(ws[i] for i in idx)
            if d >= 0 or rng.random() < math.exp(d / T):
                cur += d
                for i, v in zip(idx, new): ws[i] = v
            else:
                m[a], m[b] = m[b], m[a]
        if cur > best: best = cur; bestm = dict(m)
    return bestm, best


def lb_words(n_tokens, rng):
    toks = []
    with open(D('linearb_words.tsv'), encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            if '*' in row['form'] or int(row['n_signs']) < 2: continue
            toks += [tuple(reduce_translit(row['form']).split('-'))] * int(row['count'] or 0)
    samp = collections.Counter(rng.sample(toks, min(n_tokens, len(toks))) if n_tokens else toks)
    return list(samp.items())


def la_words():
    c = collections.Counter()
    for r in load_corpus():
        for t in r['tokens']:
            if t['t'] == 'word' and '?' not in t['s'] and len(t['s']) >= 2:
                c[tuple(t['s'])] += 1
    return list(c.items())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--corpus', default='LBs')   # LB (full) | LBs (Linear-A-sized) | LA
    ap.add_argument('--lang', default='AncientGreek')
    ap.add_argument('--restarts', type=int, default=4)
    ap.add_argument('--iters', type=int, default=150000)
    ap.add_argument('--seed', type=int, default=20261206)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    lm = LM(a.lang)
    res = {'args': vars(a), 'runs': []}
    if a.corpus in ('LB', 'LBs'):
        words = lb_words(0 if a.corpus == 'LB' else 695, rng)
        signs = sorted({s for w, _ in words for s in w})
        truth = {s: s for s in signs}            # signs ARE their reduced values; the search does not see this
        tok = collections.Counter(s for w, n in words for s in w for _ in range(n))
    else:
        words = la_words()
        signs = sorted({s for w, _ in words for s in w})
        truth = {s: reduce_translit(lb_value(s)) for s in signs if lb_value(s) and '-' not in reduce_translit(lb_value(s))}
        tok = collections.Counter(s for w, n in words for s in w for _ in range(n))
    values = sorted(set(lm.V) | set(truth.values()))
    if len(values) < len(signs):
        values += [f'x{i}' for i in range(len(signs) - len(values))]
    keys = []
    for r in range(a.restarts):
        m, sc = anneal(words, signs, values, lm, rng, a.iters)
        acc = sum(tok[s] for s in truth if m[s] == truth[s]) / max(1, sum(tok[s] for s in truth))
        true_sc = None
        if a.corpus != 'LA' or True:
            mm = dict(m); mm.update({s: v for s, v in truth.items() if s in mm})
            true_sc = sum(n * lm.word([mm[s] for s in w]) for w, n in words)
        keys.append(m)
        res['runs'].append({'restart': r, 'score': sc, 'score_with_true_values': true_sc,
                            'token_accuracy_vs_reference': acc})
        print(a.corpus, a.lang, r, round(sc, 1), 'true-key score', round(true_sc, 1), 'acc', round(acc, 3), flush=True)
    # restart agreement (token-weighted share of signs with the same value across restart pairs)
    ag = []
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            ag.append(sum(tok[s] for s in signs if keys[i][s] == keys[j][s]) / sum(tok.values()))
    res['restart_agreement_mean'] = sum(ag) / len(ag) if ag else None
    res['n_signs'] = len(signs); res['n_word_tokens'] = sum(n for _, n in words)
    json.dump(res, open(a.out, 'w'), indent=1)
    print('restart agreement', res['restart_agreement_mean'])


if __name__ == '__main__':
    main()
