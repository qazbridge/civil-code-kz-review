import sqlite3, re
SKIP = re.compile(r'^\s*О внесении (?:изменени|дополнени)|^\s*О признании утратив|ратификац|^\s*О присоединении|^\s*О подписании|^\s*О введении в действие|^\s*О республиканском бюджете|^\s*О гарантированном трансферте|^\s*Об объемах трансфертов|^\s*Об амнистии', re.I)
c = sqlite3.connect('file:/opt/aitoldy-data/indexes/law-index.sqlite?mode=ro', uri=True)
rows = [r for r in c.execute("select act_id, title_ru, level from acts where level in (3,5) and status='in_force'") if not SKIP.search(r[1] or '')]
with open('acts.tsv', 'w') as f:
    for a, t, l in rows: f.write(f"{a}\t{(t or '').replace(chr(9), ' ')}\t{l}\n")
print(len(rows), sum(1 for r in rows if r[2] == 5))
