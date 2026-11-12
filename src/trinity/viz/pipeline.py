"""Read-only scientific inputs, isolated publication output and provenance."""

import csv
import importlib.metadata
import json
import os
import platform
import shutil
import subprocess
import sys
import zipfile
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

import yaml

from . import diagrams
from .adapters import entanglement, recursion
from .editorial import diagram_placement, prepare_resources, rules
from .export import placement, save
from .fonts import font_audit
from .lint import lint_html, lint_publication, render_warnings
from .manifest import PROTOCOLS, digest, validate, write_json
from .models import BuildConfig, contained
from .theme import use_style


def version_command(args):
    try:
        run = subprocess.run(args, capture_output=True, text=True, timeout=30, check=True)
        return (run.stdout + run.stderr).strip()
    except (OSError, subprocess.SubprocessError) as error:
        return f"unavailable: {error}"


def doctor():
    from matplotlib import font_manager

    fonts = sorted({f.name for f in font_manager.fontManager.ttflist})
    packages = {}
    audit = font_audit()
    quarto = version_command(["quarto", "--version"])
    graphviz = version_command([diagrams.dot_executable() or "dot", "-V"])
    missing_tools = [
        name
        for name, version in (("quarto", quarto), ("graphviz", graphviz))
        if version.startswith("unavailable:")
    ]
    for name in ("numpy", "scipy", "matplotlib", "pandas", "pyyaml", "pyvista", "vtk"):
        try:
            packages[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            packages[name] = None
    return {
        "python": sys.version,
        "executable": sys.executable,
        "platform": platform.platform(),
        "packages": packages,
        "fonts": fonts,
        "font_files_sha256": {
            Path(f.fname).name: digest(Path(f.fname))
            for f in font_manager.fontManager.ttflist
            if f.name in {"Michelangelus", "Courier Prime", "TeX Gyre Heros", "DejaVu Serif"}
        },
        "autoral_fonts_available": audit["profiles"]["autoral"]["ready"],
        "font_audit": audit,
        "quarto": quarto,
        "graphviz": graphviz,
        "profiles": {
            name: {
                **value,
                "missing_tools": missing_tools,
                "ready": value["ready"] and not missing_tools,
            }
            for name, value in audit["profiles"].items()
        },
    }


def build(config_path, output, *, render=True):
    from .manifest import read_source
    from .tables import markdown_table

    config = BuildConfig.load(config_path)
    output = Path(output).resolve()
    # Never permit output to replace or become a parent of scientific inputs.
    protected = [config.path, config.root / "src", config.root / "publication"]
    protected += [contained(config.root, ref.manifest).parent for ref in config.sources.values()]
    if any(p == output or p.is_relative_to(output) or output.is_relative_to(p) for p in protected):
        raise ValueError("Output overlaps source material")
    output.mkdir(parents=True, exist_ok=False)
    manifest = {
        "schema_version": 1,
        "standard": "TRINITY-TVS-1.0",
        "accepted": False,
        "scientific_source_valid": False,
        "artifacts_complete": False,
        "render_passed": False,
        "editorial_reviewed": False,
        "editorial_checks_passed": False,
        "demo": config.demo,
        "profile": config.profile,
        "started_at": datetime.now(UTC).isoformat(),
        "command_argv": sys.argv,
        "toolchain": doctor(),
        "errors": [],
        "figures": [],
        "sources_sha256": {},
        "artifacts_sha256": {},
        "git_revision": version_command(["git", "-C", str(config.root), "rev-parse", "HEAD"]),
        "git_status": version_command(["git", "-C", str(config.root), "status", "--porcelain"]),
    }
    try:
        if config.profile == "autoral" and not manifest["toolchain"]["autoral_fonts_available"]:
            raise ValueError("Autoral fonts missing; use base profile for technical validation")
        sources = {alias: read_source(config.root, ref) for alias, ref in config.sources.items()}
        manifest["scientific_source_valid"] = bool(sources) and not config.demo
        manifest["source_manifests"] = {k: asdict(v) for k, v in config.sources.items()}
        files = {config.path}
        for folder in (config.root / "src/trinity", config.root / "publication/tvs"):
            files.update(
                p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts
            )
        files.update(config.root / p for p in ("pyproject.toml", "uv.lock", ".python-version"))
        for _, scientific_manifest, path in sources.values():
            files.add(path)
            files.update(
                contained(path.parent, name) for name in scientific_manifest["artifacts_sha256"]
            )
        # Archive exactly the bytes hashed, including non-Python resources and source data.
        with zipfile.ZipFile(output / "sources.zip", "w", zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(files):
                name = path.relative_to(config.root).as_posix()
                payload = path.read_bytes()
                archive.writestr(name, payload)
                import hashlib

                manifest["sources_sha256"][name] = hashlib.sha256(payload).hexdigest()
        publication = config.root / "publication/tvs"
        for name in (
            "_quarto.yml",
            "_quarto-autoral.yml",
            "styles",
            "templates",
            "filters",
            "assets",
            "editorial.json",
        ):
            src = publication / name
            if src.is_dir():
                shutil.copytree(src, output / name)
            elif src.exists():
                shutil.copy2(src, output / name)
        blocks = [
            (publication / ("demo.qmd" if config.demo else "atlas.qmd")).read_text(encoding="utf-8")
        ]
        frontmatter = yaml.safe_load(blocks[0].split("---", 2)[1])
        metadata_path = publication / "publication.json"
        metadata = (
            json.loads(metadata_path.read_text(encoding="utf-8")) if metadata_path.exists() else {}
        )
        metadata.update({k: frontmatter[k] for k in ("title", "subtitle") if k in frontmatter})
        metadata["entrypoint"] = "atlas.qmd"
        manifest["editorial"] = prepare_resources(output, metadata, profile=config.profile)
        staged_config = yaml.safe_load((output / "_quarto.yml").read_text(encoding="utf-8"))
        staged_config["format"]["html"].update({"toc": metadata.get("toc", True), "toc-depth": 2})
        (output / "_quarto.yml").write_text(
            yaml.safe_dump(staged_config, allow_unicode=True), encoding="utf-8"
        )
        (output / "figures").mkdir()
        table_done = False
        for spec in config.figures:
            paths, parameters = [], {}
            report = sources[spec.source][0] if spec.source else None
            if spec.source and PROTOCOLS[config.sources[spec.source].protocol] != spec.family:
                raise ValueError("Figure family does not match source protocol")
            with use_style():
                if spec.family == "entanglement":
                    paths = save(entanglement.plot(report, spec), output / "figures", spec)
                    generator = "src/trinity/viz/adapters/entanglement.py"
                elif spec.family == "recursion":
                    from .geometry import render as render_geometry

                    paths, parameters = render_geometry(report, output / "figures", spec)
                    generator = "src/trinity/viz/geometry.py"
                elif spec.family == "diagram":
                    generator = "publication/tvs/diagrams/arquitectura.dot"
                    paths = diagrams.render(
                        publication / "diagrams/arquitectura.dot",
                        output / "figures" / (spec.id + ".svg"),
                    )
                else:
                    import matplotlib.pyplot as plt
                    import numpy as np

                    fig, ax = plt.subplots(layout="constrained")
                    x = np.linspace(-2, 2, 101)
                    field = np.exp(-(x[:, None] ** 2 + x[None, :] ** 2))
                    image = ax.imshow(
                        field, extent=(-2, 2, -2, 2), origin="lower", cmap="Greys", vmin=0, vmax=1
                    )
                    ax.set(xlabel="x (u.a.)", ylabel="y (u.a.)")
                    fig.colorbar(image, ax=ax, label="Campo sintético (u.a.)")
                    try:
                        paths = save(fig, output / "figures", spec)
                    finally:
                        plt.close(fig)
                    generator = "src/trinity/viz/pipeline.py"
            final_width = spec.width_mm
            if spec.family == "diagram":
                parameters = diagram_placement(
                    paths[0],
                    spec.width_mm,
                    spec.height_mm,
                    spec.layout,
                    spec.justification,
                    settings=rules(output),
                )
                final_width = parameters["width_mm"]
            relative = [p.relative_to(output).as_posix() for p in paths]
            record = {
                **asdict(spec),
                **placement(paths[0], final_width),
                "effective_width_mm": final_width,
                "schema_version": 1,
                "figure_id": spec.id,
                "nature": "synthetic"
                if spec.family == "synthetic"
                else "conceptual"
                if spec.family == "diagram"
                else "deterministic_numeric",
                "source_run_id": Path(config.sources[spec.source].manifest).parent.name
                if spec.source
                else None,
                "source_manifest_sha256": config.sources[spec.source].sha256
                if spec.source
                else None,
                "generator": generator,
                "generator_sha256": digest(config.root / generator),
                "parameters": parameters,
                "seed": None,
                "color_exception_id": None,
                "status": "generated",
                "outputs": relative,
                "output_properties": {
                    p.relative_to(output).as_posix(): placement(p, final_width) for p in paths
                },
            }
            manifest["figures"].append(record)
            if spec.family == "diagram":
                # Keep a short diagram with its heading, reference and caption.
                blocks.append("\n```{=typst}\n#block(breakable: false)[\n```\n")
            blocks.append(
                ("\n{{< pagebreak >}}\n" if spec.family == "recursion" else "")
                + f"\n## {spec.caption}\n\nVéase @{spec.id}.\n\n"
                f"![{spec.caption}]({relative[0]})"
                f'{{#{spec.id} fig-alt="{spec.alt}" width="{final_width}mm"}}\n'
            )
            if spec.family == "diagram":
                blocks.append("\n```{=typst}\n]\n```\n")
            if spec.family == "recursion":
                section_spec = type(spec)(
                    spec.id + "-corte",
                    "recursion",
                    spec.source,
                    "Corte exacto z = 0; progenitoras discontinuas e hijas continuas.",
                    "Círculos de progenitoras e hijas a igual escala.",
                    90,
                    70,
                )
                with use_style():
                    cuts = save(recursion.section(report), output / "figures", section_spec)
                cut_record = {
                    **record,
                    **asdict(section_spec),
                    **placement(cuts[0], section_spec.width_mm),
                    "figure_id": section_spec.id,
                    "family": "section_2d",
                    "generator": "src/trinity/viz/adapters/recursion.py",
                    "generator_sha256": digest(
                        config.root / "src/trinity/viz/adapters/recursion.py"
                    ),
                    "parameters": {
                        "plane": "z=0",
                        "labels": {
                            f"{'P' if generation == 0 else 'H'}{i}": sphere["id"]
                            for generation, group in enumerate(recursion.spheres(report))
                            for i, sphere in enumerate(group, 1)
                        },
                    },
                    "outputs": [p.relative_to(output).as_posix() for p in cuts],
                    "output_properties": {
                        p.relative_to(output).as_posix(): placement(p, section_spec.width_mm)
                        for p in cuts
                    },
                }
                manifest["figures"].append(cut_record)
                blocks.append(
                    f"![{section_spec.caption}]({cut_record['outputs'][0]})"
                    f'{{#{section_spec.id} fig-alt="{section_spec.alt}" width="90mm"}}\n'
                )
                blocks.append(
                    "\nIdentidades del corte: "
                    + "; ".join(
                        f"{label}: `{original}`"
                        for label, original in cut_record["parameters"]["labels"].items()
                    )
                    + ".\n"
                )
            if spec.family == "entanglement" and not table_done:
                frame = entanglement.rows(report)[["x", "order", "S_q3", "three_tangle"]]
                frame.to_csv(output / "samples.csv", index=False)
                blocks.append(
                    "\n{{< pagebreak >}}\n\n## Tabla de resultados\n\n"
                    "Véase @tbl-tri-3q-resumen.\n\n"
                    + markdown_table(
                        frame.rename(
                            columns={
                                "x": "d/r",
                                "order": "Orden",
                                "S_q3": "S₃ (bits)",
                                "three_tangle": "3-tangle",
                            }
                        )
                    )
                    + "\n\n: Barrido determinista; x = d/r, S₃ en bits, 3-tangle sin unidad. "
                    "{#tbl-tri-3q-resumen}\n"
                )
                table_done = True
        document = "\n".join(blocks)
        (output / "atlas.qmd").write_text(document, encoding="utf-8")
        report = lint_publication(output)
        for figure in manifest["figures"]:
            for warning in figure.get("parameters", {}).get("editorial_warnings", []):
                report["findings"].append(
                    {
                        "rule": "diagram-label",
                        "severity": "warning",
                        "location": {"file": "atlas.qmd", "figure": figure["figure_id"]},
                        "message": warning,
                        "correction": "Recompose labels and connections before accepting.",
                    }
                )
        write_json(output / "editorial-report.json", report)
        manifest["editorial"].update(
            {
                "report": "editorial-report.json",
                "report_sha256": digest(output / "editorial-report.json"),
            }
        )
        manifest["editorial_checks_passed"] = report["passed"]
        if not report["passed"]:
            raise ValueError("Editorial AST checks failed; see editorial-report.json")
        with (output / "figure_manifest.csv").open("w", encoding="utf-8", newline="") as stream:
            fields = [
                "figure_id",
                "family",
                "nature",
                "source_run_id",
                "source_manifest_sha256",
                "generator",
                "generator_sha256",
                "width_mm",
                "height_mm",
                "caption",
                "alt",
                "seed",
                "color_exception_id",
                "status",
            ]
            writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(manifest["figures"])
        manifest["artifacts_complete"] = True
        if render:
            env = dict(os.environ, QUARTO_PYTHON=sys.executable)
            env["TYPST_FONT_PATHS"] = os.pathsep.join(
                sorted(
                    {
                        str(Path(font["path"]).parent)
                        for font in manifest["toolchain"]["font_audit"]["files"]
                    }
                    | {p for p in os.environ.get("TYPST_FONT_PATHS", "").split(os.pathsep) if p}
                )
            )
            for target in ("html", "typst"):
                args = ["quarto", "render", "atlas.qmd", "--to", target]
                run = subprocess.run(
                    args,
                    cwd=output,
                    env=env,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=180,
                )
                log = run.stdout + run.stderr
                (output / f"render-{target}.log").write_text(log, encoding="utf-8")
                if run.returncode or "Unable to resolve crossref" in log or render_warnings(log):
                    raise RuntimeError(f"Quarto {target} failed or warned; see render log")
            manifest["render_passed"] = all(
                (output / ("atlas." + ext)).exists() for ext in ("html", "pdf")
            )
            report["html"] = lint_html(output / "atlas.html")
            report["passed"] = report["passed"] and report["html"]["passed"]
            write_json(output / "editorial-report.json", report)
            manifest["editorial"]["report_sha256"] = digest(output / "editorial-report.json")
            manifest["editorial_checks_passed"] = report["passed"]
            if not report["passed"]:
                raise ValueError("Rendered HTML structural checks failed; see editorial report")
        for name, expected in manifest["sources_sha256"].items():
            if digest(contained(config.root, name)) != expected:
                raise ValueError(f"Source changed during build: {name}")
    except Exception as error:
        manifest["errors"].append(f"{type(error).__name__}: {error}")
    manifest["finished_at"] = datetime.now(UTC).isoformat()
    manifest["artifacts_sha256"] = {
        p.relative_to(output).as_posix(): digest(p) for p in output.rglob("*") if p.is_file()
    }
    write_json(output / "build_manifest.json", manifest)
    result = validate(output)
    write_json(output / "validation.json", result)
    return manifest
