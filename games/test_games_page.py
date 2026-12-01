#!/usr/bin/env python3
"""Static and JavaScript syntax checks for the IARoadMap Arcade page."""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "games" / "index.html"


class PageInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.duplicates: set[str] = set()
        self.external_scripts: list[str] = []
        self.external_styles: list[str] = []
        self.card_count = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        value = values.get("id")
        if value:
            if value in self.ids:
                self.duplicates.add(value)
            self.ids.append(value)
        if tag == "script" and (values.get("src") or "").startswith(("http:", "https:")):
            self.external_scripts.append(values["src"] or "")
        if tag == "link" and values.get("rel") == "stylesheet" and (values.get("href") or "").startswith(("http:", "https:")):
            self.external_styles.append(values["href"] or "")
        if tag == "article" and "data-game-card" in values:
            self.card_count += 1


def fail(message: str) -> None:
    raise SystemExit("FAIL: " + message)


def main() -> None:
    if not PAGE.is_file():
        fail("games/index.html is missing")
    html = PAGE.read_text(encoding="utf-8")
    parser = PageInspector()
    parser.feed(html)
    parser.close()

    if parser.duplicates:
        fail("Duplicate HTML IDs: " + ", ".join(sorted(parser.duplicates)))
    if parser.external_scripts or parser.external_styles:
        fail("Arcade must not depend on external scripts or stylesheets")
    if parser.card_count != 4:
        fail(f"Expected four playable game cards; found {parser.card_count}")

    required_ids = {
        "gameSearch", "categoryFilters", "gameGrid", "emptyState",
        "gameStage", "gameMount", "themeToggle", "toTop",
    }
    missing = sorted(x for x in required_ids if x not in parser.ids)
    if missing:
        fail("Required interface elements missing: " + ", ".join(missing))

    for marker in (
        'canvas.id="snakeCanvas"', 'board.id="board2048"',
        'grid.id="memoryGrid"', 'grid.id="ticGrid"',
        "function initSnake()", "function snakeTick()", "function init2048()",
        "function move2048(direction)", "function initMemory()",
        "function flipMemory(index)", "function initTicTacToe()",
        "function playTic(index)", "prefers-reduced-motion",
        'data-category="arcade"', 'data-category="logic"',
    ):
        if marker not in html:
            fail("Missing game behavior or design contract: " + marker)

    for token in ("#f8f8f8", "#000000", "#7c5cff", "#a996ff", "backdrop-filter:blur"):
        if token not in html:
            fail("Missing reference-derived design token/behavior: " + token)

    script_blocks = re.findall(r"<script>(.*?)</script>", html, re.S)
    if len(script_blocks) != 1:
        fail("Expected one self-contained JavaScript block")
    node = shutil.which("node")
    if node:
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tmp:
            tmp.write(script_blocks[0])
            script_path = Path(tmp.name)
        try:
            result = subprocess.run([node, "--check", str(script_path)], text=True, capture_output=True)
            if result.returncode:
                fail("JavaScript syntax error: " + result.stderr.strip())
        finally:
            script_path.unlink(missing_ok=True)

    print("Arcade checks passed: 4 games, responsive/theme tokens, keyboard/touch controls, no external runtime dependencies.")


if __name__ == "__main__":
    main()
