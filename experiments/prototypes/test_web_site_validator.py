from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from web_site_validator import audit_file


VALID_PAGE = """<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Página de teste</title>
  <style>
    .card { transition: opacity .2s ease; }
    .card:focus-visible { outline: 2px solid currentColor; }
    @media (prefers-reduced-motion: reduce) { .card { transition: none; } }
    @media (max-width: 600px) { main { width: 100%; } }
  </style>
</head>
<body>
  <header><a href="#content" aria-label="Ir para conteúdo">Pular</a></header>
  <main id="content">
    <h1>Teste</h1>
    <label for="search">Buscar</label>
    <input id="search" type="search">
    <button type="button" aria-label="Abrir opções">+</button>
    <a href="asset.svg">Abrir ativo</a>
    <img src="asset.svg" alt="Símbolo de teste">
  </main>
  <footer>Rodapé</footer>
</body>
</html>
"""


class WebSiteValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "asset.svg").write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1"></svg>',
            encoding="utf-8",
        )
        (self.root / "index.html").write_text(VALID_PAGE, encoding="utf-8")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def audit(self, html: str):
        (self.root / "index.html").write_text(html, encoding="utf-8")
        return audit_file(self.root, "index.html")

    def codes(self, report) -> set[str]:
        return {issue.code for issue in report.issues}

    def test_valid_page_passes_static_contracts(self) -> None:
        report = self.audit(VALID_PAGE)
        self.assertEqual(report.errors, 0, report.issues)

    def test_duplicate_id_is_rejected(self) -> None:
        html = VALID_PAGE.replace('<h1>Teste</h1>', '<h1 id="same">Teste</h1><p id="same">Duplicado</p>')
        report = self.audit(html)
        self.assertIn("HTML_DUPLICATE_ID", self.codes(report))

    def test_missing_image_alt_is_rejected(self) -> None:
        report = self.audit(VALID_PAGE.replace('alt="Símbolo de teste"', ""))
        self.assertIn("A11Y_IMAGE_ALT_MISSING", self.codes(report))

    def test_unlabelled_control_is_rejected(self) -> None:
        report = self.audit(VALID_PAGE.replace('<label for="search">Buscar</label>', ""))
        self.assertIn("A11Y_CONTROL_NAME_MISSING", self.codes(report))

    def test_button_requires_explicit_type(self) -> None:
        report = self.audit(VALID_PAGE.replace('type="button"', ""))
        self.assertIn("HTML_BUTTON_TYPE_MISSING", self.codes(report))

    def test_broken_local_reference_is_rejected(self) -> None:
        report = self.audit(VALID_PAGE.replace('href="asset.svg"', 'href="missing.svg"'))
        self.assertIn("HTML_BROKEN_LOCAL_REFERENCE", self.codes(report))

    def test_broken_fragment_is_rejected(self) -> None:
        report = self.audit(VALID_PAGE.replace('href="#content"', 'href="#missing"'))
        self.assertIn("HTML_BROKEN_FRAGMENT", self.codes(report))

    def test_javascript_url_is_rejected(self) -> None:
        report = self.audit(VALID_PAGE.replace('href="asset.svg"', 'href="javascript:alert(1)"'))
        self.assertIn("SECURITY_JAVASCRIPT_URL", self.codes(report))

    def test_blank_target_requires_safe_rel(self) -> None:
        report = self.audit(VALID_PAGE.replace('href="asset.svg"', 'href="https://example.invalid" target="_blank"'))
        self.assertIn("SECURITY_BLANK_TARGET_REL", self.codes(report))

    def test_transition_all_is_rejected(self) -> None:
        report = self.audit(VALID_PAGE.replace("transition: opacity .2s ease", "transition: all .2s ease"))
        self.assertIn("CSS_TRANSITION_ALL", self.codes(report))

    def test_global_user_select_none_is_rejected(self) -> None:
        report = self.audit(VALID_PAGE.replace(".card {", "body { user-select: none; } .card {"))
        self.assertIn("CSS_GLOBAL_USER_SELECT_NONE", self.codes(report))

    def test_missing_reduced_motion_is_rejected_when_motion_exists(self) -> None:
        html = VALID_PAGE.replace(
            '@media (prefers-reduced-motion: reduce) { .card { transition: none; } }',
            '',
        )
        report = self.audit(html)
        self.assertIn("CSS_REDUCED_MOTION_MISSING", self.codes(report))

    def test_external_script_is_reported_as_warning(self) -> None:
        html = VALID_PAGE.replace("</head>", '<script src="https://cdn.example.invalid/app.js"></script></head>')
        report = self.audit(html)
        self.assertIn("HTML_EXTERNAL_SCRIPT", self.codes(report))
        self.assertEqual(report.errors, 0)

    def test_path_escape_is_rejected(self) -> None:
        report = self.audit(VALID_PAGE.replace('href="asset.svg"', 'href="../../outside.txt"'))
        self.assertIn("PATH_OUTSIDE_ROOT", self.codes(report))

    def test_document_contracts_are_required(self) -> None:
        html = VALID_PAGE.replace('<html lang="pt-BR">', "<html>")
        html = html.replace('<title>Página de teste</title>', "")
        report = self.audit(html)
        codes = self.codes(report)
        self.assertIn("HTML_LANG_MISSING", codes)
        self.assertIn("HTML_TITLE_MISSING", codes)


if __name__ == "__main__":
    unittest.main()
