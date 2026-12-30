"""Reels im neuen Look (seit 30.12.2026): anklopfen, durchs Schlüsselloch oder die Tür, dann schnelle Schnitte.
python3 keyreel.py plan/<datei>.json <ausgabe> [id ...] [--check]"""
import sys, os, json, subprocess, tempfile, math, wave
import numpy as np, cv2
from brand import *
from reel import frames_video, grade, FPS
from cut import lay, blit, crop, eo
from frontdesk import swing
from cover import tint
from cards import card, CARD
SR = 44100
A0 = math.atan2(35.3, 29.5)
PTS = [(100 + 46 * math.cos(a), 76 + 46 * math.sin(a)) for a in np.linspace(A0, A0 - (2 * math.pi - (math.pi - 2 * A0)), 90)][::-1]
PTS = PTS + [(145, 168.2), (145.2, 171), (143.6, 173.2), (140.5, 174), (59.5, 174), (56.4, 173.2), (54.8, 171), (55, 168.2)]
PTS = np.float32(PTS)
def poly(cx, cy, r): return np.round((np.float32([cx, cy]) + (PTS - np.float32([100, 76])) * r / 46) * 16).astype(np.int32)
def holemask(cx, cy, r):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [poly(cx, cy, r)], 255, cv2.LINE_AA, 4); return m
def ring(cx, cy, r, inner, w):
    """Schmale Linie um das Schlüsselloch."""
    a = np.zeros((H, W), np.uint8); b = a.copy(); q = poly(cx, cy, r)
    cv2.polylines(a, [q], True, 255, int(2 * (inner + w)), cv2.LINE_AA, 4); cv2.polylines(b, [q], True, 255, int(2 * inner), cv2.LINE_AA, 4); m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [q], 255, cv2.LINE_AA, 4); return cv2.subtract(cv2.subtract(a, b), m)
def bell(f=392., n=3.2):
    """Kleine Kirchenglocke: tiefer Summton, weicher Anschlag, langsam ausklingend, nichts über 1,2 kHz."""
    t = np.arange(int(SR * n)) / SR; o = 0
    for r, a, d in ((.5, .55, 1.5), (1, 1, 1.05), (1.003, .5, 1.05), (1.2, .30, .75), (1.5, .16, .5), (2, .20, .42), (2.5, .035, .2)): o = o + a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d)
    return o / 2.2 * (1 - np.exp(-t / .012)) * np.minimum(1, (n - t) / .5)
def knock(n=.3):
    t = np.arange(int(SR * n)) / SR; r = np.random.default_rng(2).normal(0, 1, len(t)); r = np.convolve(r, np.ones(70) / 70, 'same') * 7
    return (np.sin(2 * np.pi * (165 - 120 * t) * t) * np.exp(-t / .045) + .55 * np.sin(2 * np.pi * 330 * t) * np.exp(-t / .02) + .22 * r * np.exp(-t / .012)) * (1 - np.exp(-t / .0012))
def sound(ev, dur, out):
    a = np.zeros(int(SR * (dur + 4)))
    for k, t in ev: b = knock() * .20 if k == 'k' else bell() * .20; i = int(t * SR); a[i:i + len(b)] += b
    r = np.random.default_rng(5).normal(0, 1, int(SR * .9)) * np.exp(-np.arange(int(SR * .9)) / SR / .22); r = np.convolve(r, np.ones(24) / 24, 'same'); r /= np.sqrt((r ** 2).sum())
    n = len(a) + len(r); wet = np.fft.irfft(np.fft.rfft(a, n) * np.fft.rfft(r, n), n)[:len(a)]; a = a + .22 * wet
    a = a[:int(SR * dur)]; a[-4800:] *= np.linspace(1, 0, 4800)
    with wave.open(out, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(np.repeat(a[:, None], 2, 1), -1, 1) * 32000).astype('<i2').tobytes())
def aff(img, s, u, v, X, Y):
    h, w = img.shape[:2]; return cv2.warpAffine(img, np.float32([[s, 0, X - u * w * s], [0, s, Y - v * h * s]]), (W, H), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
def shot_frames(s, i, k, want=None, peek_n=0, fly=12):
    n = round(s['dur'] * FPS); q = s['src']; f = s.get('focus', [.5, .5]); a, b = s.get('zoom', [1.03, 1.10]); pun = s.get('punch', .07 if i else 0); g = {'sat': 1.10, 'con': 1.04, 'lift': .10, **s.get('grade', {})}; col = KEYS[s.get('k', k)][0]
    if q[0] == 'V': vid = frames_video(media(q), float(q.split('@')[1]) if '@' in q else 0, n, s.get('speed', 1)); im = None
    else: im = grade(cv2.imdecode(np.fromfile(media(q), np.uint8), 1), g)
    for j in range(n):
        if want is not None and j not in want: continue
        I = im if im is not None else grade(vid[j], g); h, w = I.shape[:2]
        z = max(a + (b - a) * j / max(1, n - 1) + pun * (1 - eo(j / 7)), 1.0); S = max(W / w, H / h) * z; cw, ch = W / S, H / S; x0, y0 = (w - cw) * f[0], (h - ch) * f[1]
        if s.get('peek') and j < peek_n + fly:   # Motiv erst im Schlüsselloch, dann auf volles Bild
            u, v, ps = s['peek']; p = 0 if j < peek_n else ((j - peek_n) / fly) ** .8; p = p * p * (3 - 2 * p); ps = ps * (1 + .05 * j / max(1, peek_n))
            X, Y = 540, 1190; X1, Y1 = (u * w - x0) * S, (v * h - y0) * S; fr = aff(I, ps * (S / ps) ** p, u, v, X + (X1 - X) * p, Y + (Y1 - Y) * p)
        elif s.get('peekout'):   # Schluss: Motiv landet im Schlüsselloch
            u, v, ps = s['peekout']; p = 1 - (1 - min(1, j / 14)) ** 2; ps *= 1 + .05 * j / n; X1, Y1 = (u * w - x0) * S, (v * h - y0) * S; fr = aff(I, S * (ps / S) ** p, u, v, X1 + (540 - X1) * p, Y1 + (1190 - Y1) * p)
        else: fr = aff(I, S, 0, 0, -x0 * S, -y0 * S + s.get('drop', 0))
        d = s.get('drop', 0) / H
        if d: q0 = int(s['drop']) + 2; fr[:q0] = cv2.blur(np.repeat(fr[q0:q0 + 1], q0, 0), (601, 1))
        if s.get('tint') is not False: fr = tint(fr, col, **{**(dict(s=1, y0=max(d + .015, .385), y1=max(d + .19, .56)) if d else dict(s=.94, y0=.33, y1=.62)), 'full': .06, **(s.get('tint') or {})})
        if s.get('dim'): fr = (fr * (1 - s['dim'])).astype(np.uint8)
        yield fr
def txt(x, k):
    ink = KEYS[k][1] if x.get('ink', 'ink') == 'ink' else x['ink']; sh = '' if x.get('ink', 'ink') == 'ink' else 'text-shadow:0 2px 26px rgba(0,0,0,.45),0 1px 5px rgba(0,0,0,.3);'
    if x.get('card'): return f'<div style="position:absolute;left:{(W - x.get("w", 900)) / 2}px;width:{x.get("w", 900)}px;top:{x.get("y", 330)}px">{card(x["card"], k)}</div>'
    return f'<div style="{sh}">' + head(k, x.get('small', ''), x.get('big', ''), x.get('after', ''), y=x.get('y', 330), sm=x.get('sm', 74), bg=x.get('bg', 280), fit=x.get('fit', 930), af=x.get('af', 60), ink=ink) + '</div>'
def door_html(k, o):
    c, ink, _ = KEYS[k]; ln = lambda x, y, w, h, a, r=10: f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border:4px solid {ink};opacity:{a};border-radius:{r}px"></div>'
    return f'<div style="position:absolute;inset:0;background:{c}">{ln(64, 176, 952, 852, .9)}{ln(84, 196, 912, 812, .35, 4)}{ln(64, 1140, 952, 600, .9)}{ln(84, 1160, 912, 560, .35, 4)}</div>' + \
        f'<div style="position:absolute;left:900px;top:1010px;width:92px;height:150px;border-radius:46px;background:{c};border:4px solid {ink};display:grid;place-items:center">{mark(46, ink, c)}</div>' + \
        f'<div class="bg" style="position:absolute;left:0;right:0;top:1230px;color:{ink};font-size:430px"><i>{html.escape(o.get("num", "27"))}</i></div>'
def pagepng(sh, k, o, pn):
    t = (door_html(k, o) if o.get('type') == 'door' else '') + byline(k) + head(k, o.get('small', ''), o.get('big', ''), o.get('after', ''), y=o.get('y', 336), sm=o.get('sm', 80), bg=o.get('bg', 330), af=o.get('af', 58), fit=o.get('fit', 930))
    sh.png(wrap(t), pn); im = cv2.imread(pn, -1); return im if o.get('type') == 'door' else lay(pn)
HOLEC = (540, 1140, 250)
def overlay(fr, L, sc, cx, cy, dx, dy, op):
    """Textebene um das Schlüsselloch skalieren (Flug durchs Loch)."""
    if not L or op <= 0: return fr
    full = np.zeros((H, W, 4), np.float32); full[L['y']:L['y'] + L['h'], L['x']:L['x'] + L['w'], :3] = L['rgb']; full[L['y']:L['y'] + L['h'], L['x']:L['x'] + L['w'], 3:] = L['a']
    if sc != 1 or dx or dy: full = cv2.warpAffine(full, np.float32([[sc, 0, cx - cx * sc + dx], [0, sc, cy - cy * sc + dy]]), (W, H), flags=cv2.INTER_LINEAR)
    return fr * (1 - full[..., 3:] * op) + full[..., :3] * op
def shake(t, ks):
    x = y = 0
    for k in ks:
        d = t - k
        if 0 <= d < .3: a = 17 * math.exp(-d / .055) * math.cos(d * 58); y += a; x += .5 * a
    return x, y
def pagefx(fr, L, k, r, t, ks, r0=HOLEC[2]):
    cx, cy, _ = HOLEC; c, ink, _ = KEYS[k]; dx, dy = shake(t, ks); C = np.float32(hexrgb(c))[::-1]; I = np.float32(hexrgb(ink))[::-1]
    m = holemask(cx + dx, cy + dy, r).astype(np.float32)[..., None] / 255; b = fr.astype(np.float32)
    if r < 700:   # Tiefe am Rand des Lochs
        q = cv2.GaussianBlur(cv2.resize(m[..., 0], (W // 4, H // 4)), (0, 0), 5); q = np.roll(q, 4, 0); b = b * (.52 + .48 * np.clip(cv2.resize(q, (W, H))[..., None] * 1.15, 0, 1))
    s = r / r0; o = C * (1 - m) + b * m; rg = ring(cx + dx, cy + dy, r, 15 * min(s, 3), 4.5 * min(s, 3)).astype(np.float32)[..., None] / 255; o = o * (1 - rg) + I * rg
    return overlay(o, L, s, cx, cy, dx, dy, max(0, 1 - (s - 1) / 3.2)) if s < 4.2 else o
def drunk(fr, t, end):
    """Doppelbild und Schwanken, wird zum Ende hin scharf."""
    a = min(1, max(0, (end - t) / .35))
    if a <= 0: return fr
    def go(dx, dy, r, s): M = cv2.getRotationMatrix2D((W / 2, H * .45), r, s); M[:, 2] += (dx, dy); return cv2.warpAffine(np.float32(fr), M, (W, H), borderMode=cv2.BORDER_REPLICATE)
    q = math.sin(t * 4.2) * a; return go(34 * a + 16 * q, 9 * q, 1.6 * q, 1.03) * .55 + go(-34 * a + 16 * q, -9 * q, 1.6 * q, 1.03) * .45
def compose(p, base, t, tot, PG, T, prev=None):
    """base: fertiges Material-Bild. Texte, Seiten und Übergänge kommen darüber."""
    k = p['k']; o = p['open']; c = p.get('close'); u0 = o.get('until', 1.35); fr = base.astype(np.float32); G = 13 / FPS
    for x, L in T:
        a, b = x.get('in', 0), x.get('out', 1e9)
        if L and a - 1e-6 <= t < b: q = (t - a) * FPS; blit(fr, L, op=eo((q + 1) / 5), dy=30 * (1 - eo((q + 1) / 7)))
    if t < u0 + (G if o.get('type') != 'door' else .62):
        q = t - u0; ks = o.get('knock', [.10, .34])
        if o.get('type') == 'door':
            dx, dy = shake(t, ks); d = PG[0][..., :3]
            if dx or dy: d = cv2.warpAffine(d, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
            v = 0 if q < 0 else min(1, q / .58); v = 1 - (1 - v) ** 2.2; fr = swing(d, 4 * min(1, max(0, (t - .5) / .1)) * (1 if o.get('ajar') else 0) + 84 * v, np.clip(fr, 0, 255), dark=.16) if v > 0 or o.get('ajar') else d.astype(np.float32)
        else:
            z = 0 if q < 0 else (q / G) ** 1.5; r = HOLEC[2] * (2600 / HOLEC[2]) ** z * (1 + .006 * math.sin(t * 3)); fr = pagefx(fr, PG[0], k, r, t, ks)
    if o.get('fx') == 'drunk' and t < o.get('sober', u0 + .1): fr = drunk(fr, t, o.get('sober', u0 + .1))
    if c:
        t0 = tot - c['dur']
        if t >= t0: q = min(1, (t - t0) / .42); z = (1 - q) ** 2.2; r = HOLEC[2] * (2600 / HOLEC[2]) ** z * (1 + .006 * math.sin(t * 3)); fr = pagefx(fr, PG[1], k, r, t, [])
    return fr
def via(fr, prev, j, k):
    """Schnitt durchs Schlüsselloch: neues Bild wächst aus der Mitte, farbiger Rand."""
    r = 90 * (2700 / 90) ** ((j + 1) / 9); cx, cy = 540, 1000; m = holemask(cx, cy, r).astype(np.float32)[..., None] / 255; rg = ring(cx, cy, r, 0, 22 + r * .05).astype(np.float32)[..., None] / 255
    o = prev * (1 - rg) + np.float32(hexrgb(KEYS[k][0]))[::-1] * rg; return o * (1 - m) + fr * m
def prep(p, sh, td):
    T = []
    for i, x in enumerate(p['texts']):
        pn = f'{td}/{i}.png'; sh.png('<style>' + CARD + '</style>' + wrap(txt(x, x.get('k', p['k']))), pn); L = lay(pn); T.append((x, L))
        if L and (L['x'] < 24 or L['x'] + L['w'] > W - 24) and not x.get('card'): print('  Rand:', p['id'], x.get('small'), x.get('big'), L['x'], L['x'] + L['w'])
    return T, [pagepng(sh, p['k'], p['open'], td + '/o.png'), pagepng(sh, p['k'], p['close'], td + '/c.png') if p.get('close') else None]
def render(p, outd):
    out = os.path.join(outd, p['id'] + '.mp4'); os.makedirs(outd, exist_ok=True); tot = sum(round(s['dur'] * FPS) for s in p['shots']) / FPS; o = p['open']; pk = round(o.get('until', 1.35) * FPS)
    with tempfile.TemporaryDirectory() as td, Shot() as sh:
        T, PG = prep(p, sh, td); tmp = out[:-4] + '.tmp.mp4'
        en = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-b:v', '12M', '-maxrate', '16M', '-bufsize', '24M', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', tmp], stdin=subprocess.PIPE)
        f = 0; keep = []; last = None
        for i, s in enumerate(p['shots']):
            hold = last
            for j, b in enumerate(shot_frames(s, i, p['k'], peek_n=pk)):
                if s.get('via') and hold is not None and j < 8: b = via(b.astype(np.float32), hold, j, p['k'])
                fr = compose(p, b, f / FPS, tot, PG, T); last = b.astype(np.float32); fr = np.clip(fr, 0, 255).astype(np.uint8); en.stdin.write(fr.tobytes())
                if f % 12 == 0: keep.append(cv2.resize(fr, (216, 384), interpolation=cv2.INTER_AREA))
                f += 1
        en.stdin.close(); assert en.wait() == 0
        ev = [('k', t) for t in o.get('knock', [.10, .34])] + [('b', o.get('until', 1.35) + .05)] + [('b', t) for t in p.get('bells', [])]
        sound(ev, f / FPS, td + '/a.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', td + '/a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], check=True); os.remove(tmp)
    while len(keep) % 12: keep.append(np.full((384, 216, 3), 255, np.uint8))
    cv2.imwrite(out[:-4] + '_preview.jpg', np.vstack([np.hstack(keep[a:a + 12]) for a in range(0, len(keep), 12)]), [1, 88]); print(p['id'], round(f / FPS, 1), 's')
def check(p, outd):
    os.makedirs(outd, exist_ok=True); out = []; tot = sum(round(s['dur'] * FPS) for s in p['shots']) / FPS; pk = round(p['open'].get('until', 1.35) * FPS)
    with tempfile.TemporaryDirectory() as td, Shot() as sh:
        T, PG = prep(p, sh, td); t0 = 0
        for i, s in enumerate(p['shots']):
            n = round(s['dur'] * FPS); w = {n - 2} | ({0, min(n - 1, pk + 7)} if i == 0 else set()) | ({n // 2} if n > 80 else set())
            for j, b in zip(sorted(w), shot_frames(s, i, p['k'], w, peek_n=pk)): out.append(cv2.resize(np.clip(compose(p, b, t0 + j / FPS, tot, PG, T), 0, 255).astype(np.uint8), (324, 576), interpolation=cv2.INTER_AREA))
            t0 += n / FPS
    while len(out) % 7: out.append(np.full((576, 324, 3), 255, np.uint8))
    cv2.imwrite(os.path.join(outd, p['id'] + '_check.jpg'), np.vstack([np.hstack(out[a:a + 7]) for a in range(0, len(out), 7)]), [1, 84]); print(p['id'], round(tot, 1), 's')
if __name__ == '__main__':
    pl = json.load(open(sys.argv[1], encoding='utf-8'))
    for p in pl['reels']:
        if any(a in p['id'] for a in [a for a in sys.argv[3:] if a != '--check'] or ['']): (check if '--check' in sys.argv else render)(p, sys.argv[2])
