"""Experiment 6: prefixing vs suffixing alternation, calibrated on Linear B (Greek = suffixing).

For a set of word types (sign sequences, >= 2 signs):
  S (suffix alternation) = # unordered pairs of types that are identical except for the LAST sign
                           (same length) or where one = the other + one final sign;
  P (prefix alternation) = the same for the FIRST sign.
Null: R pseudo-corpora with the same number of types and length histogram, drawn from a first-order
Markov chain over signs (with word start/end) fitted to the same corpus - this preserves sign
frequencies, positional preferences and bigrams, so any excess alternation reflects reuse of whole
stems with variable edges (i.e. morphology, or formulaic name-building), not phonotactics.
Positive control: Linear B (DAMOS) types; LBs = Linear B subsampled to the Linear A type count.
"""
import sys, os, json, random, collections, bisect, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_corpus, D

SEED = 20261206
R = int(os.environ.get('R', 200))


def la_typeset():
    ts = set()
    for r in load_corpus():
        for t in r['tokens']:
            if t['t'] == 'word' and '?' not in t['s'] and len(t['s']) >= 2:
                ts.add(tuple(t['s']))
    return ts


def lb_typeset():
    ts = set()
    with open(D('linearb_words.tsv'), encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            s = tuple(row['form'].split('-'))
            if len(s) >= 2 and int(row['count'] or 0) > 0:
                ts.add(s)
    return ts


def alternations(ts):
    ts = set(ts)
    def count(edge):
        groups = collections.Counter()
        ext = 0
        for t in ts:
            key = t[:-1] if edge == 'S' else t[1:]
            groups[(len(t), key)] += 1
            if len(key) >= 2 and key in ts:      # t = key + one sign at the edge
                ext += 1
        pairs = sum(n * (n - 1) // 2 for (L, k), n in groups.items() if len(k) >= 2)
        return pairs + ext
    return count('P'), count('S')


class Chain:
    def __init__(self, ts):
        t = collections.defaultdict(collections.Counter)
        for w in ts:
            u = ('^',) + w + ('$',)
            for a, b in zip(u, u[1:]): t[a][b] += 1
        self.c = {}
        for a, c in t.items():
            ks = list(c); cum = []; s = 0
            for k in ks: s += c[k]; cum.append(s)
            self.c[a] = (ks, cum)

    def sample(self, rng, L):
        """Rejection-free-ish: sample until a word of length L ending properly is produced."""
        for _ in range(2000):
            out, a = [], '^'
            while True:
                ks, cum = self.c[a]
                b = ks[bisect.bisect_right(cum, rng.random() * cum[-1])]
                if b == '$' or len(out) > L: break
                out.append(b); a = b
            if len(out) == L and b == '$':
                return tuple(out)
        return None


def test(ts, rng, label):
    P, S = alternations(ts)
    ch = Chain(ts)
    lens = [len(t) for t in ts]
    nullP, nullS = [], []
    for _ in range(R):
        ps = set()
        for L in lens:
            for _ in range(50):
                w = ch.sample(rng, L)
                if w and w not in ps:
                    ps.add(w); break
        p, s = alternations(ps)
        nullP.append(p); nullS.append(s)
    def st(obs, arr):
        mu = sum(arr) / len(arr); sd = (sum((x - mu) ** 2 for x in arr) / len(arr)) ** .5
        return {'obs': obs, 'null_mean': mu, 'null_sd': sd, 'ratio': obs / mu if mu else None,
                'z': (obs - mu) / sd if sd else None, 'p': (sum(1 for x in arr if x >= obs) + 1) / (len(arr) + 1)}
    r = {'corpus': label, 'n_types': len(ts), 'prefix': st(P, nullP), 'suffix': st(S, nullS)}
    print(label, len(ts), 'P', r['prefix']['obs'], round(r['prefix']['null_mean'], 1), round(r['prefix']['z'] or 0, 2),
          '| S', r['suffix']['obs'], round(r['suffix']['null_mean'], 1), round(r['suffix']['z'] or 0, 2), flush=True)
    return r


def main():
    rng = random.Random(SEED)
    la = la_typeset(); lb = lb_typeset()
    out = {'R': R, 'runs': [test(la, rng, 'LA'), test(lb, rng, 'LB')]}
    for i in range(5):
        out['runs'].append(test(set(rng.sample(sorted(lb), len(la))), rng, f'LBs{i}'))
    json.dump(out, open(D('..', 'results', 'exp6_morphology.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
