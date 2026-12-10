// Service Worker for RM OPi Dashboard
// Auth routes, HTML navigations, APIs and non-GET requests are strictly
// network-only so a signed-in page or auth response can never be replayed
// after logout. Only public static assets under /static/ are cached.
const STATIC_CACHE = 'opi-static-v2';
const AUTH_OR_API = /^\/(login|logout|api\/|cctv\/|cctv-ws(?:\/|$))/;

self.addEventListener('install', () => {
    self.skipWaiting();
});

self.addEventListener('activate', (e) => {
    e.waitUntil(
        caches.keys()
            .then(keys => Promise.all(keys.filter(k => k !== STATIC_CACHE).map(k => caches.delete(k))))
            .then(() => self.clients.claim())
    );
});

self.addEventListener('fetch', (e) => {
    const req = e.request;
    const url = new URL(req.url);
    if (req.method !== 'GET' || req.mode === 'navigate' ||
        url.origin !== self.location.origin || AUTH_OR_API.test(url.pathname)) {
        return; // network-only: browser handles normally
    }
    if (url.pathname.startsWith('/static/') && url.pathname !== '/static/sw.js') {
        e.respondWith(
            caches.open(STATIC_CACHE).then(cache =>
                cache.match(req).then(cached => {
                    const net = fetch(req).then(res => {
                        if (res && res.ok) cache.put(req, res.clone());
                        return res;
                    }).catch(() => cached);
                    return cached || net;
                })
            )
        );
        return;
    }
    e.respondWith(fetch(req, { cache: 'no-store' }));
});
