/* Service worker : ce qui rend le site installable comme une app, et lisible sans connexion.
   - Pages : toujours la version en ligne d'abord ; sans connexion, la dernière version enregistrée.
   - Fichiers du site (styles, scripts, polices, photos) : servis tout de suite depuis l'appareil,
     puis mis à jour en arrière-plan. Les fichiers versionnés (?v=...) changent d'adresse à chaque mise à jour.
   - Rien d'autre n'est touché : l'inscription (Google), l'anti-robot (Cloudflare) et les autres sites
     passent directement par le réseau, jamais par ce fichier.
   Changer VERSION seulement si ce fichier change de fonctionnement (les anciennes copies sont alors effacées). */
const VERSION = 'hbc-v1';
const PAGES = VERSION + '-pages', FILES = VERSION + '-files';
const MAX_FILES = 220; // photos comprises : au-delà, les plus anciennes sont retirées de l'appareil
const DEV = ['localhost', '127.0.0.1', '[::1]'].includes(self.location.hostname);

// Dès l'installation, pour un premier usage hors ligne : l'accueil et ses fichiers, les pages des événements
// avec leurs styles, script, polices et grande photo (les autres photos s'ajoutent quand on les regarde).
const HTML_LINK = /(?:src|href)="([^"#:]+)"/g, CSS_URL = /url\(["']?([^"')#:]+)["']?\)/g;
const EVENT_ASSET = /\.(?:css|js|woff2|webp|png)(?:\?|$)|\/00\.jpg$/;
self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const pages = await caches.open(PAGES), files = await caches.open(FILES), seen = new Set();
    const get = async u => {
      if (seen.has(u)) return null; seen.add(u);
      try { const r = await fetch(u, { cache: 'no-cache' }); return r.ok ? r : null; } catch (e) { return null; }
    };
    const links = (text, base, re) => [...text.matchAll(re)].map(m => new URL(m[1], base).href).filter(u => u.startsWith(self.location.origin + '/'));
    const home = new URL('./', self.registration.scope).href;
    const r = await get(home); if (!r) return;
    const found = links(await r.clone().text(), home, HTML_LINK); await pages.put(home, r);
    const assets = found.filter(u => !u.endsWith('/'));
    await Promise.all(found.filter(u => u.endsWith('/')).map(async u => {
      const p = await get(u); if (!p) return;
      assets.push(...links(await p.clone().text(), u, HTML_LINK).filter(a => EVENT_ASSET.test(a)));
      await pages.put(u, p);
    }));
    await Promise.all([...new Set(assets)].map(async u => {
      const a = await get(u); if (!a) return;
      if (/\.css(?:\?|$)/.test(u)) for (const f of links(await a.clone().text(), u, CSS_URL)) { const fr = await get(f); if (fr) await files.put(f, fr); }
      await files.put(u, a);
    }));
  })().catch(() => {}));
  self.skipWaiting();
});

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    for (const k of await caches.keys()) if (!k.startsWith(VERSION + '-')) await caches.delete(k);
    await self.clients.claim();
  })());
});

async function trim(cache) {
  const keys = await cache.keys();
  for (let i = 0; i < keys.length - MAX_FILES; i++) await cache.delete(keys[i]);
}

self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return; // autres sites : jamais interceptés

  if (req.mode === 'navigate') {
    event.respondWith((async () => {
      const pages = await caches.open(PAGES);
      try {
        const r = await fetch(req);
        if (r.ok) pages.put(url.pathname, r.clone());
        return r;
      } catch (e) {
        return (await pages.match(url.pathname)) || (await pages.match('./')) || Response.error();
      }
    })());
    return;
  }

  event.respondWith((async () => {
    const files = await caches.open(FILES);
    if (DEV) { // sur votre ordinateur (tools/serve-local.py) : toujours le fichier modifié, la copie seulement hors ligne
      try { const r = await fetch(req); if (r.ok) files.put(req, r.clone()); return r; } catch (e) { return (await files.match(req)) || Response.error(); }
    }
    const hit = await files.match(req);
    const fresh = fetch(req).then(r => {
      if (r.ok && r.type === 'basic') { files.put(req, r.clone()).then(() => trim(files)); }
      return r;
    });
    if (hit) { event.waitUntil(fresh.catch(() => {})); return hit; }
    return fresh;
  })());
});
