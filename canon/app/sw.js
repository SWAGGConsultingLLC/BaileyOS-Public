/* 81 Canon app service worker. Scope is this folder only. */
const CACHE = "canon81-app-v2";
const PRECACHE = [
  "./",
  "./index.html",
  "./css/app.css",
  "./data/books.json",
  "./data/manifest.json",
  "./data/texts/1.json",
  "./data/texts/10.json",
  "./data/texts/11.json",
  "./data/texts/12.json",
  "./data/texts/14.json",
  "./data/texts/15.json",
  "./data/texts/16.json",
  "./data/texts/17.json",
  "./data/texts/18.json",
  "./data/texts/19.json",
  "./data/texts/2.json",
  "./data/texts/22.json",
  "./data/texts/23.json",
  "./data/texts/24.json",
  "./data/texts/26.json",
  "./data/texts/27.json",
  "./data/texts/28.json",
  "./data/texts/29.json",
  "./data/texts/3.json",
  "./data/texts/30.json",
  "./data/texts/31.json",
  "./data/texts/32.json",
  "./data/texts/33.json",
  "./data/texts/34.json",
  "./data/texts/35.json",
  "./data/texts/36.json",
  "./data/texts/37.json",
  "./data/texts/38.json",
  "./data/texts/39.json",
  "./data/texts/4.json",
  "./data/texts/40.json",
  "./data/texts/41.json",
  "./data/texts/42.json",
  "./data/texts/43.json",
  "./data/texts/44.json",
  "./data/texts/45.json",
  "./data/texts/47.json",
  "./data/texts/48.json",
  "./data/texts/49.json",
  "./data/texts/5.json",
  "./data/texts/50.json",
  "./data/texts/51.json",
  "./data/texts/52.json",
  "./data/texts/53.json",
  "./data/texts/54.json",
  "./data/texts/55.json",
  "./data/texts/56.json",
  "./data/texts/57.json",
  "./data/texts/58.json",
  "./data/texts/59.json",
  "./data/texts/6.json",
  "./data/texts/60.json",
  "./data/texts/61.json",
  "./data/texts/62.json",
  "./data/texts/63.json",
  "./data/texts/64.json",
  "./data/texts/65.json",
  "./data/texts/66.json",
  "./data/texts/67.json",
  "./data/texts/68.json",
  "./data/texts/69.json",
  "./data/texts/7.json",
  "./data/texts/70.json",
  "./data/texts/71.json",
  "./data/texts/72.json",
  "./data/texts/73.json",
  "./data/texts/8.json",
  "./data/texts/9.json",
  "./icons/apple-touch-icon.png",
  "./icons/favicon-32.png",
  "./icons/icon-192.png",
  "./icons/icon-512.png",
  "./icons/icon-maskable-192.png",
  "./icons/icon-maskable-512.png",
  "./js/app.js",
  "./manifest.webmanifest",
  "./privacy.html"
];

self.addEventListener("install", event => {
  event.waitUntil(
    caches.open(CACHE).then(cache => cache.addAll(PRECACHE)).then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", event => {
  event.waitUntil(
    caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE && k.startsWith("canon81-app-")).map(k => caches.delete(k)))).then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", event => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  event.respondWith(
    caches.open(CACHE).then(async cache => {
      const cached = await cache.match(req, { ignoreSearch: true });
      if (cached) return cached;
      try {
        const fresh = await fetch(req);
        if (fresh && fresh.ok && url.pathname.startsWith(new URL("./", self.location.href).pathname)) {
          cache.put(req, fresh.clone());
        }
        return fresh;
      } catch (err) {
        const fallback = await cache.match("./index.html");
        if (fallback && req.mode === "navigate") return fallback;
        throw err;
      }
    })
  );
});
