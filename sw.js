/* 期末复习 · Service Worker：network-first，离线回退缓存；/api/ 一律直连不缓存 */
const CACHE = "exam-review-v2";
const ASSETS = [
  "./", "./index.html", "./login.html", "./admin.html",
  "./css/app.css", "./js/auth.js", "./js/app.js",
  "./manifest.webmanifest", "./icon.svg", "./icon-180.png", "./icon-192.png",
];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  const url = new URL(req.url);
  if (req.method !== "GET" || url.origin !== location.origin) return;
  // 后端接口与鉴权页永不经过缓存，避免串号 / 读到旧会话
  if (url.pathname.startsWith("/api/")) return;

  e.respondWith(
    fetch(req)
      .then((res) => {
        if (res.ok && !url.pathname.startsWith("/login") && !url.pathname.startsWith("/admin")) {
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put(req, copy)).catch(() => {});
        }
        return res;
      })
      .catch(() => caches.match(req).then((m) => m || caches.match("./index.html")))
  );
});