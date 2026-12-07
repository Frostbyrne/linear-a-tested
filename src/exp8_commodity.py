"""Experiment 8: which recurring Linear A words are tied to particular commodities?

Unit = document. For each word type (>= 2 signs, undamaged, in >= 3 documents) and each commodity
logogram group (GRA AB120, VIN AB131, OLE AB130/A3xx-OLE?, OLIV AB122, FIC AB030-as-logogram, VIR A100-102,
AROM AB123, CYP, sheep/goat AB21/22 F/M), statistic = number of documents where both occur.
Null: commodity labels permuted among documents WITHIN the same site (keeps site composition, which is
the main confound: Haghia Triada vs Khania vs Zakros archives differ).  10,000 permutations; one-sided
p; Benjamini-Hochberg q across all word x commodity pairs.  Known associations (e.g. SA-RA2 with grain)
act as a positive control; anything else surviving q < 0.05 is a candidate semantic association.
"""
import sys, os, json, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_corpus, D

SEED = 20261206
N = int(os.environ.get('N_PERM', 10000))
GROUPS = {'GRA (grain)': {'AB120', 'A120B'}, 'VIN (wine)': {'AB131A', 'AB131B', 'A131C'},
          'OLIV (olives)': {'AB122'}, 'AROM (aromatics)': {'AB123'}, 'VIR (people)': {'A100-102'},
          'OVIS (sheep)': {'AB021F', 'AB021M'}, 'CAP (goats)': {'AB022F', 'AB022M'},
          'TALENT/weight': {'AB118'}, 'CYP': {'AB164'}}


def main():
    rng = random.Random(SEED)
    docs = []
    for r in load_corpus():
        words = set(); comm = set()
        for t in r['tokens']:
            if t['t'] == 'word' and '?' not in t['s'] and len(t['s']) >= 2:
                words.add(t['tr'])
            if t['t'] == 'logo':
                for g, ids in GROUPS.items():
                    if ids & set(t['s']): comm.add(g)
        if words or comm:
            docs.append({'site': r['site'], 'words': words, 'comm': frozenset(comm)})
    df = collections.Counter(w for d in docs for w in d['words'])
    vocab = sorted(w for w, n in df.items() if n >= 3)
    groups = sorted(GROUPS)
    bysite = collections.defaultdict(list)
    for i, d in enumerate(docs): bysite[d['site']].append(i)

    def cooc(comm_of):
        c = collections.Counter()
        for i, d in enumerate(docs):
            cs = comm_of[i]
            if not cs: continue
            for w in d['words']:
                if w in vset:
                    for g in cs: c[(w, g)] += 1
        return c
    vset = set(vocab)
    base = [d['comm'] for d in docs]
    obs = cooc(base)
    ge = collections.Counter()
    for _ in range(N):
        perm = list(base)
        for site, idx in bysite.items():
            vals = [base[i] for i in idx]; rng.shuffle(vals)
            for i, v in zip(idx, vals): perm[i] = v
        c = cooc(perm)
        for k, v in obs.items():
            if c.get(k, 0) >= v: ge[k] += 1
    rows = [{'word': w, 'commodity': g, 'docs_together': v, 'word_docs': df[w], 'p': (ge[(w, g)] + 1) / (N + 1)}
            for (w, g), v in obs.items() if v >= 2]
    rows.sort(key=lambda r: r['p'])
    m = len(rows); prev = 1.0
    for i in range(m - 1, -1, -1):
        q = min(prev, rows[i]['p'] * m / (i + 1)); rows[i]['q'] = q; prev = q
    res = {'n_docs': len(docs), 'n_words_tested': len(vocab), 'n_pairs': m, 'n_perm': N,
           'significant_q05': [r for r in rows if r['q'] < 0.05], 'top': rows[:40]}
    json.dump(res, open(D('..', 'results', 'exp8_commodity.json'), 'w'), indent=1)
    print(len(docs), len(vocab), m)
    for r in rows[:25]: print(r)


if __name__ == '__main__':
    main()
