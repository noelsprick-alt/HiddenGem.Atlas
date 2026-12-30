"""Schnelle Reels aus echtem Material: Hook ab Bild 1, Schnitt alle 0,4 bis 0,8 s, gelber Marker, roter Stift.
python3 cut.py plan/<datei>.json <ausgabe> [id ...]"""
import sys, os, json, subprocess, tempfile, math
import numpy as np, cv2
from style import *
from reel import frames_video, grade, FPS
from dooreel import soft_track
M = f'''@font-face{{font-family:AN;src:url({F}anton-latin-400-normal.woff2)}}@font-face{{font-family:HD;src:url({F}covered-by-your-grace-latin-400-normal.woff2)}}
@font-face{{font-family:TT;font-weight:600;src:url({F}tiktok-sans-latin-600-normal.woff2)}}@font-face{{font-family:TT;font-weight:800;src:url({F}tiktok-sans-latin-800-normal.woff2)}}
.an{{font-family:AN;text-transform:uppercase;line-height:1.07;letter-spacing:-.004em;white-space:nowrap;text-shadow:0 3px 22px rgba(0,0,0,.42),0 2px 5px rgba(0,0,0,.35)}}
.mk{{display:inline-block;position:relative;color:#14110c;text-shadow:none;padding:0 .13em;margin:0 -.04em;z-index:0}}.mk svg{{position:absolute;z-index:-1;left:-.03em;right:-.03em;top:.06em;width:calc(100% + .06em);height:calc(100% - .06em)}}
.hd{{font-family:HD;color:#E3231B;line-height:.95;white-space:nowrap;-webkit-text-stroke:5px #E3231B;filter:drop-shadow(0 3px 8px rgba(0,0,0,.3))}}.hd span{{position:relative;display:inline-block}}.hd span:before{{content:attr(data-t);position:absolute;left:0;top:0;z-index:-1;-webkit-text-stroke:26px #fff;color:#fff;stroke-linejoin:round}}
.cp{{font-family:TT,"Noto Color Emoji";font-weight:800;line-height:1.24;letter-spacing:-.012em;text-shadow:0 2px 16px rgba(0,0,0,.62),0 1px 4px rgba(0,0,0,.5);text-wrap:balance}}.cp .mk{{padding:0 .16em}}.cp .mk svg{{top:.08em;height:calc(100% - .1em)}}
.bx{{font-family:TT,"Noto Color Emoji";font-weight:800;line-height:1.42;letter-spacing:-.012em;text-wrap:balance}}.bx>span{{background:#fff;color:#111;padding:.12em .36em .15em;border-radius:.26em;box-decoration-break:clone;-webkit-box-decoration-break:clone}}
.card{{background:#fff;color:#111;border-radius:34px;box-shadow:0 26px 70px rgba(0,0,0,.38);font-family:TT,"Noto Color Emoji";overflow:hidden}}'''
MK = '<svg viewBox="0 0 400 100" preserveAspectRatio="none"><path d="M3 13 C60 4 150 9 240 5 S372 4 397 9 L394 36 L399 62 L393 92 C330 98 250 91 170 96 S40 95 5 97 L8 68 L1 42 Z" fill="#FFD21F"/></svg>'
def mk(t): return re.sub(r'\*(.+?)\*', lambda m: f'<span class="mk">{MK}{m.group(1)}</span>', html.escape(t).replace('\n', '<br>'))
def el(x, k=1.0):
    """Ein Element als HTML. k = Fortschritt für den Stift."""
    t = x['t']; al = x.get('al', 'left'); X = x.get('x', 64); y = x.get('y', 300); s = x.get('size'); rot = x.get('rot', 0)
    pos = f'position:absolute;top:{y}px;' + (f'left:{X}px;right:{x.get("r", 64)}px;text-align:{al};') + f'transform:rotate({rot}deg);transform-origin:left center;'
    if t == 'an': return f'<div class="an" style="{pos}font-size:{s or 190}px;{x.get("css", "")}">{mk(x["v"])}</div>'
    if t == 'hd': return f'<div class="hd" style="{pos}font-size:{s or 104}px;{x.get("css", "")}">{"<br>".join(f'<span data-t="{html.escape(l)}">{html.escape(l)}</span>' for l in x["v"].split(chr(10)))}</div>'
    if t == 'cp': return f'<div class="cp" style="{pos}font-size:{s or 68}px;{x.get("css", "")}">{mk(x["v"])}</div>'
    if t == 'bx': return f'<div class="bx" style="{pos}font-size:{s or 60}px;{x.get("css", "")}"><span>{mk(x["v"])}</span></div>'
    if t == 'pen':
        p = f'pathLength="100" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="{100 * k:.1f} 200"'
        return f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="position:absolute;inset:0;filter:drop-shadow(0 3px 7px rgba(0,0,0,.3))"><path d="{x["d"]}" {p} stroke="#fff" stroke-width="{x.get("w", 15) + 12}"/><path d="{x["d"]}" {p} stroke="#E3231B" stroke-width="{x.get("w", 15)}"/></svg>'
    if t == 'html': return f'<div style="{pos}">{cards(x["v"])}</div>'
FIT = '<script>document.fonts.ready.then(()=>document.querySelectorAll(".an,.hd").forEach(e=>{let s=parseFloat(getComputedStyle(e).fontSize);while(s>60&&e.scrollWidth>e.clientWidth){s-=2;e.style.fontSize=s+"px"}}))</script>'
def cards(v):
    """Kleine echte Bildschirm-Elemente: Notiz, Mail, Bewertung, Guide-Schluss, Banner."""
    if v == '@notes':
        bar = lambda w: f'<div style="display:flex;align-items:center;gap:26px;margin-top:44px"><i style="width:46px;height:46px;border:4px solid #d9a400;border-radius:50%"></i><b style="background:#111;height:46px;width:{w}px;border-radius:6px"></b></div>'
        return f'<div class="card" style="width:900px;padding:44px 54px 64px"><div style="color:#d9a400;font-weight:600;font-size:42px;display:flex;justify-content:space-between"><span>‹ Notes</span><span>Done</span></div><div style="font-weight:800;font-size:80px;margin-top:34px;letter-spacing:-.02em">Goals 2027</div>{bar(560)}{bar(690)}{bar(420)}<div style="font-weight:600;font-size:50px;margin-top:56px;color:#333">Write it down. Tell nobody.</div></div>'
    if v.startswith('@mail'):
        n = int(v[5]); t = ['I’m on a boat. One bar of signal. I’m using it to *look for dinner.*', 'If it’s urgent, *ask him.*', 'I saw your email. Then I *closed it again.*', 'I’m back on Monday. Emotionally, *Wednesday.*'][n - 1]
        return f'<div class="card" style="width:952px;padding:40px 48px 50px"><div style="display:flex;align-items:center;gap:26px;border-bottom:3px solid #eee;padding-bottom:28px"><b style="width:92px;height:92px;border-radius:50%;background:#FFD21F;display:grid;place-items:center;font-size:50px">{n}</b><div><div style="font-weight:800;font-size:46px;line-height:1.15">Out of office</div><div style="font-weight:600;font-size:36px;color:#888">Automatic reply</div></div></div><div class="cp" style="text-shadow:none;font-size:76px;line-height:1.2;margin-top:34px">{mk(t)}</div></div>'
    if v.startswith('@review'):
        n = int(v[7]); im = 'file://' + HERE + '/plan/donna.jpg'
        R = ['Breakfast late. Again.', 'Staff too cuddly.', 'Would *stay forever.*']
        rows = ''.join(f'<div style="opacity:{1 if i < n else 0};margin-top:20px">{mk(r)}</div>' for i, r in enumerate(R))
        return f'<div class="card" style="width:952px;padding:40px 48px 46px"><div style="display:flex;align-items:center;gap:26px"><b style="width:118px;height:118px;border-radius:50%;background:url({im}) 55% 78%/230%"></b><div><div style="font-weight:800;font-size:52px;line-height:1.1">Donna</div><div style="font-weight:600;font-size:38px;color:#888">Permanent guest</div></div></div><div style="font-size:78px;letter-spacing:.04em;margin-top:18px;line-height:1.1;color:#FFB400">★<span style="color:#d8d8d8">★★★★</span></div><div class="cp" style="text-shadow:none;font-size:66px;margin-top:4px">{rows}</div></div>'
    if v.startswith('@banner'):
        return f'<div style="text-align:center;width:952px"><span style="font-family:PP;font-weight:600;font-size:42px;background:#F9DE5E;color:#15130f;border-radius:20px;padding:12px 30px;box-shadow:0 6px 18px rgba(0,0,0,.3)">Comment <b style="font-weight:800">“{v.split(":")[1]}”</b> for the <b style="font-weight:800">FREE</b> guide</span></div>'
    if v.startswith('@guide'):
        _, c, fl, info = v.split(':'); return f'<div class="y" style="width:952px;text-align:center"><span class="fg" style="font-size:50px"><b>🎁</b>FREE GUIDE</span><div class="city" style="font-size:250px;margin-top:26px">{c}</div><div class="tg" style="margin-top:6px">Travel Guide {fl}</div><div class="mi" style="margin-top:34px;font-size:50px;font-weight:700">{info}</div><div class="ct" style="font-size:72px;margin-top:380px">COMMENT “{c}”</div></div>'
    return v
def lay(png):
    im = cv2.imread(png, cv2.IMREAD_UNCHANGED); a = im[..., 3]; ys, xs = np.where(a > 0)
    if not len(ys): return None
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    c = im[y0:y1, x0:x1].astype(np.float32); al = c[..., 3:] / 255; return dict(rgb=c[..., :3] * al, a=al, y=y0, x=x0, h=y1 - y0, w=x1 - x0)
def blit(fr, L, sc=1.0, wipe=1.0, op=1.0, dy=0):
    rgb, a = L['rgb'], L['a']; y, x, h, w = L['y'], L['x'], L['h'], L['w']
    if sc != 1.0:
        nw, nh = max(1, int(w * sc)), max(1, int(h * sc)); rgb = cv2.resize(rgb, (nw, nh)); a = cv2.resize(a, (nw, nh))[..., None]
        x += (w - nw) // 2; y += (h - nh) // 2; w, h = nw, nh
    y += int(dy)
    if wipe < 1: w = max(1, int(w * wipe)); rgb, a = rgb[:, :w], a[:, :w]
    Y0, Y1, X0, X1 = max(0, y), min(H, y + h), max(0, x), min(W, x + w)
    if Y1 <= Y0 or X1 <= X0: return
    r, al = rgb[Y0 - y:Y1 - y, X0 - x:X1 - x], a[Y0 - y:Y1 - y, X0 - x:X1 - x]
    fr[Y0:Y1, X0:X1] = fr[Y0:Y1, X0:X1] * (1 - al * op) + r * op
eo = lambda p: 1 - (1 - min(1, max(0, p))) ** 3
def crop(img, z, fx, fy, ox=0, oy=0):
    h, w = img.shape[:2]; s = max(W / w, H / h) * z; cw, ch = W / s, H / s
    x0 = min(max((w - cw) * fx + ox / s, 0), w - cw); y0 = min(max((h - ch) * fy + oy / s, 0), h - ch)
    return cv2.warpAffine(img, np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]]), (W, H), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
def shot_frames(s, i, want=None):
    n = round(s['dur'] * FPS); k = s['src']; f = s.get('focus', [.5, .5]); a, b = s.get('zoom', [1.03, 1.09]); pun = s.get('punch', .10); g = {'sat': 1.14, 'con': 1.05, 'lift': .10, **s.get('grade', {})}
    if k[0] == 'V': vid = frames_video(media(k), float(k.split('@')[1]) if '@' in k else 0, n, s.get('speed', 1)); im = None
    else: im = cv2.imdecode(np.fromfile(media(k), np.uint8), 1); im = grade(im, g)
    if s.get('flip') and im is not None: im = im[:, ::-1].copy()
    for j in range(n):
        if want is not None and j not in want: continue
        z = a + (b - a) * j / max(1, n - 1) + pun * (1 - eo(j / 7)); t = j / FPS + i * 1.7
        ox, oy = 5 * math.sin(t * 2.1) + 3 * math.sin(t * 5.3), 5 * math.sin(t * 1.7 + 1) + 2 * math.sin(t * 4.7)
        fr = crop(im, max(z, 1.012), *f, ox, oy) if im is not None else crop(grade(vid[j], g), max(z, 1.0), *f)
        if s.get('dim'): fr = (fr * (1 - s['dim'])).astype(np.uint8)
        yield fr
def render(p, outd, only_check=False):
    out = os.path.join(outd, p['id'] + '.mp4'); os.makedirs(outd, exist_ok=True); tot = sum(round(s['dur'] * FPS) for s in p['shots'])
    with tempfile.TemporaryDirectory() as td, Shot() as sh:
        T = []
        for i, x in enumerate(p['texts']):
            fr = []
            for q, k in enumerate([1.0] if x['t'] != 'pen' else [(q + 1) / 8 for q in range(8)]):
                pn = f'{td}/{i}_{q}.png'; sh.png('<style>' + M + '</style>' + el(x, k) + FIT, pn); fr.append(lay(pn))
            for L in fr:
                if L and x['t'] != 'pen' and (L['x'] < 20 or L['x'] + L['w'] > W - 20): print('  Rand:', p['id'], str(x.get('v'))[:40], L['x'], L['x'] + L['w'])
            T.append((x, fr))
        tmp = out[:-4] + '.tmp.mp4'
        en = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-b:v', '12M', '-maxrate', '16M', '-bufsize', '24M', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', tmp], stdin=subprocess.PIPE)
        f = 0; keep = []
        for i, s in enumerate(p['shots']):
            for fr in shot_frames(s, i):
                t = f / FPS; fr = fr.astype(np.float32)
                for x, L in T:
                    a, b = x.get('in', 0), x.get('out', 1e9)
                    if not (a - 1e-6 <= t < b): continue
                    u = (t - a) * FPS; an = x.get('an', {'pen': 'pen', 'hd': 'pop', 'an': 'pop', 'cp': 'up', 'bx': 'pop', 'html': 'up'}[x['t']])
                    if an == 'pen':
                        l = L[min(7, int(u))]
                        if l: blit(fr, l)
                    elif an == 'wipe': blit(fr, L[0], wipe=eo((u + 1) / 6))
                    elif an == 'pop': blit(fr, L[0], sc=1 + .16 * (1 - eo((u + 1) / 5)) if a > 0 else 1)
                    elif an == 'up': blit(fr, L[0], op=eo((u + 1) / 5), dy=26 * (1 - eo((u + 1) / 6)))
                    else: blit(fr, L[0])
                fr = np.clip(fr, 0, 255).astype(np.uint8); assert fr.shape == (H, W, 3); en.stdin.write(fr.tobytes())
                if f % 15 == 0: keep.append(cv2.resize(fr, (216, 384), interpolation=cv2.INTER_AREA))
                f += 1
        en.stdin.close(); assert en.wait() == 0
        soft_track(p.get('sound', []), f / FPS, td + '/a.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', td + '/a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', out], check=True); os.remove(tmp)
    while len(keep) % 12: keep.append(np.full((384, 216, 3), 255, np.uint8))
    cv2.imwrite(out[:-4] + '_preview.jpg', np.vstack([np.hstack(keep[a:a + 12]) for a in range(0, len(keep), 12)]), [1, 88]); print(p['id'], round(f / FPS, 1), 's')
def check(p, outd):
    """Schnelle Kontrolle ohne Rendern: Hook bei 0 / 1 / 2 s und jede Szene kurz vor Schluss."""
    os.makedirs(outd, exist_ok=True); out = []
    with tempfile.TemporaryDirectory() as td, Shot() as sh:
        T = []
        for i, x in enumerate(p['texts']): pn = f'{td}/{i}.png'; sh.png('<style>' + M + '</style>' + el(x) + FIT, pn); T.append((x, lay(pn)))
        t0 = 0
        for i, s in enumerate(p['shots']):
            n = round(s['dur'] * FPS); w = {n - 2} | ({0} if i == 0 else set()) | ({n // 3} if n > 100 else set())
            for j, fr in zip(sorted(w), shot_frames(s, i, w)):
                t = t0 + j / FPS; fr = fr.astype(np.float32)
                for x, L in T:
                    if x.get('in', 0) <= t < x.get('out', 1e9) and L: blit(fr, L)
                out.append(cv2.resize(np.clip(fr, 0, 255).astype(np.uint8), (324, 576), interpolation=cv2.INTER_AREA))
            t0 += n / FPS
    cv2.imwrite(os.path.join(outd, p['id'] + '_check.jpg'), np.hstack(out), [1, 86])
if __name__ == '__main__':
    pl = json.load(open(sys.argv[1], encoding='utf-8'))
    for p in pl['reels']:
        if any(p['id'].startswith(a) or a in p['id'] for a in [a for a in sys.argv[3:] if a != '--check'] or ['']): (check if '--check' in sys.argv else render)(p, sys.argv[2])
