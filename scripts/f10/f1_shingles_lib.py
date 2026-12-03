"""Ф1: почти совпадающие пункты между кодексами РК (шинглы по 6 слов, containment)."""
import json, re, sys
from collections import defaultdict, Counter
from itertools import combinations
from pathlib import Path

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

