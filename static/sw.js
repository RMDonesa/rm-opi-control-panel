// Service Worker for RM OPi Dashboard
// Network-only: nothing is cached, so a signed-in page, the login check or the
// logout response can never be replayed after logout. Page loads, auth
// routes, APIs and any non-GET request are left entirely to the browser.
const AUTH_OR_API = /^\/(login|logout|api\/)/;

self.addEventListener('install', () => {
    self.skipWaiting();
});

self.addEventListener('activate', (e) => {
    // Drop any cache an older version may have left behind.
    e.waitUntil(
        caches.keys()
            .then(keys => Promise.all(keys.map(k => caches.delete(k))))
            .then(() => self.clients.claim())
    );
});

self.addEventListener('fetch', (e) => {
    const req = e.request;
    const url = new URL(req.url);
    if (req.method !== 'GET' || req.mode === 'navigate' ||
        url.origin !== self.location.origin || AUTH_OR_API.test(url.pathname)) {
        return; // not handled: browser does a normal network request
    }
    e.respondWith(fetch(req, { cache: 'no-store' }));
});
