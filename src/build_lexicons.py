"""Build encoded comparison lexicons: data/lexicons/<Lang>.tsv  (source_form, aegean_spelling).
Sources: kaikki.org (Wiktextract, CC BY-SA 4.0) per-language JSONL extracts, Wiktionary Proto-Semitic
reconstruction titles.  Only Latin-script forms (headword or romanization) are used."""
import os, sys, re, csv, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from aegean_spell import spell

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'raw')
OUT = os.path.join(ROOT, 'data', 'lexicons'); os.makedirs(OUT, exist_ok=True)

SKIP_POS = {'character', 'symbol', 'punct', 'suffix', 'prefix', 'infix', 'interfix', 'circumfix',
            'phrase', 'proverb', 'prep_phrase', 'abbrev', 'contraction'}


def latin(s):
    s = s.strip()
    if not s or ' ' in s: return False
    for ch in s:
        if ch.isalpha():
            n = unicodedata.name(ch, '')
            if not (n.startswith('LATIN') or n.startswith('GREEK SMALL LETTER THETA') or ch in 'ʾʿəðθŋʃʒɣχħ'):
                return False
    return True


def kaikki(lang_file):
    forms = []
    for line in open(os.path.join(RAW, 'kaikki', lang_file), encoding='utf-8'):
        w, rom, pos = (line.rstrip('\n').split('\t') + ['', '', ''])[:3]
        if pos in SKIP_POS: continue
        rom = re.sub(r'\{\{[^}]*$|[{}]', '', rom)
        f = rom if rom and latin(rom) else (w if latin(w) else '')
        if lang_file in CUNEIFORM and any(ch.isupper() for ch in f):
            continue        # Sumerograms / Akkadograms are not phonetic words of the language
        if f and f[0] != '-' and f[-1] != '-' or (f and pos in ('noun', 'verb', 'adj', 'name')):
            forms.append(f)
    return forms


def proto_semitic():
    p = os.path.join(RAW, 'wiktionary', 'Proto-Semitic.txt')
    out = []
    for t in open(p, encoding='utf-8'):
        t = t.strip().split('/', 1)[-1]
        if t.startswith('-') or t.endswith('-') and len(t) < 4: continue
        out.append(t.strip('-*'))
    return out


CUNEIFORM = {'Hittite.tsv', 'Luwian.tsv', 'Hurrian.tsv'}

LANGS = {
    'Luwian': 'Luwian.tsv', 'Hurrian': 'Hurrian.tsv',
    'Hittite': 'Hittite.tsv', 'Akkadian': 'Akkadian.tsv', 'Ugaritic': 'Ugaritic.tsv', 'Hebrew': 'Hebrew.tsv',
    'Aramaic': 'Aramaic.tsv', 'Syriac': 'ClassicalSyriac.tsv', 'Etruscan': 'Etruscan.tsv',
    'AncientGreek': 'AncientGreek.tsv', 'Hungarian': 'Hungarian.tsv', 'Basque': 'Basque.tsv',
    'Sumerian': 'Sumerian.tsv', 'Egyptian': 'Egyptian.tsv', 'Sanskrit': 'Sanskrit.tsv',
    'OldGeorgian': 'OldGeorgian.tsv', 'Georgian': 'Georgian.tsv', 'Tamil': 'Tamil.tsv',
    'Nahuatl': 'ClassicalNahuatl.tsv', 'OldPersian': 'OldPersian.tsv',
}


def main():
    summary = []
    sources = {k: (lambda f=v: kaikki(f)) for k, v in LANGS.items()}
    if os.path.exists(os.path.join(RAW, 'wiktionary', 'Proto-Semitic.txt')):
        sources['ProtoSemitic'] = proto_semitic
    for lang, fn in sources.items():
        seen = {}
        for f in fn():
            sp = spell(f)
            if sp and sp not in seen:
                seen[sp] = f
        with open(os.path.join(OUT, lang + '.tsv'), 'w', encoding='utf-8') as o:
            o.write('source\tspelling\n')
            for sp, f in seen.items():
                o.write(f'{f}\t{sp}\n')
        n3 = sum(1 for s in seen if s.count('-') >= 2)
        summary.append((lang, len(seen), n3))
        print(f'{lang:14s} {len(seen):6d} spellings, {n3:6d} with >=3 syllables')


if __name__ == '__main__':
    main()
