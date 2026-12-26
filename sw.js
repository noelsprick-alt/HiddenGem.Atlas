/* HiddenGem.Atlas App (PWA). Online immer frisch, offline aus dem Speicher. */
const V = 'hg-v1', IMG = 'hg-img-v1', MAX_IMG = 150;
const CORE = ['/', '/manifest.webmanifest', '/images/app/icon-192.png'];
self.addEventListener('install', e => e.waitUntil(caches.open(V).then(c => c.addAll(CORE)).then(() => self.skipWaiting())));
self.addEventListener('activate', e => e.waitUntil(
  caches.keys().then(k => Promise.all(k.filter(n => n.startsWith('hg-') && n !== V && n !== IMG).map(n => caches.delete(n))))
    .then(() => self.clients.claim())));
async function trim(c) { const k = await c.keys(); for (let i = 0; i < k.length - MAX_IMG; i++) await c.delete(k[i]); }
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin || r.headers.has('range')) return;
  if (/\.(webp|jpe?g|png|svg|woff2?)$/i.test(u.pathname)) {
    e.respondWith(caches.open(IMG).then(async c => {
      const hit = await c.match(r);
      const net = fetch(r).then(res => { if (res.ok) c.put(r, res.clone()).then(() => trim(c)); return res; });
      if (hit) { net.catch(() => {}); return hit; }
      return net;
    }));
    return;
  }
  e.respondWith(fetch(r).then(res => {
    if (res.ok) { const copy = res.clone(); caches.open(V).then(c => c.put(r.mode === 'navigate' ? u.pathname : r, copy)); }
    return res;
  }).catch(async () => (await caches.match(r, {ignoreSearch: true})) || (r.mode === 'navigate' ? await caches.match('/') : null) || Response.error()));
});
