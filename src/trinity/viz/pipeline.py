"""Read-only scientific inputs, isolated publication output and provenance."""

import csv
import importlib.metadata
import os
import platform
import shutil
import subprocess
import sys
import zipfile
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path

from . import diagrams
from .adapters import entanglement, recursion
from .export import placement, save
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
        "autoral_fonts_available": all(
            n in fonts for n in ("Michelangelus", "Courier Prime", "TeX Gyre Heros")
        ),
        "quarto": version_command(["quarto", "--version"]),
        "graphviz": version_command([diagrams.dot_executable() or "dot", "-V"]),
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
        for name in ("_quarto.yml", "_quarto-autoral.yml", "styles", "templates", "assets"):
            src = publication / name
            if src.is_dir():
                shutil.copytree(src, output / name)
            elif src.exists():
                shutil.copy2(src, output / name)
        blocks = [
            (publication / ("demo.qmd" if config.demo else "atlas.qmd")).read_text(encoding="utf-8")
        ]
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
                    paths = save(fig, output / "figures", spec)
                    generator = "src/trinity/viz/pipeline.py"
            relative = [p.relative_to(output).as_posix() for p in paths]
            record = {
                **asdict(spec),
                **placement(paths[0], spec.width_mm),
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
                    p.relative_to(output).as_posix(): placement(p, spec.width_mm) for p in paths
                },
            }
            manifest["figures"].append(record)
            blocks.append(
                ("\n{{< pagebreak >}}\n" if spec.family in {"recursion", "diagram"} else "")
                + f"\n## {spec.caption}\n\nVéase @{spec.id}.\n\n"
                f"![{spec.caption}]({relative[0]})"
                f'{{#{spec.id} fig-alt="{spec.alt}" width="{spec.width_mm}mm"}}\n'
            )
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
        (output / "atlas.qmd").write_text("\n".join(blocks), encoding="utf-8")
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
            for target in ("html", "typst"):
                args = ["quarto", "render", "atlas.qmd", "--to", target]
                if config.profile == "autoral":
                    args += ["--profile", "autoral"]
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
                if run.returncode or "Unable to resolve crossref" in log or "WARNING" in log:
                    raise RuntimeError(f"Quarto {target} failed or warned; see render log")
            manifest["render_passed"] = all(
                (output / ("atlas." + ext)).exists() for ext in ("html", "pdf")
            )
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
