"""Storys im festen Format: Tür mit Wochentag und Datum, zweimal klopfen, Tür auf, Frage. python3 keystory.py plan/<datei>.json <ausgabe> [id ...] [--check]"""
import sys, os, json, subprocess, tempfile
import numpy as np, cv2
from brand import *
from reel import FPS, grade
from cover import frame, photo, tint, drop
from cut import lay, blit, eo
from frontdesk import swing
import keyreel as kr
DAY = {  # Wochentag: Farbe, Reihe
 'mon': ('city', 'Monday', 'Passport'), 'tue': ('wine', 'Tuesday', 'Quiz'), 'wed': ('dates', 'Wednesday', 'Trend radar'), 'thu': ('low', 'Thursday', 'Gem matcher'),
 'fri': ('room', 'Friday', 'Trip planner'), 'sat': ('change', 'Saturday', 'Gem or must-see'), 'sun': ('note', 'Sunday', 'Guest book')}
def by(k, t, y=250): c, ink, _ = KEYS[k]; return f'<div style="position:absolute;left:0;right:0;top:{y}px;text-align:center;color:{ink}"><span class="by">{mark(27, ink, c)}<span>hiddengem.atlas</span><i>{t}</i></span></div>'
def pages(sh, s, td):
    k, day, name = DAY[s['day']]; c, ink, _ = KEYS[k]; n = str(int(s['id'][8:10]))
    sh.png(wrap(kr.door_html(k, dict(num=n)) + by(k, day) + head(k, s.get('sign', 'Knock knock.'), name if len(name) < 9 else name, '', y=400, sm=70, bg=250, fit=800)), td + '/d.png'); door = cv2.imread(td + '/d.png')[..., :3]
    if s.get('split'):
        a, b = [photo(x['src'], x.get('focus', (.5, .5)), x.get('zoom', 1), g=x.get('g')) for x in s['split']]; im = np.empty((H, W, 3), np.uint8)
        im[:] = np.float32(hexrgb(c))[::-1]
        for j, q in enumerate((a, b)): x0 = 64 + j * 484; q = cv2.resize(q, (468, 832), interpolation=cv2.INTER_AREA); im[850:1682 - 60, x0:x0 + 468] = q[:772]
        tg = ''.join(f'<div class="sm" style="position:absolute;left:{64 + j * 484}px;width:468px;top:1640px;font-size:40px;color:{ink}">{html.escape(x["label"])}</div>' for j, x in enumerate(s['split']))
    else:
        im = photo(s['src'], s.get('focus', (.5, .5)), s.get('zoom', 1), g=s.get('g')); d = s.get('drop', 0)
        if d: im = drop(im, d)
        d /= H; im = tint(im, c, **(dict(s=1, y0=max(d + .015, .39), y1=max(d + .19, .57)) if d else dict(s=.96, y0=.36, y1=.62))); tg = ''
    sh.png(wrap(by(k, name) + head(k, s['small'], s['big'], s.get('after', ''), y=336, sm=74, bg=290, af=54) + tg), td + '/t.png'); return door, im, lay(td + '/t.png')
def go(s, outd, chk):
    os.makedirs(outd, exist_ok=True); out = f'{outd}/{s["id"]}.mp4'; u0 = 1.05; dur = s.get('dur', 7.5); N = round(dur * FPS)
    with tempfile.TemporaryDirectory() as td, kr.Shot() as sh:
        door, im, L = pages(sh, s, td); bf = im.astype(np.float32)
        def fr(t):
            z = 1 if s.get('split') else 1 + .03 * t / dur; b = cv2.warpAffine(im, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H * .7 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); blit(b, L)
            q = t - u0
            if q >= .6: return b
            dx, dy = kr.shake(t, [.25, .5]); d = cv2.warpAffine(door, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE) if dx or dy else door
            return d.astype(np.float32) if q < 0 else swing(d, 84 * (1 - (1 - q / .6) ** 2.2), b, dark=.16)
        if chk: return np.hstack([cv2.resize(np.clip(fr(t), 0, 255).astype(np.uint8), (270, 480), interpolation=cv2.INTER_AREA) for t in (0, 1.2, dur - .1)])
        en = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-maxrate', '12M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', td + '/v.mp4'], stdin=subprocess.PIPE)
        for j in range(N): en.stdin.write(np.clip(fr(j / FPS), 0, 255).astype(np.uint8).tobytes())
        en.stdin.close(); assert en.wait() == 0
        kr.sound([('k', .25), ('k', .5), ('b', u0 + .1)], N / FPS, td + '/a.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', td + '/v.mp4', '-i', td + '/a.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], check=True); print(s['id'])
if __name__ == '__main__':
    pl = json.load(open(sys.argv[1], encoding='utf-8')); chk = '--check' in sys.argv; R = []
    for s in pl['stories']:
        if any(a in s['id'] for a in [a for a in sys.argv[3:] if a != '--check'] or ['']): R.append(go(s, sys.argv[2], chk))
    if chk:
        while len(R) % 2: R.append(np.full_like(R[0], 255))
        cv2.imwrite(sys.argv[2] + '/_check.jpg', np.vstack([np.hstack(R[a:a + 2]) for a in range(0, len(R), 2)]), [1, 86])
