"""Ф1: почти совпадающие пункты между кодексами РК (шинглы по 6 слов, containment)."""
import json, re, sys
from collections import defaultdict, Counter
from itertools import combinations
from pathlib import Path

CODES = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(exist_ok=True)
K, MIN_SH, DF_MAX, THR = 6, 8, 50, 0.5
ART = re.compile(r'^(?:\*\*|###\s+)Статья\s+(\d+(?:-\d+)*)\.\s*(.*?)\**\s*$')
PUNKT = re.compile(r'^(\d+(?:-\d+)?)\.\s')
SKIP = re.compile(r'^(Сноска|Примечание|ПРИМЕЧАНИЕ|###|\*\*|\[|\s*\*\s)')
group = lambda c: 'GK' if c.startswith('GK') else c

def units(code, text):
    for stop in ('Если Вы обнаружили на странице ошибку', '© 2012'):
        end = text.find(stop); text = text[:end] if end > 0 else text
    art = title = None; cur = None
    for line in text.splitlines():
        line = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', line).strip()
        m = ART.match(line)
        if m:
            if cur: yield cur
            art, title, cur = m[1], m[2], None; continue
        if not art or not line or SKIP.match(line) or 'исключен' in line[:60].lower() or 'утратил' in line[:80].lower():
            continue
        p = PUNKT.match(line)
        if p or cur is None:
            if cur: yield cur
            cur = dict(code=code, art=art, title=title, p=p[1] if p else '0', text=line)
        else:
            cur['text'] += ' ' + line
    if cur: yield cur

def shingles(t):
    w = re.findall(r'[а-яәғқңөұүһіa-z]+', t.lower().replace('ё', 'е'))
    return {hash(' '.join(w[i:i+K])) for i in range(len(w) - K + 1)}

U = []
for f in sorted(CODES.glob('*.md')):
    U += list(units(f.stem, f.read_text(encoding='utf-8')))
for u in U: u['text'] = re.split(r'\s*Сноска\.', u['text'])[0]; u['sh'] = shingles(u['text'])
df = Counter(h for u in U for h in u['sh'])
for u in U: u['sh'] = {h for h in u['sh'] if df[h] <= DF_MAX}
idx = defaultdict(list)
for i, u in enumerate(U):
    if len(u['sh']) >= MIN_SH:
        for h in u['sh']: idx[h].append(i)
hits = Counter()
for lst in idx.values():
    for i, j in combinations(lst, 2):
        if group(U[i]['code']) != group(U[j]['code']): hits[i, j] += 1
cands = []
for (i, j), n in hits.items():
    c = n / min(len(U[i]['sh']), len(U[j]['sh']))
    if c >= THR:
        a, b = sorted((U[i], U[j]), key=lambda u: u['code'])
        cands.append(dict(score=round(c, 3), a={k: a[k] for k in ('code','art','title','p','text')},
                          b={k: b[k] for k in ('code','art','title','p','text')}))
cands.sort(key=lambda c: -c['score'])
pairs = Counter((group(c['a']['code']), group(c['b']['code'])) for c in cands)
(OUT / 'candidates.jsonl').write_text('\n'.join(json.dumps(c, ensure_ascii=False) for c in cands), encoding='utf-8')
stats = Counter(group(u['code']) for u in U)
(OUT / 'stats.json').write_text(json.dumps(dict(units=dict(stats), total=len(U), candidates=len(cands),
    pairs={f'{a}|{b}': n for (a, b), n in pairs.most_common()}), ensure_ascii=False, indent=1), encoding='utf-8')
print(len(U), 'пунктов,', len(cands), 'кандидатов'); print(dict(stats))
for (a, b), n in pairs.most_common(40): print(f'{a:6} {b:6} {n}')
