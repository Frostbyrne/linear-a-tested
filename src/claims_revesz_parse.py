"""Parse Revesz 2017 WSEAS Table 13 (pdftotext -layout) into lexicon rows.
Usage: python3 -I claims_revesz_parse.py <wseas2017.txt> <first_line> <last_line>
Prints JSON list to stdout."""
import sys, json, re, unicodedata as ud

LB = {1:'da',2:'ro',3:'pa',4:'te',5:'to',6:'na',7:'di',8:'a',9:'se',10:'u',11:'po',13:'me',16:'qa',17:'za',
      20:'zo',21:'qi',23:'mu',24:'ne',26:'ru',27:'re',28:'i',29:'pu2',30:'ni',31:'sa',34:'*34',37:'ti',38:'e',
      39:'pi',40:'wi',41:'si',44:'ke',45:'de',46:'je',47:'*47',50:'pu',51:'du',53:'ri',54:'wa',55:'nu',56:'pa3',
      57:'ja',58:'su',59:'ta',60:'ra',61:'o',65:'ju',66:'ta2',67:'ki',69:'tu',70:'ko',73:'mi',74:'ze',76:'ra2',
      77:'ka',78:'qe',79:'zu',80:'ma',81:'ku',82:'*82',85:'au',86:'*86',87:'*87',118:'*118',122:'*122'}

def sign(c):
    n = ud.name(c, '')
    m = re.match(r'LINEAR A SIGN AB0*(\d+)$', n)
    if m:
        k = int(m.group(1)); return LB.get(k, f'*{k}'), f'AB{k:02d}'
    m = re.match(r'LINEAR A SIGN A0*(\d+)$', n)
    if m:
        return f'*{m.group(1)}', f'A{m.group(1)}'
    m = re.match(r'LINEAR B SYLLABLE B0*(\d+) (\w+)$', n)
    if m:
        return m.group(2).lower(), f'B{int(m.group(1)):02d}(LinB glyph)'
    return None

def isg(c):
    return 0x10000 <= ord(c) <= 0x1077F

src, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
lines = open(src).read().split('\n')[a-1:b]
rows, cur, meaning = [], None, None
for l in lines:
    if 'E-ISSN' in l or 'WSEAS TRANSACTIONS' in l or not l.strip():
        continue
    idx = [i for i, c in enumerate(l) if isg(c)]
    if idx:
        i0, i1 = idx[0], idx[-1]
        pre = l[:i0].strip()
        glyphs = [c for c in l[i0:i1+1] if isg(c)]
        rest = l[i1+1:].strip()
        parts = re.split(r'\s{2,}', rest, maxsplit=1)
        if len(parts) == 2:
            translit, cog = parts
        elif rest and ('LOGOGRAM' in rest or re.search(r'[A-Z][a-z]+\b', rest)):
            translit, cog = '', rest
        else:
            translit, cog = rest, ''
        if pre:
            meaning = pre
        conv = [sign(c) for c in glyphs]
        cur = {"gloss": meaning, "glyphs": ''.join(glyphs),
               "la": '-'.join(x[0] for x in conv), "sign_ids": [x[1] for x in conv],
               "revesz_translit": translit, "target": cog}
        rows.append(cur)
    else:
        s = l.strip()
        left = l[:20].strip()
        if left and not l.startswith(' ' * 15) and cur is not None and len(left) < 20 and l[20:].strip() == '' and re.match(r'^\(?[a-z]', left):
            # bare continuation of meaning, e.g. "(father)"
            cur["gloss"] = (cur["gloss"] or '') + ' ' + left
            continue
        if re.match(r'^\S', l) and re.split(r'\s{2,}', s)[0] and len(re.split(r'\s{2,}', s)) >= 2 and not l.startswith(' '):
            # meaning-only row with no word (e.g. 'fire  LOGOGRAM', 'every  cf. all')
            p = re.split(r'\s{2,}', s)
            meaning = p[0]
            cur = {"gloss": meaning, "glyphs": '', "la": None, "sign_ids": [], "revesz_translit": '',
                   "target": ' '.join(p[1:])}
            rows.append(cur)
        elif cur is not None:
            cur["target"] = (cur["target"] + '; ' + s).strip('; ')
json.dump(rows, sys.stdout, ensure_ascii=False, indent=0)
