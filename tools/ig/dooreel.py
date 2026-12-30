"""Reels mit Hoteltüren: Tür zu, Klopfen, Tür auf, Antwort. Ton: nur Klopfen und Rezeptionsglocke."""
import os, tempfile, subprocess, wave
import numpy as np, cv2
from doors import *
from reel import cover, grade, frames_video, prep, put, ease, FPS
from frontdesk import swing
SR = 48000

def bell(f=466., n=1.9):
    """Weiche, tiefe Glocke: Grundton 466 Hz, kaum Obertöne, sanfter Anschlag (Vorgabe Noel 30.12.2026: nichts Schrilles)."""
    t = np.arange(int(SR * n)) / SR; o = 0
    for r, a, d in ((1, 1, .55), (2.0, .16, .3), (3.0, .035, .16)): o = o + a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d)
    return o * (1 - np.exp(-t / .009)) * np.minimum(1, (n - t) / .3)
def knock(n=.22):
    t = np.arange(int(SR * n)) / SR; r = np.random.default_rng(2).normal(0, 1, len(t)); r = np.convolve(r, np.ones(40) / 40, 'same') * 6
    return (np.sin(2 * np.pi * (175 - 160 * t) * t) * np.exp(-t / .035) + .5 * np.sin(2 * np.pi * 420 * t) * np.exp(-t / .014) + .25 * r * np.exp(-t / .012)) * .9
def creak(n=.42):
    t = np.arange(int(SR * n)) / SR; r = np.random.default_rng(3).normal(0, 1, len(t)); r = np.convolve(r, np.ones(90) / 90, 'same')
    return r * np.sin(np.pi * t / n) ** 2 * 1.6
def soft_track(ev, dur, out):
    """Tonspur für cut.py: nur leise, weiche Glocke. Ohne Ereignisse bleibt sie stumm."""
    a = np.zeros(int(SR * (dur + 3)))
    for t in ev: b = bell() * .20; i = int(t * SR); a[i:i + len(b)] += b
    a = a[:int(SR * dur)]; a[-2400:] *= np.linspace(1, 0, 2400)
    with wave.open(out, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.repeat(a[:, None], 2, 1) * 32000).astype('<i2').tobytes())
def track(ev, dur, out):
    a = np.zeros(int(SR * (dur + 3)))
    for t, k in ev:
        s = {'ding': bell, 'knock': knock, 'whoosh': creak}[k]() * {'ding': .20, 'knock': .45, 'whoosh': .3}[k]; i = int(t * SR); a[i:i + len(s)] += s[:len(a) - i]
    wet = np.zeros_like(a)
    for dl, g in ((.031, .22), (.047, .17), (.071, .12), (.103, .08)): k = int(dl * SR); wet[k:] += a[:-k] * g
    a = np.tanh((a + wet) * 1.05)[:int(SR * dur)]; a[-2400:] *= np.linspace(1, 0, 2400)
    with wave.open(out, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.repeat(a[:, None], 2, 1) * 30000).astype('<i2').tobytes())

def room_html(r):
    h = []
    y = r.get('low', 0)
    if r.get('list'):
        h.append((0, f'<div class="a h" style="left:86px;right:80px;top:300px;font-size:{r.get("size",112)}px">{rich(r["title"])}</div>'))
        for i, (a, b) in enumerate(r['list']): h.append((.3 + i * r.get('step', .5), f'<div class="a" style="left:90px;right:120px;top:{r.get("ly",620) + i * r.get("gap",158)}px"><div class="h" style="font-size:66px;color:#F4DDAA">{rich(a)}</div><div class="s" style="font-size:42px;margin-top:2px">{rich(b)}</div></div>'))
        return h
    h.append((0, f'<div class="a h" style="left:86px;right:{r.get("right",80)}px;bottom:{640 - y}px;font-size:{r.get("size",124)}px">{rich(r["title"])}</div>'))
    if r.get('sub'): h.append((.3, f'<div class="a s" style="left:90px;right:{r.get("sright",150)}px;top:{1300 + y}px;font-size:48px">{rich(r["sub"])}</div>'))
    if r.get('pill'): h.append((.6, f'<div class="a" style="left:86px;top:{r.get("py",330)}px"><span class="pill">{rich(r["pill"])}</span></div>'))
    return h

def reel(p, outd):
    os.makedirs(outd, exist_ok=True); out = f'{outd}/{p["id"]}.mp4'; tmp = f'{outd}/_{p["id"]}.tmp.mp4'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-b:v', '13M', '-maxrate', '17M', '-bufsize', '26M', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-movflags', '+faststart', tmp], stdin=subprocess.PIPE)
    ev, T, shots, last = [], 0., [], None
    yy = np.linspace(0, 1, H)[:, None, None].astype(np.float32)
    with tempfile.TemporaryDirectory() as td, Shot() as sh:
        n = len(p['doors']); doors = []
        for i, d in enumerate(p['doors']):
            sh.png(door(d['day'], d.get('room', f'{i + 1}/{n}'), words(d['title'], d.get('sub', ''), d.get('size', 88), d.get('photo')), sign=d.get('sign'), hang_top=d.get('top')), f'{td}/d{i}.png', transparent=False); doors.append(cv2.imread(f'{td}/d{i}.png'))
        def emit(fr): ff.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
        for i, d in enumerate(p['doors']):
            D = doors[i]
            if last is not None:   # neue Tür fällt zu
                m = 9
                for f in range(m): emit(swing(D, 88 * (1 - ease((f + 1) / m)), last))
                ev.append((T + m / FPS - .03, 'knock')); T += m / FPS
            hold = int(d.get('hold', 1.2) * FPS); kn = int(d.get('knock', max(.3, d.get('hold', 1.2) - .62)) * FPS)
            if i == 0: ev.append((T + .02, 'ding'))
            elif d.get('ding'): ev.append((T + .1, 'ding'))
            r = d.get('room_in')
            if r: ev += [(T + kn / FPS, 'knock'), (T + kn / FPS + .17, 'knock')]
            for f in range(hold):
                z = 1 + .035 * f / max(1, hold); s = 0
                if r and kn <= f < kn + 10: s = 5 * np.sin((f - kn) * 2.4) * np.exp(-((f - kn) % 5) / 2.2)
                fr = cv2.warpAffine(D, np.float32([[z, 0, W / 2 * (1 - z) + s], [0, z, 548 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); emit(fr)
                if f == hold - 1 or f == int(hold * .5) and i == 0: shots.append(cv2.resize(fr, (270, 480), interpolation=cv2.INTER_AREA))
            T += hold / FPS
            if not r: continue
            nf = int(r['dur'] * FPS); k = r['bg']; g = r.get('grade', {}); fx, fy = r.get('focus', [.5, .5]); z0, z1 = r.get('zoom', [1.10, 1.02])
            vid = frames_video(media(k), float(k.split('@')[1]) if '@' in k else 0, nf, r.get('speed', 1)) if k[0] == 'V' else None
            if vid is None: im = grade(cv2.imdecode(np.fromfile(media(k), np.uint8), cv2.IMREAD_COLOR), g)
            lays = []
            for j, (t0, h) in enumerate(room_html(r)): sh.png(h, f'{td}/{i}_{j}.png'); lays.append((t0 + .34, prep(f'{td}/{i}_{j}.png')))
            sd = np.full_like(yy, .5) if r.get('list') else np.maximum(1 - .56 * np.exp(-((yy - .675 - r.get('low', 0) / H) / .125) ** 2), .3)
            ev.append((T, 'whoosh')); om = 15; Dz = cv2.warpAffine(D, np.float32([[1.035, 0, W / 2 * -.035], [0, 1.035, 548 * -.035]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
            for f in range(nf):
                u = f / max(1, nf - 1); t = f / FPS
                base = (cover(im, z0 + (z1 - z0) * u, fx, fy) if vid is None else grade(vid[f], g)).astype(np.float32)
                fr = base * (1 - (1 - sd) * min(1, t / .5))
                if f < om: fr = swing(Dz, 92 * ease((f + 1) / om) ** 1.15, fr)
                for t0, lay in lays:
                    if t >= t0: kx = ease((t - t0) / .3); put(fr, lay, kx, (1 - kx) * 30)
                emit(fr)
                if f == int(nf * .8): shots.append(cv2.resize(np.clip(fr, 0, 255).astype(np.uint8), (270, 480), interpolation=cv2.INTER_AREA))
            last = np.clip(fr, 0, 255); T += nf / FPS
        ff.stdin.close(); ff.wait()
        track(ev, T, f'{td}/a.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-i', f'{td}/a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True); os.remove(tmp)
    cv2.imwrite(f'{outd}/{p["id"]}_preview.jpg', np.hstack(shots)); cv2.imwrite(f'{outd}/{p["id"]}_cover.jpg', doors[0], [1, 94])
    return round(T, 1)
