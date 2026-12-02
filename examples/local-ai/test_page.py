"""Static contracts for the Local Studio local AI dashboard example."""
from __future__ import annotations

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

PAGE = Path(__file__).with_name("index.html")


class StructureParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.buttons: list[dict[str, str | None]] = []
        self.mains = 0
        self.h1_count = 0
        self.scripts: list[dict[str, str | None]] = []
        self.stylesheets: list[dict[str, str | None]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        data = dict(attrs)
        if tag == "button":
            self.buttons.append(data)
        elif tag == "main":
            self.mains += 1
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "script":
            self.scripts.append(data)
        elif tag == "link" and data.get("rel") == "stylesheet":
            self.stylesheets.append(data)


class LocalAIExampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = PAGE.read_text(encoding="utf-8")
        cls.parser = StructureParser()
        cls.parser.feed(cls.html)

    def test_document_metadata_and_landmarks(self) -> None:
        self.assertTrue(self.html.lstrip().lower().startswith("<!doctype html>"))
        self.assertRegex(self.html, r'<html\\b[^>]*\\blang="pt-BR"')
        self.assertRegex(self.html, r'<meta\\b[^>]*charset="utf-8"')
        self.assertRegex(self.html, r'<meta\\b[^>]*name="viewport"')
        self.assertIn("<title>Local Studio — Painel de IA local</title>", self.html)
        self.assertEqual(self.parser.mains, 1)
        self.assertEqual(self.parser.h1_count, 1)

    def test_buttons_have_explicit_types_and_accessible_names(self) -> None:
        self.assertGreater(len(self.parser.buttons), 0)
        for button in self.parser.buttons:
            self.assertIn(button.get("type"), {"button", "submit", "reset"})
            self.assertTrue(button.get("aria-label") or button.get("title") or button.get("id"))

    def test_local_self_contained_assets(self) -> None:
        self.assertTrue(all(not script.get("src") for script in self.parser.scripts))
        self.assertEqual(self.parser.stylesheets, [])
        self.assertNotRegex(self.html, r'''(?:src|href)=["']https?://''')
        self.assertNotRegex(self.html, r"\\bfetch\\s*\\(")
        self.assertNotIn("XMLHttpRequest", self.html)

    def test_task_navigation_and_progressive_disclosure(self) -> None:
        for page in ("overview", "models", "hardware", "playground", "activity"):
            self.assertIn(f'data-page="{page}"', self.html)
        self.assertIn("<details", self.html)
        self.assertIn("hover-disclosure", self.html)
        self.assertIn("prefers-reduced-motion: reduce", self.html)
        self.assertIn(":focus-visible", self.html)
        self.assertNotRegex(self.html, r"transition\\s*:\\s*all\\b")

    def test_demo_state_is_disclosed_and_no_live_backend_is_claimed(self) -> None:
        self.assertIn("Modo demonstrativo.", self.html)
        self.assertIn("não está conectado ao Ollama", self.html)
        self.assertIn("Não conectado", self.html)


if __name__ == "__main__":
    unittest.main(verbosity=2)
