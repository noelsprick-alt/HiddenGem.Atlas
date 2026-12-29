"""Gemeinsame Gestaltung für Reels, Cover und Stories von HiddenGem.Atlas."""
import os, re, html
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
W, H = 1080, 1920
F = 'file://' + HERE + '/fonts/'
CSS = f'''
@font-face{{font-family:IS;src:url({F}instrument-serif-latin-400-normal.woff2)}}
@font-face{{font-family:IS;font-style:italic;src:url({F}instrument-serif-latin-400-italic.woff2)}}
@font-face{{font-family:PP;font-weight:600;src:url({F}poppins-latin-600-normal.woff2)}}
@font-face{{font-family:PP;font-weight:700;src:url({F}poppins-latin-700-normal.woff2)}}
@font-face{{font-family:PP;font-weight:800;src:url({F}poppins-latin-800-normal.woff2)}}
@font-face{{font-family:DM;font-weight:100 1000;src:url({F}dm-sans-latin-wght-normal.woff2)}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{background:transparent}}
.f{{position:relative;width:{W}px;height:{H}px;overflow:hidden;color:#fff;font-family:DM,"Noto Color Emoji",sans-serif}}
.a{{position:absolute}}
.lab{{font-weight:650;font-size:27px;letter-spacing:.2em;text-transform:uppercase;text-shadow:0 1px 10px rgba(0,0,0,.45)}}
.lab:before{{content:"";display:inline-block;width:13px;height:13px;border-radius:50%;background:#E2B45C;margin-right:18px;vertical-align:3px}}
.h{{font-family:IS,"Noto Color Emoji",serif;font-weight:400;line-height:.98;letter-spacing:-.012em;text-shadow:0 2px 26px rgba(0,0,0,.42),0 1px 4px rgba(0,0,0,.25);text-wrap:balance}}
.h i{{color:#F4DDAA}}
.s{{font-weight:580;font-size:46px;line-height:1.28;text-shadow:0 1px 14px rgba(0,0,0,.6),0 1px 3px rgba(0,0,0,.4);text-wrap:balance}}
.no{{font-family:IS;font-style:italic;font-size:76px;line-height:1;color:#F4DDAA;text-shadow:0 2px 16px rgba(0,0,0,.5)}}
.pill{{display:inline-flex;align-items:center;gap:20px;background:#fff;color:#161412;border-radius:999px;font-weight:700;font-size:44px;padding:26px 44px;box-shadow:0 14px 44px rgba(0,0,0,.35)}}
.y{{font-family:PP,"Noto Color Emoji",sans-serif}}
.y .city{{font-weight:800;color:#F9DE5E;letter-spacing:-.01em;line-height:1;text-shadow:0 5px 22px rgba(0,0,0,.5),0 2px 5px rgba(0,0,0,.35);text-align:center;white-space:nowrap}}
.y .fg{{display:inline-block;position:relative;background:#F9DE5E;color:#15130f;font-weight:800;font-size:44px;letter-spacing:.01em;border-radius:22px;padding:8px 34px 8px 46px;transform:rotate(-3deg);box-shadow:0 8px 24px rgba(0,0,0,.32)}}
.y .fg b{{position:absolute;left:-36px;top:-34px;font-size:62px;font-weight:400;transform:rotate(-8deg)}}
.y .tg{{font-weight:600;font-size:70px;text-align:center;text-shadow:0 3px 16px rgba(0,0,0,.55)}}
.y .mi{{font-weight:600;font-size:38px;line-height:1.5;text-align:center;text-shadow:0 2px 12px rgba(0,0,0,.75)}}
.y .ct{{font-weight:800;color:#F9DE5E;font-size:48px;text-align:center;text-shadow:0 3px 14px rgba(0,0,0,.75)}}
'''
def rich(t):
    t = html.escape(t).replace('\n', '<br>')
    return re.sub(r'\*(.+?)\*', r'<i>\1</i>', t)
def page(inner, cls='f'):
    return f'<!doctype html><meta charset="utf-8"><style>{CSS}</style><div class="{cls}">{inner}</div>'
def media(key):
    k, n = key.split(':', 1)
    n = n.split('@')[0]
    return os.path.join(REPO, 'images', 'video' if k == 'V' else 'photos', n + ('.mp4' if k == 'V' else '.webp'))
class Shot:
    """HTML zu PNG (transparent)."""
    def __enter__(self):
        from playwright.sync_api import sync_playwright
        self.p = sync_playwright().start()
        exe = next((x for x in ('/usr/bin/google-chrome', '/usr/bin/chromium') if os.path.exists(x)), None)
        self.b = self.p.chromium.launch(executable_path=exe) if exe else self.p.chromium.launch()
        self.pg = self.b.new_page(viewport={'width': W, 'height': H}); return self
    def __exit__(self, *a): self.b.close(); self.p.stop()
    def png(self, inner, out, h=H, transparent=True, full=False):
        tmp = out + '.html'; open(tmp, 'w', encoding='utf-8').write(page(inner))
        self.pg.set_viewport_size({'width': W, 'height': h}); self.pg.goto('file://' + os.path.abspath(tmp))
        self.pg.evaluate('document.fonts.ready'); self.pg.wait_for_timeout(60)
        self.pg.screenshot(path=out, omit_background=transparent, clip={'x': 0, 'y': 0, 'width': W, 'height': h}); os.remove(tmp)
