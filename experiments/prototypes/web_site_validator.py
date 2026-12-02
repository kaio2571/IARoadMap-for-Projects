#!/usr/bin/env python3
"""Static HTML/CSS quality gate for first-party IARoadMap web pages.

This tool checks structural contracts that can be verified without a browser.
It does not claim WCAG conformance, visual fidelity, or runtime correctness.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlsplit

VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}
CONTROL_TAGS = {"input", "select", "textarea"}
IDREF_ATTRIBUTES = {
    "aria-controls", "aria-describedby", "aria-labelledby", "aria-owns",
}


@dataclass(frozen=True)
class Issue:
    severity: str
    code: str
    message: str
    line: int | None = None


@dataclass
class PageReport:
    file: str
    issues: list[Issue]

    @property
    def errors(self) -> int:
        return sum(issue.severity == "ERROR" for issue in self.issues)

    @property
    def warnings(self) -> int:
        return sum(issue.severity == "WARNING" for issue in self.issues)


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.issues: list[Issue] = []
        self.ids: set[str] = set()
        self.id_lines: dict[str, int] = {}
        self.id_references: list[tuple[str, str, int]] = []
        self.resources: list[tuple[str, str, int]] = []
        self.stylesheets: list[tuple[str, int]] = []
        self.css_fragments: list[str] = []
        self.stack: list[dict[str, Any]] = []
        self.controls: list[dict[str, Any]] = []
        self.anchors: list[dict[str, Any]] = []
        self.labels_for: set[str] = set()
        self.h1_count = 0
        self.heading_levels: list[tuple[int, int]] = []
        self.main_count = 0
        self.html_seen = False
        self.html_lang = ""
        self.title = ""
        self.doctype_seen = False
        self.charset_seen = False
        self.viewport_seen = False
        self.inline_event_handlers: list[tuple[str, int]] = []

    def _issue(self, severity: str, code: str, message: str, line: int | None = None) -> None:
        self.issues.append(Issue(severity, code, message, line))

    def handle_decl(self, decl: str) -> None:
        if decl.strip().lower().startswith("doctype html"):
            self.doctype_seen = True

    def handle_starttag(self, tag: str, attrs_list: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attrs = {key.lower(): value or "" for key, value in attrs_list}
        line = self.getpos()[0]
        parent_label = any(node["tag"] == "label" for node in self.stack)
        action_record: dict[str, Any] | None = None

        if tag == "html":
            self.html_seen = True
            self.html_lang = attrs.get("lang", "").strip()
        if tag == "main":
            self.main_count += 1
        if tag == "h1":
            self.h1_count += 1
        if re.fullmatch(r"h[1-6]", tag):
            self.heading_levels.append((int(tag[1]), line))
        if tag == "meta":
            if "charset" in attrs or attrs.get("http-equiv", "").lower() == "content-type":
                self.charset_seen = True
            if attrs.get("name", "").lower() == "viewport":
                self.viewport_seen = True
        if tag == "label" and attrs.get("for"):
            self.labels_for.add(attrs["for"])

        element_id = attrs.get("id", "").strip()
        if element_id:
            if element_id in self.ids:
                self._issue("ERROR", "HTML_DUPLICATE_ID", f"ID duplicado: {element_id}", line)
            else:
                self.ids.add(element_id)
                self.id_lines[element_id] = line

        for attribute in IDREF_ATTRIBUTES:
            value = attrs.get(attribute, "")
            for target_id in value.split():
                self.id_references.append((attribute, target_id, line))

        for name, value in attrs.items():
            if name.startswith("on") and len(name) > 2:
                self.inline_event_handlers.append((name, line))
            if name in {"href", "src", "poster"} and value:
                self.resources.append((value, tag, line))

        if tag == "link" and "stylesheet" in attrs.get("rel", "").lower().split():
            href = attrs.get("href", "")
            if href:
                self.stylesheets.append((href, line))
                if _is_external(href):
                    self._issue("WARNING", "HTML_EXTERNAL_STYLESHEET",
                                "Folha de estilo externa; justificar necessidade, versão e integridade.", line)
                    if not attrs.get("integrity"):
                        self._issue("WARNING", "HTML_EXTERNAL_RESOURCE_WITHOUT_SRI",
                                    "Folha de estilo externa sem atributo integrity.", line)
        if tag == "script" and attrs.get("src") and _is_external(attrs["src"]):
            self._issue("WARNING", "HTML_EXTERNAL_SCRIPT",
                        "Script externo; justificar necessidade, versão, origem e integridade.", line)
            if not attrs.get("integrity"):
                self._issue("WARNING", "HTML_EXTERNAL_RESOURCE_WITHOUT_SRI",
                            "Script externo sem atributo integrity.", line)

        if tag == "img" and "alt" not in attrs:
            self._issue("ERROR", "A11Y_IMAGE_ALT_MISSING",
                        "Imagem sem atributo alt; use texto alternativo ou alt vazio para decoração.", line)
        if tag == "img":
            alt_text = attrs.get("alt", "").strip()
            if alt_text:
                for parent in self.stack:
                    if parent["tag"] == "a":
                        parent["text"] += alt_text
                        if parent.get("action_record") is not None:
                            parent["action_record"]["text"] += alt_text
        if tag == "iframe" and not (attrs.get("title") or attrs.get("aria-label")):
            self._issue("ERROR", "A11Y_IFRAME_NAME_MISSING", "Iframe sem título/nome acessível.", line)

        if tag == "button":
            if attrs.get("type", "").lower() not in {"button", "submit", "reset"}:
                self._issue("ERROR", "HTML_BUTTON_TYPE_MISSING",
                            "Button deve declarar type=button, submit ou reset explicitamente.", line)
            self.controls.append({
                "tag": tag, "attrs": attrs, "line": line,
                "inside_label": parent_label, "text": "",
            })
            action_record = self.controls[-1]
        elif tag in CONTROL_TAGS:
            if not (tag == "input" and attrs.get("type", "text").lower() == "hidden"):
                self.controls.append({
                    "tag": tag, "attrs": attrs, "line": line,
                    "inside_label": parent_label, "text": "",
                })

        if tag == "a":
            anchor = {"attrs": attrs, "line": line, "text": ""}
            self.anchors.append(anchor)
            action_record = anchor
            if not attrs.get("href"):
                self._issue("WARNING", "HTML_ANCHOR_WITHOUT_HREF",
                            "Elemento a sem href não oferece navegação nativa; avaliar button ou link real.", line)
            target = attrs.get("target", "").lower()
            rel = set(attrs.get("rel", "").lower().split())
            if target == "_blank" and not {"noopener", "noreferrer"}.intersection(rel):
                self._issue("ERROR", "SECURITY_BLANK_TARGET_REL",
                            'Link target="_blank" deve incluir rel="noopener" ou rel="noreferrer".', line)
            href = attrs.get("href", "")
            if href.lower().startswith("javascript:"):
                self._issue("ERROR", "SECURITY_JAVASCRIPT_URL",
                            "URL javascript: não é permitida em href.", line)

        for attribute in ("href", "src", "poster"):
            value = attrs.get(attribute, "")
            if value.lower().startswith("javascript:"):
                self._issue("ERROR", "SECURITY_JAVASCRIPT_URL",
                            f"URL javascript: não é permitida em {attribute}.", line)

        if attrs.get("aria-hidden", "").lower() == "true":
            self.stack.append({
                "tag": tag, "attrs": attrs, "line": line, "text": "",
                "action_record": action_record,
            })
            return

        node = {
            "tag": tag, "attrs": attrs, "line": line, "text": "",
            "action_record": action_record,
        }
        if tag not in VOID_TAGS:
            self.stack.append(node)

        if tag == "style":
            self.css_fragments.append("")
        elif attrs.get("style"):
            self.css_fragments.append(attrs["style"])

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_data(self, data: str) -> None:
        for node in self.stack:
            if node["tag"] in {"a", "button", "title"}:
                node["text"] += data
                if node.get("action_record") is not None:
                    node["action_record"]["text"] += data
            if node["tag"] == "style" and self.css_fragments:
                self.css_fragments[-1] += data
        if self.stack and self.stack[-1]["tag"] == "title":
            self.title += data

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index]["tag"] == tag:
                del self.stack[index:]
                return

    def finish_checks(self) -> None:
        if not self.doctype_seen:
            self._issue("ERROR", "HTML_DOCTYPE_MISSING", "Documento deve declarar <!doctype html>.")
        if not self.html_seen or not self.html_lang:
            self._issue("ERROR", "HTML_LANG_MISSING", "Elemento html deve declarar lang válido.")
        if not self.title.strip():
            self._issue("ERROR", "HTML_TITLE_MISSING", "Documento deve ter title não vazio.")
        if not self.charset_seen:
            self._issue("ERROR", "HTML_CHARSET_MISSING", "Documento deve declarar charset.")
        if not self.viewport_seen:
            self._issue("ERROR", "HTML_VIEWPORT_MISSING", "Documento deve declarar meta viewport.")
        if self.main_count != 1:
            self._issue("ERROR", "HTML_MAIN_COUNT",
                        f"Esperado exatamente um landmark main; encontrados {self.main_count}.")
        if self.h1_count != 1:
            self._issue("WARNING", "A11Y_H1_COUNT",
                        f"Esperado um título principal h1; encontrados {self.h1_count}.")

        previous_level = 0
        for level, line in self.heading_levels:
            if previous_level and level > previous_level + 1:
                self._issue("WARNING", "A11Y_HEADING_LEVEL_SKIP",
                            f"Hierarquia pula de h{previous_level} para h{level}.", line)
            previous_level = level

        for attribute, target_id, line in self.id_references:
            if target_id not in self.ids:
                self._issue("ERROR", "A11Y_BROKEN_IDREF",
                            f"{attribute} aponta para ID inexistente: {target_id}.", line)

        for control in self.controls:
            attrs = control["attrs"]
            has_name = bool(attrs.get("aria-label", "").strip())
            has_name = has_name or bool(attrs.get("aria-labelledby", "").strip())
            has_name = has_name or bool(attrs.get("id") in self.labels_for)
            has_name = has_name or bool(control["inside_label"])
            if control["tag"] == "button":
                has_name = has_name or bool(control["text"].strip())
            if control["tag"] == "input":
                input_type = attrs.get("type", "text").lower()
                if input_type in {"submit", "button", "reset"}:
                    has_name = has_name or bool(attrs.get("value", "").strip())
            if not has_name:
                self._issue("ERROR", "A11Y_CONTROL_NAME_MISSING",
                            f"<{control['tag']}> sem label ou nome acessível.", control["line"])

        for anchor in self.anchors:
            attrs = anchor["attrs"]
            has_name = bool(attrs.get("aria-label", "").strip())
            has_name = has_name or bool(attrs.get("aria-labelledby", "").strip())
            has_name = has_name or bool(anchor["text"].strip())
            if not has_name:
                self._issue("ERROR", "A11Y_LINK_NAME_MISSING",
                            "Link sem texto ou nome acessível.", anchor["line"])

        for event_name, line in self.inline_event_handlers:
            self._issue("WARNING", "SECURITY_INLINE_EVENT_HANDLER",
                        f"Handler inline {event_name} exige revisão de CSP, escaping e origem dos dados.", line)


def _is_external(value: str) -> bool:
    parsed = urlsplit(value.strip())
    return parsed.scheme.lower() in {"http", "https"} or bool(parsed.netloc)


def _safe_local_target(root: Path, source: Path, value: str) -> tuple[Path | None, str]:
    parsed = urlsplit(value.strip())
    if parsed.scheme or parsed.netloc:
        return None, ""
    if parsed.path == "":
        return source, unquote(parsed.fragment)
    decoded = unquote(parsed.path)
    target = (source.parent / decoded).resolve()
    try:
        target.relative_to(root)
    except ValueError:
        return None, "path escapes audit root"
    return target, unquote(parsed.fragment)


def _audit_css(css: str, file: str) -> list[Issue]:
    issues: list[Issue] = []
    for match in re.finditer(r"transition\s*:\s*all\b", css, re.IGNORECASE):
        issues.append(Issue("ERROR", "CSS_TRANSITION_ALL",
                            "transition: all é proibido; declarar somente propriedades necessárias."))
    for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css, re.DOTALL):
        if re.search(r"user-select\s*:\s*none", body, re.IGNORECASE):
            if re.search(r"(^|,)\s*(\*|html|body)\b", selector.strip(), re.IGNORECASE):
                issues.append(Issue("ERROR", "CSS_GLOBAL_USER_SELECT_NONE",
                                    "user-select:none não pode ser aplicado globalmente a body/html/*."))
    has_motion = bool(re.search(r"\b(?:transition|animation)\s*:", css, re.IGNORECASE))
    has_reduced_motion = bool(re.search(r"prefers-reduced-motion", css, re.IGNORECASE))
    if has_motion and not has_reduced_motion:
        issues.append(Issue("ERROR", "CSS_REDUCED_MOTION_MISSING",
                            "CSS contém animação/transição sem tratamento prefers-reduced-motion."))
    has_focus_rule = bool(re.search(r":focus(?:-visible)?\b", css, re.IGNORECASE))
    has_outline_suppression = bool(re.search(r"outline\s*:\s*(?:none|0)\b", css, re.IGNORECASE))
    if has_outline_suppression and not has_focus_rule:
        issues.append(Issue("ERROR", "CSS_FOCUS_REMOVED",
                            "outline foi removido sem regra substituta de foco."))
    if not has_focus_rule:
        issues.append(Issue("WARNING", "CSS_FOCUS_STYLE_NOT_FOUND",
                            "Nenhuma regra :focus/:focus-visible encontrada; inspecionar o indicador nativo ou customizado."))
    if not re.search(r"@media\b", css, re.IGNORECASE):
        issues.append(Issue("WARNING", "CSS_NO_MEDIA_QUERIES",
                            f"Nenhuma media query detectada em {file}; responsividade precisa de evidência."))
    return issues


def audit_file(root: Path, relative_file: str) -> PageReport:
    root = root.resolve()
    source = (root / relative_file).resolve()
    issues: list[Issue] = []
    try:
        source.relative_to(root)
    except ValueError:
        return PageReport(relative_file, [Issue("ERROR", "PATH_OUTSIDE_ROOT", "Arquivo fora da raiz de auditoria.")])
    if not source.is_file():
        return PageReport(relative_file, [Issue("ERROR", "HTML_FILE_MISSING", "Arquivo HTML não encontrado.")])

    try:
        html = source.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        return PageReport(relative_file, [Issue("ERROR", "HTML_READ_FAILED", str(exc))])

    parser = PageParser()
    try:
        parser.feed(html)
        parser.close()
    except Exception as exc:  # HTMLParser should be tolerant; report rather than hide parser failures.
        issues.append(Issue("ERROR", "HTML_PARSE_FAILED", str(exc)))
    parser.finish_checks()
    issues.extend(parser.issues)

    css_parts = list(parser.css_fragments)
    for value, tag, line in parser.resources:
        if value.lower().startswith("javascript:"):
            continue
        if _is_external(value) or value.startswith(("data:", "mailto:", "tel:")):
            continue
        target, fragment = _safe_local_target(root, source, value)
        if target is None:
            issues.append(Issue("ERROR", "PATH_OUTSIDE_ROOT", f"Referência local insegura em {tag}: {value}", line))
            continue
        parsed_path = urlsplit(value).path
        if not parsed_path and fragment:
            if fragment not in parser.ids:
                issues.append(Issue("ERROR", "HTML_BROKEN_FRAGMENT",
                                    f"Fragmento aponta para ID inexistente: #{fragment}.", line))
            continue
        if target is not None and not target.exists():
            issues.append(Issue("ERROR", "HTML_BROKEN_LOCAL_REFERENCE",
                                f"Recurso/link local não encontrado: {value}.", line))

    for href, line in parser.stylesheets:
        if _is_external(href):
            continue
        target, _ = _safe_local_target(root, source, href)
        if target and target.is_file() and target.suffix.lower() == ".css":
            try:
                css_parts.append(target.read_text(encoding="utf-8"))
            except (OSError, UnicodeError) as exc:
                issues.append(Issue("ERROR", "CSS_READ_FAILED", f"{href}: {exc}", line))

    css = "\n".join(css_parts)
    issues.extend(_audit_css(css, relative_file))
    return PageReport(relative_file, issues)


def main(argv: list[str] | None = None) -> int:
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", default=".", help="Raiz permitida para resolução de referências locais.")
    cli.add_argument("--json", dest="json_path", help="Caminho opcional para relatório JSON.")
    cli.add_argument("files", nargs="+", help="Arquivos HTML first-party a auditar.")
    args = cli.parse_args(argv)

    root = Path(args.root).resolve()
    reports = [audit_file(root, name) for name in args.files]
    total_errors = sum(report.errors for report in reports)
    total_warnings = sum(report.warnings for report in reports)

    for report in reports:
        status = "FAIL" if report.errors else "PASS"
        print(f"[{status}] {report.file}: {report.errors} erro(s), {report.warnings} aviso(s)")
        for issue in report.issues:
            location = f":{issue.line}" if issue.line is not None else ""
            print(f"  {issue.severity} {issue.code}{location}: {issue.message}")

    summary = {
        "schema_version": "1.0.0",
        "snapshot_id": os.environ.get("GITHUB_SHA"),
        "root": ".",
        "files": [
            {
                "file": report.file,
                "errors": report.errors,
                "warnings": report.warnings,
                "issues": [asdict(issue) for issue in report.issues],
            }
            for report in reports
        ],
        "summary": {
            "pages": len(reports),
            "errors": total_errors,
            "warnings": total_warnings,
            "result": "FAIL" if total_errors else "PASS",
        },
        "limitations": [
            "Auditoria estática baseada em HTMLParser e verificações CSS heurísticas.",
            "Não valida conformidade HTML completa, DOM após JavaScript, layout renderizado ou comportamento de controles.",
            "Não comprova WCAG; contraste, foco real, teclado, leitor de tela, toque e reflow exigem testes adicionais.",
            "Não comprova fidelidade visual; comparação exige navegador, viewport equivalente e evidências visuais.",
        ],
    }
    if args.json_path:
        output = Path(args.json_path)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Web static gate: {len(reports)} página(s), {total_errors} erro(s), {total_warnings} aviso(s).")
    return 1 if total_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
