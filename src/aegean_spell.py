"""Render a word of any language (Latin-script romanization) as it would plausibly be spelled in an
Aegean CV syllabary (Linear B orthographic conventions), and reduce Linear A/B transliterations and
claimed sign values to the same phonological alphabet.

Reduced alphabet (deliberately coarse, identical for every language, so no language is favoured):
  vowels    a e i o u
  consonants p (p b f ph v-as-b)  t (t th ṭ θ)  d (d ð)  k (k g q kh c ḳ x ḫ γ)  s (s š ś ṣ ṯ)
             z (z ts dz ẓ c-as-ts)  r (r l)  m  n  w (w v)  j (y j)
  laryngeals/h (h ḥ ʾ ʿ ʔ ꜣ ꜥ) are not written.
Orthographic rules (Linear B practice, Ventris & Chadwick):
  * every consonant is written with the following vowel (CV);
  * word-final consonants are omitted;
  * s, r, m, n before another consonant are omitted;
  * other pre-consonantal consonants (stop + r, stop + stop ...) take the vowel of the next syllable;
  * long vowels / doubled letters are written once.
"""
import unicodedata, re

VOW = set('aeiou')

_DIGRAPHS = [('tsh', 'z'), ('sch', 's'), ('ph', 'p'), ('th', 't'), ('kh', 'k'), ('ch', 'k'), ('gh', 'k'),
             ('sh', 's'), ('zh', 's'), ('ts', 'z'), ('dz', 'z'), ('ps', 'ps'), ('qu', 'kw'), ('ng', 'nk'),
             ('dh', 'd'), ('bh', 'p'), ('ou', 'u'), ('ei', 'e'), ('ae', 'e'), ('oe', 'e')]

_MAP = {'b': 'p', 'f': 'p', 'v': 'w', 'g': 'k', 'q': 'k', 'c': 'k', 'x': 'ks', 'h': '', 'l': 'r',
        'y': 'j', 'ð': 'd', 'θ': 't', 'ŋ': 'n', 'ɲ': 'n', 'ʃ': 's', 'ʒ': 's', 'ç': 's', 'ə': 'e',
        'ɛ': 'e', 'ɔ': 'o', 'æ': 'e', 'ø': 'o', 'œ': 'e', 'ü': 'u', 'ö': 'o', 'ı': 'i', 'ɨ': 'i',
        'ʾ': '', 'ʿ': '', 'ʔ': '', 'ꜣ': '', 'ꜥ': '', "'": '', '’': '', 'ʼ': '', 'ʻ': '', 'ˀ': '',
        'ħ': '', 'ɣ': 'k', 'χ': 'k', 'ḫ': 'k', 'ḥ': '', 'ṭ': 't', 'ṣ': 's', 'ś': 's', 'š': 's',
        'ṯ': 's', 'ḏ': 'd', 'ẓ': 'z', 'ḳ': 'k', 'ž': 's', 'č': 'z', 'ǧ': 'k', 'ġ': 'k', 'ḍ': 'd',
        'ṇ': 'n', 'ṅ': 'n', 'ñ': 'n', 'ṃ': 'm', 'ṁ': 'm', 'ṛ': 'ri', 'ḷ': 'r', 'ẖ': 'k', 'ṉ': 'n',
        'ṟ': 'r', 'ḻ': 'r', 'ḇ': 'p', 'ḡ': 'k', 'ḵ': 'k', 'ṗ': 'p', 'ṿ': 'w', 'j': 'j', 'w': 'w',
        'ʷ': 'w', 'ʰ': ''}
_KEEP_DIACRITIC = set('ḫḥṭṣśšṯḏẓḳžčǧġḍṇṅñṃṁṛḷẖṉṟḻḇḡḵṗṿ')


def normalize(word):
    """Romanized word -> string over the reduced alphabet (letters only)."""
    w = word.lower().strip()
    w = re.sub(r'[₀-₉0-9\[\]\(\)\{\}<>⸢⸣\.\?!#*/=+]', '', w)
    w = w.replace('-', '')
    out = []
    for ch in unicodedata.normalize('NFC', w):
        if ch in _KEEP_DIACRITIC or ch in _MAP:
            out.append(_MAP.get(ch, ch)); continue
        base = unicodedata.normalize('NFD', ch)[0]
        out.append(base)
    w = ''.join(out)
    for a, b in _DIGRAPHS:
        w = w.replace(a, b)
    w = ''.join(_MAP.get(c, c) for c in w)
    w = re.sub(r'[^aeioupdtkszrmnwj]', '', w)
    w = re.sub(r'(.)\1+', r'\1', w)       # geminates and long vowels written once
    return w


def syllabify(ph):
    """Reduced-alphabet string -> list of CV / V syllables in Linear B spelling."""
    syl = []
    i, n = 0, len(ph)
    while i < n:
        c = ph[i]
        if c in VOW:
            syl.append(c); i += 1; continue
        # consonant: find next vowel
        j = i
        while j < n and ph[j] not in VOW:
            j += 1
        cluster = ph[i:j]
        if j == n:            # word-final consonants: omitted
            break
        v = ph[j]
        # write cluster: drop s/r/m/n when pre-consonantal; others get the following vowel
        for k, cc in enumerate(cluster):
            last = (k == len(cluster) - 1)
            if last:
                syl.append(cc + v)
            elif cc in 'srmn':
                continue
            else:
                syl.append(cc + v)
        i = j + 1
    return [_fix(s) for s in syl]


# CV combinations absent from the Linear B grid are written with the nearest existing sign
_ABSENT = {'wu': 'u', 'ji': 'i', 'zi': 'si', 'zu': 'su', 'ju': 'ju', 'qu': 'ku'}


def _fix(s):
    return _ABSENT.get(s, s)


def spell(word):
    """Romanized word -> Linear-B-style transliteration 'ka-ra-pa' (or '' if nothing writable)."""
    return '-'.join(syllabify(normalize(word)))


def reduce_translit(tr):
    """Linear A/B transliteration ('pa-i-to', 'a2', 'pu2', 'ra2') -> reduced syllable string."""
    out = []
    for s in tr.split('-'):
        s = s.lower()
        s = {'a2': 'a', 'a3': 'a-i', 'pu2': 'pu', 'ra2': 'ra', 'ra3': 'ra-i', 'ro2': 'ro', 'ta2': 'ta',
             'pa3': 'pa', 'pte': 'te', 'nwa': 'na', 'dwe': 'de', 'dwo': 'do', 'twe': 'te', 'two': 'to',
             'swi': 'si', 'au': 'a-u', 'ai': 'a-i'}.get(s, s)
        for part in s.split('-'):
            part = normalize(part)
            if part.startswith('q'): part = 'k' + part[1:]
            out.append(_fix(part))   # same absent-sign substitutions as spell() (zu->su, ji->i, ...)
    return '-'.join(out)


def skeleton(tr):
    """Consonant skeleton of a reduced transliteration: 'ka-ra-pa' -> 'krp'."""
    return ''.join(c for c in tr if c not in VOW and c != '-')


if __name__ == '__main__':
    for w in ['Phaistos', 'ánthrōpos', 'khalkeús', 'tripous', 'šarrum', 'karpatum', 'ḫar-tág-ga-aš',
              'Knossos', 'Amnisos', 'basileus', 'shtaltán', 'kaṯkūṯā', 'tiwad']:
        print(w, '->', spell(w))
