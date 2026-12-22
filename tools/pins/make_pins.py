"""Pinterest-Pins (1000x1500) + Bulk-CSV + RSS-Feed für alle Guides mit eigenem Titelbild.

python3 tools/pins/make_pins.py            -> erzeugt fehlende social/pins/pin-<slug>-guide.jpg,
                                              social/pins/pinterest-bulk-upload.csv und pinterest.xml
Neuer Guide = JSON + Titelbild, dann dieses Skript erneut laufen lassen. Bestehende Pins werden nicht überschrieben.
"""
import csv, glob, json, os, re, sys
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
FD = os.path.dirname(os.path.abspath(__file__))
m = re.search(r"BASE = process\.env\.SITE_URL \|\| '([^']+)'", open(os.path.join(ROOT, 'scripts/build-seo.mjs'), encoding='utf-8').read())
BASE = m.group(1)
BOARD = 'Free City Travel Guides'
SKIP = {'gelsenkirchen'}                       # Titelbild nicht pin-tauglich (Noel-Regel: nur Fotos, auf denen er gut aussieht)
START = datetime(2026, 12, 3, 9, 0)           # erster Termin, danach 3 Pins pro Tag
SLOTS = [(9, 0), (13, 0), (17, 0)]
W, H = 1000, 1500
YEL, DARK, WHITE = (255, 212, 31), (28, 20, 14), (255, 255, 255)
F = lambda w, s: ImageFont.truetype(os.path.join(FD, f'poppins-latin-{w}-normal.woff'), s)


def fit(w, text, maxw, start):
    s = start
    while s > 20 and F(w, s).getlength(text) > maxw:
        s -= 2
    return F(w, s)


def pin(src, city, n, out):
    im = Image.open(os.path.join(ROOT, src)).convert('RGB')
    ph = 1140
    sw, sh = im.size
    scale = max(W / sw, ph / sh)
    im = im.resize((round(sw * scale), round(sh * scale)), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, (im.height - ph) // 2
    im = im.crop((x0, y0, x0 + W, y0 + ph))
    can = Image.new('RGB', (W, H), DARK)
    can.paste(im, (0, 0))
    grad = Image.new('L', (W, 420), 0)
    gd = ImageDraw.Draw(grad)
    for i in range(420):
        gd.line((0, i, W, i), fill=int(255 * (i / 420) ** 1.6))
    can.paste(Image.new('RGB', (W, 420), DARK), (0, ph - 420), grad)
    d = ImageDraw.Draw(can)
    # Badge oben
    bf = F(800, 38); bt = 'FREE TRAVEL GUIDE'; bw = bf.getlength(bt) + 64
    d.rounded_rectangle(((W - bw) / 2, 52, (W + bw) / 2, 122), 35, fill=YEL)
    d.text((W / 2, 87), bt, font=bf, fill=DARK, anchor='mm')
    # Stadt + Zeilen
    cf = fit(800, city.upper(), 900, 150)
    y = 1050
    sh_ = Image.new('L', (W, H), 0)
    ImageDraw.Draw(sh_).text((W / 2 + 4, y + 6), city.upper(), font=cf, fill=200, anchor='ms')
    can.paste(Image.new('RGB', (W, H), (0, 0, 0)), (0, 0), sh_.filter(ImageFilter.GaussianBlur(8)))
    d.text((W / 2, y), city.upper(), font=cf, fill=YEL, anchor='ms')
    d.text((W / 2, y + 70), f'{n} hidden gems & must-sees', font=fit(700, f'{n} hidden gems & must-sees', 880, 54), fill=WHITE, anchor='ms')
    d.text((W / 2, y + 175), 'Hidden gems · Free things · Google Maps', font=F(600, 38), fill=WHITE, anchor='ms')
    d.text((W / 2, y + 245), 'FREE GUIDE · hiddengem.atlas', font=F(700, 38), fill=YEL, anchor='ms')
    can.save(os.path.join(ROOT, out), quality=88, optimize=True)



CREAM, INK, RED, GREEN = (253, 248, 240), (26, 18, 8), (192, 82, 42), (45, 122, 79)


def wrap(text, font, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if font.getlength(t) <= maxw: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur] if cur else lines


def trap_pin(src, city, head, trap, dos, out):
    """Pin mit Mehrwert: Ort + Touristenfalle + was Noel stattdessen macht (nur echte Erlebnisse aus den Guides)."""
    ph = 820
    im = Image.open(os.path.join(ROOT, src)).convert('RGB')
    sw, sh = im.size; sc = max(W / sw, ph / sh)
    im = im.resize((round(sw * sc), round(sh * sc)), Image.LANCZOS)
    x0, y0 = (im.width - W) // 2, max(0, (im.height - ph) // 3)
    can = Image.new('RGB', (W, H), CREAM); can.paste(im.crop((x0, y0, x0 + W, y0 + ph)), (0, 0))
    top = Image.new('L', (W, 260), 0); td = ImageDraw.Draw(top)
    for i in range(260): td.line((0, i, W, i), fill=int(150 * (1 - i / 260) ** 1.5))
    can.paste(Image.new('RGB', (W, 260), (0, 0, 0)), (0, 0), top)
    d = ImageDraw.Draw(can)
    bf = F(800, 34); b1 = 'TOURIST TRAP'; w1 = bf.getlength(b1) + 56
    d.rounded_rectangle((50, 50, 50 + w1, 112), 31, fill=RED); d.text((50 + w1 / 2, 81), b1, font=bf, fill=WHITE, anchor='mm')
    b2 = city.upper(); w2 = bf.getlength(b2) + 56
    d.rounded_rectangle((66 + w1, 50, 66 + w1 + w2, 112), 31, fill=CREAM); d.text((66 + w1 + w2 / 2, 81), b2, font=bf, fill=INK, anchor='mm')
    d.rounded_rectangle((0, ph - 60, W, H + 60), 56, fill=CREAM)
    x, mw = 64, W - 128
    for size in range(72, 40, -2):
        hf = F(800, size); hl = wrap(head, hf, mw)
        if len(hl) <= 2: break
    y = ph + 44
    for l in hl: d.text((x, y), l, font=hf, fill=INK, anchor='ls'); y += int(size * 1.12)
    y += 26
    bodyf = F(600, 38)
    for lab, col, txt in (('THE TRAP', RED, trap), ('DO THIS INSTEAD', GREEN, dos)):
        d.text((x, y), lab, font=F(800, 30), fill=col, anchor='ls'); y += 52
        for l in wrap(txt, bodyf, mw)[:4]: d.text((x, y), l, font=bodyf, fill=INK, anchor='ls'); y += 52
        y += 26
    d.line((64, H - 92, W - 64, H - 92), fill=(230, 218, 200), width=3)
    d.text((W / 2, H - 44), 'Free guide + map  ·  hiddengematlas.com', font=F(700, 32), fill=RED, anchor='ms')
    can.save(os.path.join(ROOT, out), quality=88, optimize=True)
    return y


rows, items = [], []
guides = [json.load(open(f, encoding='utf-8')) for f in sorted(glob.glob(os.path.join(ROOT, 'data/guides/*.json')))]
t = START; slot = SLOTS.index((START.hour, START.minute))
for g in guides:
    se, city = g['slug_en'], g.get('city_en') or g['city']
    if se in SKIP:
        continue
    spots = [s for b in g.get('blocks', []) for s in b.get('spots', [])]
    n, free = len(spots), sum(1 for s in spots if s.get('free'))
    out = f'social/pins/pin-{se}-guide.jpg'
    if not os.path.exists(os.path.join(ROOT, out)):
        if not g.get('hero') or not os.path.exists(os.path.join(ROOT, g['hero'])):
            print('kein Titelbild, übersprungen:', se); continue
        pin(g['hero'], city, n, out); print('neu:', out)
    link = f'{BASE}en/guide/{se}/'
    desc = (f'Free {city} travel guide by a 9-to-5 traveler: {n} spots with hidden gems'
            + (f', {free} free things to do' if free else '') +
            ', a day plan, getting there and a one-tap export to Google Maps. Available in English, German and Spanish.')
    kw = f'{city} travel guide, things to do in {city}, {city} hidden gems, free things to do {city}, {city} itinerary'
    rows.append([f'{city} Travel Guide: {n} Hidden Gems & Must-Sees', BASE + out, BOARD, '', desc,
                 link + '?utm_source=pinterest&utm_medium=social', t.strftime('%Y-%m-%dT%H:%M:%S'), kw])
    items.append((f'{city} Travel Guide: {n} Hidden Gems & Must-Sees', link, desc, BASE + out, g.get('updated', '2026-11-10'), ''))
    slot += 1
    if slot >= len(SLOTS):
        slot = 0; t = (t + timedelta(days=1))
    t = t.replace(hour=SLOTS[slot][0], minute=SLOTS[slot][1])

# Pins mit Mehrwert: eine Touristenfalle pro Pin (Feld "traps" im Guide, nur mit eigenem Foto "img")
for g in guides:
    se, city = g['slug_en'], g.get('city_en') or g['city']
    for i, x in enumerate(g.get('traps', [])):
        if not x.get('img') or not os.path.exists(os.path.join(ROOT, x['img'])):
            continue
        out = f'social/pins/pin-{se}-trap-{i + 1}.jpg'
        head = x.get('h_en') or x['h']
        if not os.path.exists(os.path.join(ROOT, out)):
            trap_pin(x['img'], city, head, x.get('trap_en') or x['trap'], x.get('dos_en') or x['dos'], out); print('neu:', out)
        link = f'{BASE}en/guide/{se}/'
        title = f'{city} tourist trap: ' + (head[0].lower() + head[1:] if head.split()[0] in ('The', 'Seeing') else head)
        desc = (f'{x.get("trap_en") or x["trap"]} What I do instead: {x.get("dos_en") or x["dos"]} '
                f'From my own trip to {city}. Free {city} guide with map and day plan on hiddengematlas.com.')
        kw = f'{city} tourist trap, {city} travel tips, things to avoid in {city}, {city} hidden gems, {city} travel guide'
        rows.append([title[:100], BASE + out, BOARD, '', desc, link + '?utm_source=pinterest&utm_medium=social#falle', t.strftime('%Y-%m-%dT%H:%M:%S'), kw])
        items.append((title[:100], link, desc, BASE + out, x.get('pin_date', '2026-12-22'), f'#falle-{i + 1}'))
        slot += 1
        if slot >= len(SLOTS):
            slot = 0; t = (t + timedelta(days=1))
        t = t.replace(hour=SLOTS[slot][0], minute=SLOTS[slot][1])

with open(os.path.join(ROOT, 'social/pins/pinterest-bulk-upload.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Title', 'Media URL', 'Pinterest board', 'Thumbnail', 'Description', 'Link', 'Publish date', 'Keywords']); w.writerows(rows)

esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
feed = ['<?xml version="1.0" encoding="UTF-8"?>', '<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel>',
        f'<title>HiddenGem.Atlas – Free City Travel Guides</title><link>{BASE}</link>',
        '<description>Free city travel guides by Noel: hidden gems, day plans and Google Maps lists.</description><language>en</language>']
for title, link, desc, img, upd, frag in items:
    dt = datetime.strptime(upd, '%Y-%m-%d').replace(tzinfo=timezone.utc)
    anc = '#falle' if frag else ''
    feed.append(f'<item><title>{esc(title)}</title><link>{esc(link)}?utm_source=pinterest&amp;utm_medium=rss{anc}</link><guid isPermaLink="false">{esc(link)}{frag}</guid>'
                f'<description>{esc(desc)}</description><pubDate>{format_datetime(dt)}</pubDate>'
                f'<enclosure url="{esc(img)}" type="image/jpeg" length="0"/><media:content url="{esc(img)}" medium="image" type="image/jpeg"/></item>')
feed.append('</channel></rss>')
open(os.path.join(ROOT, 'pinterest.xml'), 'w', encoding='utf-8').write('\n'.join(feed) + '\n')
print(f'CSV: {len(rows)} Pins · Feed: {len(items)} Einträge · Basis {BASE}')
