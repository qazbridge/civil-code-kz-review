"""Ф10: абзацы законов против пунктов 23 кодексов (шинглы по 6 слов) + доля отсылок в законе.
python3 f10_laws.py <codes_dir> <acts.tsv> <corpus> <out_dir>"""
import json, re, sys, os
from collections import defaultdict, Counter
from pathlib import Path
sys.path.insert(0, os.path.dirname(__file__))
from f1_shingles_lib import units, shingles, K
CODES, ACTS, CORPUS, OUT = map(Path, sys.argv[1:5]); OUT.mkdir(exist_ok=True)
DF_MAX, THR, MIN_SH = 50, 0.5, 8
REF = re.compile(r'(в соответствии с|в порядке, (?:установленном|предусмотренном)|предусмотренн\w+|установленн\w+|согласно)\s[^.;]{0,80}?(кодекс\w*|законодательств\w+|закон\w*)', re.I)

U = []
for f in sorted(CODES.glob('*.md')):
    U += list(units(f.stem, f.read_text(encoding='utf-8')))
for u in U: u['text'] = re.split(r'\s*Сноска\.', u['text'])[0]; u['sh'] = shingles(u['text'])
df = Counter(h for u in U for h in u['sh'])
idx = defaultdict(list)
for i, u in enumerate(U):
    u['sh'] = {h for h in u['sh'] if df[h] <= DF_MAX}
    for h in u['sh']: idx[h].append(i)
print('кодексы:', len(U), 'пунктов', flush=True)

def latest(code):
    d = CORPUS / code / 'ru'
    fs = sorted(d.glob('*.md')) if d.is_dir() else []
    return fs[-1] if fs else None

cand = open(OUT / 'cand.jsonl', 'w', encoding='utf-8'); laws = open(OUT / 'laws.jsonl', 'w', encoding='utf-8')
n = 0
for line in open(ACTS, encoding='utf-8'):
    act_id, title, level = line.rstrip('\n').split('\t')[:3]
    f = latest(act_id)
    if not f: continue
    paras = copies = refs = 0; by_code = Counter()
    for raw in f.read_text(encoding='utf-8').splitlines():
        s = re.sub(r'\s*\{#[^}]*\}', '', raw).strip()
        s = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', s)
        if len(s) < 60 or s.startswith(('#', '>', '|', '<!--', '---', 'Сноска', '*')): continue
        paras += 1
        if REF.search(s): refs += 1
        sh = shingles(s)
        if len(sh) < MIN_SH: continue
        hits = Counter(i for h in sh for i in idx.get(h, ()))
        best = None
        for i, c in hits.items():
            sc = c / min(len(sh), max(len(U[i]['sh']), 1))
            if sc >= THR and (best is None or sc > best[0]): best = (sc, i)
        if best:
            copies += 1; u = U[best[1]]; by_code[u['code']] += 1
            cand.write(json.dumps(dict(law=act_id, title=title, level=level, text=s[:1500], score=round(best[0], 3),
                code=u['code'], art=u['art'], p=u['p'], ctext=u['text'][:1500]), ensure_ascii=False) + '\n')
    laws.write(json.dumps(dict(law=act_id, title=title, level=level, paras=paras, copies=copies, refs=refs,
        by_code=dict(by_code)), ensure_ascii=False) + '\n')
    n += 1
    if n % 200 == 0: print(n, flush=True)
print('законов:', n)
