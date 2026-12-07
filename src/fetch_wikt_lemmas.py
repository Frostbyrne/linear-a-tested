"""Fetch lemma titles of a Wiktionary category, then each page's wikitext head line for romanization."""
import sys, json, urllib.request, urllib.parse, time
UA = {'User-Agent': 'lexicon-research-script/0.1 (academic, non-commercial)'}
def get(params):
    url = 'https://en.wiktionary.org/w/api.php?' + urllib.parse.urlencode({**params, 'format': 'json'})
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
lang, out = sys.argv[1], sys.argv[2]
titles, cont = [], {}
while True:
    d = get({'action': 'query', 'list': 'categorymembers', 'cmtitle': f'Category:{lang} lemmas',
             'cmlimit': 500, 'cmnamespace': '0|118', **cont})
    titles += [m['title'] for m in d['query']['categorymembers']]
    if 'continue' not in d: break
    cont = {'cmcontinue': d['continue']['cmcontinue']}; time.sleep(1)
with open(out, 'w', encoding='utf-8') as f:
    for t in titles: f.write(t + '\n')
print(lang, len(titles))
