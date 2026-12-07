#!/usr/bin/env python3
"""Build a Linear B word-form frequency list from a frozen DAMOS snapshot.

Inputs (read-only, untrusted data; nothing is executed):
  raw/damos_osf/items/batch_*/item_*.json   DAMOS item records (OSF g3fs2 snapshot)
  raw/linearb_xyz/lexicon.js                lexicon (glosses + Docs2 interpretations) -> categories
  raw/kaikki_gmy/kaikki.org-dictionary-MycenaeanGreek.jsonl  Wiktionary -> categories (supplement)

Outputs:
  data/linearb_words.tsv       one row per distinct complete word form
  data/linearb_fragments.tsv   fragmentary sign groups (word broken by lacuna, e.g. ]-jo, a-ke-[)

Run: nice -n 19 python3 -I src/build_linearb_words.py /home/frost/undeciphered
"""
import collections
import glob
import json
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '/home/frost/undeciphered'
DAMOS = os.path.join(ROOT, 'raw/damos_osf/items')
LEX = os.path.join(ROOT, 'raw/linearb_xyz/lexicon.js')
KAIKKI = os.path.join(ROOT, 'raw/kaikki_gmy/kaikki.org-dictionary-MycenaeanGreek.jsonl')
OUT = os.path.join(ROOT, 'data/linearb_words.tsv')
OUT_FRAG = os.path.join(ROOT, 'data/linearb_fragments.tsv')
SOURCE = 'DAMOS(OSF:g3fs2 snapshot 2026-08-13)'

SIGN = r'(?:[a-z]+[23]?|\*\d+)'
FORM_RE = re.compile(rf'{SIGN}(?:-{SIGN})*')
DOT = '\N{COMBINING DOT BELOW}'
_CV = [c + v for c in ['', 'd', 'j', 'k', 'm', 'n', 'p', 'q', 'r', 's', 't', 'w', 'z'] for v in 'aeiou']
VALID = (set(_CV) - {'ji', 'wu', 'qu', 'zi'}) | {
    'a2', 'a3', 'au', 'dwe', 'dwo', 'nwa', 'nwo', 'pte', 'pu2', 'ra2', 'ra3', 'ro2', 'ta2',
    'twe', 'two', 'pa3', 'ai', 'ha', 'ki2', 'pi2', 'ri2', 'sa2', 'swa', 'swi', 'tya', 'tyo', 'ja2', 'ru2'}
NONWORD = collections.Counter()


def clean_word(tok):
    """Return (form, flags) for a single word token, or None if not a syllabic word.

    flags: set of {'uncertain','restored','edge','erased','fragment','query'}"""
    flags = set()
    if DOT in tok:
        flags.add('uncertain')
        tok = tok.replace(DOT, '')
    if '⟦' in tok or '⟧' in tok:
        flags.add('erased')
        tok = tok.replace('⟦', '').replace('⟧', '')
    for ch in '⌞⌟⌜⌝\'"':
        tok = tok.replace(ch, '')
    if tok.endswith('?'):
        flags.add('query')
        tok = tok.rstrip('?')
    if '?' in tok:
        flags.add('query')
        tok = tok.replace('?', '')
    if not tok or not re.search(r'[a-z]', tok):
        return None
    # reject non-word tokens: line labels / editorial words (contain '.'), logograms (uppercase),
    # seals ('='), ligatures ('+'), etc.
    if re.search(r'[A-Z.=+:;~<>|±→↓↗]', tok):
        return None
    # edge brackets
    core = tok
    lead = core.startswith(']')
    trail = core.endswith('[')
    core = core.strip('[]')
    if '•' in core or core.startswith('-') or core.endswith('-') or core == '':
        flags.add('fragment')
        return core, flags
    if '[' in core or ']' in core:
        flags.add('restored')
        core = core.replace('[', '').replace(']', '')
    if lead or trail:
        flags.add('edge')
    if not FORM_RE.fullmatch(core):
        flags.add('fragment')
        return core, flags
    if any(not sg.startswith('*') and sg not in VALID for sg in core.split('-')):
        NONWORD[core] += 1  # Latin editorial words (vacat, deest, supra, ...) or markup debris
        return None
    return core, flags


def tokenize(content):
    t = content.replace('\r', '\n').replace('\xa0', ' ')
    t = t.replace(',', ' ').replace('/', ' ')
    for line in t.split('\n'):
        for tok in line.split():
            yield tok


ONOMA = [('anthroponym', r'anthroponym|personal name|man.s name|woman.s name'),
         ('theonym', r'theonym|divine name|god.s name|goddess'),
         ('toponym', r'toponym|place[- ]?name|ethnic')]

# Documented manual corrections where the lexicon is demonstrably wrong (see linearb_SOURCES.md).
MANUAL = {'pu-ro': ('toponym', 'Pylos (lexicon wrongly: personal name)'),
          'a-mi-ni-so': ('toponym', 'Amnisos (lexicon: personal name; Docs2: toponym)')}


def onoma(text):
    return {c for c, rx in ONOMA if re.search(rx, text)}


def load_lexicon():
    """form -> dict(cats=set, gloss=str, how=set). Several entries per form are merged."""
    out = {}
    if not os.path.exists(LEX):
        return out
    s = open(LEX, encoding='utf-8').read()
    data = json.loads(s[s.index('['):s.rindex(']') + 1])
    for _, v in data:
        form = v.get('transcription', '').strip()
        if not FORM_RE.fullmatch(form):
            continue
        e = out.setdefault(form, {'cats': set(), 'gloss': '', 'how': set()})
        tr = re.sub(r'\s+', ' ', (v.get('translation') or '').strip())
        trl = tr.lower()
        if trl:
            c = onoma(trl)
            if not c and 'meaning obscure' not in trl:
                c = {'common'}
            if c:
                e['cats'] |= c
                e['how'].add('lexicon.translation')
            if not e['gloss']:
                e['gloss'] = tr
        for i in v.get('interpretations') or []:
            body = i.split(':', 1)[1] if ':' in i else i
            head = body.strip().lower()[:60]   # later text often bleeds in from neighbouring entries
            c = onoma(head)
            if c:
                e['cats'] |= c
                e['how'].add('lexicon.Docs2-interp')
                if not e['gloss']:
                    e['gloss'] = body.strip()[:80]
    return out


def load_kaikki():
    out = {}
    if not os.path.exists(KAIKKI):
        return out
    for line in open(KAIKKI, encoding='utf-8'):
        d = json.loads(line)
        pos = d.get('pos')
        rom = [f['form'] for f in d.get('forms', []) if 'romanization' in (f.get('tags') or [])
               and FORM_RE.fullmatch(f['form'])]
        if not rom:
            continue
        glosses = ' '.join(g for s in d.get('senses', []) for g in s.get('glosses', []))
        cats = ' '.join(c.get('name', '') if isinstance(c, dict) else str(c)
                        for s in d.get('senses', []) for c in s.get('categories', []))
        gl = (glosses + ' ' + cats).lower()
        if pos == 'name':
            if re.search(r'\bgods?\b|goddess|deit|theonym', gl):
                cat = 'theonym'
            elif re.search(r'place|city|town|region|toponym|island|river|country|ethnic|demonym', gl):
                cat = 'toponym'
            else:
                cat = 'anthroponym'
        elif pos in ('noun', 'adj', 'verb', 'prep', 'conj', 'det', 'num'):
            cat = 'common'
        else:
            continue
        for r in rom:
            e = out.setdefault(r, {'cats': set(), 'gloss': glosses[:80], 'how': set()})
            e['cats'].add(cat)
            e['how'].add('kaikki.' + pos)
    return out


def categorize(form, lex, kk):
    if form in MANUAL:
        c, g = MANUAL[form]
        return c, g, 'manual'
    cats, how, gloss = set(), set(), ''
    for src in (lex, kk):
        if form in src:
            cats |= src[form]['cats']
            how |= src[form]['how']
            gloss = gloss or src[form]['gloss']
    if len(cats) > 1 and 'common' in cats:
        # a gloss like "vessel" plus a name tag usually means homographs; keep both
        pass
    order = ['anthroponym', 'toponym', 'theonym', 'common']
    cat = '|'.join(c for c in order if c in cats) or 'unknown'
    return cat, gloss, ','.join(sorted(how)) if cats else ''


def main():
    files = sorted(glob.glob(os.path.join(DAMOS, '*', 'item_*.json')))
    stats = collections.defaultdict(lambda: collections.Counter())
    docs = collections.defaultdict(set)
    docs_all = collections.defaultdict(set)
    sites = collections.defaultdict(collections.Counter)
    frag = collections.Counter()
    frag_docs = collections.defaultdict(set)
    heading = {}
    n_items = n_empty = 0
    for f in files:
        d = json.load(open(f, encoding='utf-8'))
        it = d['item']
        iid = it['id']
        heading[iid] = it.get('heading_short') or it.get('heading') or iid
        site = it.get('ishort') or '?'
        content = it.get('content') or ''
        n_items += 1
        if not content.strip():
            n_empty += 1
            continue
        for tok in tokenize(content):
            r = clean_word(tok)
            if r is None:
                continue
            form, flags = r
            if 'fragment' in flags:
                frag[form] += 1
                frag_docs[form].add(iid)
                continue
            st = stats[form]
            st['all'] += 1
            docs_all[form].add(iid)
            for fl in flags:
                st[fl] += 1
            if 'restored' in flags:
                continue
            st['count'] += 1
            docs[form].add(iid)
            sites[form][site] += 1

    lex = load_lexicon()
    kk = load_kaikki()
    rows = []
    for form, st in stats.items():
        cat, gloss, how = categorize(form, lex, kk)
        nsign = form.count('-') + 1
        sample = sorted(docs[form] or docs_all[form], key=lambda x: int(x))[:5]
        rows.append({
            'form': form,
            'count': st['count'],
            'category': cat,
            'source': SOURCE,
            'n_docs': len(docs[form]),
            'n_signs': nsign,
            'n_all_incl_restored': st['all'],
            'n_restored': st['restored'],
            'n_uncertain_reading': st['uncertain'],
            'n_at_lacuna_edge': st['edge'],
            'n_erased': st['erased'],
            'n_query': st['query'],
            'sites': ';'.join(f'{k}:{v}' for k, v in sites[form].most_common()),
            'docs_sample': ';'.join(heading[i] for i in sample),
            'category_source': how,
            'gloss': re.sub(r'\s+', ' ', gloss or '').replace('\t', ' '),
        })
    rows.sort(key=lambda r: (-r['count'], -r['n_all_incl_restored'], r['form']))
    cols = list(rows[0].keys())
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write('\t'.join(cols) + '\n')
        for r in rows:
            fh.write('\t'.join(str(r[c]) for c in cols) + '\n')
    with open(OUT_FRAG, 'w', encoding='utf-8') as fh:
        fh.write('fragment\tcount\tn_docs\tsource\n')
        for k, v in frag.most_common():
            fh.write(f'{k}\t{v}\t{len(frag_docs[k])}\t{SOURCE}\n')

    # summary
    tot = sum(r['count'] for r in rows)
    att = [r for r in rows if r['count'] > 0]
    cats = collections.Counter(r['category'] for r in att)
    cat_tok = collections.Counter()
    for r in att:
        cat_tok[r['category']] += r['count']
    signs = collections.Counter(s for r in att for s in r['form'].split('-'))
    lexforms = set(lex)
    print('ambiguous categories (forms):', sum(1 for r in att if '|' in r['category']))
    print(f'items={n_items} empty={n_empty}')
    print(f'distinct forms (any)={len(rows)}; with >=1 unrestored token={len(att)}; tokens={tot}')
    print(f'restored-only forms={len(rows) - len(att)}; fragments distinct={len(frag)} tokens={sum(frag.values())}')
    print('categories (forms):', dict(cats))
    print('categories (tokens):', dict(cat_tok))
    print('single-sign forms:', sum(1 for r in att if r['n_signs'] == 1),
          'tokens', sum(r['count'] for r in att if r['n_signs'] == 1))
    print('lexicon forms:', len(lexforms), 'of which in corpus:', len(lexforms & set(stats)))
    print('hapax:', sum(1 for r in att if r['count'] == 1))
    print('rejected non-syllabic lowercase tokens:', NONWORD.most_common())
    print('sign inventory:', len(signs))
    print(' '.join(f'{k}:{v}' for k, v in sorted(signs.items(), key=lambda x: -x[1])))


if __name__ == '__main__':
    main()
