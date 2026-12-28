"""The page's CSS/JS runs become a few combined files, with nothing lost or reordered."""
import gzip
import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
try:
    from flask import Flask
except ImportError:
    raise unittest.SkipTest("flask not installed")
import asset_bundle  # noqa: E402

TEMPLATES = os.path.join(ROOT, "templates")


def real_app():
    app = Flask("t", static_folder=os.path.join(ROOT, "static"), template_folder=TEMPLATES)
    return app, asset_bundle.init_app(app)


class RealPage(unittest.TestCase):
    def setUp(self):
        self.app, self.bundle = real_app()
        with open(os.path.join(TEMPLATES, "index.html"), encoding="utf-8") as f:
            self.html = f.read()
        self.page = self.bundle.apply(self.html)

    def test_every_file_kept_in_order(self):
        def names(html):
            return re.findall(r'(?:href|src)="/static/(?:css|js)/([\w.-]+)', html)
        out = []
        for tag in re.findall(r'(?:href|src)="(/static/(?:bundle|css|js)/[^"]+)"', self.page):
            m = re.match(r"/static/bundle/([\w.]+)", tag)
            out += next(g[2] for g in self.bundle.groups if g[0] == m[1]) if m else [re.split(r"[/?]", tag)[3]]
        self.assertEqual(out, names(self.html))
        self.assertLess(len(re.findall(r'"/static/(?:bundle|css|js)/', self.page)), 8)

    def test_old_tv_and_early_scripts_stay_separate(self):
        self.assertIn("/static/js/tv_redirect.js", self.page)
        self.assertIn("/static/js/lite_mode.js", self.page)

    def test_css_files_are_closed(self):
        for f in self.bundle.groups[0][2]:
            with open(os.path.join(ROOT, "static/css", f), encoding="utf-8") as fh:
                css = re.sub(r"/\*.*?\*/", "", fh.read(), flags=re.S)
            self.assertEqual(css.count("{"), css.count("}"), f)
            self.assertNotIn("@import", css, f)

    def test_served_long_only_under_its_own_hash(self):
        client = self.app.test_client()
        for url in re.findall(r'"(/static/bundle/[^"]+)"', self.page):
            r = client.get(url, headers={"Accept-Encoding": "gzip"})
            self.assertEqual(r.status_code, 200)
            self.assertIn("immutable", r.headers["Cache-Control"])
            plain = client.get(url)
            self.assertNotIn("Content-Encoding", plain.headers)
            self.assertEqual(gzip.decompress(r.data), plain.data)
            old = client.get(url.split("?")[0] + "?v=old")
            self.assertEqual(old.headers["Cache-Control"], "no-store")
            again = client.get(url, headers={"If-None-Match": r.headers["ETag"]})
            self.assertEqual(again.status_code, 304)
        self.assertEqual(client.get("/static/bundle/nope.js").status_code, 404)


class CssComments(unittest.TestCase):
    def test_comments_go_but_quoted_text_stays(self):
        css = "/* note\n */a{b:url(\"data:x,/*keep*/\")}/**/i::before{content:'/* \\' */'}"
        out = asset_bundle._join("css", [("x.css", css)]).decode()
        self.assertEqual(out, "/* x.css */\na{b:url(\"data:x,/*keep*/\")}i::before{content:'/* \\' */'}\n")

    def test_real_files_keep_every_rule(self):
        _app, bundle = real_app()
        body = bundle.build("app.css")[1].decode()
        want = 0
        for f in bundle.groups[0][2]:
            with open(os.path.join(ROOT, "static/css", f), encoding="utf-8") as fh:
                want += re.sub(r"/\*.*?\*/", "", fh.read(), flags=re.S).count("{")
        self.assertEqual(body.count("{"), want)


class Changes(unittest.TestCase):
    def test_edit_changes_address_and_missing_file_falls_back(self):
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(d + "/js")
            for n in "ab":
                with open(f"{d}/js/{n}.js", "w") as f:
                    f.write(f"(function () {{ window.{n} = 1; }})();")
            html = '<script src="/static/js/a.js" defer></script>\n<script src="/static/js/b.js?v=1" defer></script>'
            with open(d + "/p.html", "w") as f:
                f.write(html)
            b = asset_bundle.AssetBundle(d, d + "/p.html")
            first = b.apply(html)
            self.assertIn("/static/bundle/app1.js?v=", first)
            with open(d + "/js/b.js", "a") as f:
                f.write("\n// more")
            self.assertNotEqual(first, b.apply(html))
            os.remove(d + "/js/a.js")
            with self.assertLogs(level="ERROR"):
                self.assertEqual(b.apply(html), html)


if __name__ == "__main__":
    unittest.main()
