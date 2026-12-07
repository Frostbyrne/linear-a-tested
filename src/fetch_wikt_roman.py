"""For a list of Wiktionary titles, fetch wikitext (50 per request) and extract a Latin romanization
from the language section's head template (tr= parameter) or the title itself if Latin."""
import sys, json, re, time, urllib.request, urllib.parse
UA = {'User-Agent': 'lexicon-research-script/0.1 (academic, non-commercial)'}
lang, inp, out = sys.argv[1], sys.argv[2], sys.argv[3]
titles = [t.strip() for t in open(inp, encoding='utf-8') if t.strip()]
res = []
for i in range(0, len(titles), 50):
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'revisions', 'rvprop': 'content', 'rvslots': 'main',
                                'titles': '|'.join(titles[i:i + 50]), 'format': 'json', 'formatversion': 2})
    d = json.load(urllib.request.urlopen(urllib.request.Request('https://en.wiktionary.org/w/api.php?' + q, headers=UA), timeout=60))
    for p in d['query']['pages']:
        t = p['title']; txt = p.get('revisions', [{}])[0].get('slots', {}).get('main', {}).get('content', '')
        sec = txt.split('==' + lang + '==', 1)[-1] if ('==' + lang + '==') in txt else txt
        m = re.search(r'\|\s*tr\s*=\s*([^|}\n]+)', sec)
        word = t.split('/', 1)[-1] if t.startswith('Reconstruction:') else t
        rom = m.group(1).strip() if m else (word if re.fullmatch(r"[\w\-ʾʿ]+", word) and word.isascii() or not any(ord(c) > 0x2FFF for c in word) else '')
        res.append((t, rom))
    time.sleep(3)
with open(out, 'w', encoding='utf-8') as f:
    for t, r in res: f.write(f'{t}\t{r}\tnoun\n')
print(lang, len(res), sum(1 for _, r in res if r))
