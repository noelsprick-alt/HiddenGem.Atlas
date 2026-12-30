"""Kleine Karten für die Reels: Abwesenheitsnotiz, Rechnung, Notizzettel, Hundebewertung, Türhänger."""
import html, re
from style import F, HERE
from brand import KEYS, mark
CARD = ''
def R(t): return re.sub(r'\*(.+?)\*', r'<i>\1</i>', html.escape(t).replace('\n', '<br>'))
MAIL = ['I’m on a boat.\nOne bar of signal.\nI’m using it *for dinner.*', 'If it’s urgent,\n*ask him.*', 'I saw your email.\nThen I *closed it again.*', 'I’m back on Monday.\nEmotionally, *Wednesday.*']
def box(inner, bg='#FFFDF7', ink='#1c1a17', pad='44px 52px 52px', extra=''): return f'<div style="background:{bg};color:{ink};border-radius:36px;padding:{pad};box-shadow:0 30px 80px rgba(20,15,10,.28);{extra}">{inner}</div>'
def card(v, k):
    c, ink, _ = KEYS[k]; a, *r = v.split('|')
    if k == 'note': ink = '#14243D'
    if a == 'mail':
        n = int(r[0]); return box(f'<div style="display:flex;justify-content:space-between;align-items:baseline;font:600 34px SA;opacity:.6"><span>Out of office</span><span>{n} / 4</span></div><div style="height:3px;background:{ink};opacity:.16;margin:24px 0 30px"></div><div style="font:400 104px/1 IS;letter-spacing:-.02em">{R(MAIL[n - 1])}</div>', ink=ink)
    if a == 'notes':
        ln = ''.join(f'<div style="display:flex;align-items:center;gap:26px;margin-top:38px"><i style="width:46px;height:46px;border:4px solid {ink};border-radius:50%"></i><b style="background:{ink};height:46px;width:{w}px;border-radius:8px"></b></div>' for w in (520, 640, 400)); return box(f'<div style="font:400 120px/1 IS;letter-spacing:-.02em">Goals <i>2027</i></div>{ln}', ink=ink)
    if a == 'bill':   # bill|Zeile;Betrag|...|=Summe;Betrag
        rows = ''
        for q in r:
            l, b = q.split(';'); tt = l[0] == '='; rows += f'<div style="display:flex;justify-content:space-between;align-items:baseline;{"border-top:4px solid " + ink + ";margin-top:26px;padding-top:20px" if tt else "margin-top:20px"}"><span style="font:600 46px SA;letter-spacing:-.02em">{R(l.lstrip("="))}</span><span style="font:400 {150 if tt else 104}px/1 IS;letter-spacing:-.02em">{R(b)}</span></div>'
        return box(rows, ink=ink)
    if a == 'review':
        n = int(r[0]); im = 'file://' + HERE + '/plan/donna.jpg'; L = ['Breakfast late. Again.', 'Staff too cuddly.', 'Would *stay forever.*']
        return box(f'<div style="display:flex;align-items:center;gap:28px"><b style="width:124px;height:124px;border-radius:50%;background:url({im}) 55% 78%/230%"></b><div><div style="font:400 74px/1 IS">Donna</div><div style="font:600 34px SA;opacity:.6;margin-top:6px">Permanent guest</div></div><div style="margin-left:auto;font-size:60px;letter-spacing:.02em">★<span style="opacity:.22">★★★★</span></div></div>' + ''.join(f'<div style="font:400 88px/1.02 IS;letter-spacing:-.02em;margin-top:22px;opacity:{1 if i < n else 0}">{R(q)}</div>' for i, q in enumerate(L)), ink=ink)
    if a == 'quote': return box(f'<div style="font:600 36px SA;opacity:.6">{html.escape(r[0])}</div><div style="font:400 {r[2] if len(r) > 2 else 118}px/.98 IS;letter-spacing:-.02em;margin-top:16px">{R(r[1])}</div>', ink=ink)
    if a == 'pill': return f'<div style="text-align:center"><span style="display:inline-block;background:{c};color:{ink};border-radius:999px;font:600 40px SA;letter-spacing:-.02em;padding:16px 34px 18px;box-shadow:0 8px 26px rgba(0,0,0,.16);white-space:nowrap">Comment <span style="font:italic 400 52px/.8 IS">{html.escape(r[0])}</span> for the free guide</span></div>'
