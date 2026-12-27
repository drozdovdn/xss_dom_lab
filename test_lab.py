import re
import unittest

from main import app as demo
from safe import app as protected


class PostcardTests(unittest.TestCase):
    def setUp(self):
        self.demo = demo.test_client()
        self.safe = protected.test_client()

    def test_safe_editor_without_frame(self):
        for query in ("", "?mode=demo&protected=false", "?view=card"):
            page = self.safe.get("/" + query)
            self.assertEqual(page.status_code, 200)
            self.assertIn('<p id="letter"></p>', page.text)
            self.assertIn('<form id="composer">', page.text)
            self.assertNotIn("<iframe", page.text)
            self.assertNotIn("<dialog", page.text)
            self.assertIn("letter.textContent = card.message", page.text)
            self.assertNotIn("innerHTML", page.text)
            self.assertNotIn("showNotice", page.text)

    def test_demo_stays_isolated(self):
        for query in ("", "?safe=1"):
            page = self.demo.get("/" + query)
            self.assertEqual(page.status_code, 200)
            self.assertIn('sandbox="allow-scripts"', page.text)
            self.assertIn('data-url="/?view=card"', page.text)
            self.assertIn("<dialog>", page.text)
            self.assertNotIn("innerHTML", page.text)

        card = self.demo.get("/?view=card")
        self.assertEqual(card.status_code, 200)
        self.assertIn('<p id="letter"></p>', card.text)
        self.assertNotIn("<iframe", card.text)
        self.assertNotIn('<form id="composer">', card.text)
        self.assertNotIn("openCard", card.text)
        policy = card.headers["Content-Security-Policy"].split("; ")
        self.assertIn("sandbox allow-scripts", policy)
        self.assertIn("default-src 'none'", policy)
        self.assertIn("frame-ancestors 'self'", policy)

    def test_stateless_apps(self):
        for client in (self.demo, self.safe):
            routes = {rule.rule for rule in client.application.url_map.iter_rules()}
            self.assertEqual(routes, {"/", "/static/<path:filename>"})
            self.assertEqual(client.get("/card").status_code, 404)
            for path in ("/", "/?view=card"):
                response = client.get(path)
                self.assertNotIn("Set-Cookie", response.headers)
                self.assertTrue(response.cache_control.no_store)

    def test_public_assets(self):
        for client in (self.demo, self.safe):
            for name in ("style.css", "star.svg"):
                with client.get("/static/" + name) as asset:
                    self.assertEqual(asset.status_code, 200)
            for path in ("/preview", "/static/lab.js", "/README.md", "/safe"):
                self.assertEqual(client.get(path).status_code, 404)

    def test_editor_script_authorization(self):
        for client in (self.demo, self.safe):
            page = client.get("/")
            self.assertEqual(page.text.count("<script"), 1)
            script = re.search(r'<script type="module" nonce="([^"]+)">(.*?)</script>', page.text, re.S)
            self.assertIsNotNone(script)
            nonce, code = script.groups()
            self.assertIn("openCard()", code)
            self.assertNotIn("import ", code)
            policy = page.headers["Content-Security-Policy"]
            self.assertIn(f"script-src 'nonce-{nonce}'", policy)
            self.assertNotIn("unsafe-inline", policy)
            self.assertNotIn(nonce, client.get("/").text)
        self.assertIn("frame-src 'none'", self.safe.get("/").headers["Content-Security-Policy"])
