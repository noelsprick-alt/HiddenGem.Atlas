"""Front-Desk-Format: Storys und Reels mit Hoteltüren.
python3 frontdesk.py stories plan/<datei>.json <ausgabe>
python3 frontdesk.py reels   plan/<datei>.json <ausgabe> [id]"""
import sys, os, json, tempfile, subprocess, wave
import numpy as np, cv2
from doors import *
from reel import cover, grade, frames_video, prep, put, ease, shade, FPS

def load(b):
    k = b['bg']
    im = frames_video(media(k), float(k.split('@')[1]) if '@' in k else 0, 1, 1)[0] if k[0] == 'V' else cv2.imdecode(np.fromfile(media(k), np.uint8), cv2.IMREAD_COLOR)
    return grade(im, b.get('grade', {}))

def swing(door_img, deg, back, spill=True, dark=.44):
    """Tür dreht sich um die linke Kante nach hinten, dahinter liegt back."""
    a = np.radians(deg); f = 1500.; cx, cy = W / 2, H * .46
    def pr(x, y):
        X, Z = x * np.cos(a), x * np.sin(a); s = f / (f + Z); return [cx + (X - cx) * s, cy + (y - cy) * s]
    q = np.float32([pr(0, 0), pr(W, 0), pr(W, H), pr(0, H)])
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [W, 0], [W, H], [0, H]]), q)
    lit = 1 - dark * np.sin(a)
    d = cv2.warpPerspective(door_img, M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32) * lit
    m = cv2.warpPerspective(np.full((H, W), 255, np.uint8), M, (W, H), flags=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255
    e = int(max(2, q[1][0])); th = 26 * np.sin(a)   # Türkante
    edge = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(edge, np.int32([[e - 2, q[1][1]], [e + th, q[1][1] + 6], [e + th, q[2][1] - 6], [e - 2, q[2][1]]]), 255)
    em = cv2.GaussianBlur(edge, (3, 3), 0).astype(np.float32)[..., None] / 255
    base = door_img[960, 40].astype(np.float32) * .45
    b = back.astype(np.float32)
    if spill:   # Schatten der Tür auf dem Raum
        x = np.arange(W, dtype=np.float32)[None, :, None]; b = b * (1 - .42 * np.exp(-np.clip(x - e, 0, None) / 150) * np.cos(a * .9))
    b = b * (1 - em) + base * em
    return b * (1 - m) + d * m

KEY = 'M540 640 a150 150 0 0 1 92 268 l62 372 q4 34 -30 34 h-248 q-34 0 -30 -34 l62 -372 a150 150 0 0 1 92 -268z'
def keyhole(s, sh, td):
    im = load(s); d = DAYS[s['day']]
    ph = cover(im, s.get('zoom', 1.0), *s.get('focus', [.5, .5])); p = td + '/k.jpg'; cv2.imwrite(p, ph, [1, 95])
    body = f'''<svg class="a" style="inset:0" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs><clipPath id="c"><path d="{KEY}"/></clipPath>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fbe6a4"/><stop offset=".4" stop-color="#d3a03a"/><stop offset=".7" stop-color="#9c6d1b"/><stop offset="1" stop-color="#efcf79"/></linearGradient>
    <filter id="s" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="16" stdDeviation="16" flood-opacity=".5"/></filter>
    <radialGradient id="v" cx=".5" cy=".42" r=".62"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient></defs>
    <path d="M540 500 q300 0 300 300 v316 q0 300 -300 300 q-300 0 -300 -300 v-316 q0 -300 300 -300z" fill="url(#g)" filter="url(#s)"/>
    <path d="M540 526 q274 0 274 274 v316 q0 274 -274 274 q-274 0 -274 -274 v-316 q0 -274 274 -274z" fill="none" stroke="#6d4a0c" stroke-opacity=".45" stroke-width="4"/>
    <g fill="#7a5312"><circle cx="540" cy="566" r="15"/><circle cx="540" cy="1352" r="15"/></g>
    <g clip-path="url(#c)"><image href="file://{p}" x="{s.get('kx', 0)}" y="{s.get('ky', 0)}" width="{W}" height="{H}"/><rect x="380" y="620" width="320" height="720" fill="url(#v)"/></g>
    <path d="{KEY}" fill="none" stroke="#3f2a07" stroke-width="9" stroke-opacity=".8"/></svg>
    <div class="a" style="left:60px;right:60px;top:352px;text-align:center"><div class="sign" style="font-size:94px;color:{d["paper"]};text-shadow:0 5px 16px rgba(0,0,0,.4)">{d["sign"]}</div></div>
    <div class="a" style="left:80px;right:80px;top:1424px;text-align:center"><div class="big" style="font-size:84px;color:{d["paper"]};text-shadow:0 3px 14px rgba(0,0,0,.45)">{rich(s["title"])}</div></div>'''
    return door(s['day'], s['room'], '', sign='', knob=False).replace('</div>', '</div>', 1)[:-6] + body + '</div>'

def story(s, out, sh, td):
    k = s.get('kind', 'hang')
    if k == 'hang': sh.png(door(s['day'], s['room'], sign=s.get('sign'), body=words(s['title'], s.get('sub', ''), s.get('size', 88), s.get('photo')), hang_top=s.get('top')), td + '/a.png', transparent=False); fr = cv2.imread(td + '/a.png')
    elif k == 'keyhole': sh.png(keyhole(s, sh, td), td + '/a.png', transparent=False); fr = cv2.imread(td + '/a.png')
    else:   # open: Antwort oder Auflösung, Tür steht offen
        sh.png(door(s['day'], s['room'], '', sign='', knob=True), td + '/d.png', transparent=False)
        y = np.linspace(0, 1, H)[:, None, None]
        back = cover(load(s), s.get('zoom', 1.03), *s.get('focus', [.5, .5])).astype(np.float32) * (1 - .5 * np.exp(-((y - .34) / .22) ** 2))
        fr = swing(cv2.imread(td + '/d.png'), 76, back)
        sh.png(f'<div class="a h" style="left:330px;right:60px;top:{s.get("ty",330)}px;font-size:{s.get("size",150)}px">{rich(s["title"])}</div><div class="a s" style="left:334px;right:80px;top:{s.get("suby",680)}px;font-size:46px">{rich(s["sub"])}</div>', td + '/t.png'); put(fr, prep(td + '/t.png'), 1, 0)
    cv2.imwrite(out, np.clip(fr, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])

if __name__ == '__main__':
    d = json.load(open(sys.argv[2], encoding='utf-8')); o = sys.argv[3]; os.makedirs(o, exist_ok=True)
    if sys.argv[1] == 'stories':
        with tempfile.TemporaryDirectory() as td, Shot() as sh:
            for s in d['stories']: story(s, f'{o}/{s["id"]}.jpg', sh, td); print(s['id'])
    else:
        from dooreel import reel
        for p in d['reels']:
            if len(sys.argv) < 5 or sys.argv[4] == p['id']: print(p['id'], reel(p, o))
