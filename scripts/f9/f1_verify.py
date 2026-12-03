"""Проверка цитат субагентов Ф1 и сводка по классам."""
import json, re, sys
from collections import Counter
from pathlib import Path
R = Path(sys.argv[1]); norm = lambda s: re.sub(r'\s+', ' ', s.replace('ё', 'е')).strip().lower()
g = lambda c: 'GK' if c.startswith('GK') else c
C = json.load(open(R / 'out/cands_by_id.json'))
codes = {f.stem: norm(f.read_text()) for f in (R / 'codes').glob('*.md')}
rows, bad, missing = [], [], set(C)
for f in sorted((R / 'res').glob('b*.jsonl')):
    for l in f.read_text().splitlines():
        if not l.strip(): continue
        r = json.loads(l); c = C.get(r['id'])
        if not c: bad.append((r['id'], 'нет id')); continue
        missing.discard(r['id'])
        ok = all(norm(r.get(q, '')) and norm(r[q]) in norm(c[s]['text']) for q, s in (('quote_a', 'a'), ('quote_b', 'b')))
        if not ok and r['cls'] not in ('net',): bad.append((r['id'], 'цитата'))
        rows.append(dict(r, pair=f"{g(c['a']['code'])}|{g(c['b']['code'])}", ok=ok, a=c['a'], b=c['b'], score=c['score']))
P = []
for f in sorted((R / 'res').glob('pairs-*.jsonl')):
    for l in f.read_text().splitlines():
        if not l.strip(): continue
        r = json.loads(l); ca, cb = r['a'].split()[0], r['b'].split()[0]
        r['ok'] = norm(r.get('quote_a', '')) in codes.get(ca, '') and norm(r.get('quote_b', '')) in codes.get(cb, '') and bool(r.get('quote_a'))
        P.append(r)
json.dump(dict(batch=rows, pairs=P), open(R / 'out/f1_results.json', 'w'), ensure_ascii=False, indent=1)
print('пачки:', len(rows), 'из', len(C), '| нет ответа:', len(missing), '| плохих цитат:', sum(1 for b in bad if b[1] == 'цитата'))
print(Counter(r['cls'] for r in rows))
by = Counter((r['pair'], r['cls']) for r in rows if r['cls'] in ('dubl', 'nedopustimoe', 'otstuplenie'))
for k, n in by.most_common(30): print(' ', k, n)
print('пары:', len(P), 'цитаты ок:', sum(r['ok'] for r in P)); print(Counter((r['pair'], r['cls']) for r in P))
