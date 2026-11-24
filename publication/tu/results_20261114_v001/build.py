"""Build the user-authorized results cut after its active campaign has drained."""
# ruff: noqa: E501

import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import time
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LAUNCH_SOURCE_HASHES = {
    str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob("*.py")
}


def build(program, output, frozen=None):
    from extract import collect, csv_write, instance_means, read, sha, write

    if any(sha(Path(p)) != checksum for p, checksum in LAUNCH_SOURCE_HASHES.items()):
        raise ValueError(
            "publisher source changed after launch; restart from an identified revision"
        )

    if frozen is None and not (program / "scope-closure/closure.json").exists():
        raise ValueError("safe closure has not completed")
    for key in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
    ):
        os.environ[key] = "1"
    import pandas as pd
    import yaml

    from trinity.viz.editorial import prepare_resources, resource_record, write_css
    from trinity.viz.lint import lint_html, lint_publication, render_warnings

    spec = importlib.util.spec_from_file_location(
        "tu_common_edition", ROOT / "publication/tu/program_v0.1.0/build.py"
    )
    common = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(common)
    if frozen is None:
        profiles = collect(program, output)
    else:
        output.mkdir(parents=True, exist_ok=False)
        shutil.copytree(frozen / "frozen", output / "frozen")
        (output / "data").mkdir()
        names = (
            "summary.csv",
            "attempts.csv",
            "coverage.csv",
            "phases.csv",
            "mechanisms.csv",
            "optima.csv",
            "profiles.json",
            "examples.json",
            "audits.json",
            "program-comparisons.json",
            "program-coverage.csv",
            "program-processes.csv",
            "program-realized.csv",
        )
        for name in names:
            if (frozen / "data" / name).exists():
                shutil.copyfile(frozen / "data" / name, output / "data" / name)
        shutil.copyfile(frozen / "input-inventory.json", output / "input-inventory.json")
        profiles = read(output / "data/profiles.json")
    summary = pd.read_csv(output / "data/summary.csv")
    for col in ("mean", "sd", "q25", "q75", "n", "size"):
        summary[col] = pd.to_numeric(summary[col], errors="coerce")
    import csv

    with (output / "data/attempts.csv").open(encoding="utf-8", newline="") as f:
        units = instance_means(list(csv.DictReader(f)))
    csv_write(output / "data/instance-means.csv", units)
    units = pd.DataFrame(units)
    certs = pd.read_csv(output / "data/optima.csv")
    gap = units[units.profile.str.startswith("TU-P01")].merge(
        certs[["condition", "instance", "objective"]],
        on=["condition", "instance"],
        validate="many_to_one",
    )
    gap["gap_percent"] = 100 * (gap.makespan - gap.objective) / gap.objective
    if gap["gap_percent"].min() < -1e-8:
        raise ValueError(
            "a schedule beats the alleged certified optimum; investigate before publication"
        )
    gap.to_csv(output / "data/optimal-gaps.csv", index=False)
    mechanisms = pd.read_csv(output / "data/mechanisms.csv")
    phases = pd.read_csv(output / "data/phases.csv")
    scope = read(output / "frozen/report-scope.json")
    supplementary = (
        Path(read(output / "frozen/closure.json")["supplementary"])
        if frozen is None
        else output / "frozen/supplementary"
    )
    sm = read(supplementary / "manifest.json")
    sc = read(supplementary / "config.json")
    facts = {
        "comparisons": read(output / "data/program-comparisons.json"),
        "coverage": pd.read_csv(output / "data/coverage.csv")
        .astype(object)
        .where(lambda frame: frame.notna(), None)
        .to_dict("records"),
        "supplementary": {
            "id": scope["supplementary_id"],
            "phase": sm["phase"],
            "size": sc["sizes"][0],
            "status": sm["status"],
            "elapsed_s": sm["elapsed_s"],
            "planned": len(read(supplementary / "plan.json")["work"]),
            "statuses": dict(Counter(a["status"] for a in sm["attempts"].values())),
        },
    }
    write(output / "data/report-facts.json", facts)
    paths, fonts = common.fonts()
    metadata = {
        "title": "Trinity unificado: resultados al corte",
        "subtitle": "Once condiciones principales: calidad, coste e integración funcional",
        "classification": "INFORME DE INVESTIGACIÓN",
        "description": "Programa experimental TU-0.1",
        "short_title": "Trinity · Resultados al corte TU-0.1",
        "entrypoint": "report.qmd",
        "toc": True,
        "number_sections": True,
        "people": [],
        "details": [
            {"label": "Corte principal UTC:", "value": scope["cutoff_utc"]},
            {"label": "Alcance:", "value": "11 principales; 30 instancias por control admitido"},
            {
                "label": "Estado:",
                "value": "Cierre voluntario de ampliación; evidencia exploratoria",
            },
            {"label": "Edición:", "value": "Resultados al corte, revisión 1 · TVS r4"},
        ],
        "note": "Las condiciones no ejecutadas se conservan como tales. Las aprobaciones científicas y editoriales humanas se registran aparte.",
    }
    prepare_resources(output, metadata, profile="autoral")
    write(output / "font-audit.json", fonts)
    for p in (common.HERE / "fonts").iterdir():
        shutil.copyfile(p, output / "assets" / p.name)
    write_css(output, output / "styles/composition.css")
    shutil.copyfile(
        ROOT / "publication/tu/v0.1.0/caption.typ", output / "templates/edition-caption.typ"
    )
    composition = output / "templates/composition.typ"
    rules = composition.read_text(encoding="utf-8")
    caption_rule = (output / "templates/edition-caption.typ").read_text(encoding="utf-8")
    caption_rule = caption_rule[caption_rule.index("#show figure.caption:") + 1 :]
    rules = rules.replace(
        "show figure.caption: set text(size: tvs-style.caption_pt * 1pt)", caption_rule
    ).replace(
        "#ref(reference, supplement: [Tabla]) (continuación)",
        "#strong[#ref(reference, supplement: [Tabla]) (continuación)]",
    )
    composition.write_text(rules, encoding="utf-8")
    if sha(output / "assets/logo.png") != sha(ROOT / "references/Trinity_Negro_sobre_Blanco.png"):
        raise ValueError("canonical logo mismatch")
    from figures import create
    from narrative import compose
    from tables import make

    figures = create(output, profiles, summary, units, mechanisms, phases, common)
    make(output, profiles, summary, gap, facts)
    compose(output, profiles, summary, figures, facts)
    write(output / "figure-manifest.json", figures)
    (output / "references.bib").write_text(
        """@misc{protocol,
 title={Trinity Unificado: Protocolo de Pruebas TU-0.1},
 year={2026}, note={Especificación científica local. Copias y hashes conservados por campaña.}}
@misc{tvs,
 title={Sistema editorial oficial Trinity TVS, revisión r4},
 year={2026}, note={Identidad autoral y recursos canónicos de composición conservados en esta edición.}}
""",
        encoding="utf-8",
    )
    # Cite the editorial authority within the main text, not just in build metadata.
    qmd = (output / "report.qmd").read_text(encoding="utf-8")
    qmd = qmd.replace(
        "El informe conserva fuentes por campaña.",
        "La composición aplica el sistema editorial TVS y sus recursos autorales [@tvs]. El informe conserva fuentes por campaña.",
    )
    (output / "report.qmd").write_text(qmd, encoding="utf-8")
    config = yaml.safe_load((output / "_quarto.yml").read_text(encoding="utf-8"))
    config["highlight-style"] = "monochrome"
    config["format"]["typst"].update({"toc": False, "fig-pos": "H"})
    (output / "styles/edition.css").write_text(
        "a, code, .nav-link.active, .quarto-xref, #TOC, #TOC * {color:#050505 !important;}\n#TOC .active {border-color:#050505 !important;}\n.quarto-float-caption-prefix {font-weight:700;}\n",
        encoding="utf-8",
    )
    config["format"]["html"].update(
        {
            "css": ["styles/composition.css", "styles/edition.css"],
            "lightbox": True,
            "code-copy": False,
            "format-links": False,
        }
    )
    (output / "_quarto.yml").write_text(
        yaml.safe_dump(config, allow_unicode=True), encoding="utf-8"
    )
    checks = lint_publication(output)
    write(output / "editorial-report.json", checks)
    if not checks["passed"]:
        raise ValueError(checks)
    env = dict(os.environ, TYPST_FONT_PATHS=os.pathsep.join(sorted({str(p.parent) for p in paths})))
    for target, ext in (("html", "html"), ("typst", "pdf")):
        result = subprocess.run(
            [
                "quarto",
                "render",
                "report.qmd",
                "--to",
                target,
                "--output",
                f"Trinity_TU_Resultados_Al_Corte_v1.{ext}",
            ],
            cwd=output,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=600,
        )
        log = result.stdout + "\n" + result.stderr
        (output / f"render-{target}.log").write_text(log, encoding="utf-8")
        if result.returncode or render_warnings(log):
            raise RuntimeError(log[-10000:])
    html = output / "Trinity_TU_Resultados_Al_Corte_v1.html"
    html.write_text(
        re.sub(
            r"(<figcaption\b[^>]*>\s*)((?:Figura|Tabla)\s+\d+:)",
            r"\1<strong>\2</strong>",
            html.read_text(encoding="utf-8"),
        ),
        encoding="utf-8",
    )
    check = lint_html(html)
    write(output / "html-report.json", check)
    if not check["passed"]:
        raise ValueError(check)
    # Every consumed frozen copy is checked again before sealing the edition.
    for entry in read(output / "input-inventory.json").values():
        if sha(output / entry["archived_as"]) != entry["sha256"]:
            raise ValueError("frozen input altered")
    (output / "REBUILD.md").write_text(
        """# Reconstrucción de la edición

Los directorios frozen/ y data/ conservan los insumos editoriales y valores utilizados.
Los bundles científicos completos permanecen separados en los directorios originales identificados por sus manifiestos.
Esta edición no afirma respaldo externo ni contiene todos los intentos crudos de las campañas.
El código de redacción y los recursos TVS se conservan con sus hashes. Se requieren las fuentes originales Michelangelus instaladas, TeX Gyre, Courier Prime (incluida con licencia), Quarto y el entorno bloqueado de Trinity.
La aprobación humana se registra aparte de las comprobaciones técnicas y la revisión visual del agente.

Para redibujar sin abrir los bundles originales, extraer sources.zip en una carpeta nueva y ejecutar desde su raíz:

    uv run --locked --extra visualization python publication/tu/results_20261114_v001/build.py --frozen . --output NUEVO_DESTINO

Instalar las fuentes originales Michelangelus y TeX Gyre y disponer de Quarto y Graphviz. El archivo contiene código y recursos de redacción; las fuentes Michelangelus no se redistribuyen. Esta orden no ejecuta simulaciones científicas.
""",
        encoding="utf-8",
    )
    source_files = {
        p.relative_to(output).as_posix(): sha(p) for p in output.rglob("*") if p.is_file()
    }
    write(output / "edition-inventory.json", source_files)
    with zipfile.ZipFile(output / "sources.zip", "x", zipfile.ZIP_DEFLATED) as archive:
        for name in source_files:
            if not name.endswith((".pdf", ".html", ".log")):
                archive.write(output / name, name)
        for p in HERE.iterdir():
            if p.is_file():
                archive.write(p, "publication/tu/results_20261114_v001/" + p.name)
        archive.write(common.HERE / "build.py", "publication/tu/program_v0.1.0/build.py")
        for p in (common.HERE / "fonts").iterdir():
            archive.write(p, "publication/tu/program_v0.1.0/fonts/" + p.name)
        for directory in ("src",):
            for p in (ROOT / directory).rglob("*"):
                if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc":
                    archive.write(p, p.relative_to(ROOT).as_posix())
        for name in (
            "pyproject.toml",
            "uv.lock",
            "publication/tu/v0.1.0/caption.typ",
            "references/Trinity_Negro_sobre_Blanco.png",
            "references/SISTEMA_EDITORIAL_OFICIAL.md",
            "tests/test_tu_scope_closure.py",
            "tests/test_tu_results_cut.py",
        ):
            archive.write(ROOT / name, name)
        archive.write(output / "frozen/close_scope_source.py", "experiments/tu/close_scope.py")
    write(
        output / "build_manifest.json",
        {
            "profile": "autoral",
            "editorial_revision": "TVS-1.1-editorial-r4",
            "primary_conditions": 11,
            "scientific_campaigns_launched": 0,
            "resources": resource_record(output),
            "human_scientific_approval": "PENDIENTE",
            "human_editorial_approval": "PENDIENTE",
            "agent_visual_review": "PENDIENTE",
            "accepted": False,
            "documents": {
                ext: sha(output / f"Trinity_TU_Resultados_Al_Corte_v1.{ext}")
                for ext in ("pdf", "html")
            },
            "sources_zip_sha256": sha(output / "sources.zip"),
            "figures": len(figures),
            "publisher_source_hashes": LAUNCH_SOURCE_HASHES,
        },
    )
    print(str(output), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--program", type=Path)
    parser.add_argument("--frozen", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--wait-for-closure", action="store_true")
    args = parser.parse_args()
    if not args.program and not args.frozen:
        parser.error("--program or --frozen required")
    args.program = args.program.resolve() if args.program else None
    args.frozen = args.frozen.resolve() if args.frozen else None
    args.output = args.output.resolve()
    if args.wait_for_closure:
        deadline = time.monotonic() + 86400
        while not (args.program / "scope-closure/closure.json").exists():
            handoff = args.program / "scope-closure/handoff.json"
            if (
                handoff.exists()
                and json.loads(handoff.read_text(encoding="utf-8-sig")).get("state")
                == "HANDOFF_ERROR"
            ):
                raise RuntimeError("guard handoff failed; do not render beside measurements")
            if time.monotonic() > deadline:
                raise TimeoutError("campaign closure pending beyond its budget")
            time.sleep(5)
    build(args.program, args.output, args.frozen)
