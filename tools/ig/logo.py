"""Logo HiddenGem.Atlas: python3 logo.py <ausgabe>. Schreibt SVG (Schrift in Pfaden) und PNG in allen Varianten."""
import sys, os
from brand import *
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
o = sys.argv[1]; os.makedirs(o, exist_ok=True)
def fnt(n): return TTFont(f'{HERE}/fonts/instrument-serif-latin-400-{n}.woff2')  # braucht pip install brotli
R, I = fnt('normal'), fnt('italic')
def word(size, x, y, tr=-.025):
    """HiddenGem.Atlas als Pfad, Grundlinie y. Gibt Pfad und Breite zurück."""
    d = ''; x0 = x
    for f, t in ((R, 'Hidden'), (I, 'Gem'), (R, '.Atlas')):
        gs = f.getGlyphSet(); cm = f.getBestCmap(); s = size / f['head'].unitsPerEm
        for ch in t: g = cm[ord(ch)]; p = SVGPathPen(gs); gs[g].draw(TransformPen(p, (s, 0, 0, -s, x, y))); d += p.getCommands(); x += gs[g].width * s + tr * size
    return d, x - x0
def sym(x, y, h, ink, gem):
    s = h / 148; return f'<g transform="translate({x - 54.0 * s:.2f} {y - 30 * s:.2f}) scale({s:.4f})"><path d="{HOLE}" fill="{ink}"/><path d="{GEM}" fill="{gem}"/><path d="{FAC}" fill="none" stroke="{ink}" stroke-width="3.300" stroke-linejoin="round"/></g>'
def symcut(x, y, h, ink):
    """Stein als echte Aussparung, für jeden Hintergrund."""
    s = h / 148; return f'<defs><mask id="g"><rect width="4000" height="4000" fill="#fff"/><path d="{GEM}" fill="#000"/><path d="{FAC}" fill="none" stroke="#fff" stroke-width="3.300" stroke-linejoin="round"/></mask></defs><g transform="translate({x - 54.0 * s:.2f} {y - 30 * s:.2f}) scale({s:.4f})"><path d="{HOLE}" fill="{ink}" mask="url(#g)"/></g>'
def svg(w, h, inner, bg=None): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">' + (f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else '') + inner + '</svg>'
INK = {'dunkelblau': '#14243D', 'creme': '#F6E7B4', 'weiss': '#FFFFFF', 'schwarz': '#111111'}
F = {}
for n, c in INK.items():
    F[f'logo_symbol_{n}'] = svg(800, 1200, symcut(27, 40, 1120, c))
    d, w = word(300, 0, 0); F[f'logo_quer_{n}'] = svg(round(w + 340), 420, symcut(40, 60, 300, c) + f'<path transform="translate(290 300)" d="{d}" fill="{c}"/>')
    F[f'logo_hoch_{n}'] = svg(round(w + 120), 980, symcut((w + 120) / 2 - 184, 40, 560, c) + f'<path transform="translate(66 880)" d="{d}" fill="{c}"/>')
sw = lambda h: h / 148 * 92
P = {'profilbild_dunkelblau': ('#14243D', '#F6E7B4'), 'profilbild_creme': ('#F6E7B4', '#14243D'), 'profilbild_himmelblau': ('#CDE2F4', '#13243D')}
for n, (b, i) in P.items(): F[n] = svg(1080, 1080, sym(540 - sw(620) / 2, 222, 620, i, b), b)
with Shot() as sh:
    for n, s in F.items():
        open(f'{o}/{n}.svg', 'w').write(s); w, h = [int(float(x)) for x in re.search(r'width="(\d+)" height="(\d+)"', s.split('>')[0]).groups()]
        sh.pg.set_viewport_size({'width': w, 'height': h}); sh.pg.set_content(f'<style>*{{margin:0}}html,body{{background:transparent}}svg{{display:block}}</style>{s}'); sh.pg.screenshot(path=f'{o}/{n}.png', omit_background=True, clip=dict(x=0, y=0, width=w, height=h))
