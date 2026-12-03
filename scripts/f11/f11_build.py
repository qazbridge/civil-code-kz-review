"""Ф11: списки целей сценариев для калькулятора каскада Ф7 (cascade_union.py)."""
import json, collections
T = '/Users/bagdatzhaxy/Desktop/Claude/tmp/2026-12-03-f1'
ID = dict(**{'GK-OP': 'K940001000_', 'GK-OSP': 'K990000409_'}, PK='K1500000375', CK='K2600000255', StrK='K2600000253',
          ZK='K030000442_', LK='K030000477_', VK='K2500000178', Nedra='K1700000125', EK='K2100000400', NK='K2500000214',
          TamK='K1700000123', SocK='K2300000224', TK='K1500000414', SemK='K1100000518', ZdrK='K2000000360', BK='K2500000171',
          UK='K1400000226', UPK='K1400000231', UIK='K1400000234', KoAP='K1400000235', GPK='K1500000377', APPK='K2000000350')
# кто сохраняет норму при дубле: выше по списку
PRI = ['GK-OP', 'GK-OSP', 'PK', 'NK', 'TK', 'SocK', 'SemK', 'ZK', 'LK', 'VK', 'Nedra', 'EK', 'StrK', 'CK', 'BK', 'TamK',
       'ZdrK', 'UK', 'UPK', 'GPK', 'APPK', 'KoAP', 'UIK']
tg = lambda code, art: f"{ID[code]}:{art}"
f9 = json.load(open(f'{T}/out/f1_results.json'))
A1 = set()
for r in f9['batch']:
    if r['cls'] == 'dubl':
        a, b = r['a'], r['b']
        lo = max((a, b), key=lambda u: PRI.index(u['code']))
        A1.add(tg(lo['code'], lo['art']))
for r in f9['pairs']:
    if r['cls'] == 'dubl':
        sides = [s.split()[:2] for s in (r['a'], r['b'])]
        lo = max(sides, key=lambda s: PRI.index(s[0]))
        A1.add(tg(lo[0], lo[1]))
f10 = json.load(open(f'{T}/f10/results_clean.json'))
A2own = sorted({r['law'] for r in f10 if r['cls'] == 'dubl'})
PROC = {'UPK', 'GPK', 'KoAP', 'APPK'}
E = set()
for r in f9['batch']:
    if r['cls'] == 'parallel' and r['a']['code'] in PROC and r['b']['code'] in PROC:
        E |= {tg(r['a']['code'], r['a']['art']), tg(r['b']['code'], r['b']['art'])}
NPM = [tg('UIK', n) for n in range(39, 50)] + [tg('ZdrK', n) for n in range(184, 195)]
fix = ['K940001000_:152', 'K2600000255:49', 'K940001000_:253', 'K1500000375:7', 'K940001000_:11', 'K1500000375:177',
       'K940001000_:10', 'K1500000375:28', 'K990000409_:1002', 'K2600000255:23', 'K990000409_:917', 'K2600000255:38',
       'K2300000224:145', 'K1400000234:41', 'K2000000360:186', 'K2100000400:222', 'K2500000178:86',
       'K2100000400:213', 'K2100000400:238', 'K030000442_:140', 'K940001000_:224', 'K1500000375:46',
       'K1400000226:48', 'K1400000234:78', 'K940001000_:319', 'K940001000_:71', 'K940001000_:22']
P = [
    dict(id='A1', title='Чистка дублей между кодексами (Ф9)', targets=sorted(A1), own=sorted({t.split(':')[0] for t in A1})),
    dict(id='A2', title='Чистка дублей кодексов в законах (Ф10, проверенная часть)', targets=[], own=A2own),
    dict(id='B', title='ПК становится кодексом о госрегулировании (перенос 22 и утрата 24 статей, ст. 1 и 7 ПК, ст. 19 ГК)', targets=[], own=[]),
    dict(id='B2', title='Для сравнения: упразднить ПК целиком (вариант A из Ф3)', targets=['K1500000375'], own=['K1500000375']),
    dict(id='V', title='Законы о хозяйственных товариществах, ТОО и АО в один акт', targets=['U950002255_', 'EKB529', 'Z030000415_', 'K940001000_:77', 'K940001000_:85'],
         own=['U950002255_', 'EKB529', 'Z030000415_', 'K940001000_']),
    dict(id='G', title='Правила коллизий и запрет дублей в Законе о правовых актах, ответные правки ГК ст. 3, ПК ст. 1, ЦК ст. 2',
         targets=['Z1600000480:12', 'Z1600000480:25', 'Z1600000480:27', 'K940001000_:3', 'K1500000375:1', 'K2600000255:2'],
         own=['Z1600000480', 'K940001000_', 'K1500000375', 'K2600000255']),
    dict(id='D', title='НПМ в одном акте (Социальный кодекс), в УИК и Кодексе о здоровье отсылки', targets=NPM, own=['K1400000234', 'K2000000360']),
    dict(id='E', title='Общая часть процессуального права (УПК, ГПК, КоАП, АППК)', targets=sorted(E), own=[ID[c] for c in PROC]),
    dict(id='F', title='Точечное снятие подтверждённых коллизий Ф9 и Ф10', targets=fix, own=sorted({t.split(':')[0] for t in fix})),
]
json.dump(P, open(f'{T}/f11/scenarios.json', 'w'), ensure_ascii=False, indent=1)
for p in P: print(p['id'], len(p['targets']), len(p['own']), p['title'][:60])
