"""Karussell „5 sentences that open doors“ im Schlüsselloch-Look, 1080x1350. python3 keycarousel.py <ausgabe>"""
import sys, os
import numpy as np, cv2
from brand import *
import cover, keyreel as kr
from reel import grade
HH = 1350
S = [  # Schlüssel, oben, groß, darunter, Motiv (Quelle, u, v, Größe)
 ('room', 'Hotel, bar, table, city:', '5 sentences', 'that open doors. swipe, knock, use', ('P:marrakesch-riad-pool', .6, .635, 1.15)),
 ('room', '1. At reception', 'Which room\nwould *you* pick?', 'not “can I get an upgrade?”', ('P:marrakesch-riad-nacht', .5, .5, .62)),
 ('figures', '2. On the phone', 'What’s the rate\nif I book *direct?*', 'the app keeps up to a quarter', ('P:qanat-terrasse', .45, .62, .95)),
 ('wine', '3. With the wine list', 'Something\nlike *this,* please', 'and point at a price. nobody hears it', ('P:gelsenkirchen-ruhrgebiet-noel', .685, .47, .86)),
 ('change', '4. When it’s not good', 'It’s not what I\nhoped for. *Help?*', 'tell me at the table. not Google at midnight', ('V:palma-moltak-kochen@0.2', .31, .37, 1.2)),
 ('low', '5. To the waiter', 'Where do *you* go\nafter your shift?', 'that’s how you find hidden gems', ('P:gent-aperol', .62, .62, .75)),
 ('note', 'Use one this week.', 'Save *this*', 'and tell me which door opened', ('P:zuhause-balkon', .56, .56, 1.0))]
def slide(sh, i, out):
    k, a, b, c, (src, u, v, s) = S[i]; col, ink, _ = KEYS[k]; first = i in (0, len(S) - 1); hc = (540, 935, 148)
    im = grade(cover.frame(src), {'sat': 1.08, 'con': 1.03, 'lift': .2}); h, w = im.shape[:2]; im = cv2.warpAffine(im, np.float32([[s, 0, 540 - u * w * s], [0, s, 965 - v * h * s]]), (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    dots = ''.join(f'<i style="width:{34 if j == i else 12}px;height:12px;border-radius:9px;background:{ink};opacity:{1 if j == i else .3};display:inline-block;margin:0 5px"></i>' for j in range(len(S)))
    t = byline(k, y=84) + f'<div style="position:absolute;left:50px;right:50px;top:168px;color:{ink}"><div class="sm" style="font-size:62px">{rich(a)}</div>' + (f'<div class="bg" data-fit="940" style="font-size:300px;padding:.04em 0 .12em">{rich(b)}</div>' if first else f'<div class="bg" data-fit="930" style="font-size:176px;line-height:.92;padding:.12em 0 .16em">{rich(b)}</div>') + f'<div class="sm" data-fit="900" style="font-size:46px;white-space:nowrap">{rich(c)}</div></div><div style="position:absolute;left:0;right:0;top:1286px;text-align:center">{dots}</div>'
    sh.png(wrap(sheet(k, t, hole=hc)), out + '.png'); L = cv2.imread(out + '.png', -1).astype(np.float32); al = L[..., 3:] / 255; f = np.clip(im * (1 - al) + L[..., :3] * al, 0, 255).astype(np.uint8)[:HH]; os.remove(out + '.png'); cv2.imwrite(out + '.jpg', f, [1, 94]); return f
if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    with Shot() as sh: R = [slide(sh, i, f'{o}/5-sentences_{i + 1}') for i in range(len(S))]
    cv2.imwrite('/tmp/car.jpg', np.hstack([cv2.resize(r, (360, 450), interpolation=cv2.INTER_AREA) for r in R[:4]])); cv2.imwrite('/tmp/car2.jpg', np.hstack([cv2.resize(r, (360, 450), interpolation=cv2.INTER_AREA) for r in R[4:]]))
