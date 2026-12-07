"""Stream a kaikki.org JSONL dictionary on stdin -> TSV (word, roman, pos) on stdout. Data only; no code executed."""
import sys, json
seen = set()
for line in sys.stdin:
    try: e = json.loads(line)
    except Exception: continue
    w = e.get('word', ''); pos = e.get('pos', '')
    rom = ''
    for f in e.get('forms', []) or []:
        if 'romanization' in (f.get('tags') or []) or 'transliteration' in (f.get('tags') or []):
            rom = f.get('form', ''); break
    key = (w, rom, pos)
    if key in seen: continue
    seen.add(key)
    print(f"{w}\t{rom}\t{pos}")
