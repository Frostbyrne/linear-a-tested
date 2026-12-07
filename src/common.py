"""Shared loaders for the Linear A tests."""
import json, os, csv, random
from corpus import LB

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = lambda *p: os.path.join(ROOT, 'data', *p)


def load_corpus():
    return [json.loads(l) for l in open(D('corpus.jsonl'), encoding='utf-8')]


def la_words(min_signs=2, undamaged=True, valued_only=True):
    """Return list of (inscription, site, tuple_of_sign_ids) word tokens."""
    out = []
    for r in load_corpus():
        for t in r['tokens']:
            if t['t'] != 'word':
                continue
            s = tuple(t['s'])
            if undamaged and ('?' in s):
                continue
            if len(s) < min_signs:
                continue
            if valued_only and not all(x.startswith('AB') and LB.get(int(x[2:])) for x in s):
                continue
            out.append((r['name'], r['site'], s))
    return out


def lb_value(sid):
    return LB.get(int(sid[2:])) if sid.startswith('AB') else None


def load_lb_forms(min_signs=2, min_count=1):
    forms = {}
    with open(D('linearb_words.tsv'), encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            if int(row['n_signs']) >= min_signs and int(row['count'] or 0) >= min_count:
                forms[row['form']] = row
    return forms


def translit(signs, vmap):
    return '-'.join(vmap[s] for s in signs)
