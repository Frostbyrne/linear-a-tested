"""Parse lineara.xyz LinearAInscriptions.js (public-domain data) into JSON without executing JS."""
import json, re, sys
src, out = sys.argv[1], sys.argv[2]
lines = open(src, encoding='utf-8').read().split('\n')
s = lines.index('var inscriptions = new Map([')
e = next(i for i in range(s, len(lines)) if lines[i].startswith(']);'))
body = '[' + '\n'.join(lines[s+1:e]) + ']'
body = re.sub(r',(\s*[\]}])', r'\1', body)          # trailing commas
body = re.sub(r'\\(?![\\"/bfnrtu])', r'\\\\', body)  # stray backslashes
body = re.sub(r'\\u(?![0-9a-fA-F]{4})', r'\\\\u', body)
data = json.loads(body)
keys = ['name','site','support','context','scribe','findspot','words','transliteratedWords','translatedWords']
recs = [{k: d.get(k) for k in keys} for _, d in data]
json.dump(recs, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(recs), 'inscriptions')
