#!/usr/bin/env python3
"""Contract checks for the Resume Generator web example."""

from __future__ import annotations

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

PAGE = Path(__file__).with_name("index.html")


class PageInventory(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.steps: list[str] = []
        self.story_links: list[str] = []
        self.external_scripts: list[dict[str, str]] = []
        self.main_count = 0
        self.h1_count = 0
        self.html_lang = ""
        self.title_open = False
        self.title_text = ""

    def handle_starttag(self, tag: str, attrs_list: list[tuple[str, str | None]]) -> None:
        attrs = {key: value or "" for key, value in attrs_list}
        if tag == "html":
            self.html_lang = attrs.get("lang", "")
        if tag == "main":
            self.main_count += 1
        if tag == "h1":
            self.h1_count += 1
        if attrs.get("id"):
            self.ids.append(attrs["id"])
        if "data-story-step" in attrs:
            self.steps.append(attrs.get("id", ""))
        if "data-story-link" in attrs:
            self.story_links.append(attrs.get("href", ""))
        if tag == "script" and attrs.get("src"):
            self.external_scripts.append(attrs)
        if tag == "title":
            self.title_open = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.title_open = False

    def handle_data(self, data: str) -> None:
        if self.title_open:
            self.title_text += data


class ResumeGeneratorContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = PAGE.read_text(encoding="utf-8")
        cls.parser = PageInventory()
        cls.parser.feed(cls.html)
        cls.parser.close()
        styles = re.findall(r"<style\\b[^>]*>([\\s\\S]*?)</style>", cls.html, re.IGNORECASE)
        scripts = re.findall(r"<script\\b[^>]*>([\\s\\S]*?)</script>", cls.html, re.IGNORECASE)
        cls.css = "\\n".join(styles)
        cls.js = "\\n".join(scripts)

    def test_document_landmarks_and_language(self) -> None:
        self.assertIn("<!doctype html>", self.html.lower())
        self.assertEqual(self.parser.html_lang, "pt-BR")
        self.assertTrue(self.parser.title_text.strip())
        self.assertEqual(self.parser.main_count, 1)
        self.assertEqual(self.parser.h1_count, 1)

    def test_unique_ids_and_complete_story_navigation(self) -> None:
        self.assertEqual(len(self.parser.ids), len(set(self.parser.ids)), "IDs HTML duplicados")
        self.assertEqual(len(self.parser.steps), 11)
        self.assertEqual(len(self.parser.story_links), 11)
        self.assertEqual(set(self.parser.story_links), {f"#{step}" for step in self.parser.steps})
        self.assertIn('id="story-nav"', self.html)

    def test_core_editor_and_dynamic_collections_exist(self) -> None:
        for selector in (
            'id="resume-form"', 'id="full-name"', 'id="resume-preview"',
            'id="experience-list"', 'id="education-list"',
            'id="certification-list"', 'id="language-list"', 'id="project-list"',
            'data-add="experience"', 'data-add="education"',
            'data-add="certification"', 'data-add="language"', 'data-add="project"',
        ):
            self.assertIn(selector, self.html)

    def test_preview_templates_and_print_geometry(self) -> None:
        for template in ("professional", "classic", "compact"):
            self.assertIn(f'<option value="{template}">', self.html)
        self.assertRegex(self.css, r"@page[\\s\\S]*?size\\s*:\\s*A4")
        self.assertRegex(self.css, r"@media\\s+print")
        self.assertIn("window.print()", self.js)

    def test_backup_and_optional_local_resume_storage(self) -> None:
        for control in ('id="export-json"', 'id="import-json"', 'id="import-file"', 'id="clear-button"', 'id="save-locally"'):
            self.assertIn(control, self.html)
        persist = re.search(r"function persistIfEnabled\\(\\)\\s*\\{([\\s\\S]*?)\\n\\s*\\}", self.js)
        self.assertIsNotNone(persist)
        self.assertRegex(persist.group(1), r"if\\s*\\(!saveLocally\\.checked\\)\\s*return")
        self.assertIn("localStorage.setItem(STORAGE_KEY", persist.group(1))

    def test_visual_accessibility_and_responsive_fallbacks(self) -> None:
        for requirement in (
            "prefers-reduced-motion", "prefers-reduced-transparency", ":focus-visible",
            "scroll-snap-type", "scroll-snap-align", "backdrop-filter",
        ):
            self.assertIn(requirement, self.css)
        self.assertIn("IntersectionObserver", self.js)
        self.assertIn("setupNativeStoryFallback", self.js)
        self.assertIn("setupGsapStory", self.js)

    def test_gsap_is_version_pinned_and_has_sri(self) -> None:
        self.assertIn("gsap@3.15.0", self.js)
        self.assertIn("ScrollTrigger.min.js", self.js)
        self.assertGreaterEqual(len(re.findall(r"sha384-[A-Za-z0-9+/=]+", self.js)), 2)
        self.assertIn("script.integrity = integrity", self.js)
        self.assertIn('script.crossOrigin = "anonymous"', self.js)
        self.assertIn("GSAP indisponível", self.js)
        self.assertEqual(self.parser.external_scripts, [], "Não adicionar scripts remotos estáticos sem revisão de SRI")

    def test_dom_insertion_uses_text_nodes_and_web_urls_are_restricted(self) -> None:
        self.assertRegex(self.js, r"function createNode\\([\\s\\S]*?node\\.textContent\\s*=\\s*text")
        self.assertRegex(self.js, r"function safeWebUrl\\([\\s\\S]*?url\\.protocol\\s*===\\s*\\"https:\\"\\s*\\|\\|\\s*url\\.protocol\\s*===\\s*\\"http:\\"")
        self.assertIn('link.rel = "noopener noreferrer"', self.js)
        self.assertNotRegex(self.js, r"\\b(?:fetch|XMLHttpRequest|WebSocket)\\s*\\(")


if __name__ == "__main__":
    unittest.main(verbosity=2)
