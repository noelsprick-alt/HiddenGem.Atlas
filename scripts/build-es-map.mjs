// Baut data/es-map.json aus: Englisch → Spanisch für Trends, Events, Routen, Quiz und Orte.
// Pro Lauf höchstens MAX neue Texte (kostenloser Übersetzungsdienst), der Rest folgt in den nächsten Nächten.
import {readFileSync, writeFileSync, existsSync} from 'node:fs';
import vm from 'node:vm';
import {tr as trReal} from './translate-lib.mjs';

const MAX = +(process.env.MAX || 900), F = 'data/es-map.json', dry = process.env.DRY === '1';
const tr = dry ? async s => '[es] ' + s : trReal;
const cur = existsSync(F) ? JSON.parse(readFileSync(F, 'utf8')) : {m: {}};
const map = cur.m || {};
const load = f => { try{ return JSON.parse(readFileSync('data/' + f, 'utf8')); }catch(e){ return null; } };
const want = [], seen = new Set();
const add = s => { s = s == null ? '' : String(s); if (!s.trim() || seen.has(s) || !/[A-Za-z]{2}/.test(s)) return; seen.add(s); want.push(s); };
const fields = (o, fs) => fs.forEach(f => { if (o && !o[f + '_es']) add(o[f + '_en'] || (f === 'title' ? '' : '')); });

// Reihenfolge = Wichtigkeit
((load('trends.json') || {}).items || []).forEach(x => fields(x, ['cat', 'title', 'desc']));
((load('events.json') || {}).items || []).forEach(x => fields(x, ['title', 'desc', 'rule', 'place']));
const rt = load('routes.json'); (Array.isArray(rt) ? rt : (rt && rt.items) || []).forEach(r => { fields(r, ['title', 'intro', 'best']); (r.stops || []).forEach(s => fields(s, ['name', 'note'])); });
// Orte aus index.html (Liste MOMENTS)
try{
  const h = readFileSync('index.html', 'utf8'), a = h.indexOf('const MOMENTS = ['), b = h.indexOf('\n];', a);
  vm.runInNewContext(h.slice(a, b + 3).replace('const MOMENTS', 'MOMENTS'), Object.assign(globalThis.ctx = {MOMENTS: []}));
  ctx.MOMENTS.forEach(x => fields(x, ['title', 'city']));
}catch(e){ console.error('MOMENTS nicht lesbar: ' + e.message); }
// Quiz auf der Startseite
try{
  const c = {}; vm.runInNewContext(readFileSync('data/quiz-pool.js', 'utf8'), c);
  const en = [].concat(c.QS_POOL_EN || [], Object.values(c.QS_POOL_EN_BY_IDX || {}), c.QS_EN || []);
  en.forEach(q => { if (!q) return; add(q.q); add(q.fact); (q.opts || []).forEach(o => { add(o.t); add(o.h); }); });
}catch(e){ console.error('Quiz nicht lesbar: ' + e.message); }
for (const f of ['moments-extra.json', 'moments-world.json', 'moments-unesco.json']){ const d = load(f); (Array.isArray(d) ? d : (d && d.items) || []).forEach(x => fields(x, ['title'])); }

const open = want.filter(s => map[s] == null);
let done = 0, failRow = 0;
for (const s of open.slice(0, MAX)){
  try{ map[s] = await tr(s, 'en', 'es'); done++; failRow = 0; }
  catch(e){ if (++failRow >= 12){ console.error('Dienst antwortet nicht, Abbruch bis zum nächsten Lauf'); break; } }
}
// Veraltetes aufräumen (z. B. alte Trends)
const keep = {}; for (const k of Object.keys(map)) if (seen.has(k)) keep[k] = map[k];
if (!dry) writeFileSync(F, JSON.stringify({note: 'Englisch → Spanisch. Wird nachts von scripts/build-es-map.mjs ergänzt; Einträge von Hand bleiben erhalten.', m: keep}, null, 0));
console.log(`${want.length} Texte · ${done} neu übersetzt · ${open.length - done} offen`);
