"""Проверка цитат Ф10 и сводка по классам."""
import json, re, sys
from collections import Counter
from pathlib import Path
R = Path(sys.argv[1]); norm = lambda s: re.sub(r'\s+', ' ', s.replace('ё', 'е')).strip().lower()
g = lambda c: 'GK' if c.startswith('GK') else c
S = json.load(open(R / 'f10/sample_by_id.json')); rows = []; missing = set(S)
for f in sorted((R / 'f10/res').glob('v*.jsonl')):
    for l in f.read_text().splitlines():
        if not l.strip(): continue
        r = json.loads(l); c = S.get(r.get('id'))
        if not c: continue
        missing.discard(r['id'])
        r['ok'] = bool(r.get('quote_law')) and norm(r['quote_law']) in norm(c['text']) and norm(r.get('quote_code', '')) in norm(c['ctext'])
        rows.append(dict(r, code=g(c['code']), law=c['law'], title=c['title'], art=c['art'], p=c['p'], src=c['code'], text=c['text'], ctext=c['ctext']))
json.dump(rows, open(R / 'f10/results.json', 'w'), ensure_ascii=False, indent=1)
print('оценено', len(rows), 'из', len(S), '| нет:', len(missing), '| плохих цитат:', sum(not r['ok'] for r in rows if r['cls'] != 'net'))
print(Counter(r['cls'] for r in rows))
for code in sorted({r['code'] for r in rows}):
    print(' ', code, dict(Counter(r['cls'] for r in rows if r['code'] == code)))
