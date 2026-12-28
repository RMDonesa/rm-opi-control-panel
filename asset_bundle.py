"""Serves the dashboard's many CSS/JS files as a few combined ones.

templates/index.html stays the only list of files: keep adding normal <link>/<script defer>
tags there. When the page is sent, each run of tags is swapped for one combined file whose
address holds a hash of its content, so browsers and Cloudflare can keep it for a year and
still fetch a new one right after a deploy. Any problem: the page keeps its normal tags.
"""
import gzip
import hashlib
import logging
import os
import re
import threading

from flask import Response, request

CSS_TAG = r'<link rel="stylesheet" href="/static/css/([\w.-]+\.css)(?:\?[^"]*)?" ?/?>'
JS_TAG = r'<script src="/static/js/([\w.-]+\.js)(?:\?[^"]*)?" defer></script>'
SEPARATE = {"tv_redirect.js"}  # must still run on old TV browsers that cannot read the rest
ALONE = {"scripts.js"}  # big and often changed: its own file, so an edit re-downloads only this
# A file with top-level names shares them with the others, so it cannot be fenced in a try block.
TOP_LEVEL = re.compile(r"^(?:async\s+)?(?:function|const|let|var|class)\b", re.M)
# A comment, or a quoted text (kept as it is, in case it holds comment marks).
CSS_COMMENT = re.compile(r"""("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|/\*.*?\*/""", re.S)
YEAR = "public, max-age=31536000, immutable"


def _groups(html):
    """[(file name, kind, [source files], original tags)] in page order."""
    out = []
    css = re.search(rf"{CSS_TAG}(?:\s*{CSS_TAG})+", html)
    if css:
        out.append(("app.css", "css", [m[1] for m in re.finditer(CSS_TAG, css[0])], css[0]))
    js = re.search(rf"{JS_TAG}(?:\s*{JS_TAG})+", html)
    runs, last = [], None
    for m in re.finditer(JS_TAG, js[0]) if js else ():
        kind = m[1] if m[1] in SEPARATE | ALONE else "shared"
        if kind != last or not runs:
            runs.append([])
        runs[-1].append(m)
        last = kind
    for i, run in enumerate(r for r in runs if r[0][1] not in SEPARATE):
        out.append((f"app{i + 1}.js", "js", [m[1] for m in run], js[0][run[0].start():run[-1].end()]))
    return out


def _join(kind, sources):
    parts = []
    for name, text in sources:
        if kind == "js" and not TOP_LEVEL.search(text):
            # One failing file must not stop the ones after it (as with separate tags).
            text = f"try{{\n{text}\n}}catch(e){{console.error({name!r},e)}}"
        if kind == "css":
            text = CSS_COMMENT.sub(lambda m: m[1] or "", text)
        parts.append(f"/* {name} */\n{text}\n" + (";\n" if kind == "js" else ""))
    return "".join(parts).encode("utf-8")


class AssetBundle:
    def __init__(self, static_folder, template_path):
        self.static = static_folder
        self._built, self._lock = {}, threading.Lock()
        try:
            with open(template_path, encoding="utf-8") as f:
                self.groups = _groups(f.read())
        except OSError:
            self.groups = []

    def build(self, name):
        """(hash, body, gzipped body); rebuilt only when a source file changes."""
        kind, files = next((k, f) for n, k, f, _ in self.groups if n == name)
        paths = [os.path.join(self.static, kind, f) for f in files]
        stamp = [(s.st_mtime_ns, s.st_size) for s in map(os.stat, paths)]
        with self._lock:
            hit = self._built.get(name)
            if hit and hit[0] == stamp:
                return hit[1]
            sources = []
            for f, p in zip(files, paths):
                with open(p, encoding="utf-8") as fh:
                    sources.append((f, fh.read()))
            body = _join(kind, sources)
            made = (hashlib.sha256(body).hexdigest()[:16], body, gzip.compress(body, 9))
            self._built[name] = (stamp, made)
            return made

    def apply(self, html):
        """The page with its runs of tags swapped for the combined files."""
        try:
            for name, kind, _files, tags in self.groups:
                url = f"/static/bundle/{name}?v={self.build(name)[0]}"
                html = html.replace(tags, f'<link rel="stylesheet" href="{url}" />' if kind == "css"
                                    else f'<script src="{url}" defer></script>', 1)
        except Exception as e:  # a normal, slower page is better than none
            logging.getLogger().error(f"[BUNDLE] Using separate files: {e}")
        return html

    def serve(self, name):
        if name not in [g[0] for g in self.groups]:
            return Response("Not found", 404)
        tag, body, gz = self.build(name)
        zipped = "gzip" in request.headers.get("Accept-Encoding", "").lower()
        resp = Response(gz if zipped else body,
                        mimetype="text/css" if name.endswith(".css") else "text/javascript")
        if zipped:
            resp.headers["Content-Encoding"] = "gzip"
        resp.headers["Vary"] = "Accept-Encoding"
        # An address from another version must never be kept under the wrong hash.
        resp.headers["Cache-Control"] = YEAR if request.args.get("v") == tag else "no-store"
        resp.set_etag(tag, weak=True)
        return resp.make_conditional(request)


def init_app(app, template="index.html"):
    bundle = AssetBundle(app.static_folder, os.path.join(app.template_folder, template))
    app.add_url_rule("/static/bundle/<name>", "asset_bundle", bundle.serve)
    return bundle
