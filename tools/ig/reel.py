"""Reel-Baukasten: python3 reel.py plan/<datei>.json <id> <ausgabeordner>
Szenen mit eigenem Material, ruhige Kamerafahrt, Text in Etappen, Fortschrittsbalken. 1080x1920, 30 fps, ohne Ton."""
import sys, os, json, subprocess, tempfile, math
import numpy as np, cv2
from style import *
FPS = 30
ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3

def cover(img, zoom=1.0, fx=.5, fy=.5):
    h, w = img.shape[:2]; s = max(W / w, H / h) * zoom
    tx = -(w * s - W) * fx; ty = -(h * s - H) * fy
    return cv2.warpAffine(img, np.float32([[s, 0, tx], [0, s, ty]]), (W, H), flags=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)

def frames_video(path, start, n, speed):
    dur = n / FPS * speed + .2
    vf = f'fps={FPS}/{speed},setpts={1/speed}*PTS,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},unsharp=5:5:0.5' if False else f'setpts={1/speed}*(PTS-STARTPTS),fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},unsharp=5:5:0.45'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(start), '-t', str(dur), '-i', path, '-vf', vf, '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    out = []
    while True:
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        out.append(np.frombuffer(b, np.uint8).reshape(H, W, 3))
    p.wait()
    while len(out) < n: out.append(out[-1])
    return out[:n]

def grade(img, g):
    b = img.astype(np.float32)
    if g.get('lift'): b = 255 * (b / 255) ** (1 / (1 + g['lift']))
    m = b.mean(axis=2, keepdims=True); b = m + (b - m) * g.get('sat', 1.08)
    b = (b - 128) * g.get('con', 1.04) + 128
    b[..., 2] *= 1.012; b[..., 0] *= .988
    return np.clip(b, 0, 255).astype(np.uint8)

def shade(kind):
    y = np.linspace(0, 1, H)[:, None]
    top = np.clip(1 - y / .48, 0, 1) ** 1.3; bot = np.exp(-((y - .70) / .165) ** 2); bot = np.maximum(bot, np.where(y > .70, .55, 0))
    d = {'top': .62 * top, 'bottom': np.maximum(.60 * bot, .30 * top), 'both': np.maximum(.60 * top, .56 * bot), 'all': np.full_like(y, .42), 'none': y * 0}[kind]
    return (1 - d)[:, :, None].astype(np.float32)

# ── Textebenen je Layout ──
def layers(sc, post):
    st, L = post.get('style', 'ed'), []
    k = sc['kind']; lab = sc.get('label') or post.get('label', '')
    if k == 'hook':
        if st == 'guide':
            L.append((0, None, f'<div class="y"><div class="a" style="top:330px;left:60px;right:60px;text-align:center"><span class="fg"><b>🎁</b>FREE GUIDE</span></div><div class="a" style="top:470px;left:60px;right:60px;text-align:center;font-weight:800;font-size:{sc.get("size",104)}px;line-height:1.08;color:#F9DE5E;text-shadow:0 5px 26px rgba(0,0,0,.6),0 2px 5px rgba(0,0,0,.4);text-wrap:balance">{rich(sc["title"])}</div></div>'))
            if sc.get('sub'): L.append((.7, None, f'<div class="y"><div class="a mi" style="top:1270px;left:90px;right:90px;font-size:58px;font-weight:700">{rich(sc["sub"])}</div></div>'))
        else:
            L.append((0, None, f'<div class="a lab" style="left:90px;top:318px">{rich(lab)}</div><div class="a h" style="left:86px;right:80px;top:380px;font-size:{sc.get("size",146)}px">{rich(sc["title"])}</div>'))
            if sc.get('sub'): L.append((.8, None, f'<div class="a s" style="left:90px;right:150px;top:{sc.get("suby",1300)}px">{rich(sc["sub"])}</div>'))
    elif k == 'spot':
        if st == 'guide':
            L.append((0, None, f'<div class="y"><div class="a" style="left:80px;right:80px;bottom:618px;text-align:left"><div style="font-weight:800;font-size:{sc.get("size",92)}px;line-height:1.05;color:#F9DE5E;text-shadow:0 4px 20px rgba(0,0,0,.6)">{sc["n"]}. {rich(sc["title"])}</div></div></div>'))
            L.append((.35, None, f'<div class="y"><div class="a" style="left:80px;right:150px;top:1318px;font-weight:600;font-size:44px;line-height:1.32;text-shadow:0 2px 14px rgba(0,0,0,.8)">{rich(sc["sub"])}</div></div>'))
        else:
            tag = f'<div class="a no" style="left:88px;bottom:{sc.get("tagb",770)}px">{rich(str(sc["n"]))}</div>' if sc.get('n') else ''
            L.append((0, None, tag + f'<div class="a h" style="left:86px;right:80px;bottom:612px;font-size:{sc.get("size",124)}px">{rich(sc["title"])}</div>'))
            L.append((.35, None, f'<div class="a s" style="left:90px;right:160px;top:1322px">{rich(sc["sub"])}</div>'))
    elif k == 'swap':
        o = lambda x: f'<div class="a lab" style="left:90px;top:318px">Everyone books</div><div class="a h" style="left:86px;right:80px;top:372px;font-size:118px;{x}">{rich(sc["old"])}</div>'
        L.append((0, .8, o('')))
        L.append((.8, None, o('opacity:.72;text-decoration:line-through;text-decoration-thickness:5px')))
        L.append((.9, None, f'<div class="a h" style="left:86px;right:80px;bottom:612px;font-size:{sc.get("size",168)}px">{rich(sc["title"])}</div><div class="a no" style="left:88px;bottom:{sc.get("tagb",800)}px">{sc["n"]}</div>'))
        L.append((1.2, None, f'<div class="a s" style="left:90px;right:150px;top:1322px">{rich(sc["sub"])}</div>'))
    elif k == 'think':
        t = sc['snap']
        L.append((0, t, f'<div class="a lab" style="left:90px;top:318px">What people think</div><div class="a h" style="left:86px;right:80px;top:380px;font-size:132px">{rich(sc["old"])}</div>'))
        L.append((t, None, f'<div class="a lab" style="left:90px;top:318px;color:#F4DDAA">Reality</div><div class="a h" style="left:86px;right:80px;top:380px;font-size:{sc.get("size",132)}px">{rich(sc["title"])}</div>'))
    elif k == 'list':
        L.append((0, None, f'<div class="a lab" style="left:90px;top:318px">{rich(lab)}</div><div class="a h" style="left:86px;right:80px;top:372px;font-size:{sc.get("size",104)}px">{rich(sc["title"])}</div>'))
        y = sc.get('y', 640)
        for i, (a, b) in enumerate(sc['rows']):
            L.append((.35 + i * sc.get('step', .75), None, f'<div class="a" style="left:90px;right:120px;top:{y + i * sc.get("gap",190)}px;border-top:2px solid rgba(255,255,255,.5);padding-top:20px"><div class="h" style="font-size:66px;color:#F4DDAA">{rich(a)}</div><div class="s" style="font-size:39px;margin-top:4px">{rich(b)}</div></div>'))
    elif k == 'cta':
        if st == 'guide':
            L.append((0, None, f'<div class="y"><div class="a" style="top:560px;left:50px;right:50px;text-align:center"><span class="fg"><b>🎁</b>FREE GUIDE</span></div><div class="a city" style="top:660px;left:0;right:0;font-size:{sc.get("size",190)}px">{rich(sc["city"])}</div><div class="a tg" style="top:{sc.get("tgy",870)}px;left:0;right:0">Travel Guide {sc["flag"]}</div><div class="a mi" style="top:1130px;left:60px;right:60px">{rich(sc["info"])}</div></div>'))
            L.append((.45, None, f'<div class="a" style="top:1290px;left:0;right:0;text-align:center"><span class="pill">💬 {rich(sc["ask"])}</span></div>'))
        else:
            L.append((0, None, f'<div class="a lab" style="left:90px;top:318px">{rich(lab)}</div><div class="a h" style="left:86px;right:80px;top:380px;font-size:{sc.get("size",138)}px">{rich(sc["title"])}</div>'))
            L.append((.5, None, f'<div class="a" style="top:1270px;left:86px"><span class="pill">{sc.get("icon","💬")} {rich(sc["ask"])}</span></div>'))
    if post.get('banner') and k != 'cta':
        L.append((0, None, f'<div class="y a" style="left:0;right:0;top:172px;text-align:center"><span style="display:inline-block;background:#F9DE5E;color:#15130f;font-weight:600;font-size:33px;padding:11px 32px;border-radius:18px;box-shadow:0 6px 20px rgba(0,0,0,.3)">{post["banner"]}</span></div>'))
    return L

def prep(png):
    im = cv2.imread(png, cv2.IMREAD_UNCHANGED).astype(np.float32); a = im[..., 3:] / 255
    ys, xs = np.where(a[..., 0] > 0)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return im[y0:y1, x0:x1, :3], a[y0:y1, x0:x1], y0, x0

def put(fr, lay, op, dy):
    rgb, a, y0, x0 = lay; h, w = a.shape[:2]; y = int(round(y0 + dy))
    if y + h > H: h = H - y; rgb, a = rgb[:h], a[:h]
    reg = fr[y:y + h, x0:x0 + w]; aa = a * op
    fr[y:y + h, x0:x0 + w] = reg * (1 - aa) + rgb * aa

def render(post, out, preview=None):
    scs = post['scenes']; tot = len(scs)
    os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-b:v', '14M', '-maxrate', '18M', '-bufsize', '28M', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    shots = []
    rng = np.random.default_rng(3); grain = [rng.normal(0, 1.3, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(6)]
    grain = [cv2.resize(g, (W, H))[..., None] for g in grain]
    with tempfile.TemporaryDirectory() as td, Shot() as sh:
        for si, sc in enumerate(scs):
            n = int(round(sc['dur'] * FPS)); lays = []
            for li, (t0, t1, h) in enumerate(layers(sc, post)):
                p = f'{td}/{si}_{li}.png'; sh.png(h, p); lays.append((t0, t1, prep(p)))
            key = sc['bg']; path = media(key); fx, fy = sc.get('focus', [.5, .5]); g = sc.get('grade', {})
            if key[0] == 'V':
                st = float(key.split('@')[1]) if '@' in key else 0
                vids = frames_video(path, st, n, sc.get('speed', 1.0))
            else:
                img = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR); img = grade(img, g)
            z0, z1 = sc.get('zoom', [1.02, 1.10] if si % 2 == 0 else [1.10, 1.02]); mv = sc.get('move', [0, 0])
            sd = shade(sc.get('shade', {'hook': 'both', 'spot': 'bottom', 'swap': 'both', 'think': 'top', 'list': 'all', 'cta': 'both'}[sc['kind']]))
            for f in range(n):
                t = f / FPS; u = f / max(1, n - 1)
                punch = .035 * (1 - ease(t / .3)) if si else 0
                if key[0] == 'V':
                    base = grade(vids[f], g); z = 1 + punch
                    fr = cover(base, z) if punch > .001 else base
                else: fr = cover(img, z0 + (z1 - z0) * u + punch, fx + mv[0] * (u - .5), fy + mv[1] * (u - .5))
                fr = fr.astype(np.float32)
                if sc['kind'] == 'think':
                    k = ease((t - sc['snap']) / .22) if t >= sc['snap'] else 0
                    if k < 1:
                        m = fr.mean(axis=2, keepdims=True) * .72 + 8; fr = m * (1 - k) + fr * k
                    if 0 <= t - sc['snap'] < .1: fr = fr + 46 * (1 - (t - sc['snap']) / .1)
                fr = fr * sd + grain[f % 6]
                # Fortschritt
                if post.get('bar', True):
                    gw, x0, x1 = 10, 90, 990; w = (x1 - x0 - gw * (tot - 1)) / tot
                    for j in range(tot):
                        a = int(x0 + j * (w + gw)); b = int(a + w)
                        fr[250:255, a:b] = fr[250:255, a:b] * .62 + 255 * .38
                        q = 1 if j < si else (u if j == si else 0)
                        if q: fr[250:255, a:int(a + w * q)] = 255
                for t0, t1, lay in lays:
                    if t < t0 or (t1 is not None and t >= t1): continue
                    k = 1 if (si == 0 and t0 == 0) or (sc['kind'] == 'swap' and lay is lays[1][2]) or lay is lays[-1][2] and post.get('banner') and sc['kind'] != 'cta' else ease((t - t0) / .32)
                    put(fr, lay, k, (1 - k) * 34)
                fr = np.clip(fr, 0, 255).astype(np.uint8)
                ff.stdin.write(fr.tobytes())
                if f == int(n * .82): shots.append(cv2.resize(fr, (360, 640), interpolation=cv2.INTER_AREA))
    ff.stdin.close(); ff.wait()
    if preview: cv2.imwrite(preview, np.hstack(shots))
    return sum(s['dur'] for s in scs)

def cover_img(post, out):
    c = post.get('cover') or {}; first = post['scenes'][0]; g = c.get('grade', first.get('grade', {}))
    key = c.get('bg', first['bg']); fx, fy = c.get('focus', first.get('focus', [.5, .5]))
    if key[0] == 'V': fr = frames_video(media(key), float(key.split('@')[1]) if '@' in key else 0, 1, 1)[0]
    else: fr = cv2.imdecode(np.fromfile(media(key), np.uint8), cv2.IMREAD_COLOR)
    fr = cover(grade(fr, g), c.get('zoom', 1.02), fx, fy).astype(np.float32)
    if post.get('style') == 'guide':
        s = post['scenes'][-1]; fr *= shade('both') * .9
        inner = f'''<div class="y"><div class="a" style="top:300px;left:0;right:0;text-align:center;font-weight:700;font-size:30px;letter-spacing:.3em;text-shadow:0 2px 10px rgba(0,0,0,.6)">HIDDENGEM.ATLAS</div>
        <div class="a" style="top:{c.get('y',430)}px;left:0;right:0;text-align:center"><span class="fg"><b>🎁</b>FREE GUIDE</span></div>
        <div class="a city" style="top:{c.get('y',430)+110}px;left:0;right:0;font-size:{s.get('size',190)}px">{rich(s['city'])}</div>
        <div class="a tg" style="top:{c.get('y',430)+130+s.get('size',190)}px;left:0;right:0">Travel Guide {s['flag']}</div>
        <div class="a mi" style="top:1225px;left:60px;right:60px">{rich(s['info'])}</div><div class="a ct" style="top:1365px;left:0;right:0">COMMENT “{post['keyword']}”</div></div>'''
    else:
        fr *= shade('both')
        inner = f'''<div class="a lab" style="left:90px;top:{c.get('y',760)-70}px">{rich(c.get('label', post.get('label','')))}</div><div class="a h" style="left:86px;right:80px;top:{c.get('y',760)}px;font-size:{c.get('size',first.get('size',146))}px">{rich(c.get('title', first.get('title','')))}</div>'''
    with tempfile.TemporaryDirectory() as td, Shot() as sh: sh.png(inner, td + '/c.png'); put(fr, prep(td + '/c.png'), 1, 0)
    cv2.imwrite(out, np.clip(fr, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])

if __name__ == '__main__':
    plan = json.load(open(sys.argv[1], encoding='utf-8')); outd = sys.argv[3]
    for p in plan['posts']:
        if sys.argv[2] in ('all', p['id']) and p.get('scenes'):
            d = render(p, f'{outd}/{p["id"]}.mp4', f'{outd}/{p["id"]}_preview.jpg'); cover_img(p, f'{outd}/{p["id"]}_cover.jpg'); print(p['id'], round(d, 1), 's')
