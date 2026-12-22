// 雪线离线缓存 v2。缓存名 ski- 开头；更新时只删除 ski- 开头的旧缓存，
// 不动同站其他游戏（2048 / 数字门）的缓存。每次发版把版本号加一，
// 并同步改 index.html 里的 VERSION。
const CACHE = 'ski-v2';
const ASSETS = ['./', './index.html', './manifest.json'];

self.addEventListener('install', (e) => {
  e.waitUntil(
    caches.open(CACHE)
      .then((c) => c.addAll(ASSETS))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(
        keys.filter((k) => k.startsWith('ski-') && k !== CACHE)
            .map((k) => caches.delete(k))
      ))
      .then(() => self.clients.claim())
  );
});

// 在线优先拿最新版，最多等 2.5 秒；没信号就用手机里存的那份。
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    try {
      const fresh = await Promise.race([
        fetch(e.request),
        new Promise((_, reject) => setTimeout(reject, 2500)),
      ]);
      if (fresh && fresh.ok) cache.put(e.request, fresh.clone());
      return fresh;
    } catch (err) {
      const hit = await cache.match(e.request, { ignoreSearch: true });
      if (hit) return hit;
      const index = await cache.match('./index.html');
      if (index) return index;
      throw err;
    }
  })());
});
