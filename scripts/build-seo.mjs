#!/usr/bin/env node
// Erzeugt statische, indexierbare Seiten (DE + EN) aus den Daten der Website:
//   Länder, UNESCO pro Land, Städte, Hidden-Gem-/Story-Orte, Tagesrouten (+ Blog, sobald ohne Entwurfsmarker)
//   + sitemap.xml, robots.txt, seo.css.   Aufruf:  node scripts/build-seo.mjs
// Die Single-Page-App (index.html) bleibt unverändert die Hauptseite; die Seiten hier sind der Einstieg für Google.
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { loadGuides, renderGuides } from './guides.mjs';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const rd = (p) => fs.readFileSync(path.join(ROOT, p), 'utf8');
const rj = (p) => JSON.parse(rd(p));
let BASE = process.env.SITE_URL || 'https://hiddengematlas.com/';
if (fs.existsSync(path.join(ROOT, 'CNAME'))) BASE = 'https://' + rd('CNAME').trim() + '/';
// Autor (E-E-A-T): eine Person mit Profilseite und Social-Profilen, in allen Artikeln gleich
const ABOUT_P = { de: 'de/ueber-mich/', en: 'en/about/' };
const SOCIAL = ['https://www.instagram.com/hiddengem.atlas/', 'https://www.tiktok.com/@howtotravel_guide', 'https://www.youtube.com/@HiddengemAtlas-byNoel'];
const AUTHOR = (lang) => ({ '@type': 'Person', name: 'Noel Sprick', url: BASE + ABOUT_P[lang], image: BASE + 'images/hero/krabi-aussicht-p.webp', jobTitle: lang === 'en' ? 'Travel creator' : 'Reise-Creator', sameAs: SOCIAL });
if (!BASE.endsWith('/')) BASE += '/';
const TODAY = new Date().toISOString().slice(0, 10);
const GYG_ID = 'H0DWLVB', GYG_CODE = 'HIDDENGEMATLAS5', GYG_APP = 'https://gyg.me/hiddengematlas-app', GOAT = 'hiddengem-atlas';
const OMIO_URL = 'https://www.filify.co/SHmCa', OMIO_CODE = 'xwjmj3nl', OMIO_UNTIL = '2027-04-07';
// Omio nur für Europa (Bahn/Bus-Anreise sinnvoll)
const EU_CC = new Set('AD AL AT BA BE BG BY CH CY CZ DE DK EE ES FI FR GB GR HR HU IE IS IT LI LT LU LV MC MD ME MK MT NL NO PL PT RO RS SE SI SK SM UA VA XK'.split(' '));

// ---------- Daten laden ----------
const html = rd('index.html');
const i0 = html.indexOf('const MOMENTS = [');
const i1 = html.indexOf('\n];', i0);
const MOMENTS = vm.runInNewContext('(' + html.slice(i0 + 'const MOMENTS = '.length, i1 + 2) + ')');
const bi0 = html.indexOf('const BLOG_DATA = [');
const BLOG = bi0 > 0 ? vm.runInNewContext('(' + html.slice(bi0 + 'const BLOG_DATA = '.length, html.indexOf('\n];', bi0) + 2) + ')') : [];
const items = (f) => { const d = rj('data/' + f); return Array.isArray(d) ? d : d.items; };
const unescoFile = rj('data/moments-unesco.json');
const all = [].concat(MOMENTS, items('moments-extra.json'), items('moments-world.json'), unescoFile.items, items('moments-curated.json'));
const seen = new Set(); const P = [];
for (const m of all) { if (!m || !m.id || seen.has(m.id) || !m.cc || m.cc === 'EU' || typeof m.lat !== 'number') continue; seen.add(m.id); P.push(m); }
for (const m of P) { const tg = unescoFile.tag[m.id]; if (tg && !m.unesco) { m.unesco = tg[0]; m.whc = tg[1]; } }
const content = rj('data/content.json');
const routes = items('routes.json').filter((r) => r.stops && r.stops.length > 1);
const GUIDES = loadGuides(ROOT); // data/guides/*.json (status "live")
// Stadtseiten, zu denen es einen ausführlichen Guide gibt: noindex + Verweis auf den Guide (sonst konkurrieren beide um dasselbe Keyword)
const GUIDE_MATCH = []; const GUIDE_HIT = new Set();

// ---------- Hilfen ----------
const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const strip = (s) => String(s ?? '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
const slugify = (s) => String(s ?? '').replace(/ä/gi, 'ae').replace(/ö/gi, 'oe').replace(/ü/gi, 'ue').replace(/ß/g, 'ss')
  .normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/&/g, ' and ').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 70).replace(/-+$/, '');
const dn = { de: new Intl.DisplayNames(['de'], { type: 'region' }), en: new Intl.DisplayNames(['en'], { type: 'region' }) };
const cname = (lang, cc) => { try { return dn[lang].of(cc) || cc; } catch { return cc; } };
const flag = (cc) => cc.length === 2 ? String.fromCodePoint(...[...cc.toUpperCase()].map((c) => 0x1F1E6 + c.charCodeAt(0) - 65)) : '';
const F = (m, k, lang) => (lang === 'en' ? (m[k + '_en'] || m[k]) : m[k]) || '';
const townOf = (m, lang) => (lang === 'en' ? (m.town_en || m.town) : m.town) || '';
const nf = (n, lang) => n.toLocaleString(lang === 'en' ? 'en-GB' : 'de-DE');

// Texte
const TX = {
  de: { home: 'Start', countries: 'Länder', unesco: 'UNESCO-Welterbe', routes: 'Tagesrouten', map: 'Karte', other: 'English', impressum: 'Impressum', privacy: 'Datenschutz',
    mapCta: 'Auf der interaktiven Karte öffnen', toMap: 'Alle Orte auf der Karte', gmaps: 'In Google Maps ansehen', places: 'Orte', cities: 'Städte', gems: 'Hidden Gems', stories: 'Verrückte Geschichten', adventures: 'Abenteuer', bars: 'Bars', sights: 'Must-Sees',
    t: { gem: 'Hidden Gem', mustsee: 'Must-See', story: 'Verrückte Geschichte', adventure: 'Abenteuer', bar: 'Bar', unesco: 'UNESCO-Welterbe' },
    near: 'Mehr in der Nähe', ad: 'Werbung', gygH: 'Mehr erleben, weniger zahlen', gygP: (c) => `Kochkurs, Bootstour oder das Museum ohne Warteschlange: Touren und Tickets in ${c} findest du bei GetYourGuide. Mit dem Code ${GYG_CODE} zahlst du 5 % weniger – das Ersparte reicht oft für den Kaffee danach.`, gygB: (c) => `Touren in ${c} ansehen`, gygApp: '📱 GetYourGuide-App holen', omH: 'Anreise ohne Stau', omP: (c) => `Zug und Bus nach ${c} statt Autobahn und Parkplatzsuche: Bei Omio siehst du alle Verbindungen auf einen Blick. Neukunden sparen mit dem Code ${OMIO_CODE} 12 % (Buchungen bis 75 €, gültig bis 07.04.2027).`, omB: (c) => `Zug & Bus nach ${c}`,
    gygD: 'Affiliate-Link: Buchst du darüber, bekomme ich eine kleine Provision. Du zahlst keinen Cent mehr – mit Code sogar weniger.', stops: 'Stationen', best: 'Beste Zeit', allC: 'Alle Länder', allU: 'UNESCO-Welterbe weltweit', allR: 'Alle Tagesrouten', foot: 'Von Noel Sprick, Gladbeck. Karte mit über 4.400 Orten, Tagesrouten und ehrlichen Reisetipps.',
    src: 'Quelle der UNESCO-Daten: UNESCO World Heritage List, Stand 23.08.2026. Namen in der offiziellen englischen Schreibweise.', danger: 'Rote Liste', since: 'seit', walk: 'Gehzeit', min: 'Min.', pop: 'Beliebte Länder' },
  en: { home: 'Home', countries: 'Countries', unesco: 'UNESCO World Heritage', routes: 'Day routes', map: 'Map', other: 'Deutsch', impressum: 'Legal notice', privacy: 'Privacy',
    mapCta: 'Open on the interactive map', toMap: 'All places on the map', gmaps: 'View in Google Maps', places: 'Places', cities: 'Cities', gems: 'Hidden gems', stories: 'Wild stories', adventures: 'Adventures', bars: 'Bars', sights: 'Must-sees',
    t: { gem: 'Hidden gem', mustsee: 'Must-see', story: 'Wild story', adventure: 'Adventure', bar: 'Bar', unesco: 'UNESCO World Heritage' },
    near: 'More nearby', ad: 'Ad', gygH: 'See more, pay less', gygP: (c) => `Cooking class, boat trip or the museum without the queue: find tours and tickets in ${c} on GetYourGuide. With the code ${GYG_CODE} you pay 5% less – the savings often cover the coffee afterwards.`, gygB: (c) => `See tours in ${c}`, gygApp: '📱 Get the GetYourGuide app', omH: 'Get there without the traffic jam', omP: (c) => `Train and bus to ${c} instead of motorways and parking hunts: Omio shows every connection at a glance. New users save 12% with the code ${OMIO_CODE} (bookings up to €75, valid until 7 April 2027).`, omB: (c) => `Train & bus to ${c}`,
    gygD: 'Affiliate link: if you book through it, I earn a small commission. You don\'t pay a cent more – with the code you actually pay less.', stops: 'Stops', best: 'Best time', allC: 'All countries', allU: 'UNESCO World Heritage worldwide', allR: 'All day routes', foot: 'By Noel Sprick, Gladbeck. A map of 4,400+ places, day routes and honest travel tips.',
    src: 'UNESCO data source: UNESCO World Heritage List, snapshot 23 Aug 2026.', danger: 'Danger list', since: 'since', walk: 'Walking', min: 'min', pop: 'Popular countries' },
};
const typeOf = (m) => m.unesco ? 'unesco' : (m.theme || (m.kind === 'gem' ? 'gem' : 'mustsee'));

// ---------- Gruppen & Slugs ----------
const byCc = new Map(); for (const m of P) { if (!byCc.has(m.cc)) byCc.set(m.cc, []); byCc.get(m.cc).push(m); }
const detailKey = (m) => 'moment-' + m.id;
const hasDetail = (m) => { const d = content.detail?.[detailKey(m)]; return d && strip(d.text).length > 120 && !/Entwurf/.test(d.text || ''); };
// Eigene Fotos aus data/content.json (Galerie je Ort; Videos -> Posterbild)
const photosOf = (ids) => { const out = []; for (const id of ids) for (const src of (content.detail?.['moment-' + id]?.photos || [])) { const im = /\.mp4$/.test(src) ? src.replace('images/video/', 'images/video/p/').replace(/\.mp4$/, '.webp') : src; if (/\.webp$/.test(im) && !out.includes(im) && fs.existsSync(path.join(ROOT, im))) out.push(im); } return out; };
const thumbOf = (s) => (s.startsWith('images/photos/') ? s.replace('images/photos/', 'images/photos/t/') : s);
const gallery = (imgs, alt, U) => (imgs.length ? `<div class="gal">${imgs.slice(0, 6).map((s) => `<a href="${U}${s}"><img src="${U}${thumbOf(s)}" alt="${esc(alt)}" loading="lazy"></a>`).join('')}</div>` : '');
const wantPlace = (m) => m.kind === 'gem' || !!m.theme || hasDetail(m);
const uniq = (map, base, id) => { let s = base || 'x', n = 2; while (map.has(s)) s = base + '-' + n++; map.set(s, id); return s; };

const SL = { de: { c: {}, t: {}, p: {} }, en: { c: {}, t: {}, p: {} } };
const countries = [...byCc.keys()].filter((cc) => byCc.get(cc).length >= 3).sort();
for (const lang of ['de', 'en']) {
  const cm = new Map();
  for (const cc of countries) SL[lang].c[cc] = uniq(cm, slugify(cname(lang, cc)), cc);
  for (const cc of countries) {
    const g = new Map(), tm = new Map(); SL[lang].t[cc] = {};
    for (const m of byCc.get(cc)) { if (!m.town) continue; if (!g.has(m.town)) g.set(m.town, 0); g.set(m.town, g.get(m.town) + 1); }
    for (const [tw, n] of [...g.entries()].sort((a, b) => b[1] - a[1])) if (n >= 4) {
      const m = byCc.get(cc).find((x) => x.town === tw); SL[lang].t[cc][tw] = uniq(tm, slugify(townOf(m, lang)) || slugify(tw), tw);
    }
  }
  const pm = new Map();
  for (const m of P) if (wantPlace(m)) SL[lang].p[m.id] = uniq(pm, slugify(F(m, 'city', lang)) + '-' + slugify(townOf(m, lang)).slice(0, 30), m.id);
}
const RS = { de: {}, en: {} };
for (const r of routes) for (const lang of ['de', 'en']) RS[lang][r.id] = slugify(F(r, 'title', lang)) + '-' + slugify(townOf(r, lang));
const PATHS = {
  de: { hub: 'de/laender/', unesco: 'de/unesco/', routes: 'de/routen/', c: (cc) => `de/land/${SL.de.c[cc]}/`, uc: (cc) => `de/unesco/${SL.de.c[cc]}/`, t: (cc, t) => `de/stadt/${SL.de.c[cc]}/${SL.de.t[cc][t]}/`, p: (id) => `de/ort/${SL.de.p[id]}/`, r: (id) => `de/route/${RS.de[id]}/` },
  en: { hub: 'en/countries/', unesco: 'en/unesco/', routes: 'en/routes/', c: (cc) => `en/country/${SL.en.c[cc]}/`, uc: (cc) => `en/unesco/${SL.en.c[cc]}/`, t: (cc, t) => `en/city/${SL.en.c[cc]}/${SL.en.t[cc][t]}/`, p: (id) => `en/place/${SL.en.p[id]}/`, r: (id) => `en/route/${RS.en[id]}/` },
};
const other = (l) => (l === 'de' ? 'en' : 'de');

const guideKeys = GUIDES.map((g) => { const ks = new Set([g.slug, g.slug_en, slugify(g.city), slugify(g.city_en), slugify(String(g.city || '').replace(/\(.*?\)/g, ''))]);
  const par = String(g.city || '').match(/\(([^)]+)\)/); if (par) ks.add(slugify(par[1])); ks.delete(''); return { g, ks }; });
function guideForTown(cc, tw) {
  const s1 = SL.de.t[cc] && SL.de.t[cc][tw], s2 = slugify(tw);
  for (const x of guideKeys) { if (String(x.g.cc).toUpperCase() !== String(cc).toUpperCase()) continue;
    for (const k of x.ks) if (k === s1 || k === s2 || (k.length > 5 && s1 && s1.startsWith(k + '-'))) return x.g; }
  return null;
}
const guideCta = (lang, g, U) => { const gp = `${lang}/guide/${lang === 'de' ? g.slug : (g.slug_en || g.slug)}/`, c = lang === 'de' ? g.city : (g.city_en || g.city);
  return `<div class="gcta"><p><b>${lang === 'de' ? 'Der ausführliche Guide' : 'The full guide'}:</b> ${esc(lang === 'de' ? `Sehenswürdigkeiten, Hidden Gems, Essen, Tagesplan und FAQ für ${c} – mit Karte.` : `Sights, hidden gems, food, day plan and FAQ for ${c} – with map.`)}</p><a class="btn" href="${U}${gp}">${esc(lang === 'de' ? `Zum ${c}-Guide` : `Open the ${c} guide`)} →</a></div>`; };

// ---------- Rendering ----------
const OUT = []; // {path, html, alt:{de,en}}
const sitemap = [];
// Sitemap nur mit starken Seiten (Crawl-Budget): schwache Massenseiten bleiben online und indexierbar, stehen aber nicht in der Sitemap
const SM_MIN = { country: 15, city: 8, unesco: 4 };
const SM_KEEP = new Set((rj('data/seo-keep.json').pages) || []);
// Dünne Seiten automatisch auf noindex (Entscheidung Noel 20.12.2026): unter 300 Wörter UND keine Impression in der Search Console.
// Gilt nur für Unterseiten unter de/ und en/ (keine Guides, keine Über-mich-Seite, keine Übersichtsseiten). Die Seiten bleiben online und auf der Karte.
const IMPR = new Set((rj('data/seo-impressions.json').pages) || []);
const THIN_WORDS = 300;
const wordCount = (html) => html.replace(/<nav class="tabbar"[\s\S]*?<\/nav>/, ' ').replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>|<[^>]+>/g, ' ').split(/\s+/).filter(Boolean).length;
const autoThin = (p, html) => { const seg = p.split('/').filter(Boolean); return (seg[0] === 'de' || seg[0] === 'en') && seg.length >= 3 && !['guide', 'ueber-mich', 'about'].includes(seg[1]) && !IMPR.has(p) && wordCount(html) < THIN_WORDS; };
// Dünne Seiten (wenig eigener Inhalt) bleiben erreichbar, werden aber nicht indexiert und nicht in die Sitemap geschrieben.
const THIN = { n: 0, sm: 0, auto: 0 };
const up = (p) => '../'.repeat(p.split('/').filter(Boolean).length);

// Bing: Meta-Descriptions unter ~120 Zeichen gelten als zu kurz -> mit passendem, wahrem Zusatz auf 120-158 Zeichen auffüllen.
const DESC_PAD = {
  de: { map: [' – kuratiert von Noel (HiddenGem.Atlas): Hidden Gems, ehrliche Tipps und echte Preise.', ' – kuratiert von Noel: Hidden Gems und ehrliche Tipps.', ' – von Noel kuratiert.'],
        nomap: [' – mit Karte, Google-Maps-Link und ehrlichen Tipps von Noel (HiddenGem.Atlas).', ' – mit Karte, Google-Maps-Link und Tipps von Noel.', ' – mit Karte und Tipps von Noel.', ' – mit Karte.'] },
  en: { map: [' – curated by Noel (HiddenGem.Atlas): hidden gems, honest tips and real prices.', ' – curated by Noel: hidden gems and honest tips.', ' – curated by Noel.'],
        nomap: [' – with map, Google Maps link and honest tips from Noel (HiddenGem.Atlas).', ' – with map, Google Maps link and tips from Noel.', ' – with map and tips from Noel.', ' – with map.'] },
};
function padDesc(d, lang) {
  d = String(d || '');
  if (d.length >= 120) return d;
  const base = d.replace(/[\s.…]+$/, '').replace(/\s*[–-]\s*(von|from) Noel$/i, '');
  const set = DESC_PAD[lang] || DESC_PAD.en;
  const list = /karte|map/i.test(base) ? set.map : set.nomap;
  for (const s of list) if ((base + s).length <= 158) return base + s;
  return d;
}

// App-Look (21.12.2026): Tab-Leiste unten am Handy, wie in der Design-Vorschau „App“.
const TABS = { de: { home: 'Start', guides: 'Guides', map: 'Karte', countries: 'Länder', nav: 'App-Navigation' }, en: { home: 'Home', guides: 'Guides', map: 'Map', countries: 'Countries', nav: 'App navigation' } };
const SVG = (d) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
function tabbar(lang, p, U) {
  const L = TABS[lang], cur = ' aria-current="page"';
  const g = /\/(guide|blog)\//.test(p), c = !g && !/\/(ueber-mich|about)\//.test(p);
  return `<nav class="tabbar" aria-label="${L.nav}">`
    + `<a href="${U}index.html">${SVG('<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z"/>')}<span>${L.home}</span></a>`
    + `<a href="${U}${lang}/guide/"${g ? cur : ''}>${SVG('<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 21V5"/>')}<span>${L.guides}</span></a>`
    + `<a href="${U}index.html#/momente">${SVG('<path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/>')}<span>${L.map}</span></a>`
    + `<a href="${U}${PATHS[lang].hub}"${c ? cur : ''}>${SVG('<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>')}<span>${L.countries}</span></a>`
    + `</nav>`;
}

function page({ lang, p, title, desc, h1, lead, body, crumbs, ld = [], alt, type = 'website', image, lastmod, noindex = false, inSitemap = true }) {
  const U = up(p), t = TX[lang]; desc = padDesc(desc, lang);
  { const SFX = ' | HiddenGem.Atlas'; let core = title.endsWith(SFX) ? title.slice(0, -SFX.length) : title; const max = 68 - SFX.length;
    if (core.length > max) core = core.slice(0, max).replace(/[\s,:;-]+\S*$/, '') + '…'; title = core + SFX; }
  const url = BASE + p, img = BASE + (image || 'og-image.jpg');
  const bc = [{ n: t.home, u: BASE }].concat(crumbs.map((c) => ({ n: c.n, u: c.p ? BASE + c.p : url })));
  const ldAll = [{ '@context': 'https://schema.org', '@type': 'BreadcrumbList', itemListElement: bc.map((c, i) => ({ '@type': 'ListItem', position: i + 1, name: c.n, item: c.u })) }].concat(ld);
  const altTags = alt ? `<link rel="alternate" hreflang="${lang}" href="${url}">\n<link rel="alternate" hreflang="${other(lang)}" href="${BASE + alt}">\n<link rel="alternate" hreflang="x-default" href="${BASE + (lang === 'de' ? p : alt)}">` : '';
  const sw = alt ? `<a class="lang" href="${U + alt}" hreflang="${other(lang)}" lang="${other(lang)}">${t.other}</a>` : '';
  const crumbHtml = crumbs.map((c) => (c.p ? `<a href="${U + c.p}">${esc(c.n)}</a>` : `<span>${esc(c.n)}</span>`)).join(' <i>/</i> ');
  const out = `<!DOCTYPE html>
<html lang="${lang}"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>${esc(title)}</title>
<meta name="description" content="${esc(desc)}">
<meta name="robots" content="${noindex ? 'noindex, follow' : 'index, follow, max-image-preview:large'}">
<link rel="canonical" href="${url}">
${altTags}
<meta property="og:type" content="${type}"><meta property="og:site_name" content="HiddenGem.Atlas"><meta property="og:title" content="${esc(title)}"><meta property="og:description" content="${esc(desc)}"><meta property="og:url" content="${url}"><meta property="og:image" content="${img}"><meta property="og:locale" content="${lang === 'de' ? 'de_DE' : 'en_GB'}">
<meta name="twitter:card" content="summary_large_image"><meta name="theme-color" content="#fdf8f0">
<link rel="preload" href="${U}fonts/dm-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="${U}seo.css">
<script type="application/ld+json">${JSON.stringify(ldAll)}</script>
</head><body>
<header class="top"><a class="logo" href="${U}index.html">Hidden<em>Gem</em>.Atlas</a><nav>
<a href="${U}${PATHS[lang].hub}">${t.countries}</a><a href="${U}${PATHS[lang].unesco}">UNESCO</a><a href="${U}${PATHS[lang].routes}">${t.routes}</a>${GUIDES.length ? `<a href="${U}${lang}/guide/">Guides</a>` : ''}<a href="${U}index.html#/momente">${t.map}</a>${sw}</nav></header>
<main><nav class="crumb" aria-label="Breadcrumb">${crumbHtml}</nav>
<h1>${h1}</h1>
${lead ? `<p class="lead">${lead}</p>` : ''}
${body}
</main>
<footer><p>${t.foot}</p><p><a href="${U}${PATHS[lang].hub}">${t.allC}</a> · <a href="${U}${PATHS[lang].unesco}">${t.allU}</a> · <a href="${U}${PATHS[lang].routes}">${t.allR}</a></p>
<p><a href="${U}${ABOUT_P[lang]}">${lang === 'en' ? 'About me' : 'Über mich'}</a> · <a href="${U}index.html#/impressum">${t.impressum}</a> · <a href="${U}index.html#/datenschutz">${t.privacy}</a> · <a href="https://www.instagram.com/hiddengem.atlas/" rel="noopener">Instagram</a> · <a href="https://www.tiktok.com/@howtotravel_guide" rel="noopener">TikTok</a> · <a href="https://www.youtube.com/@HiddengemAtlas-byNoel" rel="noopener">YouTube</a></p></footer>
${tabbar(lang, p, U)}
<script data-goatcounter="https://${GOAT}.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body></html>`;
  let html = out;
  if (!noindex && autoThin(p, out)) { html = out.replace('<meta name="robots" content="index, follow, max-image-preview:large">', '<meta name="robots" content="noindex, follow">'); noindex = true; THIN.auto++; }
  OUT.push({ path: p + 'index.html', html });
  if (noindex) THIN.n++; else if (!inSitemap && !SM_KEEP.has(p)) THIN.sm++; else sitemap.push({ p, alt: alt ? { [lang]: p, [other(lang)]: alt } : null, lang, lastmod });
}

const trim = (s, n) => { s = strip(s); return s.length <= n ? s : s.slice(0, n - 1).replace(/\s+\S*$/, '') + '…'; };
const gygUrl = (town, cc) => `https://www.getyourguide.com/s/?q=${encodeURIComponent(town)}&partner_id=${GYG_ID}&cmp=seo-${(cc || 'xx').toLowerCase()}`;
const omioBox = (lang, town, cc) => { if (!EU_CC.has(cc) || !town || TODAY > OMIO_UNTIL) return ''; const t = TX[lang]; return `<aside class="gyg om"><span class="ad">${t.ad}</span><h2>${t.omH}</h2><p>${esc(t.omP(town))}</p><a class="btn" href="${OMIO_URL}" rel="sponsored noopener" target="_blank">🚆 ${esc(t.omB(town))} ↗</a><small>${t.gygD}</small></aside>`; };
const ESIM_URL = 'https://traveldata.shop/HIDDENGEMATLAS', ESIM_CODE = 'HIDDENGEMATLAS';
const ROAM_FREE = new Set('AT BE BG HR CY CZ DK EE FI FR DE GR HU IE IT LV LT LU MT NL PL PT RO SK SI ES SE IS LI NO'.split(' '));
const esimBox = (lang, town, cc) => { if (!cc || !town) return ''; const de = lang === 'de', t = TX[lang];
  if (ROAM_FREE.has(cc)) {
    const pp = de ? `Mit deutschem oder anderem EU-Handyvertrag surfst du in ${town} meist wie zu Hause. Hast du einen Tarif ohne EU-Roaming (z. B. aus der Schweiz oder Großbritannien) oder brauchst mehr Datenvolumen, ist eine Reise-eSIM günstiger. Über meinen Link bekommst du 20 % Rabatt plus 10 % Cashback auf deine erste eSIM bei travelData.shop (Code ${ESIM_CODE}).` : `Not on an EU phone plan (for example from the UK, Switzerland, the US or Canada)? Then roaming in ${town} can get expensive fast. A travel eSIM is usually much cheaper: buy it before you go and get online the moment you land. With my link you get 20% off plus 10% cashback on your first eSIM at travelData.shop (code ${ESIM_CODE}).`;
    return `<aside class="gyg om esim"><span class="ad">${t.ad}</span><p>📶 ${esc(pp)} <a href="${ESIM_URL}" rel="sponsored noopener" target="_blank">${de ? 'eSIM ansehen' : 'See eSIMs'} ↗</a></p></aside>`;
  }
  const h = de ? 'Netz im Ausland – ohne Roaming-Schock' : 'Mobile data abroad – without roaming shock';
  const pp = de ? `Außerhalb der EU kann mobiles Internet über deinen Handyvertrag schnell teuer werden, je nach Tarif auch in ${town}. Eine Reise-eSIM buchst du vorab, installierst sie in wenigen Minuten und hast vor Ort sofort Netz. Über meinen Link bekommst du 20 % Rabatt plus 10 % Cashback auf deine erste eSIM bei travelData.shop (Code ${ESIM_CODE}). Dein Handy muss eSIM-fähig sein.` : `Mobile data on your regular phone plan can get expensive fast abroad, depending on your plan in ${town} too. Buy a travel eSIM before you go, install it in a few minutes and get online the moment you land. With my link you get 20% off plus 10% cashback on your first eSIM at travelData.shop (code ${ESIM_CODE}). Your phone needs to support eSIM.`;
  const b = de ? `eSIM für ${town} ansehen` : `See eSIMs for ${town}`;
  return `<aside class="gyg om"><span class="ad">${t.ad}</span><h2>${h}</h2><p>${esc(pp)}</p><a class="btn" href="${ESIM_URL}" rel="sponsored noopener" target="_blank">📶 ${esc(b)} ↗</a><small>${t.gygD}</small></aside>`; };
const gygBox = (lang, town, cc, direct) => { const t = TX[lang]; return `<aside class="gyg"><span class="ad">${t.ad}</span><h2>${t.gygH}</h2><p>${esc(t.gygP(town))}</p><a class="btn" href="${esc(direct || gygUrl(town, cc))}" rel="sponsored noopener" target="_blank">${esc(t.gygB(town))} ↗</a><a class="btn alt" href="${GYG_APP}" rel="sponsored noopener" target="_blank">${t.gygApp}</a><small>${t.gygD}</small></aside>`; };
const gmapsUrl = (m) => `https://www.google.com/maps/search/?api=1&query=${m.lat},${m.lon}`;
const rank = (m) => (m.kind === 'gem' ? 0 : m.theme ? 1 : m.unesco ? 2 : 3);
const sortP = (a) => [...a].sort((x, y) => rank(x) - rank(y) || (y.rating || 0) - (x.rating || 0));
const li = (m, lang, U, showTown) => {
  const hasPage = SL[lang].p[m.id]; const nm = esc(F(m, 'city', lang)); const ty = TX[lang].t[typeOf(m)];
  const link = hasPage ? `<a href="${U}${PATHS[lang].p(m.id)}">${nm}</a>` : nm;
  const extra = m.unesco ? ` <em>${TX[lang].since} ${m.unesco}</em>${m.danger ? ' · ' + TX[lang].danger : ''}` : '';
  return `<li>${link} <span class="ty">${ty}${showTown && townOf(m, lang) ? ' · ' + esc(townOf(m, lang)) : ''}</span>${extra}</li>`;
};

// --- Länder & Städte ---
const popular = countries.map((cc) => [cc, byCc.get(cc).length]).sort((a, b) => b[1] - a[1]).slice(0, 14).map((x) => x[0]);
for (const lang of ['de', 'en']) {
  const t = TX[lang], o = other(lang);
  for (const cc of countries) {
    const list = byCc.get(cc), cn = cname(lang, cc), p = PATHS[lang].c(cc), U = up(p);
    const un = list.filter((m) => m.unesco), cur = list.filter((m) => m.theme), gem = list.filter((m) => m.kind === 'gem');
    const stats = [];
    if (un.length) stats.push(`${un.length} ${t.unesco}`); if (gem.length) stats.push(`${gem.length} ${t.gems}`);
    const tm = SL[lang].t[cc]; const towns = Object.keys(tm).map((tw) => [tw, list.filter((m) => m.town === tw)]).sort((a, b) => b[1].length - a[1].length);
    const ex = sortP(list).slice(0, 3).map((m) => F(m, 'city', lang)).join(', ');
    const title = lang === 'de' ? `${cn}: Hidden Gems, Must-Sees & UNESCO-Welterbe | HiddenGem.Atlas` : `${cn}: hidden gems, must-sees & UNESCO sites | HiddenGem.Atlas`;
    const desc = lang === 'de' ? `${nf(list.length, lang)} Orte in ${cn}${stats.length ? ' - ' + stats.join(', ') : ''}. Darunter ${ex}. Mit Karte und Routenplaner.` : `${nf(list.length, lang)} places in ${cn}${stats.length ? ' - ' + stats.join(', ') : ''}. Including ${ex}. With map and route planner.`;
    let body = `<p><a class="btn" href="${U}index.html#/momente">${t.mapCta} →</a>${un.length >= 2 ? ` <a class="btn alt" href="${U}${PATHS[lang].uc(cc)}">${t.unesco} (${un.length})</a>` : ''}</p>`;
    const feat = sortP(list.filter((m) => m.kind === 'gem' || m.theme)).slice(0, 40);
    if (feat.length) body += `<h2>${lang === 'de' ? 'Geheimtipps, Geschichten & Abenteuer' : 'Hidden gems, stories & adventures'}</h2><ul class="pl">${feat.map((m) => li(m, lang, U, true)).join('')}</ul>`;
    if (towns.length) body += `<h2>${t.cities}</h2><ul class="chips">${towns.slice(0, 40).map(([tw, a]) => `<li><a href="${U}${PATHS[lang].t(cc, tw)}">${esc(townOf(a[0], lang))} <b>${a.length}</b></a></li>`).join('')}</ul>`;
    const rest = sortP(list.filter((m) => !feat.includes(m))).slice(0, 150);
    if (rest.length) body += `<h2>${lang === 'de' ? 'Weitere Sehenswürdigkeiten' : 'More sights'}</h2><ul class="pl two">${rest.map((m) => li(m, lang, U, true)).join('')}</ul>${list.length - feat.length > rest.length ? `<p><a href="${U}index.html#/momente">${t.toMap}: ${nf(list.length, lang)} →</a></p>` : ''}`;
    if (towns[0]) body += gygBox(lang, townOf(towns[0][1][0], lang), cc);
    body += esimBox(lang, cn, cc);
    page({ lang, p, title, desc: trim(desc, 158), h1: `${flag(cc)} ${esc(cn)}`, lead: esc(lang === 'de' ? `${nf(list.length, lang)} Orte in ${cn}: ${stats.join(' · ') || 'Sehenswürdigkeiten'} - von Noel gesammelt und auf einer Karte planbar.` : `${nf(list.length, lang)} places in ${cn}: ${stats.join(' · ') || 'sights'} - collected by Noel and plannable on a map.`),
      body, noindex: list.length < 8 && !un.length && !gem.length && !cur.length, inSitemap: list.length >= SM_MIN.country, crumbs: [{ n: t.countries, p: PATHS[lang].hub }, { n: cn }], alt: PATHS[o].c(cc), ld: [{ '@context': 'https://schema.org', '@type': 'CollectionPage', name: title, url: BASE + p, inLanguage: lang, about: { '@type': 'Country', name: cn }, mainEntity: { '@type': 'ItemList', itemListElement: sortP(list).slice(0, 30).map((m, i) => ({ '@type': 'ListItem', position: i + 1, name: F(m, 'city', lang) })) } }] });

    // UNESCO je Land
    if (un.length >= 2) {
      const up2 = PATHS[lang].uc(cc), U2 = up(up2); const us = [...un].sort((a, b) => a.unesco - b.unesco || a.city.localeCompare(b.city));
      const tt = lang === 'de' ? `UNESCO-Welterbe in ${cn}: alle ${us.length} Stätten | HiddenGem.Atlas` : `UNESCO World Heritage Sites in ${cn}: all ${us.length} | HiddenGem.Atlas`;
      const dd = lang === 'de' ? `Alle ${us.length} UNESCO-Welterbestätten in ${cn} mit Aufnahmejahr, darunter ${us.slice(0, 3).map((m) => m.city).join(', ')}. Auf Karte und Routenplaner.` : `All ${us.length} UNESCO World Heritage Sites in ${cn} with year of inscription, including ${us.slice(0, 3).map((m) => m.city).join(', ')}. On a map with route planner.`;
      const rows = us.map((m) => `<li><b>${m.city}</b> <span class="ty">${t.since} ${m.unesco}${m.cat === 'nature' ? (lang === 'de' ? ' · Natur' : ' · natural') : (lang === 'de' ? ' · Kultur' : ' · cultural')}${m.danger ? ' · ' + t.danger : ''}</span> <a class="mini" href="${gmapsUrl(m)}" rel="noopener" target="_blank">${t.gmaps}</a></li>`).join('');
      page({ lang, p: up2, title: tt, desc: trim(dd, 158), h1: `${flag(cc)} ${lang === 'de' ? 'UNESCO-Welterbe in' : 'UNESCO World Heritage in'} ${esc(cn)}`, lead: esc(lang === 'de' ? `${us.length} Stätten, sortiert nach Jahr der Aufnahme.` : `${us.length} sites, sorted by year of inscription.`),
        body: `<p><a class="btn" href="${U2}index.html#/momente">${t.mapCta} →</a> <a class="btn alt" href="${U2}${p}">${esc(cn)}</a></p><ol class="pl uns">${rows}</ol><p class="src">${t.src}</p>`,
        inSitemap: un.length >= SM_MIN.unesco, crumbs: [{ n: t.unesco, p: PATHS[lang].unesco }, { n: cn }], alt: PATHS[o].uc(cc), ld: [{ '@context': 'https://schema.org', '@type': 'ItemList', name: tt, itemListElement: us.map((m, i) => ({ '@type': 'ListItem', position: i + 1, item: { '@type': 'TouristAttraction', name: m.city, geo: { '@type': 'GeoCoordinates', latitude: m.lat, longitude: m.lon } } })) }] });
    }
    // Städte
    for (const [tw, a] of towns) {
      const tp = PATHS[lang].t(cc, tw), U3 = up(tp), tn = townOf(a[0], lang);
      const tt = lang === 'de' ? `${tn}: Hidden Gems & Sehenswürdigkeiten (${cn}) | HiddenGem.Atlas` : `${tn}: hidden gems & things to see (${cn}) | HiddenGem.Atlas`;
      const exs = sortP(a).slice(0, 3).map((m) => F(m, 'city', lang)).join(', ');
      const dd = lang === 'de' ? `${a.length} Orte in ${tn}, ${cn}: ${exs} und mehr. Mit Karte, Google-Maps-Link und Touren.` : `${a.length} places in ${tn}, ${cn}: ${exs} and more. With map, Google Maps link and tours.`;
      const rts = routes.filter((r) => r.cc === cc && r.town === tw);
      const gd = guideForTown(cc, tw); if (gd) { GUIDE_HIT.add(gd.slug); if (lang === 'de') GUIDE_MATCH.push(`${tw} → ${gd.slug}`); }
      let b = (gd ? guideCta(lang, gd, U3) : '') + `<p><a class="btn" href="${U3}index.html#/momente">${t.mapCta} →</a> <a class="btn alt" href="${U3}${p}">${flag(cc)} ${esc(cn)}</a></p><ul class="pl two">${sortP(a).map((m) => li(m, lang, U3, false)).join('')}</ul>`;
      const tph = photosOf(sortP(a).map((m) => m.id)); if (tph.length) b = b.replace('</p>', '</p>' + gallery(tph, tn, U3));
      if (rts.length) b += `<h2>${t.routes}</h2><ul class="pl">${rts.map((r) => `<li><a href="${U3}${PATHS[lang].r(r.id)}">${esc(F(r, 'title', lang))}</a></li>`).join('')}</ul>`;
      b += gygBox(lang, tn, cc) + omioBox(lang, tn, cc) + esimBox(lang, tn, cc);
      page({ lang, p: tp, title: tt, desc: trim(dd, 158), image: tph[0], noindex: !!gd || (a.length < 4 && !tph.length && !rts.length), inSitemap: a.length >= SM_MIN.city || tph.length > 0 || rts.length > 0, h1: esc(tn), lead: esc(lang === 'de' ? `${a.length} Orte in ${tn}, ${cn}.` : `${a.length} places in ${tn}, ${cn}.`), body: b,
        crumbs: [{ n: t.countries, p: PATHS[lang].hub }, { n: cn, p }, { n: tn }], alt: PATHS[o].t(cc, tw),
        ld: [{ '@context': 'https://schema.org', '@type': 'CollectionPage', name: tt, url: BASE + tp, inLanguage: lang, about: { '@type': 'City', name: tn }, mainEntity: { '@type': 'ItemList', itemListElement: sortP(a).slice(0, 30).map((m, i) => ({ '@type': 'ListItem', position: i + 1, name: F(m, 'city', lang) })) } }] });
    }
  }

  // --- Orte (Hidden Gems, Geschichten, Abenteuer, Bars) ---
  for (const m of P.filter((x) => SL[lang].p[x.id] && SL.de.c[x.cc])) {
    const p = PATHS[lang].p(m.id), U = up(p), cn = cname(lang, m.cc), tn = townOf(m, lang), nm = F(m, 'city', lang), ty = t.t[typeOf(m)];
    const ti = strip(F(m, 'title', lang));
    const d = content.detail?.[detailKey(m)]; const detail = hasDetail(m) ? (lang === 'en' ? d.text_en || d.text : d.text) : '';
    const near = sortP(P.filter((x) => x.id !== m.id && x.cc === m.cc && x.town === m.town && x.kind !== 'x')).slice(0, 8);
    const title = `${nm}${tn && tn !== nm ? ', ' + tn : ''} - ${ty} | HiddenGem.Atlas`;
    const loc = `${cn}${tn ? ', ' + tn : ''}`; const desc = ti.length + loc.length < 150 ? `${ti} (${loc})` : trim(ti, 158);
    let b = `<p class="meta"><span class="badge">${ty}</span> ${flag(m.cc)} <a href="${U}${PATHS[lang].c(m.cc)}">${esc(cn)}</a>${tn && SL[lang].t[m.cc]?.[m.town] ? ` · <a href="${U}${PATHS[lang].t(m.cc, m.town)}">${esc(tn)}</a>` : tn ? ' · ' + esc(tn) : ''}${m.unesco ? ` · ${t.since} ${m.unesco}` : ''}</p>`;
    const ph = photosOf([m.id]); b += gallery(ph, `${nm}${tn ? ', ' + tn : ''}`, U);
    if (detail) b += `<div class="story">${detail.replace(/<p><em>✍️[^<]*<\/em><\/p>/g, '')}</div>`;
    b += `<p><a class="btn" href="${U}index.html#/momente/${encodeURIComponent(m.id)}">${t.mapCta} →</a> <a class="btn alt" href="${gmapsUrl(m)}" rel="noopener" target="_blank">${t.gmaps} ↗</a></p>`;
    if (near.length) b += `<h2>${t.near}</h2><ul class="pl two">${near.map((x) => li(x, lang, U, false)).join('')}</ul>`;
    if (m.gyg || (m.kind === 'gem' && tn)) b += gygBox(lang, tn || nm, m.cc, m.gyg) + esimBox(lang, tn || nm, m.cc);
    b += omioBox(lang, tn, m.cc);
    page({ lang, p, title, desc, h1: esc(nm), lead: esc(ti), body: b, type: 'article', image: ph[0], noindex: !detail && !ph.length,
      crumbs: [{ n: t.countries, p: PATHS[lang].hub }, { n: cn, p: PATHS[lang].c(m.cc) }, { n: nm }], alt: PATHS[other(lang)].p(m.id),
      ld: [{ '@context': 'https://schema.org', '@type': 'TouristAttraction', name: nm, description: ti, url: BASE + p, inLanguage: lang, geo: { '@type': 'GeoCoordinates', latitude: m.lat, longitude: m.lon }, address: { '@type': 'PostalAddress', addressLocality: tn, addressCountry: m.cc }, isAccessibleForFree: m.price === 'free' ? true : undefined }] });
  }

  // --- Routen ---
  for (const r of routes) {
    const p = PATHS[lang].r(r.id), U = up(p), cn = cname(lang, r.cc), tn = townOf(r, lang);
    const title = `${F(r, 'title', lang)} - ${lang === 'de' ? 'Tagesroute' : 'day route'} ${tn} | HiddenGem.Atlas`;
    const st = r.stops;
    const dir = (() => { const s = st.slice(0, 10); const f = (x) => x.lat + ',' + x.lon; return `https://www.google.com/maps/dir/?api=1&origin=${f(s[0])}&destination=${f(s[s.length - 1])}${s.length > 2 ? '&waypoints=' + s.slice(1, -1).map(f).join('%7C') : ''}&travelmode=walking`; })();
    const rows = st.map((s) => `<li><b>${esc(s.t)}</b> ${esc(F(s, 'name', lang))}${s.note ? `<br><span class="ty">${esc(F(s, 'note', lang))}</span>` : ''}${s.km ? ` <small>${s.km} km${s.walk ? ' · ' + t.walk + ' ' + s.walk + ' ' + t.min : ''}</small>` : ''} <a class="mini" href="https://www.google.com/maps/search/?api=1&query=${s.lat},${s.lon}" rel="noopener" target="_blank">Maps</a></li>`).join('');
    const b = `<p class="meta"><span class="badge">${t.routes}</span> ${flag(r.cc)} <a href="${U}${PATHS[lang].c(r.cc)}">${esc(cn)}</a> · ${esc(tn)}${r.best ? ` · ${t.best}: ${esc(F(r, 'best', lang))}` : ''}</p>
<p><a class="btn" href="${esc(dir)}" rel="noopener" target="_blank">${lang === 'de' ? 'Route in Google Maps öffnen' : 'Open route in Google Maps'} ↗</a> <a class="btn alt" href="${U}index.html#/planer">${lang === 'de' ? 'Alle Routen in der App' : 'All routes in the app'}</a></p>
<h2>${t.stops}</h2><ol class="pl uns">${rows}</ol>${gygBox(lang, tn, r.cc)}${omioBox(lang, tn, r.cc)}${esimBox(lang, tn, r.cc)}`;
    page({ lang, p, title, desc: trim(F(r, 'intro', lang), 158), h1: esc(F(r, 'title', lang)), lead: esc(F(r, 'intro', lang)), body: b, type: 'article',
      crumbs: [{ n: t.routes, p: PATHS[lang].routes }, { n: tn }], alt: PATHS[other(lang)].r(r.id),
      ld: [{ '@context': 'https://schema.org', '@type': 'TouristTrip', name: F(r, 'title', lang), description: F(r, 'intro', lang), inLanguage: lang, itinerary: { '@type': 'ItemList', itemListElement: st.map((s, i) => ({ '@type': 'ListItem', position: i + 1, item: { '@type': 'TouristAttraction', name: F(s, 'name', lang), geo: { '@type': 'GeoCoordinates', latitude: s.lat, longitude: s.lon } } })) } }] });
  }

  // --- Verzeichnisse ---
  { const p = PATHS[lang].hub, U = up(p);
    const list = countries.map((cc) => [cc, cname(lang, cc), byCc.get(cc).length]).sort((a, b) => a[1].localeCompare(b[1], lang));
    page({ lang, p, title: lang === 'de' ? 'Alle Länder: Hidden Gems & Must-Sees weltweit | HiddenGem.Atlas' : 'All countries: hidden gems & must-sees worldwide | HiddenGem.Atlas',
      desc: lang === 'de' ? `${list.length} Länder, über 5.000 Orte: Hidden Gems, UNESCO-Welterbe, verrückte Geschichten, Abenteuer und Bars - mit Karte und Routenplaner.` : `${list.length} countries, 5,000+ places: hidden gems, UNESCO sites, wild stories, adventures and bars - with map and route planner.`,
      h1: lang === 'de' ? 'Alle Länder' : 'All countries', lead: lang === 'de' ? 'Wähle ein Land und plane deine eigene Route.' : 'Pick a country and plan your own route.',
      body: `<p><a class="btn" href="${U}index.html#/momente">${t.mapCta} →</a></p><ul class="chips">${list.map(([cc, n, c]) => `<li><a href="${U}${PATHS[lang].c(cc)}">${flag(cc)} ${esc(n)} <b>${c}</b></a></li>`).join('')}</ul>`,
      crumbs: [{ n: t.countries }], alt: PATHS[other(lang)].hub }); }
  { const p = PATHS[lang].unesco, U = up(p);
    const list = countries.filter((cc) => byCc.get(cc).filter((m) => m.unesco).length >= 2).map((cc) => [cc, cname(lang, cc), byCc.get(cc).filter((m) => m.unesco).length]).sort((a, b) => b[2] - a[2]);
    const tot = P.filter((m) => m.unesco).length;
    page({ lang, p, title: lang === 'de' ? 'UNESCO-Welterbe weltweit: alle Stätten nach Land | HiddenGem.Atlas' : 'UNESCO World Heritage worldwide: all sites by country | HiddenGem.Atlas',
      desc: lang === 'de' ? `${nf(tot, lang)} UNESCO-Welterbestätten nach Land sortiert - mit Aufnahmejahr, Karte und Google-Maps-Link.` : `${nf(tot, lang)} UNESCO World Heritage Sites by country - with year of inscription, map and Google Maps link.`,
      h1: lang === 'de' ? 'UNESCO-Welterbe weltweit' : 'UNESCO World Heritage worldwide', lead: lang === 'de' ? `${nf(tot, lang)} Stätten, nach Land sortiert.` : `${nf(tot, lang)} sites, sorted by country.`,
      body: `<ul class="chips">${list.map(([cc, n, c]) => `<li><a href="${U}${PATHS[lang].uc(cc)}">${flag(cc)} ${esc(n)} <b>${c}</b></a></li>`).join('')}</ul><p class="src">${t.src}</p>`,
      crumbs: [{ n: t.unesco }], alt: PATHS[other(lang)].unesco }); }
  { const p = PATHS[lang].routes, U = up(p);
    page({ lang, p, title: lang === 'de' ? 'Tagesrouten: fertig geplante Stadtrouten | HiddenGem.Atlas' : 'Day routes: ready-made city itineraries | HiddenGem.Atlas',
      desc: lang === 'de' ? 'Fertig geplante Tagesrouten mit Uhrzeiten, Gehzeiten und Google-Maps-Link - von einem Berufstätigen, der nur wenig Urlaub hat.' : 'Ready-made day routes with times, walking distances and a Google Maps link - from someone with a full-time job and little holiday.',
      h1: t.routes, lead: lang === 'de' ? 'Jede Route öffnest du mit einem Klick in Google Maps.' : 'Open any route in Google Maps with one click.',
      body: `<ul class="pl">${routes.map((r) => `<li><a href="${U}${PATHS[lang].r(r.id)}">${flag(r.cc)} ${esc(F(r, 'title', lang))}</a> <span class="ty">${esc(townOf(r, lang))}</span></li>`).join('')}</ul>`,
      crumbs: [{ n: t.routes }], alt: PATHS[other(lang)].routes }); }
}

// ---------- Blog (nur Texte ohne Entwurfsmarker) ----------
// Sobald Noel die echten Geschichten in content.json ersetzt (Marker "Entwurf" entfernt), entstehen hier automatisch Artikel-Seiten.
let blogN = 0; const blogIdx = { de: [], en: [] };
for (const b of BLOG) {
  const d = content.detail?.['blog-' + b.id]; if (!d || /Entwurf/.test(d.text || '') || strip(d.text).length < 600) continue;
  const bph = []; for (const src of (d.photos || [])) { const im = /\.mp4$/.test(src) ? src.replace('images/video/', 'images/video/p/').replace(/\.mp4$/, '.webp') : src; if (/\.webp$/.test(im) && !bph.includes(im) && fs.existsSync(path.join(ROOT, im))) bph.push(im); }
  for (const lang of ['de', 'en']) {
    const text = lang === 'en' ? d.text_en || d.text : d.text; const ttl = lang === 'en' ? b.title_en || b.title : b.title;
    const p = `${lang}/blog/${slugify(ttl)}/`; const alt = `${other(lang)}/blog/${slugify(other(lang) === 'en' ? b.title_en || b.title : b.title)}/`;
    page({ lang, p, title: ttl + ' | HiddenGem.Atlas', desc: trim(text, 158), h1: esc(ttl), lead: '', body: gallery(bph, ttl, up(p)) + `<div class="story">${text}</div><p><a class="btn" href="${up(p)}index.html#/blog">Blog →</a></p>`, type: 'article', image: bph[0] || (b.image && fs.existsSync(path.join(ROOT, b.image)) ? b.image : undefined), crumbs: [{ n: 'Blog' }, { n: ttl }], alt,
      ld: [{ '@context': 'https://schema.org', '@type': 'Article', headline: ttl, inLanguage: lang, author: AUTHOR(lang), dateModified: TODAY }] });
    blogIdx[lang].push({ p, ttl, text });
    blogN++;
  }
}
// Blog-Übersicht (Hub) je Sprache: /de/blog/ und /en/blog/
for (const lang of ['de', 'en']) { if (!blogIdx[lang].length) continue; const p = `${lang}/blog/`, U = up(p);
  page({ lang, p, title: lang === 'de' ? 'Reiseblog: ehrliche Geschichten & Tipps | HiddenGem.Atlas' : 'Travel blog: honest stories & tips | HiddenGem.Atlas',
    desc: lang === 'de' ? 'Reisegeschichten und ehrliche Tipps von Noel Sprick: Hidden Gems, Städtetrips, echte Kosten und Routen für Berufstätige mit wenig Urlaub.' : 'Travel stories and honest tips by Noel Sprick: hidden gems, city trips, real costs and routes for people with a full-time job and little holiday.',
    h1: 'Blog', lead: lang === 'de' ? 'Geschichten und Tipps von meinen Reisen.' : 'Stories and tips from my travels.',
    body: `<ul class="pl">${blogIdx[lang].map((e) => `<li><a href="${BASE}${e.p}">${esc(e.ttl)}</a></li>`).join('')}</ul>`,
    crumbs: [{ n: 'Blog' }], alt: `${other(lang)}/blog/` });
}

// ---------- Stadt-Guides (scripts/guides.mjs) ----------
const guideN = renderGuides({ GUIDES, ROOT, BASE, TODAY, OUT, page, up, other, esc, trim, strip, omioBox, gygBox, gygUrl, esimBox, AUTHOR });

// ---------- Über mich (Autorenseite, E-E-A-T) ----------
{ const AB = rj('data/about.json').t || {};
  for (const lang of ['de', 'en']) {
    const a = (k) => esc((AB[k] || {})[lang] || ''), de = lang === 'de', p = ABOUT_P[lang], U = up(p);
    const tl = [['2017', 'tl_17t', 'tl_17s'], ['2020', 'tl_20t', 'tl_20s'], ['2021', 'tl_21t', 'tl_21s'], ['2022', 'ab_japan-der-wendepunkt', 'ab_kyoto-tokyo-nara-das'], ['2023', 'tl_23t', 'tl_23s'], ['2025', 'tl_25t', 'tl_25s'], ['2026', 'tl_26t', 'tl_26s']]
      .filter(([, h]) => AB[h]).map(([y, h, x]) => `<li><b>${y}</b> · <strong>${a(h)}</strong><br>${a(x)}</li>`).join('');
    const body = `<figure class="about-photo"><img src="${U}images/hero/krabi-aussicht-p.webp" alt="${de ? 'Noel Sprick, Gründer von HiddenGem.Atlas, in Krabi' : 'Noel Sprick, founder of HiddenGem.Atlas, in Krabi'}" width="900" height="1600" loading="eager"></figure>
<blockquote>${a('ab2_q')}</blockquote><p>${a('ab2_after')}</p>
<p>${a('ab2_p1')}</p><p>${a('ab2_p2')}</p><p>${a('ab2_p3')}</p>
<h2>${a('ab2_why_t')}</h2><ul><li><strong>${a('ab2_r1t')}</strong> ${a('ab2_r1s')}</li><li><strong>${a('ab2_r2t')}</strong> ${a('ab2_r2s')}</li><li><strong>${a('ab2_r3t')}</strong> ${a('ab2_r3s')}</li></ul>
<h2>${de ? 'Mein Weg' : 'My path'}</h2><ul class="timeline">${tl}</ul>
<h2>${de ? 'So arbeite ich' : 'How I work'}</h2><p>${de ? 'Jeder Guide entsteht aus eigenen Reisen. Was ich nicht selbst gesehen habe, ist als Empfehlung gekennzeichnet. Preise nenne ich mit Stand. Gesponserte Erlebnisse und Affiliate-Links sind als Werbung markiert, meine Meinung bleibt meine.' : 'Every guide comes from my own trips. Anything I have not seen myself is marked as a recommendation. Prices come with a date. Sponsored experiences and affiliate links are labelled as ads, my opinion stays my own.'}</p>
<p><a class="btn" href="${U}${lang}/guide/">${de ? 'Zu meinen Reiseführern' : 'See my travel guides'} →</a></p>
<p>${SOCIAL.map((u) => `<a href="${u}" rel="me noopener">${u.includes('instagram') ? 'Instagram' : u.includes('tiktok') ? 'TikTok' : 'YouTube'}</a>`).join(' · ')}</p>`;
    page({ lang, p, title: de ? 'Über mich: Noel Sprick, 9-to-5-Traveller' : 'About me: Noel Sprick, 9-to-5 traveller',
      desc: de ? 'Wer hinter HiddenGem.Atlas steckt: Noel, 29, aus dem Ruhrgebiet. Vollzeitjob, 20+ Länder, Hidden Gems und ehrliche Kosten.' : 'Who is behind HiddenGem.Atlas: Noel, 29, from Germany\'s Ruhr area. Full-time job, 20+ countries, hidden gems and honest costs.',
      h1: a('ab2_h2'), lead: a('ab2_pitch'), body, crumbs: [{ n: de ? 'Über mich' : 'About me' }], alt: ABOUT_P[other(lang)], type: 'profile', image: 'images/hero/krabi-aussicht-p.webp',
      ld: [{ '@context': 'https://schema.org', '@type': 'ProfilePage', inLanguage: lang, mainEntity: AUTHOR(lang) }] });
  }
}

// ---------- Schreiben ----------
for (const d of ['de', 'en']) fs.rmSync(path.join(ROOT, d), { recursive: true, force: true });
for (const o of OUT) { const f = path.join(ROOT, o.path); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, o.html); }

// lastmod nur, wenn echt bekannt (Guides: Feld "updated") – sonst weglassen, damit Google dem Datum vertraut.
const urlTag = (s) => `<url><loc>${BASE}${s.p}</loc>${s.lastmod ? `<lastmod>${s.lastmod}</lastmod>` : ''}${s.alt ? Object.entries(s.alt).map(([l, ap]) => `<xhtml:link rel="alternate" hreflang="${l}" href="${BASE}${ap}"/>`).join('') : ''}</url>`;
const smWrap = (list, home) => `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n${home ? `<url><loc>${BASE}</loc><lastmod>${TODAY}</lastmod></url>\n` : ''}${list.map(urlTag).join('\n')}\n</urlset>\n`;
sitemap.push({ p: 'quiz/' });
sitemap.push({ p: 'safe/' });
fs.writeFileSync(path.join(ROOT, 'sitemap.xml'), smWrap(sitemap, true));
// Eigene Sitemap nur mit Guides + Blog (die wichtigsten Seiten) – in der Search Console zuerst einreichen.
fs.writeFileSync(path.join(ROOT, 'sitemap-guides.xml'), smWrap(sitemap.filter((x) => /\/(guide|blog)\//.test(x.p)), true));
// Textversion (eine URL pro Zeile) – Ausweichlösung, falls die Search Console XML-Sitemaps auf GitHub Pages nicht abruft.
fs.writeFileSync(path.join(ROOT, 'sitemap.txt'), [BASE, BASE + 'quiz/', BASE + 'safe/'].concat(sitemap.filter((x) => /\/(guide|blog)\//.test(x.p)).map((x) => BASE + x.p)).join('\n') + '\n');
fs.writeFileSync(path.join(ROOT, 'robots.txt'), `User-agent: *\nAllow: /\nDisallow: /*.kml$\nDisallow: /*.csv$\n\nSitemap: ${BASE}sitemap.xml\nSitemap: ${BASE}sitemap-guides.xml\nSitemap: ${BASE}sitemap.txt\n`);

fs.writeFileSync(path.join(ROOT, 'seo.css'), `@font-face{font-family:'DM Sans';font-weight:100 1000;font-display:swap;src:url(fonts/dm-sans-latin-wght-normal.woff2) format('woff2')}
@font-face{font-family:'Cormorant Garamond';font-weight:400;font-display:swap;src:url(fonts/cormorant-garamond-latin-400-normal.woff2) format('woff2')}
:root{--bg:#fdf8f0;--bg2:#f7f0e4;--text:#1a1208;--text2:#5c4a2a;--gold:#c97a2a;--line:rgba(90,60,20,.16);--dark:#1a0e04}
@media(prefers-color-scheme:dark){:root{--bg:#16110a;--bg2:#211910;--text:#f3ead9;--text2:#c9b793;--gold:#e8923a;--line:rgba(255,230,190,.16)}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:16px/1.65 'DM Sans',system-ui,sans-serif}
a{color:var(--gold)}.top{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;padding:14px 16px;background:var(--dark)}
.logo{font:400 24px 'Cormorant Garamond',Georgia,serif;color:#fdf8f0;text-decoration:none}.logo em{color:#e8923a}
.top nav{display:flex;gap:14px;flex-wrap:wrap;font-size:14px}.top nav a{color:#f3ead9;text-decoration:none}.top nav a:hover{color:#e8923a}.lang{border:1px solid #e8923a;border-radius:20px;padding:0 10px}
main{max-width:860px;margin:0 auto;padding:24px 16px 48px}h1{font:400 clamp(30px,6vw,46px)/1.15 'Cormorant Garamond',Georgia,serif;margin:.3em 0 .3em}
h2{font:400 26px 'Cormorant Garamond',Georgia,serif;margin:1.6em 0 .5em}.lead{font-size:18px;color:var(--text2);margin:0 0 1.2em}
.crumb{font-size:13px;color:var(--text2)}.crumb i{opacity:.5;font-style:normal}.crumb a{color:var(--text2)}
.btn{display:inline-block;background:var(--gold);color:#16140f;font-weight:600;padding:10px 18px;border-radius:24px;text-decoration:none;margin:0 6px 8px 0}.btn.alt{background:none;border:1px solid var(--gold);color:var(--gold)}
.pl{padding-left:20px;margin:0}.pl li{padding:5px 0;border-bottom:1px solid var(--line)}.pl.two{columns:2;column-gap:28px}.pl.two li{break-inside:avoid}.uns{padding-left:28px}
.ty{color:var(--text2);font-size:13px}.mini{font-size:12px;margin-left:6px}.meta{color:var(--text2);font-size:14px}.badge{background:var(--bg2);border:1px solid var(--line);border-radius:12px;padding:1px 9px;font-size:12px;color:var(--gold)}
.chips{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:8px}.chips a{display:inline-block;border:1px solid var(--line);background:var(--bg2);border-radius:20px;padding:5px 13px;text-decoration:none;color:var(--text)}.chips b{color:var(--gold);font-weight:600;margin-left:4px}
.gyg{margin:2em 0;padding:18px;border:1px solid var(--gold);border-radius:12px;background:var(--bg2)}.gyg h2{margin:.1em 0 .3em}.gyg .ad{font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--text2)}.gyg small{display:block;color:var(--text2);margin-top:6px}
.gal{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:8px;margin:1.2em 0}.gal img{width:100%;height:auto;aspect-ratio:3/4;object-fit:cover;border-radius:10px;display:block}.story{font-size:17px}.src{font-size:12px;color:var(--text2);margin-top:2em}
footer{border-top:1px solid var(--line);padding:24px 16px;text-align:center;font-size:13px;color:var(--text2)}footer a{color:var(--text2)}
.guide .hero{margin:1em 0}.guide .hero img{width:100%;height:auto;max-height:460px;object-fit:cover;border-radius:14px;display:block}.byline{color:var(--text2);font-size:14px;margin:.2em 0 1em}
.toc{border:1px solid var(--line);background:var(--bg2);border-radius:12px;padding:12px 16px;margin:1em 0 1.6em}.toc summary{cursor:pointer;font-weight:600}.toc ol{margin:.6em 0 0;padding-left:22px}.toc li{padding:2px 0}.toc a{text-decoration:none;color:var(--text)}.toc a:hover{color:var(--gold)}
.gtext p,.gtext li{font-size:17px}.disc{font-size:13px;color:var(--text2);border-left:3px solid var(--gold);padding:4px 12px;margin:1.2em 0}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px;margin:1em 0}.facts div{background:var(--bg2);border:1px solid var(--line);border-radius:10px;padding:10px 12px;font-size:15px}.facts b{display:block;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--gold);margin-bottom:2px}
.spot{border-left:3px solid var(--line);padding:2px 0 2px 14px;margin:1.4em 0}.spot.gem{border-left-color:var(--gold)}.spot h3{font:600 19px/1.3 'DM Sans',system-ui,sans-serif;margin:.2em 0}
.gembadge{background:var(--gold);color:#16140f;border-radius:12px;padding:1px 9px;font-size:12px;font-weight:600;margin-left:8px;vertical-align:middle;white-space:nowrap}
.usp{display:flex;flex-wrap:wrap;gap:8px;margin:.6em 0 1em}.usp .chip{display:inline-block;background:var(--bg2);border:1px solid var(--line);border-radius:20px;padding:6px 12px;font-size:14px;color:var(--text);text-decoration:none}.usp a.chip:hover{border-color:var(--gold)}.usp .chip a{color:var(--gold)}
.freebadge{background:#2e7d4f;color:#fff;border-radius:12px;padding:1px 9px;font-size:12px;font-weight:600;margin-left:8px;vertical-align:middle;white-space:nowrap}
.deal,.freebox,.mapsbox{background:var(--bg2);border:1px solid var(--line);border-radius:14px;padding:14px 18px;margin:1.4em 0}.deal{border-color:var(--gold)}.deal h2,.freebox h2,.mapsbox h2{margin-top:.2em}.deal .ad{float:right;font-size:11px;color:var(--text2)}.freebox ul{columns:2;column-gap:24px;padding-left:18px}.freebox li{break-inside:avoid;margin:.2em 0}.mapsbox h3{font-size:16px;margin:.9em 0 .2em}button.btn{border:0;cursor:pointer;font:inherit;font-weight:600}
@media(max-width:600px){.freebox ul{columns:1}}
.trapbox{background:#fff4f0;border:2px solid #c0522a;border-radius:20px;padding:14px 18px;margin:1.4em 0}.trapbox h2{margin-top:.2em;color:#c0522a}.trap1 h3{font-size:17px;margin:.6em 0 .3em}.trap1 p{margin:.3em 0}.trap1 b{color:#c0522a}.trap1 .do b{color:#2d7a4f}@media(prefers-color-scheme:dark){.trapbox{background:rgba(192,82,42,.12)}}
.gmapbox{margin:1.4em 0}.gmap{height:440px;border-radius:14px;border:1px solid var(--line);background:var(--bg2);display:flex;align-items:center;justify-content:center;color:var(--text2);overflow:hidden;z-index:0}.gmap.leaflet-container{display:block}.gmapbtns{margin:.8em 0 .2em}
.gpin{background:none;border:0}.pin{display:flex;align-items:center;justify-content:center;width:28px;height:28px;border-radius:50%;font:700 13px/1 system-ui,sans-serif;color:#1a1208;background:#ffd84c;border:2px solid #fff;box-shadow:0 2px 6px rgba(0,0,0,.35);position:relative}.pin.pg{background:#9b56d0;color:#fff}.pin i{position:absolute;right:-9px;top:-9px;font-style:normal;font-size:12px}
.leaflet-popup-content{margin:10px 12px;font:14px/1.4 system-ui,sans-serif}.leaflet-popup-content img{display:block;width:100%;height:110px;object-fit:cover;border-radius:8px;margin-bottom:6px}.leaflet-popup-content a{color:#c97a2a;font-weight:600}
@media(max-width:600px){.gmap{height:360px}}
@media print{header,footer,nav,.usp,.toc,.deal,.gyg,.omio,.btn,.noprint,.gcards,video,.about,.crumbs{display:none!important}body{background:#fff;color:#000}.gmap{height:520px;break-inside:avoid}.spot{break-inside:avoid}a{color:#000;text-decoration:none}.guide img{max-height:220px;object-fit:cover}}
.spot .tip{background:var(--bg2);border-radius:8px;padding:7px 11px;font-size:15px}.spot .meta{margin:.3em 0}.spot .gm{font-size:14px;margin:.4em 0}.spot .gtext p{margin:.4em 0}
.media{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:8px;margin:1em 0}.media img,.media video{width:100%;border-radius:10px;display:block;aspect-ratio:3/4;object-fit:cover;background:var(--bg2)}
.sbox{background:var(--bg2);border:1px solid var(--line);border-radius:14px;padding:4px 18px 12px;margin:1.6em 0}
.itin h3{margin:1.2em 0 .3em;font:600 18px 'DM Sans',system-ui,sans-serif}.itin ol{padding-left:22px}.itin li{padding:3px 0}
.faq{border-bottom:1px solid var(--line);padding:8px 0}.faq summary{cursor:pointer;font-weight:600}
.gcards{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:14px}.gcards a{display:block;text-decoration:none;color:var(--text);border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--bg2)}.about-photo{margin:1.2rem 0}.about-photo img{width:100%;max-width:340px;height:auto;aspect-ratio:9/16;object-fit:cover;border-radius:14px;display:block}blockquote{margin:1.2rem 0;padding:.8rem 1.1rem;border-left:4px solid #c4572e;background:rgba(196,87,46,.07);font-style:italic}.timeline{list-style:none;padding:0}.timeline li{margin:.7rem 0;padding-left:.9rem;border-left:2px solid #c4572e}.gcards img{width:100%;height:130px;object-fit:cover;object-position:50% 30%;display:block}.gcards .ph{height:130px;display:flex;align-items:center;justify-content:center;font-size:44px;background:var(--dark)}.gcards span{display:block;padding:10px 12px;font-weight:600}
.about{border-top:1px solid var(--line);margin-top:2em;padding-top:1em}
@media(max-width:620px){.pl.two{columns:1}}
.ask{margin:2rem 0;padding:1.1rem 1.2rem;border:1px solid var(--gold);border-radius:12px;background:var(--bg2)}.ask h2{margin-top:0}
.gcta{margin:0 0 1.4rem;padding:1rem 1.2rem;border:2px solid var(--gold);border-radius:12px;background:var(--bg2)}.gcta p{margin:0 0 .6rem}
.esim p{margin:0;font-size:14px}
.stk{display:none}
@media (max-width:760px){.stk{display:flex;position:fixed;left:8px;right:8px;bottom:8px;z-index:50;align-items:center;gap:8px;padding:8px 10px;border-radius:12px;background:#16140f;color:#f3ead7;box-shadow:0 6px 24px rgba(0,0,0,.35);font-size:13px}.stk a{flex:1;color:#f3c64a;font-weight:600;text-decoration:none}.stk .ad{font-size:9px;opacity:.6;margin:0;text-transform:uppercase}.stk button{border:0;border-radius:8px;padding:6px 8px;background:#f3c64a;color:#16140f;font-weight:700;font-size:11px}body{padding-bottom:64px}}
@media print{.stk,.ask{display:none!important}}
/* App-Look (21.12.2026): Karten, Pillen, DM-Sans-Ueberschriften, heller Kopf, Tab-Leiste am Handy */
:root{--card:#fff;--accent:#1f6f5f;--shadow:0 2px 10px rgba(26,18,8,.07)}
@media(prefers-color-scheme:dark){:root{--card:#211910;--accent:#5fb8a2;--shadow:0 2px 10px rgba(0,0,0,.45)}}
.top{background:var(--bg);border-bottom:1px solid var(--line)}.logo{color:var(--text)}.top nav a{color:var(--text)}.top nav a:hover{color:var(--gold)}
h1,h2{font-family:'DM Sans',system-ui,sans-serif;font-weight:700;letter-spacing:-.02em}h1{font-size:clamp(28px,6vw,40px);line-height:1.15}h2{font-size:22px;line-height:1.25}
.spot,.spot.gem{background:var(--card);border:0;border-radius:20px;padding:14px 18px;box-shadow:var(--shadow)}
.facts div,.toc,.sbox,.freebox,.mapsbox,.gcards a{background:var(--card);border:0;border-radius:20px;box-shadow:var(--shadow)}
.deal,.gyg,.ask,.gcta{background:var(--card);border-radius:20px}
.chips a,.usp .chip,.badge{background:var(--card);border-radius:999px}.btn{border-radius:999px}
.spot .tip{border-radius:14px}.guide .hero img,.gal img,.media img,.media video,.gmap{border-radius:20px}
.disc{border-left:0;background:var(--bg2);border-radius:14px;padding:10px 14px}
.tabbar{display:none}
@media(max-width:760px){.top nav a:not(.lang){display:none}.top nav{gap:8px}
.tabbar{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));position:fixed;left:0;right:0;bottom:0;z-index:60;background:var(--card);border-top:1px solid var(--line);padding:6px 0 calc(6px + env(safe-area-inset-bottom));box-shadow:0 -4px 20px rgba(26,18,8,.06)}
.tabbar a{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;min-height:48px;font-size:11.5px;font-weight:500;color:var(--text2);text-decoration:none}
.tabbar a[aria-current]{color:var(--accent);font-weight:700}.tabbar svg{width:22px;height:22px}
body{padding-bottom:calc(76px + env(safe-area-inset-bottom))}.stk{bottom:calc(70px + env(safe-area-inset-bottom))}body:has(.stk){padding-bottom:calc(140px + env(safe-area-inset-bottom))}}
@media print{.tabbar{display:none!important}}
`);
console.log(`Dünne Seiten (noindex, nicht in Sitemap): ${THIN.n} · schwache Seiten (index, nicht in Sitemap): ${THIN.sm} · davon automatisch dünn (0 Impressionen): ${THIN.auto}`);
if (process.env.GM) console.log(GUIDE_MATCH.join(" | "));
console.log(`Stadtseiten mit Guide (noindex + Link zum Guide): ${GUIDE_MATCH.length} – ohne Treffer: ${GUIDES.filter((g) => !GUIDE_HIT.has(g.slug)).map((g) => g.slug).join(', ') || 'keine'}`);
console.log(`Seiten: ${OUT.length} (Länder ${countries.length}×2, Blog ${blogN}, Guides ${guideN}) · Sitemap-URLs: ${sitemap.length + 1} · Basis ${BASE}`);

// Fragenbank für das Reise-Quiz (quiz/index.html) neu bauen
await import('./build-quiz.mjs');
