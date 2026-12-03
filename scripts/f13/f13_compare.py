import json, glob, re, collections
key = {x['id']: x for x in json.load(open('f13/sample_key.json'))}
codes = {p.split('/')[-1][:-3]: open(p).read() for p in glob.glob('codes/*.md')}
norm = lambda s: re.sub(r'\s+', ' ', (s or '')).strip().lower()
allc = norm(' '.join(codes.values()))
# детализация и параллель считаются одной группой; отступление и «нет» тоже не коллизия
G = {'dubl': 'dubl', 'detal': 'ok', 'parallel': 'ok', 'otstuplenie': 'ok', 'net': 'net',
     'nedopustimoe': 'koll', 'neyasno': 'neyasno'}
res, miss, badq = {}, [], 0
for f in sorted(glob.glob('f13/res/*.jsonl')):
    for l in open(f):
        l = l.strip()
        if not l: continue
        try: r = json.loads(l)
        except Exception: continue
        res[r['id']] = r
rows = []
for i, k in key.items():
    r = res.get(i)
    if not r: miss.append(i); continue
    q = norm(r.get('quote'))
    qok = bool(q) and (q in norm(k['A_text']) or q in norm(k['B_text']) or q in allc)
    badq += not qok
    rows.append({**k, 'cx': r['cls'], 'cx_why': r.get('why'), 'qok': qok,
                 'agree': G.get(k['our']) == G.get(r['cls'])})
tot = collections.Counter(); ag = collections.Counter()
for x in rows:
    g = (x['src'], G[x['our']]); tot[g] += 1; ag[g] += x['agree']
print('ответов', len(rows), 'нет ответа', len(miss), 'цитат не найдено', badq)
print('всего согласие', sum(x['agree'] for x in rows), '/', len(rows))
for g in sorted(tot): print(g, ag[g], '/', tot[g])
conf = collections.Counter((G[x['our']], G.get(x['cx'], x['cx'])) for x in rows)
print('матрица наш -> Codex', sorted(conf.items()))
json.dump(rows, open('f13/compare.json', 'w'), ensure_ascii=False, indent=1)
