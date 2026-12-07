"""Build data/lexicons/SemiticRootsKaphtor.tsv from kaphtor's data/semitic-roots/semitic_roots.json
(CC BY 4.0, plasma-ai/kaphtor, SED-based; https://github.com/plasma-ai/kaphtor).  Keeps vocalised forms of
Bronze/Iron Age Northwest Semitic, Akkadian and Eblaite reflexes, plus Proto-Semitic reconstructions without
'V' placeholders.  Usage: python -I src/build_semitic_roots_lexicon.py path/to/semitic_roots.json"""
import sys, os, re, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aegean_spell import spell
KEEP = {'Akkadian', 'Ugaritic', 'Hebrew', 'Phoenician', 'Punic', 'Aramaic', 'Biblical Aramaic', 'Eblaitic', 'Amorite',
        'Canaanite', 'Emar', 'Moabite'}
VOWELS = set('aeiouāēīōūâêîôûáéíóúàèìòùăĕĭŏŭǝə')


STOP = {'from', 'on', 'in', 'names', 'name', 'element', 'passim', 'reads', 'read', 'cf', 'and', 'or', 'id', 'also', 'see',
        'pl', 'sg', 'du', 'fem', 'masc', 'the', 'of', 'with', 'as', 'a', 'an', 'is', 'only', 'loan', 'probably', 'perhaps',
        'possibly', 'meaning', 'mng', 'var', 'by', 'to', 'for', 'not', 'but', 'later', 'early', 'late', 'old', 'new', 'used',
        'written', 'writing', 'sense', 'same', 'form', 'forms', 'word', 'words', 'derived', 'unclear', 'uncertain', 'lit',
        'there', 'this', 'that', 'than', 'at', 'it', 'be', 'are', 'was', 'were', 'which', 'who', 'where', 'when', 'often',
        'alternative', 'among', 'compared', 'consort', 'earliest', 'gloss', 'glossing', 'guarantor', 'has', 'hers',
        'lexical', 'may', 'note', 'sellers', 'syllabic', 'verbs', 'abbrev', 'source'}
_CITE = re.compile(r"\([^()]*[\s\d.,;A-Z][^()]*\)")   # parentheses holding citations or comments


def clean_token(tok):
    """Return a cleaned Semitic form, or None for editorial words, labels, sigla, names and placeholders.
    Optional letters in parentheses are kept: (ʾa-)dām -> ʾa-dām, mal(i)k -> malik."""
    t = tok.strip()
    t = t.replace('(=)', '').replace('(', '').replace(')', '')
    t = t.strip('=:/;,.-– ')
    if not t or len(t) < 2: return None
    if re.search(r'[A-Z0-9.=:ᵈᵐᶠ₀-₉\[\]{}*?!<>"]|V', t): return None    # sigla, names, Akkadograms, logograms, placeholders
    if t.lower() in STOP: return None
    if not any(c in VOWELS for c in t.lower()): return None                  # bare roots (e.g. 'dmm')
    return t


def english_vocabulary(roots):
    """English words, learned from the file itself: every word of the English 'meaning' glosses, plus plain-ASCII
    words that occur at least twice in commentary positions (not first in a chunk) of the reflex texts."""
    vocab, comm = set(), collections.Counter()
    for r in roots:
        vocab.update(w.lower() for w in re.findall(r"[A-Za-z]+", r.get('meaning') or ''))
        for x in r['reflexes']:
            for chunk in re.split(r'[;,:()]', x.get('text') or ''):
                for w in chunk.split()[1:]:
                    if re.fullmatch(r'[a-z]+', w): comm[w] += 1
    return vocab | {w for w, n in comm.items() if n >= 2}


def forms(text, english=frozenset()):
    prev = None
    while prev != text:                                     # strip citation/comment parentheses, innermost first
        prev, text = text, _CITE.sub(' ', text)
    text = re.sub(r"'[^']*'|‘[^’]*’|\"[^\"]*\"", ' ', text)   # glosses
    for chunk in re.split(r'[;,:]| or | = ', text):
        for part in chunk.strip().split(' ')[:1]:            # first token of each chunk; the rest is commentary
            for alt in part.split('/'):
                f = clean_token(alt)
                if f and not (re.fullmatch(r'[a-z]+', f) and f in english): yield f


def main(src):
    roots = json.load(open(src, encoding='utf-8'))['roots']
    english = english_vocabulary(roots)
    out = {}
    for r in roots:
        ps = (r.get('ps') or '').strip()
        for f in re.split(r'[/,;]|\s+', ps):
            f = clean_token(f.strip().strip('*'))
            if f: out.setdefault(f, spell(f))
        for x in r['reflexes']:
            if x['lang'] in KEEP and not x.get('text_withheld'):
                for f in forms(x.get('text', ''), english):
                    out.setdefault(f, spell(f))
    dst = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'lexicons_extra', 'SemiticRootsKaphtor.tsv')
    n = 0
    with open(dst, 'w', encoding='utf-8') as o:
        o.write('source\tspelling\n')
        for f, s in sorted(out.items()):
            if s and not re.search(r'[\s{}*]', f): o.write(f'{f}\t{s}\n'); n += 1
    print(n, 'entries ->', dst)


if __name__ == '__main__':
    main(sys.argv[1])
