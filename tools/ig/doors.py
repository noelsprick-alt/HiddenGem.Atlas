"""Hotel-Türen: das feste Format für Storys und Reels. Jeder Wochentag hat seine Tür, seine Farbe und sein Schild."""
from style import *
# Tag: Türfarbe, dunkle Kante, Schildtitel, Schildfarbe (Papier), Tinte
DAYS = {
 'mon': dict(door='#E3A72F', deep='#8F6312', sign='CHECK-IN', paper='#FFF6DF', ink='#6B4708', icon='key'),
 'tue': dict(door='#1F5A46', deep='#0C2A20', sign='STAFF ONLY', paper='#F7F0DC', ink='#154534', icon='bell'),
 'wed': dict(door='#D2573A', deep='#7A2A17', sign='WAKE-UP CALL', paper='#FFF1E4', ink='#94331B', icon='sun'),
 'thu': dict(door='#2B4FA0', deep='#132754', sign='ROOM SERVICE', paper='#F3F1E8', ink='#1C3878', icon='cloche'),
 'fri': dict(door='#7B1E3A', deep='#3A0A19', sign='DO NOT DISTURB', paper='#FBEEE6', ink='#6B1430', icon='moon'),
 'sat': dict(door='#17717A', deep='#08383D', sign='LOST & FOUND', paper='#EFF4EA', ink='#0F555C', icon='lens'),
 'sun': dict(door='#E9DCC0', deep='#A08D63', sign='GUEST BOOK', paper='#2A2017', ink='#F4DDAA', icon='pen'),
}
F2 = F
DCSS = f'''
@font-face{{font-family:GL;src:url({F2}gloock-latin-400-normal.woff2)}}
.door{{position:absolute;inset:0;background:var(--d);overflow:hidden}}
.door:before{{content:"";position:absolute;inset:0;background:
 linear-gradient(90deg,rgba(0,0,0,.30),rgba(0,0,0,0) 7%,rgba(255,255,255,.07) 30%,rgba(0,0,0,0) 62%,rgba(0,0,0,.24)),
 linear-gradient(180deg,rgba(255,255,255,.12),rgba(0,0,0,0) 26%,rgba(0,0,0,.20))}}
.door:after{{content:"";position:absolute;inset:0;opacity:.5;mix-blend-mode:multiply;background:repeating-linear-gradient(91deg,rgba(0,0,0,.035) 0 2px,transparent 2px 7px,rgba(0,0,0,.02) 7px 9px,transparent 9px 17px)}}
.pan{{position:absolute;left:96px;right:96px;border-radius:6px;background:var(--d);box-shadow:inset 0 0 0 3px rgba(0,0,0,.20),inset 9px 11px 22px rgba(0,0,0,.42),inset -7px -9px 18px rgba(255,255,255,.17),0 0 0 9px rgba(0,0,0,.05),-3px -3px 4px rgba(0,0,0,.25),4px 5px 5px rgba(255,255,255,.17)}}
.pan i{{position:absolute;inset:46px;border-radius:4px;background:linear-gradient(160deg,rgba(255,255,255,.07),rgba(0,0,0,.05));box-shadow:0 0 0 2px rgba(0,0,0,.10),-6px -7px 12px rgba(255,255,255,.15),8px 10px 16px rgba(0,0,0,.33)}}
.plate{{position:absolute;left:50%;top:214px;transform:translateX(-50%);padding:14px 50px 12px;border-radius:12px;background:linear-gradient(165deg,#fbe6a4,#d9a944 38%,#b98425 62%,#f1d17c);color:#3f2a07;font-family:GL;font-size:62px;line-height:1;letter-spacing:.06em;box-shadow:0 9px 18px rgba(0,0,0,.42),inset 0 2px 1px rgba(255,255,255,.75),inset 0 -3px 4px rgba(90,55,0,.5);text-shadow:0 2px 0 rgba(255,255,255,.4)}}
.plate:before,.plate:after{{content:"";position:absolute;top:50%;width:13px;height:13px;margin-top:-6px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#fff3c4,#8d6217 75%);box-shadow:0 1px 2px rgba(0,0,0,.5)}}.plate:before{{left:15px}}.plate:after{{right:15px}}
.hang{{position:absolute;left:50%;top:430px;width:760px;transform:translateX(-50%) rotate(-1.6deg);transform-origin:50% 90px;filter:drop-shadow(0 26px 26px rgba(0,0,0,.42)) drop-shadow(0 4px 4px rgba(0,0,0,.3))}}
.card{{position:relative;background:var(--p);color:var(--i);border-radius:44px;padding:232px 58px 56px;text-align:center;-webkit-mask:radial-gradient(circle 88px at 50% 118px,transparent 87px,#000 88px);mask:radial-gradient(circle 88px at 50% 118px,transparent 87px,#000 88px)}}
.card:before{{content:"";position:absolute;inset:20px;border:4px solid var(--i);border-radius:30px;opacity:.85}}
.card:after{{content:"";position:absolute;inset:31px;border:1.5px solid var(--i);border-radius:22px;opacity:.6}}
.sign{{font-family:GL;font-size:92px;line-height:.95;letter-spacing:.005em}}
.rule{{display:flex;align-items:center;justify-content:center;gap:18px;margin:22px 0 24px}}.rule:before,.rule:after{{content:"";height:3px;width:120px;background:var(--i)}}.rule b{{width:14px;height:14px;transform:rotate(45deg);background:var(--i)}}
.big{{font-family:IS,"Noto Color Emoji",serif;font-size:88px;line-height:1.0;letter-spacing:-.012em;text-wrap:balance}}
.sm{{font-family:DM,"Noto Color Emoji",sans-serif;font-weight:560;font-size:38px;line-height:1.32;margin-top:24px;text-wrap:balance}}
.knob{{position:absolute;left:50%;top:548px;width:126px;height:126px;margin-left:-63px;margin-top:-63px;border-radius:50%;background:radial-gradient(circle at 36% 28%,#fff6cf 0,#f0cd73 22%,#c48e2c 55%,#7a5312 86%);box-shadow:0 12px 20px rgba(0,0,0,.55),inset -6px -8px 14px rgba(70,40,0,.55),inset 4px 5px 8px rgba(255,255,255,.55)}}
.knob:after{{content:"";position:absolute;inset:37px;border-radius:50%;box-shadow:0 0 0 2px rgba(80,50,5,.35),inset 0 2px 3px rgba(0,0,0,.35)}}
.ph{{width:100%;height:330px;object-fit:cover;border-radius:14px;margin:6px 0 24px;display:block}}
.han{{position:absolute;left:0;right:0;bottom:120px;text-align:center;font-weight:650;font-size:32px;letter-spacing:.01em;color:#fff;text-shadow:0 2px 8px rgba(0,0,0,.5)}}
'''
def door(day, room, body='', sign=None, knob=True, handle=False, plate_top=None, hang_top=None):
    d = DAYS[day]
    v = f'--d:{d["door"]};--p:{d["paper"]};--i:{d["ink"]}'
    s = d['sign'] if sign is None else sign
    size = 92 if len(s) <= 10 else 80 if len(s) <= 13 else 70
    hang = f'<div class="hang"{f" style=top:{hang_top}px" if hang_top else ""}><div class="card"><div class="sign" style="font-size:{size}px">{html.escape(s)}</div><div class="rule"><b></b></div>{body}</div></div>' if body or s else ''
    k = f'<div class="knob"{f" style=top:{hang_top+118}px" if hang_top else ""}></div>' if knob else ''
    return f'''<style>{DCSS}</style><div class="door" style="{v}"><div class="pan" style="top:110px;height:300px;display:none"></div><div class="pan" style="top:130px;height:1180px"><i></i></div><div class="pan" style="top:1390px;height:420px"><i></i></div>
    <div class="plate">{html.escape(room)}</div>{hang}{k}{'<div class="han">@hiddengem.atlas</div>' if handle else ''}</div>'''
def words(big, small='', size=88, photo=None):
    p = f'<img class="ph" src="file://{media(photo)}">' if photo else ''
    return f'{p}<div class="big" style="font-size:{size}px">{rich(big)}</div>' + (f'<div class="sm">{rich(small)}</div>' if small else '')
