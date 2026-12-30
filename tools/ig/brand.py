"""Marke HiddenGem.Atlas: Schlüsselloch, Farben je Schlüssel, Schrift. Gilt für Reels, Titelbilder, Storys und Karussell (seit 30.12.2026)."""
import os, html, re
from style import W, H, F, HERE, REPO, media, Shot
KEYS = {  # Farbe, Tinte, Name
 'city':    ('#CDE2F4', '#13243D', 'Key to the city'),
 'room':    ('#F6E7B4', '#43142A', 'Room key'),
 'change':  ('#DDD3F0', '#2B1D49', 'Key change'),
 'wine':    ('#F1CDCD', '#54122A', 'Wine key'),
 'figures': ('#CFE2CB', '#12382B', 'Key figures'),
 'dates':   ('#FAD0AE', '#4C2012', 'Key dates'),
 'low':     ('#BEE4DC', '#0D3639', 'Low-key'),
 'note':    ('#14243D', '#F6E7B4', 'Keynote'),
 'off':     ('#DCE9A6', '#2B3B10', 'Off-key'),
}
CSS = f'''@font-face{{font-family:IS;src:url({F}instrument-serif-latin-400-normal.woff2)}}@font-face{{font-family:IS;font-style:italic;src:url({F}instrument-serif-latin-400-italic.woff2)}}
@font-face{{font-family:SA;font-weight:400 700;src:url({F}instrument-sans-latin-wght-normal.woff2)}}
*{{box-sizing:border-box;margin:0;padding:0}}html,body{{background:transparent}}
.sm{{font-family:SA,"Noto Color Emoji";font-weight:600;letter-spacing:-.028em;line-height:1.06;text-align:center;text-wrap:balance}}
.bg{{font-family:IS,"Noto Color Emoji";font-weight:400;letter-spacing:-.026em;line-height:.86;text-align:center;white-space:nowrap}}
.by{{font-family:SA;font-weight:600;font-size:31px;letter-spacing:-.01em;display:inline-flex;align-items:center;gap:13px;white-space:nowrap}}.by i{{font-family:IS;font-size:39px;font-weight:400;letter-spacing:0}}'''
# Schlüsselloch: Kreis mit Schaft. Grundform 200x200, Kreis-Mitte (100,76), r 46
HOLE = 'M70.5 111.300A46 46 0 1 1 129.500 111.300L145 168.200Q146.500 174 140.500 174H59.500Q53.500 174 55 168.200Z'
GEM = 'M81 55H119L134 74L100 114L66 74Z'
FAC = 'M66 74H134M81 55L89.500 74L100 55L110.500 74L119 55M89.500 74L100 114L110.500 74'
def mark(size, ink, gem=None, extra=''):
    """Bildmarke. gem = Farbe des Steins (Hintergrundfarbe)."""
    return f'<svg width="{size}" height="{size * 156 / 100:.1f}" viewBox="50 26 100 152" style="display:block;{extra}"><path d="{HOLE}" fill="{ink}"/><path d="{GEM}" fill="{gem}"/><path d="{FAC}" fill="none" stroke="{ink}" stroke-width="3.300" stroke-linejoin="round"/></svg>'
def rich(t): return re.sub(r'\*(.+?)\*', r'<i>\1</i>', html.escape(t).replace('\n', '<br>'))
FIT = '<script>document.fonts.ready.then(()=>document.querySelectorAll("[data-fit]").forEach(e=>{const m=+e.dataset.fit;let s=parseFloat(getComputedStyle(e).fontSize);const r=document.createRange();r.selectNodeContents(e);while(s>40&&r.getBoundingClientRect().width>m){s-=2;e.style.fontSize=s+"px"}}))</script>'
def byline(k, extra='', y=250):
    c, ink, n = KEYS[k]; return f'<div style="position:absolute;left:0;right:0;top:{y}px;text-align:center;color:{ink}"><span class="by">{mark(27, ink, c)}<span>hiddengem.atlas</span><i>{html.escape(n)}{extra}</i></span></div>'
def head(k, small, big, after='', y=330, sm=80, bg=330, fit=930, af=58, ink=None, gap=0):
    """Dreiklang: kleine Zeile, großes Wort, kleine Zeile."""
    c, i, n = KEYS[k]; ink = ink or i
    return f'<div style="position:absolute;left:50px;right:50px;top:{y}px;color:{ink}">' + (f'<div class="sm" data-fit="940" style="font-size:{sm}px;white-space:nowrap">{rich(small)}</div>' if small else '') + (f'<div class="bg" data-fit="{fit}" style="font-size:{bg}px;margin-top:{gap}px;padding:.05em 0 .14em">{rich(big)}</div>' if big else '') + (f'<div class="sm" data-fit="900" style="font-size:{af}px;white-space:nowrap">{rich(after)}</div>' if after else '') + '</div>'
def holepath(cx, cy, r):
    s = r / 46; return f'<g transform="translate({cx - 100 * s:.2f} {cy - 76 * s:.2f}) scale({s:.4f})"><path d="{HOLE}"/></g>'
def sheet(k, inner, hole=(540, 1130, 262)):
    """Farbige Seite mit durchsichtigem Schlüsselloch, feiner Linie und etwas Tiefe."""
    c, ink, n = KEYS[k]; hp = holepath(*hole); s = hole[2] / 46
    return f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="position:absolute;inset:0"><defs><mask id="m"><rect width="{W}" height="{H}" fill="#fff"/><g fill="#000">{hp}</g></mask><mask id="q"><rect width="{W}" height="{H}" fill="#000"/><g fill="none" stroke="#fff" stroke-linejoin="round" stroke-width="{39 / s:.3f}">{hp}</g><g fill="#000" stroke="#000" stroke-linejoin="round" stroke-width="{30 / s:.3f}">{hp}</g></mask><mask id="i"><g fill="#fff">{hp}</g></mask><filter id="b" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="20"/></filter></defs><g mask="url(#i)"><g fill="none" stroke="#000" stroke-opacity=".5" stroke-width="{34 / s:.3f}" filter="url(#b)" transform="translate(0 12)">{hp}</g></g><rect width="{W}" height="{H}" fill="{c}" mask="url(#m)"/><rect width="{W}" height="{H}" fill="{ink}" mask="url(#q)"/></svg>' + inner
def wrap(x): return '<style>' + CSS + '</style>' + x + FIT
def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
