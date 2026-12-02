"""Static contracts for the optional Glass UI example."""
from __future__ import annotations

import re
import unittest
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

PAGE = Path(__file__).with_name("index.html")


class PageStructure(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.buttons: list[dict[str, str | None]] = []
        self.links: list[dict[str, str | None]] = []
        self.mains = 0
        self.h1_count = 0
        self.scripts: list[dict[str, str | None]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        data = dict(attrs)
        if "id" in data:
            self.ids.append(data["id"] or "")
        if tag == "button":
            self.buttons.append(data)
        elif tag == "a":
            self.links.append(data)
        elif tag == "main":
            self.mains += 1
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "script":
            self.scripts.append(data)


class GlassUiContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = PAGE.read_text(encoding="utf-8")
        cls.parser = PageStructure()
        cls.parser.feed(cls.html)

    def test_document_metadata_and_semantic_landmarks(self) -> None:
        self.assertTrue(self.html.lstrip().lower().startswith("<!doctype html>"))
        self.assertRegex(self.html, r'<html\b[^>]*\blang="pt-BR"')
        self.assertRegex(self.html, r'<meta\b[^>]*charset="utf-8"')
        self.assertRegex(self.html, r'<meta\b[^>]*name="viewport"')
        self.assertIn("<title>Glass UI — Especificação visual | IA Roadmap</title>", self.html)
        self.assertEqual(self.parser.mains, 1)
        self.assertEqual(self.parser.h1_count, 1)

    def test_ids_anchors_and_button_contracts(self) -> None:
        counts = Counter(self.parser.ids)
        self.assertFalse([key for key, count in counts.items() if count > 1])
        known = set(self.parser.ids)
        for link in self.parser.links:
            href = link.get("href", "") or ""
            if href.startswith("#"):
                self.assertIn(href[1:], known, href)
        self.assertTrue(self.parser.buttons)
        for button in self.parser.buttons:
            self.assertEqual(button.get("type"), "button")
            self.assertTrue(button.get("aria-label") or button.get("title") or button.get("id"))

    def test_no_external_runtime_dependencies(self) -> None:
        self.assertTrue(all(not script.get("src") for script in self.parser.scripts))
        self.assertNotRegex(self.html, r'''(?:src|href)=["']https?://''')
        self.assertNotRegex(self.html, r"\bfetch\s*\(")
        self.assertNotRegex(self.html, r"XMLHttpRequest")

    def test_semantic_tokens_exist_in_both_themes(self) -> None:
        for token in ("--attention", "--risk", "--benefit", "--glass-1", "--glass-2", "--glass-3"):
            self.assertGreaterEqual(self.html.count(token), 2, token)
        for color_state in (".warning", ".danger", ".success"):
            self.assertIn(color_state, self.html)
        self.assertIn("ícone + rótulo + texto", self.html)

    def test_fixed_header_and_clipped_sheen_contract(self) -> None:
        self.assertRegex(self.html, r"\.topbar\.glass\s*\{[^}]*position\s*:\s*fixed")
        self.assertIn("main { padding: 112px 0 90px; }", self.html)
        self.assertIn("border-radius:inherit", self.html)
        self.assertIn("inset:0", self.html)
        self.assertIn("pointer-events:none", self.html)
        self.assertIn(".glass.glass-sheen > * { position:relative; z-index:1; }", self.html)

    def test_motion_transparency_and_fallback_contracts(self) -> None:
        self.assertIn("prefers-reduced-motion: reduce", self.html)
        self.assertIn("prefers-reduced-transparency: reduce", self.html)
        self.assertIn("@supports not ((backdrop-filter: blur(1px))", self.html)
        self.assertNotRegex(self.html, r"transition\s*:\s*all\b")
        self.assertIn("if (!reduceMotion && 'IntersectionObserver' in window)", self.html)
        self.assertIn("(pointer: coarse)", self.html)

    def test_explicit_rule_comments_are_preserved(self) -> None:
        for rule in ("G-01", "G-02", "G-03", "G-04", "G-05", "G-08", "G-09",
                     "G-10", "G-11", "G-12", "G-13", "G-14", "G-15", "G-16", "G-17"):
            self.assertIn(rule, self.html)
        self.assertIn("REGRA IA ROADMAP", self.html)


if __name__ == "__main__":
    unittest.main(verbosity=2)
