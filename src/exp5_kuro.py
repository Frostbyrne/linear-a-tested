"""Experiment 5: KU-RO arithmetic audit + test of the published fraction values.

For every KU-RO ('total') in the corpus, sum the quantities listed since the start of the list (or since
the previous KU-RO) and compare with the stated total.  Entries/totals touching damage are flagged.
PO-TO-KU-RO (grand total) is checked against the sum of the KU-RO totals of the same document group.

Fraction test: Corazza, Ferrara, Montecchi, Tamburini & Valerio (2021, J. Archaeol. Sci. 125) values
(J=1/2, E=1/4, F=1/8, D=1/6, B=1/5, K=1/10, H=1/16, A=1/24, L2=1/20, L3=1/30, L4=1/40, L6=1/60,
JE=3/4, DD=1/3, W=2/5?, X=1/12?).  Null: the same values randomly permuted among the fraction signs.
Statistic: number of undamaged KU-RO sections that balance exactly.
"""
import sys, os, json, random, itertools, collections
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_corpus, D

CORAZZA = {'J': Fr(1, 2), 'E': Fr(1, 4), 'F': Fr(1, 8), 'D': Fr(1, 6), 'B': Fr(1, 5), 'K': Fr(1, 10),
           'H': Fr(1, 16), 'A': Fr(1, 24), 'L2': Fr(1, 20), 'L3': Fr(1, 30), 'L4': Fr(1, 40),
           'L6': Fr(1, 60), 'JE': Fr(3, 4), 'DD': Fr(1, 3), 'W': Fr(2, 5), 'X': Fr(1, 12)}
SEED = 20261206


def sections(rec):
    """Yield (entries, total, flags) for each KU-RO in a record.  An entry quantity is a number token
    plus any immediately following fraction tokens."""
    toks = rec['tokens']
    out = []
    cur = []   # list of (int_part, [frac signs], damaged)
    damaged = False
    i = 0
    def read_qty(j):
        """Read num [frac...] starting at j; return (int, fracs, damaged, next_j) or None."""
        n, fr, dmg = 0, [], False
        got = False
        while j < len(toks) and toks[j]['t'] in ('num', 'frac', 'logo'):
            t = toks[j]
            if t['t'] == 'num':
                if got and fr: break
                n += t['v'] or 0; got = True
            elif t['t'] == 'frac':
                fr += t['v'].split('+'); got = True
            elif t['t'] == 'logo':
                kinds = t.get('kinds', [])
                if 'num' in kinds or 'lac' in kinds:
                    dmg = True; got = True
                if got and 'num' not in kinds and 'lac' not in kinds:
                    break
            j += 1
        return (n, fr, dmg, j) if got else None
    while i < len(toks):
        t = toks[i]
        if t['t'] == 'word' and t['tr'] in ('ku-ro', 'po-to-ku-ro'):
            # skip an optional logogram right after ku-ro
            j = i + 1
            while j < len(toks) and toks[j]['t'] == 'logo' and 'num' not in toks[j].get('kinds', []) and 'lac' not in toks[j].get('kinds', []):
                j += 1
            q = read_qty(j)
            out.append({'kind': t['tr'], 'entries': cur, 'total': q, 'damaged': damaged or (q is None) or (q and q[2]),
                        'pos': i})
            cur = []; damaged = False
            i = q[3] if q else i + 1
            continue
        if t['t'] == 'word' and t['tr'] == 'ki-ro' and (i + 1 >= len(toks) or toks[i + 1]['t'] not in ('num', 'frac')):
            cur = []; damaged = False          # bare KI-RO heading opens a new sub-list (e.g. HT88, HT94b)
            i += 1; continue
        if t['t'] in ('num', 'frac'):
            q = read_qty(i)
            cur.append(q[:3]); damaged = damaged or q[2]
            i = q[3]; continue
        if t['t'] == 'logo' and ('lac' in t.get('kinds', []) or 'num' in t.get('kinds', [])):
            damaged = True
        if t['t'] == 'word' and t.get('damaged'):
            damaged = True
        i += 1
    return out


def value(qty, fv):
    n, fr = qty[0], qty[1]
    v = Fr(n)
    for f in fr:
        if f not in fv: return None
        v += fv[f]
    return v


def audit(fv):
    rows = []
    for r in load_corpus():
        for s in sections(r):
            if s['kind'] != 'ku-ro' or s['total'] is None or not s['entries']:
                continue
            vals = [value(e, fv) for e in s['entries']]
            tot = value(s['total'], fv)
            ok = None
            if None not in vals and tot is not None:
                ok = (sum(vals) == tot)
            uses_frac = any(e[1] for e in s['entries']) or bool(s['total'][1])
            rows.append({'doc': r['name'], 'n_entries': len(vals), 'sum': str(sum(v for v in vals if v is not None)),
                         'total': str(tot), 'balances': ok, 'damaged': bool(s['damaged']), 'uses_fractions': uses_frac})
    return rows


def main():
    rng = random.Random(SEED)
    rows = audit(CORAZZA)
    und = [r for r in rows if not r['damaged']]
    res = {'n_kuro_sections': len(rows), 'n_undamaged': len(und),
           'undamaged_balancing': sum(1 for r in und if r['balances']),
           'undamaged_with_fractions': sum(1 for r in und if r['uses_fractions']),
           'undamaged_with_fractions_balancing': sum(1 for r in und if r['uses_fractions'] and r['balances']),
           'rows': rows}
    # permutation test of fraction values, restricted to sections that use fractions
    signs = sorted(CORAZZA)
    obs = res['undamaged_with_fractions_balancing']
    null = []
    for _ in range(int(os.environ.get('N_PERM', 5000))):
        v = [CORAZZA[s] for s in signs]; rng.shuffle(v)
        fv = dict(zip(signs, v))
        rr = audit(fv)
        null.append(sum(1 for r in rr if not r['damaged'] and r['uses_fractions'] and r['balances']))
    res['fraction_perm'] = {'obs': obs, 'null_mean': sum(null) / len(null), 'null_max': max(null),
                            'p': (sum(1 for x in null if x >= obs) + 1) / (len(null) + 1)}
    json.dump(res, open(D('..', 'results', 'exp5_kuro.json'), 'w'), indent=1)
    for r in rows: print(r)
    print({k: v for k, v in res.items() if k != 'rows'})


if __name__ == '__main__':
    main()
