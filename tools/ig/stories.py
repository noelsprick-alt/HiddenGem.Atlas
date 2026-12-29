"""Tages-Storys: python3 stories.py plan/<datei>.json <ausgabeordner>  -> JPG 1080x1920, Platz für Sticker y 1130-1480 bleibt frei."""
import sys, os, json, tempfile
import numpy as np, cv2
from style import *
from reel import cover, grade, frames_video, prep, put

def bg(b):
    k = b['bg']
    im = frames_video(media(k), float(k.split('@')[1]) if '@' in k else 0, 1, 1)[0] if k[0] == 'V' else cv2.imdecode(np.fromfile(media(k), np.uint8), cv2.IMREAD_COLOR)
    return grade(im, b.get('grade', {})), b.get('focus', [.5, .5]), b.get('zoom', 1.02)

def fit(im, w, h, z, fx, fy):
    ih, iw = im.shape[:2]; s = max(w / iw, h / ih) * z
    return cv2.warpAffine(im, np.float32([[s, 0, -(iw * s - w) * fx], [0, s, -(ih * s - h) * fy]]), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

def story(s, out, sh, td):
    y = np.linspace(0, 1, H)[:, None, None]
    foot = f'<div class="a" style="left:90px;bottom:250px;font-weight:600;font-size:32px;letter-spacing:.02em;text-shadow:0 1px 10px rgba(0,0,0,.6)">@hiddengem.atlas</div>'
    if s.get('tiles'):
        n = len(s['tiles']); fr = np.zeros((H, W, 3), np.float32); hh = H // n; inner = ''
        for i, t in enumerate(s['tiles']):
            im, f, z = bg(t); h = hh if i < n - 1 else H - hh * (n - 1)
            fr[i * hh:i * hh + h] = fit(im, W, h - (8 if i < n - 1 else 0) , z, *f).repeat(1, 0) if False else 0
            p = fit(im, W, h, z, *f); fr[i * hh:i * hh + h] = p
            if i: fr[i * hh - 5:i * hh + 5] = 255
            inner += f'<div class="a" style="left:90px;top:{i * hh + (t.get("ty") or hh - 250)}px"><div class="lab" style="font-size:25px">{rich(t["label"])}</div><div class="h" style="font-size:{t.get("size", 96)}px;margin-top:12px">{rich(t["title"])}</div></div>'
        yy = (np.arange(H) % hh / hh)[:, None, None]; fr = fr * (1 - .62 * np.clip((yy - .4) / .6, 0, 1))
        fr[:hh] *= (1 - .55 * np.clip(1 - y[:hh] / .3, 0, 1)); foot = ''
        inner += f'<div class="a h" style="left:86px;right:80px;top:{s.get("top",262)}px;font-size:{s.get("size",104)}px">{rich(s["title"])}</div>'
    else:
        im, f, z = bg(s); fr = cover(im, z, *f).astype(np.float32)
        fr = fr * (1 - .60 * np.clip(1 - y / .62, 0, 1) ** .9) * (1 - .45 * np.clip((y - .6) / .4, 0, 1))
        inner = f'<div class="a lab" style="left:90px;top:262px">{rich(s["label"])}</div><div class="a h" style="left:86px;right:80px;top:322px;font-size:{s.get("size",150)}px">{rich(s["title"])}</div><div class="a s" id="sub" style="left:90px;right:150px;top:{s.get("suby",860)}px;font-size:48px">{rich(s["sub"])}</div>'
    p = td + '/s.png'; sh.png(inner + foot, p); put(fr, prep(p), 1, 0)
    cv2.imwrite(out, np.clip(fr, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])

if __name__ == '__main__':
    d = json.load(open(sys.argv[1], encoding='utf-8')); o = sys.argv[2]; os.makedirs(o, exist_ok=True)
    with tempfile.TemporaryDirectory() as td, Shot() as sh:
        for s in d['stories']: story(s, f'{o}/{s["id"]}.jpg', sh, td); print(s['id'])
