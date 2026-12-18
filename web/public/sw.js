const TILE_CACHE = 'new-assiut-map-tiles-v5';
const GEO_CACHE = 'new-assiut-geo-v4';
const DATA_CACHE = 'new-assiut-data-v3';
const MAX_TILE_ENTRIES = 3500;

function getBasePath() {
  try {
    const scopePath = new URL(self.registration.scope).pathname;
    return scopePath.endsWith('/') ? scopePath : `${scopePath}/`;
  } catch {
    return '/';
  }
}

self.addEventListener('install', (event) => {
  const base = getBasePath();
  event.waitUntil(
    caches.open(DATA_CACHE).then((cache) =>
      cache
        .addAll([
          `${base}data/design_v27-final.json`,
          `${base}data/results.json`,
          `${base}data/timeseries.json`,
          `${base}geo/basemap.bounds.json`,
          `${base}geo/basemap_2026.bounds.json`,
        ])
        .catch(() => {}),
    ),
  );
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  const keep = new Set([TILE_CACHE, GEO_CACHE, DATA_CACHE]);
  event.waitUntil(
    caches
      .keys()
      .then((keys) => Promise.all(keys.filter((k) => !keep.has(k)).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()),
  );
});

async function trimCache(cacheName, maxEntries) {
  const cache = await caches.open(cacheName);
  const keys = await cache.keys();
  if (keys.length > maxEntries) {
    const excess = keys.length - maxEntries;
    for (let i = 0; i < excess; i++) {
      await cache.delete(keys[i]);
    }
  }
}

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;

  let url;
  try {
    url = new URL(req.url);
  } catch {
    return;
  }

  const base = getBasePath();
  const isEsri = url.hostname.includes('arcgisonline.com');
  const isSameOrigin = url.origin === self.location.origin;
  const isLocalTile = isSameOrigin && url.pathname.startsWith(`${base}tiles/`);
  const isGeoAsset = isSameOrigin && url.pathname.startsWith(`${base}geo/`);
  const isStaticAsset = isSameOrigin && url.pathname.startsWith(`${base}assets/`);
  const isDataFile =
    isSameOrigin &&
    url.pathname.startsWith(`${base}data/`) &&
    url.pathname !== `${base}data/mtimes.json`;

  if (!isEsri && !isLocalTile && !isGeoAsset && !isStaticAsset && !isDataFile) return;

  // Network-first for /data/* JSONs so new static deploys never show stale numbers, with cache fallback offline
  if (isDataFile) {
    event.respondWith(
      caches.open(DATA_CACHE).then(async (cache) => {
        try {
          const fresh = await fetch(req, { cache: 'no-cache' });
          if (fresh && fresh.ok) {
            cache.put(req, fresh.clone());
            return fresh;
          }
        } catch {
          // Offline fallback below
        }
        const cached = await cache.match(req, { ignoreVary: true });
        return cached || fetch(req);
      }),
    );
    return;
  }

  const targetCache = isEsri || isLocalTile ? TILE_CACHE : GEO_CACHE;

  event.respondWith(
    caches.open(targetCache).then(async (cache) => {
      const cached = await cache.match(req, { ignoreVary: true });
      if (cached) return cached;

      const networkRes = await fetch(req);
      // Esri serves a ~2.5 KB grey placeholder JPEG past native imagery zoom; skip so overzoom stays crisp
      if (isEsri && networkRes && networkRes.ok) {
        const clHeader = networkRes.headers.get('content-length');
        const size = clHeader ? Number(clHeader) : 99999;
        if (size > 0 && size < 3500) {
          return new Response(null, { status: 404, statusText: 'Placeholder tile skipped' });
        }
      }

      if (networkRes && (networkRes.ok || networkRes.type === 'opaque')) {
        cache.put(req, networkRes.clone()).then(() => {
          if (isEsri || isLocalTile) trimCache(TILE_CACHE, MAX_TILE_ENTRIES);
        });
      }
      return networkRes;
    }),
  );
});
