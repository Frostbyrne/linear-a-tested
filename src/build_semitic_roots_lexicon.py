"""Build data/lexicons/SemiticRootsKaphtor.tsv from kaphtor's data/semitic-roots/semitic_roots.json
(CC BY 4.0, plasma-ai/kaphtor, SED-based; https://github.com/plasma-ai/kaphtor).  Keeps vocalised forms of
Bronze/Iron Age Northwest Semitic, Akkadian and Eblaite reflexes, plus Proto-Semitic reconstructions without
'V' placeholders.  Usage: python -I src/build_semitic_roots_lexicon.py path/to/semitic_roots.json"""
import sys, os, re, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aegean_spell import spell
KEEP = {'Akkadian', 'Ugaritic', 'Hebrew', 'Phoenician', 'Punic', 'Aramaic', 'Biblical Aramaic', 'Eblaitic', 'Amorite',
        'Canaanite', 'Emar', 'Moabite'}
VOWELS = set('aeiouāēīōūâêîôûáéíóúàèìòùăĕĭŏŭǝə')


def forms(text):
    text = re.sub(r"\([^)]*\)", ' ', text)            # citations
    text = re.sub(r"'[^']*'|‘[^’]*’|\"[^\"]*\"", ' ', text)  # glosses
    for f in re.split(r'[;,/]| or ', text):
        f = f.strip().split(' ')[0] if f.strip() else ''
        f = re.sub(r'[\[\]\d{}<>]|id\.$', '', f).strip('-').strip()
        if f and any(c in VOWELS for c in f.lower()) and not f.isupper():
            yield f


def main(src):
    roots = json.load(open(src, encoding='utf-8'))['roots']
    out = {}
    for r in roots:
        ps = (r.get('ps') or '').lstrip('*').strip('-').strip()
        if ps and 'V' not in ps and any(c in VOWELS for c in ps):
            for f in re.split(r'[/,]', ps):
                f = f.strip().strip('-*')
                if f: out.setdefault(f, spell(f))
        for x in r['reflexes']:
            if x['lang'] in KEEP and not x.get('text_withheld'):
                for f in forms(x.get('text', '')):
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
