"""Source-backed exploratory summaries, paired intervals, figures and offline reports."""

from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from xml.sax.saxutils import escape

import numpy as np

from .audit import (
    ROOT,
    digest,
    inventory_artifacts,
    read_json,
    sha256,
    stable_seed,
    utc_now,
    write_json,
)


def archive_analysis_sources(root):
    """Keep final analysis code as a versioned overlay on the frozen experiment sources."""
    import zipfile

    paths = [ROOT / "pyproject.toml", ROOT / "uv.lock"]
    paths += list((ROOT / "src/trinity/qcd").glob("*.py"))
    paths += list((ROOT / "tests").glob("test_qcd_*.py"))
    paths += [
        p
        for p in (ROOT / "experiments/qcd").glob("*")
        if p.is_file() and p.suffix in {".py", ".md", ".json"}
    ]
    sources = {p.relative_to(ROOT).as_posix(): sha256(p) for p in sorted(paths)}
    version = digest(sources)
    archive = root / "analysis/sources" / f"{version}.zip"
    archive.parent.mkdir(parents=True, exist_ok=True)
    if not archive.exists():
        with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED) as output:
            for relative in sources:
                output.write(ROOT / relative, relative)
    record = {
        "sources": sources,
        "archive": archive.relative_to(root).as_posix(),
        "archive_sha256": sha256(archive),
        "version": version,
        "scope": "overlay on sources.zip; final analysis, orchestration and tests; "
        "does not replace frozen experimental sources",
    }
    write_json(root / "analysis/source_manifest.json", record)
    return record


def save_csv(path, rows):
    if not rows:
        Path(path).write_text("", encoding="utf-8")
        return
    fields = sorted(set().union(*(row.keys() for row in rows)))
    with Path(path).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow(
                {
                    k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v
                    for k, v in row.items()
                }
            )


def interval(values, seed, resamples=10000):
    values = np.asarray(values, dtype=float)
    if not len(values):
        return None, None, None
    mean = float(values.mean())
    if len(values) < 2:
        return mean, None, None
    rng = np.random.default_rng(seed)
    bootstrap = np.mean(rng.choice(values, (resamples, len(values)), replace=True), axis=1)
    lower, upper = np.quantile(bootstrap, [0.025, 0.975])
    return mean, float(lower), float(upper)


def _metric(row):
    return row.get(
        "quality_primary_name",
        row.get(
            "primary_metric",
            {"P3": "utility_per_attempt", "P4": "solved_fraction"}.get(
                row["problem_id"], "quality"
            ),
        ),
    )


def _stratum(row):
    return (
        row["problem_id"],
        row.get("phase", ""),
        row.get("library", row.get("family", "")),
        row.get("scenario_id", ""),
        str(row.get("n", "")),
        _metric(row),
    )


def analyze(run_dir):
    root = Path(run_dir).resolve()
    manifest = read_json(root / "manifest.json")
    output = root / "analysis"
    output.mkdir(exist_ok=True)
    all_rows = []
    for job_id, status in manifest["jobs"].items():
        path = root / "raw" / job_id / "rows.json"
        if status["status"] == "completed" and path.is_file():
            all_rows.extend(read_json(path))
    save_csv(output / "runs.csv", all_rows)
    # Unit first, then seeds/repetitions: never promote nested observations to independent N.
    values = defaultdict(list)
    timing = defaultdict(list)
    secondary = defaultdict(list)
    invalid = []
    for row in all_rows:
        if row.get("validity_status") in {"invalid", "fail"}:
            invalid.append(row)
            continue
        if row.get("measurement_role") == "warmup":
            continue
        q = row.get("quality_primary")
        if q is None or not math.isfinite(q):
            continue
        key = (*_stratum(row), row["variant_id"], row["independent_unit_id"])
        values[key].append(q)
        timing[key].append(row["wall_time_s"])
        if row.get("quality_secondary") is not None:
            secondary[key].append(row["quality_secondary"])
    means = {key: float(np.mean(v)) for key, v in values.items()}
    grouped = defaultdict(dict)
    for key, value in means.items():
        grouped[key[:-1]][key[-1]] = value
    aggregates = []
    for key, unit_values in sorted(grouped.items()):
        mean, lower, upper = interval(list(unit_values.values()), stable_seed("aggregate", key))
        aggregates.append(
            dict(
                zip(
                    ("problem_id", "phase", "family", "scenario_id", "n", "metric", "variant_id"),
                    key,
                    strict=True,
                )
            )
        )
        aggregates[-1].update(
            mean=mean,
            ci95_low=lower,
            ci95_high=upper,
            independent_n=len(unit_values),
            nested_n=sum(len(values[(*key, unit)]) for unit in unit_values),
            wall_time_mean_s=float(
                np.mean([np.mean(timing[(*key, unit)]) for unit in unit_values])
            ),
            secondary_mean=float(
                np.mean(
                    [
                        np.mean(secondary[(*key, unit)])
                        for unit in unit_values
                        if secondary[(*key, unit)]
                    ]
                )
            )
            if any(secondary[(*key, unit)] for unit in unit_values)
            else None,
        )
    contrasts = []
    controls = {(_stratum(row), row["variant_id"]): row.get("control_id") for row in all_rows}
    for key, unit_values in sorted(grouped.items()):
        stratum, variant = key[:-1], key[-1]
        control = controls.get((stratum, variant))
        if not control or control == variant:
            continue
        reference = grouped.get((*stratum, control), {})
        matched = sorted(set(unit_values) & set(reference))
        if not matched:
            continue
        differences = [unit_values[u] - reference[u] for u in matched]
        effect, lo, hi = interval(differences, stable_seed("contrast", key, control))
        ratios = [
            np.mean(timing[(*key, u)]) / np.mean(timing[(*stratum, control, u)]) for u in matched
        ]
        ratio, ratio_lo, ratio_hi = interval(ratios, stable_seed("time-ratio", key, control))
        contrasts.append(
            dict(
                zip(
                    ("problem_id", "phase", "family", "scenario_id", "n", "metric"),
                    stratum,
                    strict=True,
                )
            )
        )
        contrasts[-1].update(
            variant_id=variant,
            control_id=control,
            independent_n=len(matched),
            difference_variant_minus_control=effect,
            ci95_low=lo,
            ci95_high=hi,
            time_ratio=ratio,
            time_ratio_ci95_low=ratio_lo,
            time_ratio_ci95_high=ratio_hi,
            exploratory=True,
            multiplicity_adjusted=False,
        )
    save_csv(output / "aggregates.csv", aggregates)
    save_csv(output / "paired_contrasts.csv", contrasts)
    save_csv(output / "invalid_results.csv", invalid)
    coverage = []
    planned = read_json(root / "plan.json")["jobs"]
    for job in planned:
        coverage.append(
            {
                "job_id": job["job_id"],
                "problem_id": job["problem_id"],
                **manifest["jobs"][job["job_id"]],
            }
        )
    save_csv(output / "coverage.csv", coverage)
    resources = []
    for problem in ("P1", "P2", "P3", "P4", "P5"):
        measured = [r for r in all_rows if r["problem_id"] == problem]
        peaks = [r["job_peak_rss_bytes"] for r in measured if r.get("job_peak_rss_bytes")]
        resources.append(
            {
                "problem_id": problem,
                "observed_job_peak_rss_bytes": max(peaks) if peaks else None,
                "supervised_wall_s": manifest.get("spent_s", {}).get(problem, 0),
                "completed_jobs": sum(
                    r["problem_id"] == problem and r["status"] == "completed" for r in coverage
                ),
                "rss_scope": "fresh job process and descendants; paired arms share RSS",
            }
        )
    save_csv(output / "resources.csv", resources)
    result = {
        "created_utc": utc_now(),
        "campaign_status": manifest["status"],
        "raw_rows": len(all_rows),
        "resources": resources,
        "invalid_rows": len(invalid),
        "aggregates": aggregates,
        "contrasts": contrasts,
        "coverage": {
            problem: dict(
                (state, sum(r["problem_id"] == problem and r["status"] == state for r in coverage))
                for state in sorted({r["status"] for r in coverage})
            )
            for problem in ("P1", "P2", "P3", "P4", "P5")
        },
        "method": "10,000 percentile bootstrap resamples of independent units; paired contrasts",
        "failures": "Invalid scientific outputs excluded from effect estimation and listed; "
        "timeouts/missing jobs retained in coverage, never imputed as successes.",
        "source_manifest_sha256": sha256(root / "manifest.json"),
        "analysis_source_sha256": sha256(Path(__file__)),
    }
    write_json(output / "summary.json", result)
    return result


def _figures(root, summary):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update(
        {
            "font.size": 10,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.dpi": 120,
            "savefig.dpi": 180,
            "axes.titleweight": "bold",
        }
    )
    output = root / "analysis/figures"
    output.mkdir(exist_ok=True)
    figures = []

    def save(fig, name, caption, sources):
        fig.savefig(output / f"{name}.png", bbox_inches="tight")
        fig.savefig(output / f"{name}.svg", bbox_inches="tight")
        plt.close(fig)
        figures.append(
            {
                "name": name,
                "caption": caption,
                "sources": sources,
                "png": f"figures/{name}.png",
                "svg": f"figures/{name}.svg",
            }
        )

    scan_paths = sorted((root / "raw").glob("p1-scan-*/exact_scan.csv"))
    if scan_paths:
        scan_path = scan_paths[len(scan_paths) // 2]
        with scan_path.open(encoding="utf-8") as stream:
            scan = list(csv.DictReader(stream))
        fig, ax = plt.subplots(figsize=(8, 4.4), layout="constrained")
        for profile, style in zip(("C0", "C1", "C2", "C3"), ("-", "--", "-.", ":"), strict=True):
            selected = sorted(
                [
                    r
                    for r in scan
                    if r["profile"] == profile
                    and int(r["catalogue_size"]) == 3
                    and float(r["tau"]) == 1
                    and float(r["epsilon"]) == 0
                    and float(r["dephasing"]) == 0
                ],
                key=lambda r: float(r["phase"]),
            )
            ax.plot(
                [float(r["phase"]) for r in selected],
                [float(r["coherent_p0"]) for r in selected],
                style,
                label=profile,
            )
        ax.axhline(1 / 3, color=".3", linewidth=1, label="Mezcla: 1/3")
        ax.set(
            xlabel="Fase relativa (rad)",
            ylabel="Probabilidad P(C=0)",
            title="P1 · Interferencia exacta en una instancia",
            ylim=(-0.02, 0.72),
        )
        ax.legend(ncol=3)
        save(
            fig,
            "p1_phase",
            "Simulación exacta; instancia central de β. Las curvas pueden "
            "superponerse porque varias políticas preparan los mismos pesos. Interferencia "
            "no demuestra ventaja computacional.",
            [str(scan_path.relative_to(root))],
        )
    aggregates = summary["aggregates"]
    for problem, metric, label in (
        ("P1", "regret", "Regret de prueba (menor es mejor)"),
        ("P2", "brier", "Brier de prueba (menor es mejor)"),
    ):
        families = sorted(
            {
                r["family"]
                for r in aggregates
                if r["problem_id"] == problem and r["metric"] == metric
            }
        )
        for family in families:
            selected = [
                r
                for r in aggregates
                if r["problem_id"] == problem and r["metric"] == metric and r["family"] == family
            ]
            selected.sort(key=lambda r: r["mean"])
            fig, ax = plt.subplots(
                figsize=(8, max(4.5, 0.31 * len(selected))), layout="constrained"
            )
            for i, r in enumerate(selected):
                ax.plot(r["mean"], i, "o", color="#165a82")
                if r["ci95_low"] is not None:
                    ax.plot([r["ci95_low"], r["ci95_high"]], [i, i], color="#165a82")
            ax.set(
                yticks=range(len(selected)),
                yticklabels=[r["variant_id"] for r in selected],
                xlabel=label,
                title=f"{problem} · {family}: estimación e IC exploratorio 95 %",
            )
            ax.invert_yaxis()
            save(
                fig,
                f"{problem.lower()}_{family}_quality",
                "Primero se promedian inicializaciones "
                "dentro de cada dataset. Los intervalos remuestrean datasets independientes; "
                "no están ajustados por multiplicidad. N se conserva en aggregates.csv.",
                ["analysis/aggregates.csv"],
            )
    for problem in ("P3", "P4"):
        selected = [
            r
            for r in summary["contrasts"]
            if r["problem_id"] == problem
            and r["variant_id"]
            in {"h_memory", "h_regional", "tiered", "H-memory", "h_with_memory", "h_no_memory"}
        ]
        if not selected:
            selected = [r for r in summary["contrasts"] if r["problem_id"] == problem][:24]
        if not selected:
            continue
        groups = sorted({r["family"] for r in selected}) if problem == "P4" else [None]
        candidates = selected
        for group in groups:
            selected = [r for r in candidates if group is None or r["family"] == group]
            suffix = f"_{group}" if group is not None else ""
            fig, ax = plt.subplots(figsize=(8, max(4, 0.28 * len(selected))), layout="constrained")
            for i, r in enumerate(selected):
                ax.plot(r["difference_variant_minus_control"], i, "o", color="#165a82")
                if r["ci95_low"] is not None:
                    ax.plot([r["ci95_low"], r["ci95_high"]], [i, i], color="#165a82")
            ax.axvline(0, color=".3", linestyle="--", linewidth=1)
            ax.set(
                yticks=range(len(selected)),
                yticklabels=[
                    f"{r['family']} {r['scenario_id']} / {r['variant_id']}" for r in selected
                ],
                xlabel="Diferencia de calidad: variante menos control",
                title=f"{problem}{suffix} · Comparaciones pareadas (IC exploratorio 95 %)",
            )
            save(
                fig,
                f"{problem.lower()}_paired{suffix}",
                "Las diferencias se calculan sobre las mismas "
                "trayectorias o familias. Un empate en calidad no acredita equivalencia de coste. "
                "La tabla completa conserva todos los contrastes.",
                ["analysis/paired_contrasts.csv"],
            )
    for family in ("smooth", "localized", "multiscale"):
        selected = [r for r in aggregates if r["problem_id"] == "P5" and r["family"] == family]
        if not selected:
            continue
        fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
        for arm in sorted({r["variant_id"] for r in selected}):
            rows = sorted(
                [r for r in selected if r["variant_id"] == arm], key=lambda r: int(r["n"])
            )
            ax.plot(
                [int(r["n"]) ** 3 for r in rows],
                [r["wall_time_mean_s"] for r in rows],
                marker="o",
                label=arm,
            )
        ax.set(
            xscale="log",
            yscale="log",
            xlabel="Grados de libertad",
            ylabel="Tiempo total (s)",
            title=f"P5 · {family}: coste a precisión verificada",
        )
        ax.legend(ncol=2)
        save(
            fig,
            f"p5_{family}",
            "Medias de repeticiones temporales dentro de cada caso. "
            "Solo salidas que cumplen residual y error discreto; las fallidas permanecen en "
            "coverage.csv e invalid_results.csv. El caso suave es un autovector; multiscale "
            "aumenta tamaño y contenido espectral.",
            ["analysis/aggregates.csv"],
        )
    # Training trajectories: average initializations inside datasets before bands.
    for problem, family in (("P1", "beta"), ("P2", "beta"), ("P2", "xor")):
        unit_curves = defaultdict(list)
        sources = []
        for path in sorted(
            (root / "raw").glob(f"{problem.lower()}-{family}-d*-i*/joint-C2/training.csv")
        ):
            job = read_json(path.parent / "job.json")
            with path.open(encoding="utf-8") as stream:
                data = list(csv.DictReader(stream))
            if not data:
                continue
            curve = np.array([float(r["train_loss"]) for r in data])
            if problem == "P1":
                curve = 2 / 3 + curve
            unit_curves[job["dataset"]].append(curve)
            sources.append(str(path.relative_to(root)))
        if unit_curves:
            curves = np.stack([np.mean(v, axis=0) for v in unit_curves.values()])
            fig, ax = plt.subplots(figsize=(8, 4.3), layout="constrained")
            average = curves.mean(axis=0)
            ax.plot(np.arange(len(average)), average, label="joint-C2")
            if len(curves) >= 2:
                rng = np.random.default_rng(stable_seed("curve", problem, family))
                indices = rng.integers(0, len(curves), (10000, len(curves)))
                # Chunked by step to bound memory; fixed bootstrap units for whole trajectory.
                lo, hi = [], []
                for step in range(curves.shape[1]):
                    limits = np.quantile(curves[:, step][indices].mean(axis=1), [0.025, 0.975])
                    lo.append(limits[0])
                    hi.append(limits[1])
                ax.fill_between(np.arange(len(average)), lo, hi, alpha=0.2)
            ax.set(
                xlabel="Actualizaciones (evaluaciones en training.csv)",
                ylabel="Regret de entrenamiento" if problem == "P1" else "Brier de entrenamiento",
                title=f"{problem} · {family}: aprendizaje, N={len(curves)} datasets",
            )
            save(
                fig,
                f"{problem.lower()}_{family}_learning",
                "Media e IC bootstrap 95 % por dataset. Esta curva de entrenamiento no sustituye "
                "la evaluación de prueba; se conserva el historial completo de todos los brazos.",
                sources,
            )
    p2 = [r for r in aggregates if r["problem_id"] == "P2" and r["metric"] == "brier"]
    for family in sorted({r["family"] for r in p2}):
        selected = [r for r in p2 if r["family"] == family]
        fig, ax = plt.subplots(figsize=(10, 5.4), layout="constrained")
        for i, row in enumerate(selected):
            ax.scatter(
                row["wall_time_mean_s"],
                row["mean"],
                marker=("o", "s", "^", "D")[i // 5],
                color=plt.get_cmap("tab20")(i),
                label=row["variant_id"],
            )
        ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8)
        ax.set(
            xlabel="Tiempo medio por entrenamiento y evaluación (s)",
            ylabel="Brier de prueba",
            title=f"P2 · {family}: calidad y coste observado",
        )
        save(
            fig,
            f"p2_{family}_cost",
            "Cada punto representa un brazo, promediado primero por "
            "dataset. Véanse los intervalos de calidad y los costes exactos en las tablas.",
            ["analysis/aggregates.csv"],
        )
        fig, ax = plt.subplots(figsize=(8, 5), layout="constrained")
        indices = np.arange(len(selected))
        ax.plot(indices, [r["mean"] for r in selected], "o-", label="Prueba ID")
        ax.plot(indices, [r["secondary_mean"] for r in selected], "s--", label="Prueba OOD")
        ax.set(
            xticks=indices,
            xticklabels=[r["variant_id"] for r in selected],
            ylabel="Brier",
            title=f"P2 · {family}: generalización y cambio de distribución",
        )
        plt.setp(ax.get_xticklabels(), rotation=60, ha="right")
        ax.legend()
        save(
            fig,
            f"p2_{family}_ood",
            "ID y OOD son conjuntos separados, generados antes de "
            "entrenar. Se evalúan parámetros congelados; se muestran medias sin IC.",
            ["analysis/aggregates.csv"],
        )
    all_rows = []
    for path in (root / "raw").glob("*/rows.json"):
        all_rows.extend(read_json(path))
    p3 = [
        r for r in all_rows if r["problem_id"] == "P3" and r.get("scenario_id") == "b32-ttl16-none"
    ]
    if p3:
        arms = sorted({r["variant_id"] for r in p3})
        fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), layout="constrained")
        for ax, metric, title in zip(
            axes,
            ("wall_time_s", "messages_total"),
            ("Tiempo por trayectoria (s)", "Mensajes por trayectoria"),
            strict=True,
        ):
            ax.boxplot(
                [[r[metric] for r in p3 if r["variant_id"] == arm] for arm in arms],
                tick_labels=arms,
                orientation="horizontal",
            )
            ax.set(xlabel=title)
        save(
            fig,
            "p3_messages",
            "Distribuciones entre trayectorias, escenario bloque32/TTL16. "
            "Los mensajes son lógicos; referencias con/sin señal no implementan mediación.",
            ["analysis/runs.csv"],
        )
    p4 = [
        r
        for r in aggregates
        if r["problem_id"] == "P4"
        and r["variant_id"] in {"h_regional", "flat_cache"}
        and "d4-c8-t2-high-favorable" in r["scenario_id"]
    ]
    if p4:
        fig, ax = plt.subplots(figsize=(8, 4.4), layout="constrained")
        for library in sorted({r["family"] for r in p4}):
            selected = {r["variant_id"]: r for r in p4 if r["family"] == library}
            if len(selected) == 2:
                ax.scatter(
                    selected["flat_cache"]["wall_time_mean_s"],
                    selected["h_regional"]["wall_time_mean_s"],
                    label=library,
                    s=55,
                )
        upper = max(r["wall_time_mean_s"] for r in p4) * 1.1
        ax.plot([0, upper], [0, upper], "--", color=".4")
        ax.set(
            xlabel="Plano con caché (s)",
            ylabel="H regional (s)",
            title="P4 · Coste con capacidad y caché equiparadas",
        )
        ax.legend()
        save(
            fig,
            "p4_cost",
            "Medias por biblioteca y familias independientes. La diagonal "
            "marca igualdad; las tablas contienen todas las escalas y problemas no resueltos.",
            ["analysis/aggregates.csv"],
        )
    p5 = [
        r
        for r in all_rows
        if r["problem_id"] == "P5" and r.get("measurement_role") == "measurement"
    ]
    if p5:
        fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
        for arm in sorted({r["variant_id"] for r in p5}):
            rows = [r for r in p5 if r["variant_id"] == arm]
            ax.scatter(
                [r["wall_time_s"] for r in rows],
                [max(r["quality_primary"], 1e-18) for r in rows],
                label=arm,
                alpha=0.6,
            )
        ax.axhline(1e-10, color=".3", linestyle="--")
        ax.set(
            xscale="log",
            yscale="log",
            xlabel="Tiempo total (s)",
            ylabel="Residual relativo",
            title="P5 · Precisión alcanzada y coste por intento",
        )
        ax.legend(ncol=2)
        save(
            fig,
            "p5_error_time",
            "Cada punto es un intento temporal de una familia/malla. "
            "Se incluyen fallos numéricos con salida. La línea indica la tolerancia de residual.",
            ["analysis/runs.csv"],
        )
    continuous = sorted(
        [r for r in aggregates if r["problem_id"] == "P5" and r["family"] == "continuous"],
        key=lambda r: int(r["n"]),
    )
    if continuous:
        h = np.array([1 / (int(r["n"]) + 1) for r in continuous])
        error = np.array([r["secondary_mean"] for r in continuous])
        fig, ax = plt.subplots(figsize=(8, 4.5), layout="constrained")
        ax.loglog(h, error, "o-", label="Error frente a solución continua")
        ax.loglog(h, error[-1] * (h / h[-1]) ** 2, "--", label="Referencia proporcional a h²")
        ax.set(
            xlabel="Paso de malla h",
            ylabel="Error relativo",
            title="P5 · Convergencia espacial del caso continuo",
        )
        ax.legend()
        save(
            fig,
            "p5_continuous",
            "La referencia h² se ancla en la malla más fina. "
            "Este error incluye discretización y se distingue del residual del solver. "
            "Es una verificación manufacturada, no una muestra de operadores generales.",
            ["analysis/aggregates.csv"],
        )
    write_json(output / "sources.json", figures)
    return figures


def report(run_dir):
    root = Path(run_dir).resolve()
    summary = analyze(root)
    analysis_sources = archive_analysis_sources(root)
    figures = _figures(root, summary)
    manifest = read_json(root / "manifest.json")
    provenance = read_json(root / "provenance.json")
    certificate = read_json(root / "conformity/certificate.json")
    lines = [
        "# Trinity QCD: evaluación exploratoria reproducible",
        "",
        f"Campaña: `{root.name}`. Protocolo 0.2.0; formalización 0.3.0.",
        "",
        "## Estado y alcance",
        "",
        f"Estado de ejecución: **{manifest['status']}**. Puerta de conformidad: "
        f"**{'aprobada' if certificate['pass'] else 'fallida'}**. "
        f"Se conservaron {summary['raw_rows']} filas de resultados y "
        f"{summary['invalid_rows']} salidas científicamente inválidas o fuera de tolerancia.",
        "",
        "Los datos son simulaciones clásicas exactas, muestreadas y numéricas. "
        "La campaña es exploratoria; los intervalos no convierten sus comparaciones en "
        "pruebas confirmatorias. No contiene mediciones de hardware cuántico.",
        "",
        "| Problema | Completados | Fallidos | No ejecutados |",
        "|---|---:|---:|---:|",
    ]
    for problem, counts in summary["coverage"].items():
        lines.append(
            f"| {problem} | {counts.get('completed', 0)} | {counts.get('failed', 0)} | "
            f"{sum(v for k, v in counts.items() if k not in {'completed', 'failed'})} |"
        )
    lines += [
        "",
        "Completado significa que el proceso produjo resultados; su validez numérica "
        "se registra por separado. Los límites, interrupciones y errores se conservan por "
        "identificador en [coverage.csv](coverage.csv).",
        "",
        "## Resultados observados",
        "",
    ]
    for problem in ("P1", "P2", "P3", "P4", "P5"):
        rows = [r for r in summary["aggregates"] if r["problem_id"] == problem]
        lines += [f"### {problem}", ""]
        if not rows:
            lines += ["Sin estimaciones válidas disponibles. Véase el registro de cobertura.", ""]
            continue
        main = [
            r
            for r in rows
            if r["variant_id"]
            in {
                "joint-C2",
                "h_memory",
                "h_no_memory",
                "h_regional",
                "tiered",
                "h_diag",
                "h_coarse",
                "flat_diag",
                "flat_coarse",
                "jacobi",
                "classical-mlp",
                "best-fixed",
            }
        ]
        if not main:
            main = rows[:12]
        lines += [
            "| Familia / escenario | Variante | Métrica | Media | IC 95 % | N independiente |",
            "|---|---|---|---:|---|---:|",
        ]
        for r in main:
            ci = (
                "no estimable (N=1)"
                if r["ci95_low"] is None
                else (f"[{r['ci95_low']:.6g}, {r['ci95_high']:.6g}]")
            )
            label = f"{r['family']} {r['scenario_id']} {r['n']}".strip()
            lines.append(
                f"| {label} | {r['variant_id']} | {r['metric']} | {r['mean']:.6g} | "
                f"{ci} | {r['independent_n']} |"
            )
        interpretation = {
            "P1": "El óptimo 2/3 y la respuesta a fase son referencias de corrección. "
            "El regret de prueba mide aprendizaje; la mejora contextual debe compararse "
            "con best-fixed, y no únicamente con 1/3. El barrido que usa pesos analíticos "
            "no constituye aprendizaje.",
            "P2": "Brier menor indica mejor predicción probabilística en estos generadores. "
            "La tabla completa incluye OOD. El control scalar evalúa la misma función "
            "en un ordenador clásico; el MLP tiene 13 parámetros frente a 12 del modelo "
            "QCD, sin garantía de igual capacidad expresiva. Un fallo de generalización "
            "puede involucrar datos, optimización y ansatz.",
            "P3": "La información autorizada y su retención pueden cambiar la utilidad. "
            "Solo H frente al coordinador plano con igual información y memoria aísla "
            "la organización. Los empates se informan como empates en estas trayectorias.",
            "P4": "Todos los brazos usan la misma búsqueda de coste uniforme. Los efectos "
            "medidos corresponden a mediación, caché y composición. Las cotas de "
            "optimalidad se limitan a los casos con oráculo exhaustivo; los problemas "
            "no resueltos cuentan en el denominador.",
            "P5": "Se exige residual relativo <=1e-10 y error discreto <=1e-8. La prueba "
            "continuous tiene error de discretización y se interpreta aparte. El seno "
            "suave es un autovector: su bajo número de iteraciones no prueba escalabilidad "
            "en problemas generales. La capacidad gruesa es compartida con el control plano.",
        }[problem]
        lines += ["", interpretation, ""]
        lines += _observed_findings(problem, rows)
        relevant = [
            r
            for r in summary["contrasts"]
            if r["problem_id"] == problem
            and r["variant_id"] in {"joint-C2", "h_memory", "h_regional", "h_coarse"}
        ]
        if relevant:
            lines += ["Contrastes principales observados (variante menos control):", ""]
            if problem in {"P3", "P4", "P5"}:
                ties = sum(abs(r["difference_variant_minus_control"]) <= 1e-10 for r in relevant)
                ratios = [r["time_ratio"] for r in relevant]
                lines += [
                    f"En {ties} de {len(relevant)} estratos, la diferencia de calidad "
                    "tiene magnitud <=1e-10. Esta igualdad numérica de las medias "
                    "observadas no prueba equivalencia general. Los cocientes de tiempo "
                    f"variante/control van de {min(ratios):.4g} a {max(ratios):.4g}; "
                    "un cociente mayor que uno indica mayor coste de la variante.",
                    "",
                ]
            for r in relevant:
                lines.append(
                    f"- {r['family']} {r['scenario_id']} {r['n']}: "
                    f"{r['variant_id']} frente a {r['control_id']}, "
                    f"diferencia {r['difference_variant_minus_control']:.6g}; "
                    f"cociente de tiempos {r['time_ratio']:.4g}; N={r['independent_n']}."
                )
            lines.append("")
        for figure in figures:
            if figure["name"].startswith(problem.lower()):
                lines += [f"![{figure['name']}]({figure['png']})", "", figure["caption"], ""]
    seconds = sum(manifest.get("spent_s", {}).values()) + manifest.get("verification_wall_s", 0)
    lines += [
        "## Coste y límites de inferencia",
        "",
        "| Problema | Tiempo supervisado (s) | Máximo RSS observado (MiB) |",
        "|---|---:|---:|",
    ]
    for resource in summary["resources"]:
        peak = resource["observed_job_peak_rss_bytes"]
        memory = f"{peak / 2**20:.3f}" if peak is not None else "sin medición"
        lines.append(
            f"| {resource['problem_id']} | {resource['supervised_wall_s']:.3f} | {memory} |"
        )
    lines += [
        "",
        f"Tiempo supervisado acumulado de experimentos y conformidad: {seconds:.3f} s. "
        "Incluye arranque de procesos; el tiempo por brazo dentro de un bloque pareado "
        "se informa por separado. El RSS observado se muestrea cada 25 ms: es un máximo "
        "observado, no garantía de capturar todo pico instantáneo. El RSS de bloques "
        "compartidos no se atribuye a cada brazo.",
        "",
        "Los tiempos describen esta máquina local y su carga durante la campaña; "
        "no se impuso exclusividad del equipo ni afinidad de CPU. Las repeticiones "
        "y el orden rotativo reducen algunos efectos de ejecución, sin eliminar "
        "esa limitación de las comparaciones temporales.",
        "",
        "Los bytes de mensajes son serialización lógica local. No representan red física. "
        "Los conteos de puertas/depth/ancillas permanecen nulos cuando no existe una "
        "síntesis a puertas elementales; aplicar matrices densas no mide coste de hardware.",
        "",
        "Los IC remuestrean datasets, trayectorias o familias; las inicializaciones y "
        "repeticiones temporales se promedian dentro de esas unidades. No se asigna un "
        "IC de generalización a una única familia/malla. Las comparaciones son exploratorias "
        "y no ajustadas por multiplicidad. Las salidas inválidas quedan fuera de estimaciones "
        "de efecto, con cobertura explícita; esa exclusión limita cualquier comparación.",
        "",
        "## Reproducibilidad y auditoría",
        "",
        f"Python: `{provenance['python'].splitlines()[0]}`. "
        f"Hash de fuentes: `{provenance['sources_hash']}`.",
        "",
        "El directorio superior conserva config.json, plan.json, manifest.json, "
        "provenance.json, sources.zip, el árbol congelado snapshot y los artefactos raw. "
        "La fuente de cada gráfica aparece en figures/sources.json. Las tablas completas "
        "son runs.csv, aggregates.csv y paired_contrasts.csv.",
        "",
        f"Las fuentes finales de análisis y auditoría se conservan por separado en "
        f"{analysis_sources['archive']}; su inventario está en analysis/source_manifest.json. "
        "Para regenerar esta presentación, superponga ese archivo sobre una extracción de "
        "sources.zip, instale el entorno bloqueado y ejecute el comando report. El archivo "
        "original de fuentes científicas permanece intacto.",
        "",
        "```powershell",
        f'uv run --locked python -m trinity.qcd audit --run "{root}"',
        f'uv run --locked python -m trinity.qcd reproduce --run "{root}" '
        "--output results/qcd_replay --job <job_id>",
        "```",
        "",
        "## Conclusiones y pendientes",
        "",
        "La conformidad matemática, la generalización estadística y la eficiencia son "
        "criterios distintos. Los contrastes anteriores delimitan los efectos observados "
        "a las configuraciones ejecutadas. Ninguno demuestra aceleración cuántica. "
        "Una ventaja atribuible a geometría, H o recursión exige persistir frente a "
        "controles con la misma capacidad, información y presupuesto.",
        "",
        "Paseos, H cuántica, adaptación online, hardware y una construcción geométrica "
        "general permanecen fuera de esta campaña según el alcance acordado. "
        "Los casos no ejecutados tienen su causa registrada; no constituyen resultados negativos.",
        "",
        "Las mejoras siguientes son hipótesis para otra campaña: aumentar datasets y "
        "reservar generadores externos para distinguir variación muestral de limitación "
        "del ansatz; estudiar mediación con latencia de red real y topologías variables; "
        "ampliar bibliotecas de composición manteniendo el mismo buscador y caché; "
        "y evaluar Poisson con operadores heterogéneos y referencias planas de igual "
        "capacidad. Deben fijarse nuevos presupuestos y criterios antes de observar sus "
        "resultados. No se presentan como mejoras ya demostradas.",
        "",
    ]
    checks = root / "final_checks/completion.json"
    if checks.is_file():
        import xml.etree.ElementTree as ET

        completed = read_json(checks)
        replay = completed["reproduction"]
        lines += [
            "## Verificaciones posteriores a la campaña",
            "",
            f"Código de salida de la regresión completa: {completed['regression_exit_code']}. "
            "El detalle y los conteos están en final_checks/junit.xml y regression.log.",
            "",
            "| Trabajo seleccionado antes del cierre | Reproducción numérica |",
            "|---|---|",
        ]
        junit = root / "final_checks/junit.xml"
        if junit.is_file():
            tree = ET.parse(junit)
            suites = list(tree.iter("testsuite"))
            counts = {
                key: sum(int(s.get(key, 0)) for s in suites)
                for key in ("tests", "failures", "errors", "skipped")
            }
            passed = counts["tests"] - counts["failures"] - counts["errors"] - counts["skipped"]
            # Insert before the replay table so prose does not interrupt table rows.
            lines[-2:-2] = [
                f"Regresión completa: {passed} aprobadas, {counts['failures']} fallidas, "
                f"{counts['errors']} errores y {counts['skipped']} omitidas.",
                "",
                *[
                    f"Prueba omitida: {node.get('message', node.text or '')}"
                    for node in tree.iter("skipped")
                ],
                "",
            ]
        for item in replay:
            outcome = item.get("result", {}).get("pass", item.get("status", "sin resultado"))
            lines.append(f"| {item['job']} | {outcome} |")
        lines += [
            "",
            "La reproducción cubre cinco trabajos preseleccionados, "
            "uno por problema; no valida por reejecución todos los trabajos.",
            "",
        ]
    recoveries = sorted(root.glob("recovery_*.json"))
    if recoveries:
        lines += [
            "## Incidencias operativas",
            "",
            "Se recuperó una actualización del manifiesto tras un rechazo de reemplazo "
            "atómico en Windows. Se contrastó el estado temporal con el supervisor y "
            "los resultados existentes, sin repetir ni cambiar el experimento. "
            "El registro recovery_*.json identifica los hashes y la corrección de "
            "reintentos acotados en la orquestación. Las fuentes científicas congeladas "
            "permanecieron intactas.",
            "",
        ]
    lines += [
        "Convención de registros: P3/P4 usan shots_total=0 para ausencia de shots; "
        "las otras simulaciones exactas usan null cuando no aplica. Ninguno de esos "
        "valores representa mediciones de hardware. Esta diferencia de serialización "
        "no interviene en las estimaciones de calidad o coste.",
        "",
    ]
    markdown = "\n".join(lines)
    destination = root / "analysis/report.md"
    destination.write_text(markdown, encoding="utf-8")
    _pdf(root / "analysis/report.pdf", lines, root / "analysis")
    inventory_artifacts(root)
    return {
        "report_markdown": str(destination),
        "report_pdf": str(root / "analysis/report.pdf"),
        "figures": len(figures),
        "status": manifest["status"],
    }


def _observed_findings(problem, rows):
    """State measured effects without turning descriptive thresholds into inference."""
    lines = []
    if problem in {"P1", "P2"}:
        for family in sorted({r["family"] for r in rows}):
            arms = {r["variant_id"]: r for r in rows if r["family"] == family}
            joint, fixed = arms.get("joint-C2"), arms.get("best-fixed")
            if not joint or not fixed:
                continue
            difference = joint["mean"] - fixed["mean"]
            lines += [
                f"Observado en {family}: joint-C2 = {joint['mean']:.6g}, "
                f"best-fixed = {fixed['mean']:.6g}; diferencia descriptiva "
                f"{difference:.6g} (menor es mejor). N={joint['independent_n']} datasets.",
                "",
            ]
            if problem == "P1":
                lines += [
                    "Objetivos exploratorios sobre medias: regret <=0.005 "
                    f"{'alcanzado' if joint['mean'] <= 0.005 else 'no alcanzado'}; "
                    "ganancia frente a fijo >=0.005 "
                    f"{'alcanzada' if -difference >= 0.005 else 'no alcanzada'}. "
                    "Estos umbrales no prueban significación ni ventaja de arquitectura.",
                    "",
                ]
            for name in ("executor-flat", "executor-scalar", "classical-mlp"):
                if name in arms:
                    delta = joint["mean"] - arms[name]["mean"]
                    lines += [
                        f"Frente a {name}, diferencia de medias = {delta:.6g}. "
                        f"Tiempo medio joint-C2 = {joint['wall_time_mean_s']:.6g} s; "
                        f"control = {arms[name]['wall_time_mean_s']:.6g} s.",
                        "",
                    ]
            if problem == "P2":
                lines += [
                    f"Brier OOD observado: joint-C2 = {joint['secondary_mean']:.6g}; "
                    f"best-fixed = {fixed['secondary_mean']:.6g}. "
                    "La ordenación se limita a estos generadores y presupuestos.",
                    "",
                ]
    if problem == "P5":
        continuous = sorted(
            [r for r in rows if r["family"] == "continuous"], key=lambda r: int(r["n"])
        )
        if continuous:
            lines += [
                "Verificación continua independiente:",
                "",
                "| n | Error relativo frente a solución continua | Orden entre mallas |",
                "|---:|---:|---:|",
            ]
            previous = None
            for item in continuous:
                n, error = int(item["n"]), item["secondary_mean"]
                order = "no estimable"
                if previous is not None:
                    old_n, old_error = previous
                    order = f"{math.log(old_error / error) / math.log((n + 1) / (old_n + 1)):.5g}"
                lines.append(f"| {n} | {error:.7g} | {order} |")
                previous = (n, error)
            lines += [
                "",
                "El orden describe este seno manufacturado; no establece "
                "convergencia uniforme para otros coeficientes o geometrías.",
                "",
            ]
        for family in ("smooth", "localized", "multiscale"):
            cases = [r for r in rows if r["family"] == family and r["n"]]
            if not cases:
                continue
            largest = max(int(r["n"]) for r in cases)
            arms = {r["variant_id"]: r for r in cases if int(r["n"]) == largest}
            if {"jacobi", "flat_coarse", "h_coarse"} <= arms.keys():
                costs = "; ".join(
                    f"{name} = {arms[name]['wall_time_mean_s']:.6g} s"
                    for name in ("jacobi", "flat_coarse", "h_coarse")
                )
                lines += [
                    f"Observado en {family}, n={largest}: {costs}. "
                    "Son medias de repeticiones del mismo caso, no muestras independientes "
                    "de una población de operadores. Menos iteraciones no garantiza menos "
                    "tiempo total; los historiales y conteos completos están en raw y runs.csv.",
                    "",
                ]
    return lines


def _pdf(path, lines, base):
    import re

    import matplotlib
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (
        CondPageBreak,
        Image,
        Paragraph,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )

    styles = getSampleStyleSheet()
    fonts = Path(matplotlib.get_data_path()) / "fonts/ttf"
    pdfmetrics.registerFont(TTFont("QCDSans", str(fonts / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("QCDSansBold", str(fonts / "DejaVuSans-Bold.ttf")))
    for name in ("Normal", "Heading1", "Heading2", "Heading3"):
        styles[name].fontName = "QCDSans" if name == "Normal" else "QCDSansBold"
    styles["Normal"].fontSize = 9
    styles["Normal"].leading = 13
    story, table, code = [], [], False

    def flush_table():
        if not table:
            return
        cells = [[Paragraph(escape(cell), styles["Normal"]) for cell in row] for row in table]
        width = 6.7 * inch / len(cells[0])
        t = Table(cells, colWidths=[width] * len(cells[0]), repeatRows=1, hAlign="LEFT")
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e5edf2")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                    ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.grey),
                ]
            )
        )
        story.extend([t, Spacer(1, 10)])
        table.clear()

    for line in lines:
        if line.startswith("|"):
            if not line.startswith("|---"):
                table.append([cell.strip() for cell in line.strip("|").split("|")])
            continue
        flush_table()
        if line.startswith("```"):
            code = not code
            continue
        if not line:
            if not (
                story
                and isinstance(story[-1], Paragraph)
                and story[-1].style.name.startswith("Heading")
            ):
                story.append(Spacer(1, 6))
        elif line.startswith("!["):
            relative = line.split("](", 1)[1][:-1]
            from PIL import Image as PILImage

            with PILImage.open(base / relative) as im:
                ratio = im.height / im.width
            width = min(6.7 * inch, 8.5 * inch / ratio)
            story.append(Image(str(base / relative), width=width, height=width * ratio))
        else:
            level = len(line) - len(line.lstrip("#"))
            if level:
                story.append(CondPageBreak(110))
            style = styles[f"Heading{min(level, 3)}"] if level else styles["Normal"]
            text = line[level:].strip() if level else line
            text = re.sub(r"\[([^]]+)\]\(([^)]+)\)", r"\1 (\2)", text)
            if code:
                # Keep commands in Markdown for copying; wrap paths in PDF without clipping.
                text = text.replace("\\", "\\ ").replace("/", "/ ")
            story.append(Paragraph(escape(text.replace("**", "").replace("`", "")), style))
    flush_table()
    document = SimpleDocTemplate(
        str(path),
        title="Trinity QCD: evaluación exploratoria",
        author="Trinity research",
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
    )

    def footer(canvas, doc):
        canvas.setFont("Helvetica", 8)
        canvas.drawString(0.75 * inch, 0.35 * inch, "Trinity QCD | simulación exploratoria")
        canvas.drawRightString(7.5 * inch, 0.35 * inch, str(doc.page))

    document.build(story, onFirstPage=footer, onLaterPages=footer)
