/* Caches ONLY public static assets and the offline page. Pages, API responses and anything
   authenticated always go to the network and are never stored, so private health data is not cached. */
const CACHE = "wellness-static-v1";
const PRECACHE = ["/offline", "/static/css/style.css", "/static/css/responsive.css", "/static/js/app.js",
  "/static/icons/icon-192.png", "/static/icons/icon-512.png"];

self.addEventListener("install", (event) => {
  event.waitUntil(caches.open(CACHE).then((c) => c.addAll(PRECACHE)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener("fetch", (event) => {
  const req = event.request, url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== location.origin) return;
  if (url.pathname.startsWith("/static/")) {
    event.respondWith(caches.match(req).then((hit) => hit || fetch(req).then((res) => {
      if (res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); }
      return res;
    })));
  } else if (req.mode === "navigate") {
    event.respondWith(fetch(req).catch(() => caches.match("/offline")));  // network only; offline page as fallback
  }
});
