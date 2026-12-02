"""Page-specific static contracts for the Conecta reference example."""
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


class SocialNetworkExampleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = PAGE.read_text(encoding="utf-8")
        cls.parser = StructureParser()
        cls.parser.feed(cls.html)

    def test_document_has_language_metadata_and_main_heading(self) -> None:
        self.assertTrue(self.html.lstrip().lower().startswith("<!doctype html>"))
        self.assertRegex(self.html, r'<html\b[^>]*\blang="pt-BR"')
        self.assertRegex(self.html, r'<meta\b[^>]*charset="utf-8"')
        self.assertRegex(self.html, r'<meta\b[^>]*name="viewport"')
        self.assertRegex(self.html, r"<title>Conecta — Rede social</title>")
        self.assertEqual(self.parser.mains, 1)
        self.assertEqual(self.parser.h1_count, 1)

    def test_static_buttons_declare_their_behavior(self) -> None:
        self.assertGreater(len(self.parser.buttons), 0)
        for button in self.parser.buttons:
            self.assertIn(button.get("type"), {"button", "submit", "reset"})

    def test_page_does_not_depend_on_remote_scripts_or_stylesheets(self) -> None:
        self.assertTrue(all(not script.get("src") for script in self.parser.scripts))
        self.assertEqual(self.parser.stylesheets, [])
        self.assertNotRegex(self.html, r'''(?:src|href)=["']https?://''')
        self.assertNotRegex(self.html, r"\bfetch\s*\(")
        self.assertNotRegex(self.html, r"XMLHttpRequest")

    def test_responsive_accessibility_and_safety_contracts_are_present(self) -> None:
        for contract in (
            "@media(max-width:1120px)",
            "@media(max-width:760px)",
            "@media(max-width:390px)",
            "prefers-reduced-motion:reduce",
            ":focus-visible",
            "const esc = value =>",
            'aria-live="polite"',
            'aria-modal="true"',
            "ArrowRight",
            "tabIndex=selected?0:-1",
            "modalReturnFocus",
        ):
            self.assertIn(contract, self.html)
        self.assertNotRegex(self.html, r"transition\s*:\s*all\b")
        self.assertNotRegex(self.html, r"javascript\s*:")


if __name__ == "__main__":
    unittest.main(verbosity=2)
