"""Build the TU results document with canonical TVS resources, without running experiments."""
# Thread limits precede numeric imports; long strings preserve captions/provenance text.
# ruff: noqa: E402, E501

import argparse
import importlib.metadata
import os
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[key] = "1"
os.environ["PYTHONUTF8"] = "1"

import pandas as pd
import yaml
from extract import HERE, ROOT, collect, read, sha, write
from figures import create
from tables import make

from trinity.viz.editorial import prepare_resources, resource_record, write_css
from trinity.viz.fonts import font_audit
from trinity.viz.lint import lint_html, lint_publication, render_warnings


def font_paths():
    cache = ROOT / "tmp/qcd030-fonts"
    expected = {
        "CourierPrime-Regular.ttf": "72f793376f8e2841656bf21d77a5de010f2929bd6956a22ee848ad0c7eb978af",
        "CourierPrime-Bold.ttf": "ff1f38786c849d1c41fa8e447960abdb2bd75fdfb0cfcdeb524fad65a5af3638",
        "OFL.txt": "9a755af092b494944c99f471be6fddd19b006a448fefdc4717e4ee0aa09a97b0",
    }
    for name, digest in expected.items():
        if not (cache / name).exists() and (ROOT / "frozen/fonts" / name).exists():
            cache.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / "frozen/fonts" / name, cache / name)
        if sha(cache / name) != digest:
            raise ValueError(f"Original Courier Prime resource mismatch: {name}")
    files = [
        Path(os.environ["LOCALAPPDATA"]) / "Microsoft/Windows/Fonts" / f"Michelangelus-{style}.ttf"
        for style in ["Regular", "Bold", "Italic", "BoldItalic"]
    ]
    files += [cache / "CourierPrime-Regular.ttf", cache / "CourierPrime-Bold.ttf"]
    for filename in ["texgyreheros-regular.otf", "texgyreheros-bold.otf", "texgyretermes-math.otf"]:
        path = subprocess.check_output(["kpsewhich", filename], text=True, encoding="utf-8").strip()
        if not path:
            raise RuntimeError(f"Original font required: {filename}")
        files.append(Path(path))
    audit = font_audit(files)
    if not audit["profiles"]["autoral"]["ready"]:
        raise RuntimeError(audit)
    return files, audit


def frozen_data(output, frozen):
    for name in ["evidence", "data"]:
        shutil.copytree(frozen / name, output / name)
    shutil.copyfile(frozen / "input-inventory.json", output / "input-inventory.json")
    for row in read(output / "input-inventory.json").values():
        assert sha(output / row["archived_as"]) == row["sha256"]
    selected = {}
    for name, control in [("TU-P01", "critical"), ("TU-P04-A", "scan"), ("TU-T07", "C6")]:
        p = output / "evidence" / name
        row = next(
            x
            for x in read(p / "plan.json")["work"]
            if not x["warmup"]
            and x["repeat"] == 0
            and x["instance"] == 0
            and x["control"] == control
        )
        selected[name] = {
            "row": row,
            "bundle": read(p / "illustration-instance.json"),
            "result": read(p / "illustration-result.json"),
        }
    return (
        pd.read_csv(output / "data/instance-means.csv"),
        pd.read_csv(output / "data/coverage-summary.csv"),
        selected,
        read(output / "data/canonical-comparisons.json"),
        read(output / "data/canonical-interactions.json"),
    )


def archive(output):
    """Portable redraw inputs plus code/lock; original campaign bundles remain separately identified."""
    target = output / "sources.zip"
    files = {}
    for dirname in ["evidence", "data"]:
        for path in (output / dirname).rglob("*"):
            if path.is_file():
                files[f"frozen/{path.relative_to(output).as_posix()}"] = path
    files["frozen/input-inventory.json"] = output / "input-inventory.json"
    for path in HERE.glob("*"):
        if path.is_file():
            files[f"publication/tu/v0.1.0/{path.name}"] = path
    for path in (ROOT / "src").rglob("*"):
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
            files[path.relative_to(ROOT).as_posix()] = path
    for name in [
        "pyproject.toml",
        "README.md",
        "uv.lock",
        ".python-version",
        "references/Trinity_Negro_sobre_Blanco.png",
        "references/SISTEMA_EDITORIAL_OFICIAL.md",
    ]:
        files[name] = ROOT / name
    for name in ["CourierPrime-Regular.ttf", "CourierPrime-Bold.ttf", "OFL.txt"]:
        files[f"frozen/fonts/{name}"] = ROOT / "tmp/qcd030-fonts" / name
    files["REBUILD.md"] = output / "REBUILD.md"
    inventory = {name: sha(path) for name, path in sorted(files.items())}
    write(output / "publication-source-inventory.json", inventory)
    with zipfile.ZipFile(target, "x", zipfile.ZIP_DEFLATED) as z:
        for name, path in sorted(files.items()):
            z.write(path, name)
        z.write(output / "publication-source-inventory.json", "publication-source-inventory.json")
    with zipfile.ZipFile(target) as z:
        import hashlib

        assert all(
            hashlib.sha256(z.read(name)).hexdigest() == digest for name, digest in inventory.items()
        )
    return {
        "sha256": sha(target),
        "members": len(files),
        "scope": "Portable publication redraw; no campaigns executed. Full original campaign source archives remain in the original bundles, identified by provenance.",
    }


def build(output, frozen=None):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    metadata = read(HERE / "publication.json")
    prepare_resources(output, metadata, profile="autoral")
    shutil.copyfile(HERE / "caption.typ", output / "templates/edition-caption.typ")
    with (output / "templates/composition-apply.typ").open("a", encoding="utf-8") as stream:
        stream.write('\n#include "templates/edition-caption.typ"\n')
    fonts, audit = font_paths()
    write(output / "font-audit.json", audit)
    for name in ["CourierPrime-Regular.ttf", "CourierPrime-Bold.ttf", "OFL.txt"]:
        shutil.copyfile(ROOT / "tmp/qcd030-fonts" / name, output / "assets" / name)
    write_css(output, output / "styles/composition.css")
    assert sha(output / "assets/logo.png") == sha(
        ROOT / "references/Trinity_Negro_sobre_Blanco.png"
    )
    units, states, selected, comparisons, interactions = (
        frozen_data(output, Path(frozen)) if frozen else collect(output)
    )
    print("Evidence extracted and hashes checked", flush=True)
    figures = create(output, units, states, selected, comparisons, interactions, fonts)
    make(output, units, states, comparisons, interactions)
    shutil.copyfile(HERE / "manuscript.qmd", output / "report.qmd")
    shutil.copyfile(HERE / "references.bib", output / "references.bib")
    config = yaml.safe_load((output / "_quarto.yml").read_text(encoding="utf-8"))
    config["highlight-style"] = "monochrome"
    (output / "styles/edition.css").write_text(
        ":root { --bs-code-color: #050505; --bs-link-color: #050505; "
        "--bs-link-hover-color: #050505; }\n"
        "code, a, .nav-link.active, .quarto-xref { color: #050505 !important; }\n"
        "#TOC .active { border-color: #050505 !important; }\n"
        "#TOC, #TOC * { color: #050505 !important; }\n"
        "#TOC { font-family: 'TeX Gyre Heros', Arial, sans-serif; }\n"
        ".quarto-float-caption-prefix { font-weight: 700; }\n",
        encoding="utf-8",
    )
    config["format"]["html"]["css"] = ["styles/composition.css", "styles/edition.css"]
    config["format"]["html"].update({"lightbox": True, "code-copy": False, "format-links": False})
    config["format"]["typst"].update({"toc": False, "fig-pos": "H"})
    (output / "_quarto.yml").write_text(
        yaml.safe_dump(config, allow_unicode=True), encoding="utf-8"
    )
    lint = lint_publication(output)
    write(output / "editorial-report.json", lint)
    if not lint["passed"]:
        raise ValueError(lint)
    env = dict(os.environ)
    env["TYPST_FONT_PATHS"] = os.pathsep.join(sorted({str(p.parent) for p in fonts}))
    for target, extension in [("html", "html"), ("typst", "pdf")]:
        result = subprocess.run(
            [
                "quarto",
                "render",
                "report.qmd",
                "--to",
                target,
                "--output",
                f"Trinity_TU_Resultados_Pilotos_v1.{extension}",
            ],
            cwd=output,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=300,
        )
        log = result.stdout + "\n" + result.stderr
        (output / f"render-{target}.log").write_text(log, encoding="utf-8")
        if result.returncode or render_warnings(log) or "Could not convert TeX math" in log:
            raise RuntimeError(f"{target} render failed: {log[-10000:]}")
        print(f"{target} rendered", flush=True)
    html_path = output / "Trinity_TU_Resultados_Pilotos_v1.html"
    html_text, caption_labels = re.subn(
        r"(<figcaption\b[^>]*>\s*)((?:Figura|Tabla)\s+\d+:)",
        r"\1<strong>\2</strong>",
        html_path.read_text(encoding="utf-8"),
    )
    assert caption_labels == len(figures) + len(list((output / "tables").glob("*.qmd")))
    html_path.write_text(html_text, encoding="utf-8")
    html = lint_html(output / "Trinity_TU_Resultados_Pilotos_v1.html")
    write(output / "html-report.json", html)
    if not html["passed"]:
        raise ValueError(html)
    for original, entry in read(output / "input-inventory.json").items():
        assert sha(output / entry["archived_as"]) == entry["sha256"]
        if not frozen:
            assert sha(ROOT / original) == entry["sha256"]
    (output / "REBUILD.md").write_text(
        """# Reconstrucción editorial TU\n\nExtraer sources.zip en una carpeta nueva. Instalar el entorno uv bloqueado con el extra visualization.\nDisponer de Quarto, Graphviz, Poppler y las fuentes originales Michelangelus y TeX Gyre.\nCourier Prime y su licencia se incluyen; Michelangelus no se redistribuye.\n\nEjecutar desde la raíz extraída:\n\n```powershell\n$env:PYTHONPATH='src'\nuv run --locked --extra visualization python publication/tu/v0.1.0/build.py --output NUEVO_DESTINO --frozen frozen\n```\n\nEsto vuelve a componer la publicación a partir de evidencia congelada; no ejecuta experimentos.\nLos bundles científicos originales completos se conservan aparte, identificados en la procedencia.\nEl HTML usa la tipografía autoral instalada en el equipo lector; no embebe archivos Michelangelus.\nLa aprobación humana científica/editorial se registra aparte; no se fabrica durante el build.\n""",
        encoding="utf-8",
    )
    archive_record = archive(output)
    write(
        output / "build_manifest.json",
        {
            "schema_version": 1,
            "edition": "TU-pilots-results-v1",
            "editorial_revision": "TVS-1.1-editorial-r4",
            "profile": "autoral",
            "render_passed": True,
            "editorial_checks_passed": True,
            "human_editorial_approval": "PENDIENTE",
            "human_scientific_approval": "PENDIENTE",
            "accepted": False,
            "agent_visual_review": "PENDIENTE",
            "input_files": len(read(output / "input-inventory.json")),
            "figures": len(figures),
            "html_caption_labels_bolded": caption_labels,
            "edition_overrides": "Black code/navigation; original bold caption labels; canonical TVS measures unchanged",
            "resources": resource_record(output),
            "source_archive": archive_record,
            "packages": {
                p: importlib.metadata.version(p)
                for p in ["numpy", "pandas", "matplotlib", "pyvista", "vtk"]
            },
            "documents": {
                extension: sha(output / f"Trinity_TU_Resultados_Pilotos_v1.{extension}")
                for extension in ["pdf", "html"]
            },
            "scientific_campaigns_launched": 0,
            "notes": [
                "Empirical, conceptual, geometry-input and projection figures explicitly distinguished.",
                "Publication redraw archive does not claim to contain full original campaign replay bundles.",
            ],
        },
    )
    print(output, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--frozen", type=Path)
    args = parser.parse_args()
    build(args.output, args.frozen)
