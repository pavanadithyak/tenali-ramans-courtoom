// Tenali Court service worker: app-shell precache (no audio), network-first for JSON + pages, cache-first for static assets.
const CACHE = "tenali-court-v2";
const SHELL = ["./", "./index.html", "./trials.html", "./manifest.json", "./icon-192.png", "./icon-512.png"];

self.addEventListener("install", e => {
  e.waitUntil(
    caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET" || req.headers.has("range")) return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  // Audio is never cached or precached, so first load stays fast.
  if (url.pathname.includes("/audio/") || /\.(wav|mp3|ogg|m4a)$/i.test(url.pathname)) return;

  const isJSON = /\.json$/i.test(url.pathname);
  const isDoc = req.mode === "navigate" || req.destination === "document";

  // Network-first for JSON data and HTML pages; fall back to cache when offline.
  if (isJSON || isDoc) {
    e.respondWith(
      fetch(req).then(r => {
        if (r && r.status === 200) {
          const copy = r.clone();
          caches.open(CACHE).then(c => c.put(req, copy));
        }
        return r;
      }).catch(() =>
        caches.match(req, { ignoreSearch: true }).then(hit =>
          hit || (isDoc ? caches.match("./index.html") : undefined)
        )
      )
    );
    return;
  }

  // Cache-first for static assets.
  e.respondWith(
    caches.match(req, { ignoreSearch: true }).then(hit => {
      if (hit) return hit;
      return fetch(req).then(r => {
        if (r && r.status === 200 && r.type === "basic") {
          const copy = r.clone();
          caches.open(CACHE).then(c => c.put(req, copy));
        }
        return r;
      });
    })
  );
});
