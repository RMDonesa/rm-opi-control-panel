import json, os, re

BASE_DIR = "/home/orangepi/flask"
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")

# 1. Create manifest.json
manifest = {
    "name": "RM OPi Control Panel",
    "short_name": "OPi Panel",
    "start_url": "/",
    "display": "standalone",
    "background_color": "#111827",
    "theme_color": "#1f2937",
    "icons": [
        {
            "src": "/static/icon-192.png",
            "sizes": "192x192",
            "type": "image/png"
        },
        {
            "src": "/static/icon-512.png",
            "sizes": "512x512",
            "type": "image/png"
        }
    ]
}

with open(os.path.join(STATIC_DIR, "manifest.json"), "w") as f:
    json.dump(manifest, f, indent=2)
print("Created static/manifest.json")

# 2. Create minimal sw.js (service worker)
sw_content = """// Service Worker for RM OPi Dashboard
const CACHE_NAME = 'opi-cache-v1';
self.addEventListener('install', (e) => {
    self.skipWaiting();
});

self.addEventListener('activate', (e) => {
    return self.clients.claim();
});

self.addEventListener('fetch', (e) => {
    // Direct network pass-through for live telemetry
    e.respondWith(fetch(e.request).catch(() => caches.match(e.request)));
});
"""

with open(os.path.join(STATIC_DIR, "sw.js"), "w") as f:
    f.write(sw_content)
print("Created static/sw.js")

# 3. Inject PWA tags and Service Worker register into index.html
index_file = os.path.join(TEMPLATES_DIR, "index.html")
if os.path.isfile(index_file):
    with open(index_file, "r") as f:
        html = f.read()

    pwa_head_snippet = """
    <!-- PWA Settings -->
    <link rel="manifest" href="/static/manifest.json">
    <meta name="theme-color" content="#1f2937">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
    <meta name="apple-mobile-web-app-title" content="OPi Panel">
    <link rel="apple-touch-icon" href="/static/icon-192.png">
    <script>
      if ('serviceWorker' in navigator) {
        window.addEventListener('load', () => {
          navigator.serviceWorker.register('/static/sw.js').catch(err => console.log('SW registration failed:', err));
        });
      }
    </script>
</head>"""

    if "</head>" in html and "manifest.json" not in html:
        html = html.replace("</head>", pwa_head_snippet, 1)
        with open(index_file, "w") as f:
            f.write(html)
        print("Injected PWA headers & SW registration into index.html")
    else:
        print("PWA headers already present or </head> tag missing.")
