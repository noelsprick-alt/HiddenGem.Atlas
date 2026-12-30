"""Karussell „Honest out-of-office“: python3 carousel.py <ausgabeordner>  -> 1080x1350"""
import sys, os
from doors import *
H2 = 1350
def slide(d, inner, n, tot): 
    c = DAYS[d]
    dots = ''.join(f'<i style="width:{34 if j == n else 12}px;height:12px;border-radius:9px;background:#fff;opacity:{1 if j == n else .45};display:inline-block;margin:0 5px"></i>' for j in range(tot))
    return f'''<style>{DCSS}.mail{{position:absolute;left:84px;right:84px;top:190px;bottom:200px;background:{c["paper"]};color:{c["ink"]};border-radius:40px;padding:56px 60px;box-shadow:0 34px 60px rgba(0,0,0,.4);display:flex;flex-direction:column}}.hd{{display:grid;grid-template-columns:150px 1fr;gap:12px 10px;font:600 33px DM;border-bottom:3px solid {c["ink"]};padding-bottom:30px}}.hd b{{opacity:.6;font-weight:600}}.tx{{flex:1;display:flex;align-items:center;font-family:IS;line-height:1.03;letter-spacing:-.01em}}.tx>div{{text-wrap:balance}}.st{{position:absolute;right:46px;bottom:44px;font:400 40px GL;border:5px solid {c["ink"]};border-radius:14px;padding:8px 22px 10px;transform:rotate(-7deg);opacity:.85}}</style>
    <div class="door" style="--d:{c["door"]};--p:{c["paper"]};--i:{c["ink"]};height:{H2}px"><div class="pan" style="top:70px;height:{H2 - 140}px"></div>{inner}<div class="a" style="left:0;right:0;bottom:104px;text-align:center">{dots}</div></div>'''
def mail(to, sub, tx, size=94, st=''): return f'<div class="mail"><div class="hd"><b>To</b><span>{html.escape(to)}</span><b>Subject</b><span>{html.escape(sub)}</span></div><div class="tx" style="font-size:{size}px"><div>{rich(tx)}</div></div>{f"<div class=st>{st}</div>" if st else ""}</div>'
S = [
 ('fri', f'<div class="hang" style="top:210px"><div class="card" style="padding-bottom:70px"><div class="sign" style="font-size:88px">OUT OF OFFICE</div><div class="rule"><b></b></div><div class="big" style="font-size:112px">The <i>honest</i> edition</div><div class="sm">Five replies you want to send on day one of your holiday</div></div></div><div class="knob" style="top:328px"></div>'),
 ('sun', mail('Everyone', 'Out of office', 'Thank you for your message. I am currently out of the office and will reply upon my return.', 86, 'POLITE').replace('opacity:.6', 'opacity:.7')),
 ('thu', mail('Everyone', 'Out of office', 'I’m on a ferry. There is one bar of signal and I’m using it to *look for dinner.*', 104, 'HONEST')),
 ('wed', mail('The one who writes URGENT', 'Re: URGENT', 'If it’s urgent, please ask yourself *if it’s urgent.*', 116, 'HONEST')),
 ('sat', mail('My boss', 'Back soon', 'I’ll be back on Monday. Emotionally, *Wednesday.*', 122, 'HONEST')),
 ('tue', mail('Whoever finds this', 'My phone', 'My phone is in the hotel safe. I know the code. *I won’t use it.*', 112, 'HONEST')),
 ('mon', f'<div class="hang" style="top:210px"><div class="card" style="padding-bottom:70px"><div class="sign" style="font-size:92px">CHECK-OUT</div><div class="rule"><b></b></div><div class="big" style="font-size:98px">Send this to the colleague who <i>needs a holiday.</i></div><div class="sm">Which one would you really send?</div></div></div><div class="knob" style="top:328px"></div>')]
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    with Shot() as sh:
        for i, (d, x) in enumerate(S): sh.png(slide(d, x, i, len(S)), f'{o}/2027-01-03_out-of-office_{i + 1}.png', h=H2, transparent=False)
