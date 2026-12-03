"""Checks that keep the portfolio honest: complete in both languages, safe links, in sync."""

import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

import build

ROOT = Path(__file__).parent.parent
DATA = json.loads((ROOT / "data" / "profile.json").read_text())


def t(v):
    return v["en"] if isinstance(v, dict) else v


def walk(value, path=""):
    if isinstance(value, dict):
        for k, v in value.items():
            yield from walk(v, f"{path}.{k}")
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from walk(v, f"{path}[{i}]")
    else:
        yield path, value


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and "href" in a:
            self.hrefs.append((a["href"], a.get("rel", "")))
        if "id" in a:
            self.ids.add(a["id"])


class SiteTests(unittest.TestCase):
    def test_every_translatable_field_has_both_languages(self):
        def check(value, path):
            if isinstance(value, dict) and set(value) <= {"es", "en"} and value:
                self.assertEqual(set(value), {"es", "en"}, path)
                for lang, text in value.items():
                    self.assertTrue(text, f"{path}.{lang} is empty")
                if all(isinstance(v, list) for v in value.values()):
                    self.assertEqual(len(value["es"]), len(value["en"]), f"{path}: list lengths differ")
            elif isinstance(value, dict):
                for k, v in value.items():
                    check(v, f"{path}.{k}")
            elif isinstance(value, list):
                for i, v in enumerate(value):
                    check(v, f"{path}[{i}]")

        check(DATA, "profile")

    def test_committed_pages_match_the_data(self):
        for name, html in build.build().items():
            self.assertEqual((ROOT / name).read_text(), html, f"{name} is stale; run python3 build.py")

    def test_external_links_are_https(self):
        for path, value in walk(DATA):
            if value is None:
                continue
            if path.endswith(".url") or ".links." in path:
                self.assertTrue(str(value).startswith("https://"), f"{path}: {value}")

    def test_pages_have_valid_anchors_and_safe_links(self):
        for name, html in build.build().items():
            parser = Links()
            parser.feed(html)
            for href, rel in parser.hrefs:
                if href.startswith("#"):
                    self.assertIn(href[1:], parser.ids, f"{name}: dangling anchor {href}")
                elif href.startswith("http"):
                    self.assertTrue(href.startswith("https://"), f"{name}: {href}")
                    if "xavy26.github.io" not in href:
                        self.assertIn("noopener", rel, f"{name}: {href} lacks rel=noopener")

    def test_relative_assets_resolve_from_each_page(self):
        for name, html in build.build().items():
            parser = Links()
            parser.feed(html)
            base = (ROOT / name).parent
            for ref in re.findall(r'(?:href|src)="((?:\.\./)*assets/[^"]+)"', html):
                self.assertTrue((base / ref).resolve().is_file(), f"{name}: missing {ref}")

    def test_one_h1_and_motion_is_finite_and_respects_reduced_motion(self):
        for name, html in build.build().items():
            self.assertEqual(html.count("<h1>"), 1, name)
            self.assertNotIn("indefinite", html, name)
        css = (ROOT / "assets" / "style.css").read_text()
        self.assertIn("prefers-reduced-motion: reduce", css)

    def test_pages_declare_language_and_alternates(self):
        es, en = build.build()["index.html"], build.build()["en/index.html"]
        self.assertIn('<html lang="es">', es)
        self.assertIn('<html lang="en">', en)
        for html in (es, en):
            self.assertIn('hreflang="es"', html)
            self.assertIn('hreflang="en"', html)

    def test_no_placeholder_text(self):
        for name, html in build.build().items():
            self.assertNotRegex(html, r"\bTODO\b|(?i:lorem ipsum)|\bTBD\b|XXX", name)

    def test_no_secrets_or_internal_hosts(self):
        text = json.dumps(DATA)
        for pattern in (r"\bsk-[A-Za-z0-9]{20,}", r"ghp_[A-Za-z0-9]{10,}", r"AKIA[0-9A-Z]{12,}",
                        r"(?i)password\s*[:=]", r"\+?\d[\d\s-]{8,}\d", r"@(gmail|hotmail|outlook)\.", r"(?i)ciudadela|fecha de nacimiento", r"\b10\.\d+\.\d+\.\d+\b", r"localhost"):
            self.assertIsNone(re.search(pattern, text), pattern)

    def test_ai_work_is_not_overclaimed(self):
        # Learning areas must say so; nothing may claim production AI experience.
        focus = {t(f["topic"]): f["status"]["en"].lower() for f in DATA["focus"]}
        for topic, status in focus.items():
            if any(k in topic for k in ("LangChain", "RAG", "LangGraph", "MCP")):
                self.assertTrue(any(w in status for w in ("learning", "progress", "no ")), topic)
        self.assertTrue(focus, "focus section is empty")

    def test_experience_is_chronological_and_dated(self):
        for job in DATA["experience"]:
            self.assertRegex(job["start"], r"^\d{4}-\d{2}$")
            if job["end"]:
                self.assertGreaterEqual(job["end"], job["start"])
        starts = [j["start"] for j in DATA["experience"]]
        self.assertEqual(starts, sorted(starts, reverse=True))

    def test_project_ids_are_unique_and_grouped(self):
        ids = [p["id"] for p in DATA["projects"]]
        self.assertEqual(len(ids), len(set(ids)))
        for p in DATA["projects"]:
            self.assertIn(p["group"], {"work", "open", "other"})


if __name__ == "__main__":
    unittest.main()
