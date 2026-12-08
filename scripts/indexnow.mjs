#!/usr/bin/env node
// Meldet neue/geänderte Seiten per IndexNow an Bing (und Yandex, Seznam, Naver, Yep).
// Aufruf:  node scripts/indexnow.mjs <datei-mit-geänderten-pfaden>   oder   node scripts/indexnow.mjs --all
import fs from 'node:fs';
const KEY = '8e136fe562c89d2843734e4003803ae0';
const BASE = 'https://hiddengematlas.com/';
const HOST = 'hiddengematlas.com';
let urls = [];
if (process.argv[2] === '--all') {
  urls = [...fs.readFileSync('sitemap.xml', 'utf8').matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1]);
} else if (process.argv[2] && fs.existsSync(process.argv[2])) {
  urls = fs.readFileSync(process.argv[2], 'utf8').split('\n').map((s) => s.trim()).filter(Boolean)
    .map((p) => (p === 'index.html' ? BASE : /index\.html$/.test(p) ? BASE + p.replace(/index\.html$/, '') : null)).filter(Boolean);
}
urls = [...new Set(urls)].slice(0, 10000);
if (!urls.length) { console.log('IndexNow: nichts zu melden'); process.exit(0); }
const body = JSON.stringify({ host: HOST, key: KEY, keyLocation: BASE + KEY + '.txt', urlList: urls });
for (const ep of ['https://api.indexnow.org/indexnow', 'https://www.bing.com/indexnow']) {
  const res = await fetch(ep, { method: 'POST', headers: { 'Content-Type': 'application/json; charset=utf-8' }, body });
  const txt = (await res.text()).slice(0, 300).replace(/\s+/g, ' ');
  console.log('IndexNow', ep, ':', urls.length, 'URLs ->', res.status, res.statusText, txt);
  if (res.ok) break;
}
