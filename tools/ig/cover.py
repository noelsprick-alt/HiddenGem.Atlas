"""Titelbilder im neuen Look (seit 30.12.2026): Foto mit getöntem Himmel (A) oder Farbseite mit Schlüsselloch (B).
python3 cover.py <ausgabe> [id ...]   ·   python3 cover.py <ausgabe> highlights"""
import sys, os, cv2, numpy as np, tempfile
from brand import *
from reel import grade
def frame(k):
    if k[0] == 'V':
        c = cv2.VideoCapture(media(k)); c.set(0, float(k.split('@')[1]) * 1000); ok, im = c.read(); assert ok, k; return im
    return cv2.imdecode(np.fromfile(media(k), np.uint8), 1)
def photo(src, focus=(.5, .5), zoom=1, flip=0, g=None, hh=H):
    im = frame(src)
    if flip: im = im[:, ::-1].copy()
    im = grade(im, {'sat': 1.08, 'con': 1.03, 'lift': .10, **(g or {})}); h, w = im.shape[:2]; s = max(W / w, hh / h) * zoom; cw, ch = W / s, hh / s
    x0, y0 = (w - cw) * focus[0], (h - ch) * focus[1]
    return cv2.warpAffine(im, np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]]), (W, hh), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
def tint(im, col, s=.92, y0=.30, y1=.62, full=.10):
    """Farbiger Himmel: oben Serienfarbe, Struktur bleibt leicht sichtbar, unten echtes Foto."""
    c = np.float32(hexrgb(col))[::-1]; h, w = im.shape[:2]; g = cv2.cvtColor(cv2.resize(im, (w // 4, h // 4), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    a = cv2.GaussianBlur(g, (0, 0), 1.5); a = cv2.resize(np.clip(1.0 + .24 * (a - a.mean()), .90, 1.04), (w, h), interpolation=cv2.INTER_LINEAR)
    y = np.linspace(0, 1, h, dtype=np.float32); k = np.clip((y1 - y) / (y1 - y0), 0, 1); k = np.maximum(k * k * (3 - 2 * k) * s, full)[:, None, None]
    return np.clip(im.astype(np.float32) * (1 - k) + (c * a[..., None]) * k, 0, 255).astype(np.uint8)
def yr(ink, y=1010): return f'<div style="position:absolute;left:64px;right:64px;top:{y}px;display:flex;justify-content:space-between;font-family:SA;font-weight:600;font-size:34px;color:{ink}"><span>20</span><span>27</span></div>'
C = {  # id: (Layout, Schlüssel, Bild, oben, groß, darunter, Optionen). A = getöntes Foto, B = Schlüsselloch, D = Tür
 '2026-12-31_dear-2027': ('A', 'dates', 'P:cala-marmols-abstieg', 'Dear', '2027', 'I’m ready for you', dict(focus=(.4, .6), drop=330)),
 '2027-01-01_tell-no-one': ('B', 'note', 'P:zuhause-balkon', 'Don’t tell anyone', 'your *goals*', 'it’s ruining them', dict(peek=(.56, .54, 1.3), g=dict(lift=.35))),
 '2027-01-02_dont-book-bruges': ('A', 'city', 'P:gent-graslei', 'Don’t book', 'Bruges', 'book this instead', dict(focus=(.35, .5))),
 '2027-01-03_out-of-office': ('B', 'off', 'P:krabi-affe', 'If it’s urgent,', 'ask *him*', '4 out-of-office replies', dict(peek=(.755, .60, 2.3))),
 '2027-01-04_hotel-math': ('A', 'figures', 'P:marrakesch-riad-pool', 'You pay €100. The hotel gets', '€75', 'a controller explains', dict(focus=(.55, .6))),
 '2027-01-05_never-ask': ('D', 'room', 'P:marrakesch-riad-pool', 'Never ask for a', 'free *upgrade*', 'ask this instead', dict(focus=(.75, .72))),
 '2027-01-06_i-drank-for-a-living': ('B', 'wine', 'P:gelsenkirchen-ruhrgebiet-noel', 'I drank', 'for a *living*', '3 rules for any wine list', dict(peek=(.685, .455, 1.18))),
 '2027-01-07_one-star': ('B', 'off', 'V:zuhause-donna@0.2', 'My dog left me', '1 *star*', 'I read the review', dict(peek=(.37, .575, 2.0))),
 '2027-01-08_your-shoe': ('B', 'city', 'P:duesseldorf-rheinufer', 'This city takes', 'your *shoe*', 'free guide to Ghent', dict(peek=(.775, .80, 2.6))),
 '2027-01-09_must-see-mallorca': ('A', 'low', 'P:cala-marmols-felsbogen', 'Must-see hidden gem in', 'Mallorca', 'your car can’t come', dict(focus=(.6, .5), drop=430)),
 '2027-01-10_all-good-liar': ('B', 'change', 'V:palma-moltak-kochen@0.2', '“All good, thank you.”', '*Liar*', 'I ran the restaurant. I knew.', dict(peek=(.31, .365, 1.6))),
}
def drop(im, d):
    r = np.empty_like(im); r[d:] = im[:H - d]; r[:d] = cv2.blur(np.repeat(im[:1], d, 0), (601, 1)); return r
def cover(sh, i, out, C=C):
    lay, k, src, a, b, c, o = C[i]; col, ink, _ = KEYS[k]; g = o.get('g'); hole = (540, 1140, 262)
    if o.get('peek'):
        import keyreel; u, v, s = o['peek']; raw = frame(src); raw = grade(raw, {'sat': 1.08, 'con': 1.03, 'lift': .10, **(g or {})}); im = keyreel.aff(raw, s, u, v, 540, 1195)
    else: im = photo(src, o.get('focus', (.5, .5)), o.get('zoom', 1), o.get('flip', 0), g)
    if o.get('drop'): im = drop(im, o['drop'])
    if lay == 'A':
        d = o.get('drop', 0) / H; im = tint(im, col, **{**(dict(s=1, y0=max(d + .015, .385), y1=max(d + .19, .56)) if d else dict(s=.95, y0=.34, y1=.62)), **o.get('tint', {})}); h = byline(k) + head(k, a, b, c, y=o.get('y', 336))
    elif lay == 'D':
        import keyreel; from frontdesk import swing; pn = out + '.d.png'; sh.png(wrap(keyreel.door_html(k, dict(num='27')) + byline(k) + head(k, a, b, c, y=322, sm=74, bg=290, af=54, fit=850)), pn); d = cv2.imread(pn)[..., :3]; os.remove(pn)
        im = np.clip(swing(d, o.get('deg', 20), np.roll(im, 0, 1), dark=.16), 0, 255).astype(np.uint8); h = ''
    else: h = sheet(k, byline(k) + head(k, a, b, c, y=336), hole=hole)
    if h:
        pn = out + '.png'; sh.png(wrap(h), pn); L = cv2.imread(pn, -1).astype(np.float32); al = L[..., 3:] / 255; im = np.clip(im * (1 - al) + L[..., :3] * al, 0, 255).astype(np.uint8); os.remove(pn)
    cv2.imwrite(out + '.jpg', im, [1, 94]); return im
HL = {'START': ('note', 'hi'), '9TO5': ('dates', '9–5'), 'HACKS': ('room', 'psst'), 'GEMS': ('low', ''), 'GUIDES': ('city', 'go'), 'QUIZ': ('wine', '?'), 'TRENDS': ('figures', 'now'), 'EUROPE': ('change', 'EU'), 'ASIA': ('off', 'asia'), 'COLLAB': ('wine', '&')}
def highlight(sh, n, out):
    """Highlight-Titelbild: Schlüsselloch, im Kopf ein Kürzel statt des Steins."""
    k, t = HL[n]; c, ink, _ = KEYS[k]; h = 620; w = h * 100 / 156; s = h / 156
    m = mark(w, ink, c) if not t else f'<svg width="{w}" height="{h}" viewBox="50 26 100 152" style="display:block"><path d="{HOLE}" fill="{ink}"/></svg>'
    z = 200 if t == 'EU' else {1: 330, 2: 250, 3: 190}.get(len(t), 158)
    sh.png(wrap(f'<div style="position:absolute;inset:0;background:{c}"></div><div style="position:absolute;left:{540 - w / 2}px;top:{960 - h / 2}px">{m}</div><div style="position:absolute;left:{540 - w / 2}px;width:{w}px;top:{960 - h / 2 + 4 * s}px;height:{92 * s}px;display:grid;place-items:center;font:italic 400 {z}px/1 IS;letter-spacing:-.03em;color:{c}"><span style="transform:translateY(-4%)">{html.escape(t)}</span></div>'), out + '.png', transparent=False)
    im = cv2.imread(out + '.png'); os.remove(out + '.png'); cv2.imwrite(out + '.jpg', im, [1, 94]); return im[420:1500]
if __name__ == '__main__':
    if 'highlights' in sys.argv:
        o = sys.argv[1]; os.makedirs(o, exist_ok=True)
        with Shot() as sh: R = [cv2.resize(highlight(sh, n, f'{o}/Highlight_{n}'), (280, 280), interpolation=cv2.INTER_AREA) for n in HL]
        cv2.imwrite('/tmp/hl.jpg', np.vstack([np.hstack(R[:5]), np.hstack(R[5:])])); sys.exit()
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); ims = []
    with Shot() as sh:
        for i in C:
            if any(a in i for a in sys.argv[2:] or ['']): ims.append(cv2.resize(cover(sh, i, f'{o}/{i}'), (360, 640), interpolation=cv2.INTER_AREA))
    while len(ims) % 4: ims.append(np.full((640, 360, 3), 255, np.uint8))
    cv2.imwrite(o + '/_sheet.jpg', np.vstack([np.hstack(ims[a:a + 4]) for a in range(0, len(ims), 4)]), [1, 88])
