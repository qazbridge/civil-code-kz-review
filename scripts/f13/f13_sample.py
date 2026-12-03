import json, random, collections
random.seed(13)
out = []
# Ф9 текстовые совпадения: все nedopustimoe + 20% остальных по классам
f9 = [json.loads(l) for l in open('out/f9-sovpadeniya.jsonl')]
cb = json.load(open('out/cands_by_id.json'))
def strat(rows, key, must, frac=0.2):
    by = collections.defaultdict(list)
    for r in rows: by[r[key]].append(r)
    pick = []
    for k, v in by.items():
        n = len(v) if k in must else max(1, round(len(v) * frac))
        pick += random.sample(v, n)
    return pick
for r in strat(f9, 'klass', {'nedopustimoe'}):
    c = cb[r['id']]
    out.append({'id': 'h' + r['id'], 'src': 'f9', 'our': r['klass'],
                'A': f"{c['a']['code']} ст. {c['a']['art']} п. {c['a']['p']}", 'A_text': c['a']['text'][:1500],
                'B': f"{c['b']['code']} ст. {c['b']['art']} п. {c['b']['p']}", 'B_text': c['b']['text'][:1500]})
# Ф9 смысловые находки по парам: все nedopustimoe + 20% прочих, проверка утверждения
pp = [json.loads(l) for l in open('out/f9-prioritetnye-pary.jsonl')]
for i, r in enumerate(strat(pp, 'cls', {'nedopustimoe'})):
    out.append({'id': f'p{i:03d}', 'src': 'f9pairs', 'our': r['cls'], 'A': r['a'], 'B': r['b'],
                'claim': r.get('why', ''), 'topic': r.get('topic', ''),
                'A_text': r.get('quote_a', ''), 'B_text': r.get('quote_b', '')})
# Ф10 закон против кодекса
v = json.load(open('f10/results_clean.json'))
for r in strat(v, 'cls', {'nedopustimoe'}):
    out.append({'id': 'z' + r['id'], 'src': 'f10', 'our': r['cls'],
                'A': f"Закон «{r['title']}» ({r['law']})", 'A_text': r['text'][:1500],
                'B': f"{r['code']} ст. {r['art']} п. {r['p']}", 'B_text': r['ctext'][:1500]})
json.dump(out, open('f13/sample_key.json', 'w'), ensure_ascii=False, indent=0)
random.shuffle(out)
blind = [{k: x[k] for k in x if k not in ('our', 'claim')} for x in out]
claims = {x['id']: x.get('claim') for x in out if x['src'] == 'f9pairs'}
for i in range(0, len(blind), 60):
    with open(f'f13/batches/k{i//60:02d}.jsonl', 'w') as f:
        for x in blind[i:i+60]: f.write(json.dumps(x, ensure_ascii=False) + '\n')
print(len(out), collections.Counter(x['src'] for x in out), collections.Counter((x['src'], x['our']) for x in out))
