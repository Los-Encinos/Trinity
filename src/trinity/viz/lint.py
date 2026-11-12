"""Editorial checks on the assembled Pandoc AST; never rewrite scientific prose."""

import json
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

import yaml

from .editorial import validate_metadata

ARROWS = re.compile(r"<[-=]+>|[-=]+>|<[-=]+|[→←↔⇒⇐⇔⟶⟷]")
INCLUDE = re.compile(r'\{\{<\s*include\s+["\']?([^\s"\'>]+)["\']?\s*>\}\}')


def render_warnings(log):
    """Quarto and Typst use different capitalization and prefix conventions."""
    return [
        line
        for line in log.splitlines()
        if "warning:" in line.lower() or line.lstrip().startswith("WARNING")
    ]


def lint_html(path):
    """Check rendered semantics and anchors; this does not replace browser inspection."""

    class Document(HTMLParser):
        def __init__(self):
            super().__init__()
            self.ids, self.links, self.missing_alt = set(), [], []
            self.viewport, self.main = False, False

        def handle_starttag(self, tag, attributes):
            attrs = dict(attributes)
            if attrs.get("id"):
                self.ids.add(attrs["id"])
            if tag == "a" and attrs.get("href", "").startswith("#"):
                self.links.append(unquote(attrs["href"][1:]))
            if tag == "img" and not attrs.get("alt", "").strip():
                self.missing_alt.append(attrs.get("src", "<image>"))
            self.viewport |= tag == "meta" and attrs.get("name") == "viewport"
            self.main |= tag == "main"

    document = Document()
    document.feed(Path(path).read_text(encoding="utf-8"))
    missing = sorted({target for target in document.links if target and target not in document.ids})
    return {
        "passed": document.viewport and document.main and not missing and not document.missing_alt,
        "unresolved_anchors": missing,
        "images_without_alt": document.missing_alt,
        "viewport": document.viewport,
        "main_landmark": document.main,
        "browser_visual_review": "PENDIENTE",
        "keyboard_review": "PENDIENTE",
    }


def assemble(source, root=None, stack=()):
    source = Path(source).resolve()
    root = Path(root or source.parent).resolve()
    if not source.is_relative_to(root) or source in stack:
        raise ValueError(f"Escaping or cyclic publication include: {source}")
    text = source.read_text(encoding="utf-8")
    return INCLUDE.sub(lambda m: assemble(source.parent / m[1], root, (*stack, source)), text)


def lint_ast(document, *, source="<document>", bibliography_ids=()):
    findings, identifiers, references = [], {}, []

    def finding(rule, path, message, correction, severity="error"):
        findings.append(
            {
                "rule": rule,
                "location": {"file": str(source), "ast": path},
                "severity": severity,
                "message": message,
                "correction": correction,
            }
        )

    def plain(node):
        if isinstance(node, list):
            return "".join(plain(x) for x in node)
        if not isinstance(node, dict):
            return ""
        kind, value = node.get("t"), node.get("c", [])
        if kind in {"Math", "Code", "CodeBlock", "RawBlock", "RawInline"}:
            return ""
        if kind == "Str":
            return value
        if kind in {"Space", "SoftBreak", "LineBreak"}:
            return " "
        if kind in {"Link", "Image", "Span"}:
            return plain(value[1])
        if kind == "Cite":
            return plain(value[1])
        return plain(value)

    def attr(value, path):
        if (
            isinstance(value, list)
            and len(value) == 3
            and isinstance(value[0], str)
            and isinstance(value[1], list)
            and isinstance(value[2], list)
        ):
            identity = value[0]
            if identity:
                if identity in identifiers:
                    finding(
                        "duplicate-id",
                        path,
                        f"Duplicate identifier: {identity}",
                        "Assign unique IDs and update references.",
                    )
                identifiers[identity] = path
            if "tvs-continued" in value[1]:
                attrs = dict(value[2])
                reference = attrs.get("reference", "")
                if not re.fullmatch(r"tbl-[\w-]+", reference):
                    finding(
                        "component-reference",
                        path,
                        "tvs-continued requires a table ID.",
                        "Set reference=tbl-ID.",
                    )
                else:
                    references.append((reference, path))
                if attrs.get("keep", "false") not in {"true", "false"}:
                    finding(
                        "component-keep",
                        path,
                        "keep must be true or false.",
                        "Use keep=true only for short tables.",
                    )

    def visit(node, path="$"):
        if isinstance(node, list):
            attr(node, path)
            for index, child in enumerate(node):
                visit(child, f"{path}[{index}]")
        elif isinstance(node, dict):
            kind, value = node.get("t"), node.get("c")
            if kind in {"Math", "Code", "CodeBlock", "RawBlock", "RawInline"}:
                # Equation IDs belong to Quarto's following attribute paragraph.
                return
            if kind in {"Para", "Plain", "Header"}:
                text = plain(value[2] if kind == "Header" else value)
                if ARROWS.search(text):
                    finding(
                        "narrative-arrows",
                        path,
                        text,
                        "Describe the relation in prose; retain formal math as math.",
                    )
                for identity in re.findall(r"\{#([\w-]+)\}", text):
                    identifiers[identity] = path
            if kind == "Image":
                attributes, caption, _ = value
                alternative = dict(attributes[2]).get("fig-alt", "")
                if ARROWS.search(alternative):
                    finding(
                        "narrative-arrows",
                        path,
                        alternative,
                        "Describe the alternative text in prose.",
                    )
                if (
                    not dict(attributes[2]).get("fig-alt", "").strip()
                    and not plain(caption).strip()
                ):
                    finding(
                        "image-alt",
                        path,
                        "Image has no alternative text.",
                        "Provide meaningful fig-alt text.",
                    )
            if kind == "Cite":
                for citation in value[0]:
                    identity = citation["citationId"]
                    if re.match(r"^(fig|tbl|eq|sec|lst)-", identity) or bibliography_ids:
                        references.append((identity, path))
            if kind == "Link" and value[2][0].startswith("#"):
                references.append((value[2][0][1:], path))
            for key, child in node.items():
                visit(child, f"{path}.{key}")

    visit(document.get("blocks", []), "$.blocks")
    for identity, path in references:
        if identity not in identifiers and identity not in bibliography_ids:
            finding(
                "unresolved-reference",
                path,
                f"Unknown reference: {identity}",
                "Define the target or correct its identifier.",
            )
    return {
        "schema_version": 1,
        "passed": not any(f["severity"] == "error" for f in findings),
        "findings": findings,
    }


def lint_publication(publication):
    publication = Path(publication).resolve()
    if publication.is_dir():
        configuration = publication / "publication.json"
        metadata = json.loads(configuration.read_text(encoding="utf-8"))
        source = (publication / metadata.get("entrypoint", "atlas.qmd")).resolve()
        if not source.is_relative_to(publication):
            raise ValueError("Publication entrypoint escapes its directory")
    else:
        source, configuration = publication, publication.parent / "publication.json"
    if configuration.exists():
        validate_metadata(json.loads(configuration.read_text(encoding="utf-8")))
    assembled = assemble(source)
    run = subprocess.run(
        ["quarto", "pandoc", "--from", "markdown", "--to", "json"],
        input=assembled,
        cwd=source.parent,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
    )
    if run.returncode:
        raise ValueError(f"Pandoc AST unavailable: {run.stderr.strip()}")
    document = json.loads(run.stdout)
    bibliography = set()
    if assembled.startswith("---"):
        header = yaml.safe_load(assembled.split("---", 2)[1]) or {}
        names = header.get("bibliography", [])
        for name in [names] if isinstance(names, str) else names:
            bibliography.update(
                re.findall(
                    r"@\w+\s*\{\s*([^,\s]+)", (source.parent / name).read_text(encoding="utf-8")
                )
            )
    result = lint_ast(document, source=source, bibliography_ids=bibliography)
    result["entrypoint"] = source.name

    def included(path):
        paths = [path]
        for match in INCLUDE.finditer(path.read_text(encoding="utf-8")):
            paths.extend(included((path.parent / match[1]).resolve()))
        return paths

    result["assembled_sources"] = list(
        dict.fromkeys(p.relative_to(source.parent).as_posix() for p in included(source))
    )
    return result
