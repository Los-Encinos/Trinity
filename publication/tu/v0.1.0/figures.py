"""TVS monochrome figures from archived TU pilot observations."""
# Long strings preserve complete scientific captions and provenance descriptions.
# ruff: noqa: E501

import os
import subprocess

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from extract import read, sha, write
from matplotlib import font_manager
from matplotlib.patches import Circle

LABELS = {
    "full": "Completa",
    "dirty": "Dirty-bit",
    "memo": "Memo",
    "sid": "SID",
    "sid_crc": "SID+CRC",
    "sid_no_reuse": "SID sin\nreutilizar",
    "fifo": "FIFO",
    "critical": "Crítica",
    "successors": "Sucesores",
    "milp": "MILP",
    "qcd": "QCD",
    "scalar": "Escalar",
    "linear": "Lineal",
    "heuristic": "Heurística",
    "softmax": "Softmax",
    "scan": "Escaneo",
    "bvh": "BVH",
    "compiled": "Compilada",
    "region_map": "Mapa/hash",
    "dijkstra": "Dijkstra",
    "hierarchical": "Jerárquica",
    "edf": "EDF",
    "weighted": "Valor/duración",
    "restart": "Reinicio",
    "checkpoint": "Checkpoint",
    "incremental": "Incremental",
}


def create(output, units, states, selected, comparisons, interactions, fonts):
    dest = output / "figures"
    dest.mkdir()
    registry = []
    for f in fonts:
        font_manager.fontManager.addfont(str(f))
    plt.rcParams.update(
        {
            "font.family": "TeX Gyre Heros",
            "font.size": 10,
            "axes.labelsize": 10,
            "axes.titlesize": 10.5,
            "xtick.labelsize": 9.5,
            "ytick.labelsize": 9.5,
            "legend.fontsize": 9.5,
            "text.color": "#050505",
            "axes.edgecolor": "#050505",
            "axes.labelcolor": "#050505",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.linewidth": 0.7,
            "savefig.facecolor": "white",
            "figure.facecolor": "white",
            "pdf.fonttype": 42,
            "svg.fonttype": "none",
            "lines.linewidth": 1,
        }
    )

    def save(fig, name, source, nature="empirical", notes=""):
        fig.savefig(dest / f"{name}.png", dpi=320)
        fig.savefig(dest / f"{name}.svg")
        plt.close(fig)
        registry.append(
            {
                "id": name,
                "nature": nature,
                "sources": source,
                "placement_width_mm": 155,
                "native_width_mm": 157.48,
                "minimum_label_pt": 9.5 * 155 / 157.48,
                "png_sha256": sha(dest / f"{name}.png"),
                "svg_sha256": sha(dest / f"{name}.svg"),
                "notes": notes,
            }
        )

    def subset(exp):
        return units[units.experiment == exp]

    def points(ax, exp, metric, controls, *, scale=1, xlabel="", horizontal=False):
        df = subset(exp)
        offsets = np.linspace(-0.13, 0.13, 5)
        for x, control in enumerate(controls):
            rows = df[df.control == control].sort_values("instance")
            values = rows[metric].to_numpy() * scale
            if horizontal:
                ax.scatter(
                    values,
                    x + offsets[: len(values)],
                    s=15,
                    facecolors="white",
                    edgecolors="black",
                    linewidths=0.7,
                    zorder=3,
                )
                ax.plot([values.mean()], [x], "D", color="black", markersize=4, zorder=4)
            else:
                ax.scatter(
                    x + offsets[: len(values)],
                    values,
                    s=15,
                    facecolors="white",
                    edgecolors="black",
                    linewidths=0.7,
                    zorder=3,
                )
                ax.plot([x], [values.mean()], "D", color="black", markersize=4, zorder=4)
        ticks = [LABELS.get(c, c) for c in controls]
        if horizontal:
            ax.set_yticks(range(len(controls)), ticks)
            ax.invert_yaxis()
            ax.set_xlabel(xlabel)
        else:
            ax.set_xticks(range(len(controls)), ticks)
            ax.set_ylabel(xlabel)
        ax.tick_params(length=3)

    fig, ax = plt.subplots(figsize=(6.2, 3.8), layout="constrained")
    y = np.arange(len(states))
    ax.barh(y, states.valid, height=0.62, color="white", edgecolor="black", label="Válidos")
    ax.barh(
        y,
        states.timeout,
        left=states.valid,
        height=0.62,
        color="white",
        edgecolor="black",
        hatch="////",
        label="TIMEOUT",
    )
    for i, row in states.iterrows():
        ax.text(row.planned + 2, i, f"{row.valid}/{row.planned}", va="center", fontsize=9.5)
    ax.set_yticks(y, states.experiment)
    ax.invert_yaxis()
    ax.set_xlim(0, 189)
    ax.set_xlabel("Intentos, incluidos calentamientos")
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.01), ncol=2, frameon=False)
    save(
        fig,
        "01-cobertura",
        ["data/coverage-summary.csv"],
        notes="Five independent instances per condition; attempts are not independent units.",
    )

    # A structural diagram uses arrows only inside the diagram, never as narrative.
    dot = """digraph G {
      graph [rankdir=LR,bgcolor="white",nodesep=.28,ranksep=.38,margin=0];
      node [shape=box,fontname="Arial",fontsize=12,margin=".11,.10",color="black",style="solid"];
      edge [color="black",arrowsize=.65];
      a[label="Instancia\npública"];
      b[label="Política\npropone"];
      c[label="Dominio\nadmite"];
      d[label="Resultado\nvalidado"];
      e[label="Eventos\nobservables"];
      f[label="Evaluador\nindependiente"];
      {rank=same;a;e;} {rank=same;d;f;}
      a->b->c->d; e->c; d->f; a->e[style=invis];
    }"""
    (dest / "02-arquitectura.dot").write_text(dot, encoding="utf-8")
    executable = os.environ.get("TRINITY_DOT", "C:/Program Files/Graphviz/bin/dot.exe")
    for suffix in ["svg", "png"]:
        subprocess.run(
            [
                executable,
                f"-T{suffix}",
                *(["-Gdpi=320"] if suffix == "png" else []),
                str(dest / "02-arquitectura.dot"),
                "-o",
                str(dest / f"02-arquitectura.{suffix}"),
            ],
            check=True,
        )
    from trinity.viz.editorial import diagram_placement

    placement = diagram_placement(dest / "02-arquitectura.svg", 140, 55, layout="simple")
    if placement["editorial_warnings"]:
        raise ValueError(placement)
    registry.append(
        {
            "id": "02-arquitectura",
            "nature": "conceptual, not experimental data",
            "sources": ["figures/02-arquitectura.dot"],
            "placement": placement,
        }
    )

    sample = selected["TU-P01"]
    dispatch = [x for x in sample["result"]["trace"] if x["kind"] == "dispatch"]
    pd.DataFrame(dispatch).to_csv(output / "data/p01-schedule.csv", index=False)
    fig, ax = plt.subplots(figsize=(6.2, 2.8), layout="constrained")
    for row in dispatch:
        ax.broken_barh(
            [(row["tick"], row["end"] - row["tick"])],
            (row["processor"] - 0.29, 0.58),
            facecolors="white",
            edgecolors="black",
            linewidth=0.65,
        )
        if row["end"] - row["tick"] >= 9:
            ax.text(
                (row["tick"] + row["end"]) / 2,
                row["processor"],
                str(int(row["task"][1:])),
                ha="center",
                va="center",
                fontsize=9.5,
            )
    ax.set_yticks(range(4), [f"P{i}" for i in range(4)])
    ax.invert_yaxis()
    ax.set_xlabel("Tiempo simulado (unidades del generador)")
    ax.set_ylabel("Procesador simulado")
    ax.set_xlim(0, max(x["end"] for x in dispatch) + 2)
    save(
        fig,
        "03-calendario",
        ["data/p01-schedule.csv", "evidence/TU-P01/illustration-instance.json"],
        notes="Instance 0, critical policy; labels omitted on narrow bars; full task IDs in CSV.",
    )

    controls = ["fifo", "critical", "successors", "sid", "sid_crc", "milp"]
    fig, ax = plt.subplots(figsize=(6.2, 3.4), layout="constrained")
    points(ax, "TU-P01", "makespan", controls, xlabel="Makespan (tiempo simulado)")
    ax.text(5, ax.get_ylim()[1] * 0.96, "n = 2", ha="center", fontsize=9.5)
    ax.set_title("Círculos: instancias · rombos: medias")
    save(
        fig,
        "04-planificacion",
        ["data/instance-means.csv"],
        notes="MILP has only two complete three-repeat groups; other controls have five.",
    )

    controls = ["full", "dirty", "memo", "sid", "sid_crc", "sid_no_reuse"]
    fig, axes = plt.subplots(1, 2, figsize=(6.2, 3.8), layout="constrained", sharey=True)
    points(
        axes[0],
        "TU-P02",
        "evaluations",
        controls,
        scale=1 / 21000,
        xlabel="Evaluaciones / 21000",
        horizontal=True,
    )
    points(
        axes[1], "TU-P02", "wall_s", controls, xlabel="Tiempo completo (s; log)", horizontal=True
    )
    axes[0].set_xlim(0.96, 1.006)
    axes[0].axvline(1, color="black", ls=":", lw=0.7)
    axes[1].set_xscale("log")
    axes[1].set_xticks([1, 3, 10, 30], ["1", "3", "10", "30"])
    axes[1].xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    axes[0].set_ylim(len(controls) - 0.5, -0.5)
    axes[0].set_title("(a) Trabajo")
    axes[1].set_title("(b) Coste real")
    save(
        fig,
        "05-incrementalidad",
        ["data/instance-means.csv"],
        notes="Points, not truncated bars; work uses declared 21000-operation full recomputation denominator.",
    )

    scores = pd.read_csv(output / "data/qcd-score-pairs.csv")
    fig, axes = plt.subplots(1, 2, figsize=(6.2, 2.5), layout="constrained")
    axes[0].plot([0, 1], [0, 1], ":", color="black", lw=0.8)
    axes[0].scatter(scores.coherent, scores.scalar, s=4, color="black", rasterized=True)
    axes[0].set(
        xlabel="Score coherente",
        ylabel="Score escalar",
        xlim=(0, 1),
        ylim=(0, 1),
        title="(a) Misma función y parámetros",
    )
    errors = scores.groupby("instance").absolute_error.max()
    axes[1].scatter(range(1, 6), errors, marker="o", color="black")
    axes[1].axhline(1e-10, ls="--", color="black", lw=0.8)
    axes[1].text(1.1, 1.3e-10, r"Tolerancia $10^{-10}$", fontsize=9.5)
    axes[1].set_yscale("symlog", linthresh=1e-17)
    axes[1].set(
        xlabel="Instancia",
        ylabel="Máximo error absoluto",
        title="(b) Comparación numérica",
    )
    axes[1].set_xticks(range(1, 6))
    axes[1].set_ylim(0, 1e-9)
    save(
        fig,
        "06-paridad-qcd",
        ["data/qcd-score-pairs.csv"],
        notes="2000 scores in five nested instances; no independent-score inference.",
    )

    controls = ["qcd", "scalar", "linear", "heuristic", "softmax"]
    fig, axes = plt.subplots(2, 1, figsize=(6.2, 4.5), layout="constrained")
    points(axes[0], "TU-P03-B", "regret", controls, xlabel="Regret por episodio")
    points(
        axes[1],
        "TU-P03-B",
        "worker_s",
        controls,
        scale=1000,
        xlabel="Tiempo interno (ms)",
    )
    axes[0].set_title("(a) Calidad de selección")
    axes[1].set_title("(b) Coste operativo")
    save(
        fig,
        "07-seleccion-qcd",
        ["data/instance-means.csv"],
        notes="Different QCD and linear training optimizers; five independent instances.",
    )

    geometry(output, selected["TU-P04-A"], save)

    fig, axes = plt.subplots(2, 1, figsize=(6.2, 4.5), layout="constrained")
    points(
        axes[0],
        "TU-P04-A",
        "amortized_query_s",
        ["scan", "bvh", "compiled", "region_map"],
        scale=1e6,
        xlabel="Coste (µs/consulta)",
    )
    axes[0].set_title("(a) Cobertura: incluye construcción y mantenimiento")
    points(
        axes[1],
        "TU-P04-B",
        "wall_s",
        ["dijkstra", "hierarchical"],
        xlabel="Tiempo completo (s)",
    )
    axes[1].set_title("(b) Rutas: igual coste medio validado, 11.408")
    save(
        fig,
        "09-espacio-rutas",
        ["data/instance-means.csv"],
        notes="Coverage: first 64-module uniform case; route cost equality is validated independently.",
    )

    controls = ["fifo", "edf", "weighted", "sid_crc", "milp"]
    df = subset("TU-P05").pivot(index="instance", columns="control", values="utility")
    gaps = df[controls].sub(df.milp, axis=0)
    gaps.to_csv(output / "data/p05-gaps-to-milp.csv")
    fig, ax = plt.subplots(figsize=(6.2, 2.9), layout="constrained")
    for x, c in enumerate(controls):
        ax.scatter(
            x + np.linspace(-0.13, 0.13, 5), gaps[c], facecolors="white", edgecolors="black", s=22
        )
        ax.plot(x, gaps[c].mean(), "D", color="black", markersize=4)
    ax.axhline(0, ls=":", color="black", lw=0.8)
    ax.set_xticks(range(5), [LABELS[c] for c in controls])
    ax.set_ylabel("Utilidad menos MILP (mismo caso)")
    save(
        fig,
        "10-contratos",
        ["data/p05-gaps-to-milp.csv"],
        notes="Small absolute gaps and low load; no implication of equal policies under congestion.",
    )

    controls = ["restart", "checkpoint", "incremental", "sid", "sid_crc", "sid_no_reuse"]
    fig, axes = plt.subplots(2, 1, figsize=(6.2, 4.5), layout="constrained")
    points(
        axes[0],
        "TU-P06",
        "wasted_work",
        controls,
        xlabel="W (trabajo simulado)",
    )
    points(axes[1], "TU-P06", "recovery_ticks", controls, xlabel="Recuperación (u. simuladas)")
    axes[0].set_title("(a) Trabajo perdido")
    axes[1].set_title("(b) Recuperación observada; cero censuras en este piloto")
    save(
        fig,
        "11-recuperacion",
        ["data/instance-means.csv"],
        notes="No conversion of simulated time to real seconds; censored cases would remain missing.",
    )

    df = subset("TU-T07")
    fig, axes = plt.subplots(
        1, 2, figsize=(6.2, 4.3), layout="constrained", gridspec_kw={"width_ratios": [1.2, 1]}
    )
    offsets = {
        "B0": (6, 10),
        "B1": (-2, -15),
        "C1": (4, -14),
        "C2": (5, 8),
        "C3": (-20, -14),
        "C4": (4, 7),
        "C5": (-20, 11),
        "C6": (4, -14),
    }
    for control, rows in df.groupby("control"):
        x, y = rows.policy_s.mean() * 1000, rows.utility.mean()
        axes[0].plot(x, y, "o", mfc="white", mec="black", ms=5)
        axes[0].annotate(
            control, (x, y), xytext=offsets[control], textcoords="offset points", fontsize=10
        )
    axes[0].set(
        xscale="log",
        xlabel="Tiempo de política (ms; log)",
        ylabel="Utilidad al horizonte",
        title="(a) Calidad y coste",
    )
    axes[0].set_ylim(80, 99)
    comps = [
        c
        for c in comparisons
        if c["experiment"] == "TU-T07"
        and c["metric"] == "utility"
        and c["baseline"] == "B0"
        and c["ci95"] is not None
    ]
    comps.sort(key=lambda c: c["variant"])
    for y, c in enumerate(comps):
        lo, hi = c["ci95"]
        x = c["estimate"]
        axes[1].errorbar(x, y, xerr=[[x - lo], [hi - x]], fmt="o", color="black", capsize=2, ms=4)
    axes[1].axvline(0, color="black", ls=":", lw=0.8)
    axes[1].set_yticks(range(len(comps)), [c["variant"] for c in comps])
    axes[1].invert_yaxis()
    axes[1].set(xlabel="Utilidad: variante menos B0", title="(b) Diferencia frente a B0")
    save(
        fig,
        "12-integral",
        ["data/instance-means.csv", "data/canonical-comparisons.json"],
        notes="C6 is not the largest mean; C5/C6 jointly alter geometry and recursion.",
    )

    requests = [
        ("TU-P01", "sid_crc"),
        ("TU-P02", "sid"),
        ("TU-P02", "sid_crc"),
        ("TU-P03", "scalar"),
        ("TU-P04-A", "compiled"),
        ("TU-P04-B", "hierarchical"),
        ("TU-P05", "sid_crc"),
        ("TU-P06", "sid_crc"),
        ("TU-T07", "C6"),
    ]
    fig, ax = plt.subplots(figsize=(6.2, 3.35), layout="constrained")
    plotted = []
    for exp, control in requests:
        c = next(
            x
            for x in comparisons
            if x["experiment"] == exp and x["metric"] == "wall_s" and x["variant"] == control
        )
        t = c["time_ratio"]
        y = len(plotted)
        x = t["estimate"]
        lo, hi = t["ci95"]
        ax.errorbar(x, y, xerr=[[x - lo], [hi - x]], fmt="o", color="black", capsize=2, ms=4)
        plotted.append({"experiment": exp, "variant": control, "baseline": c["baseline"], **t})
    ax.set_yticks(
        range(len(plotted)),
        [
            f"{x['experiment']} · {LABELS.get(x['variant'], x['variant']).replace(chr(10), ' ')}"
            for x in plotted
        ],
    )
    ax.invert_yaxis()
    ax.set_xscale("log")
    ax.axvline(1, color="black", ls=":", lw=0.8)
    ax.set_xlabel("Tiempo del control / tiempo de la variante (proceso completo)")
    ax.set_title("Menor que 1: la variante tarda más · IC 95 % exploratorio")
    write(output / "data/plotted-wall-ratios.json", plotted)
    save(
        fig,
        "13-coste-completo",
        ["data/plotted-wall-ratios.json"],
        notes="Paired geometric means, five instances, 10000 bootstrap draws; no pooling across domains.",
    )

    budgets = pd.DataFrame(read(output / "evidence/main-budgets.json"))
    budgets = budgets[budgets.prepared].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(6.2, 3.6), layout="constrained")
    for i, row in budgets.iterrows():
        x, y = row.official_projection_s / 3600, row.quadratic_overhead_scenario_s / 3600
        ax.plot([x, y], [i, i], color="black", lw=0.8)
        ax.plot(x, i, "o", color="black", ms=4)
        ax.plot(y, i, "x", color="black", ms=5)
    ax.set_yticks(range(len(budgets)), budgets.pilot)
    ax.invert_yaxis()
    ax.axvline(21.6, ls="--", color="black", lw=0.8)
    ax.text(21.3, 3.3, "21.6 h operativas", rotation=90, ha="right", va="center", fontsize=9.5)
    ax.set_xlim(0, 24)
    ax.set_xlabel("Horas proyectadas por campaña")
    ax.plot([], [], "o", color="black", label="Proyección oficial")
    ax.plot([], [], "x", color="black", label="Sensibilidad de archivo")
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1.01), ncol=2)
    save(
        fig,
        "14-presupuestos",
        ["evidence/main-budgets.json"],
        nature="engineering projection, not observed main campaign",
        notes="Sensitivity range is not a statistical confidence interval; eight prepared profiles only.",
    )
    write(output / "figure-manifest.json", registry)
    return registry


def geometry(output, sample, save):
    import pyvista as pv

    modules = sample["bundle"]["public"]["modules"]
    queries = np.array(sample["bundle"]["public"]["queries"][:2])
    plotter = pv.Plotter(off_screen=True, window_size=(1800, 1600))
    plotter.set_background("white")
    for module in modules:
        sphere = pv.Sphere(
            radius=module["radius"], center=module["center"], theta_resolution=18, phi_resolution=12
        )
        plotter.add_mesh(
            sphere,
            style="wireframe",
            color="black" if module["id"] == "m0" else "#a0a0a0",
            line_width=1.8 if module["id"] == "m0" else 0.6,
            lighting=False,
        )
    for q in queries:
        plotter.add_mesh(pv.Sphere(radius=0.18, center=q), color="black", lighting=False)
    plotter.view_isometric()
    plotter.enable_parallel_projection()
    plotter.reset_camera()
    plotter.camera.zoom(1.12)
    camera = {
        "position": list(plotter.camera.position),
        "focal_point": list(plotter.camera.focal_point),
        "view_up": list(plotter.camera.up),
        "parallel_scale": plotter.camera.parallel_scale,
        "parallel_projection": True,
    }
    path = output / "figures/08-pyvista-scene.png"
    plotter.screenshot(path)
    plotter.close()
    write(output / "data/p04-camera.json", camera)
    pd.DataFrame(
        [{**m, "x": m["center"][0], "y": m["center"][1], "z": m["center"][2]} for m in modules]
    ).drop(columns="center").to_csv(output / "data/p04-modules.csv", index=False)
    pd.DataFrame(queries, columns=["x", "y", "z"]).to_csv(
        output / "data/p04-queries.csv", index=False
    )
    fig, axes = plt.subplots(
        1, 2, figsize=(6.2, 3.4), layout="constrained", gridspec_kw={"width_ratios": [1, 1]}
    )
    axes[0].imshow(plt.imread(path))
    axes[0].axis("off")
    axes[0].set_title("(a) Instancia archivada · 64 módulos")
    q = queries[0]
    for module in modules:
        center = np.array(module["center"])
        r2 = module["radius"] ** 2 - (center[2] - q[2]) ** 2
        if r2 >= 0 and np.linalg.norm(center[:2] - q[:2]) < 6:
            axes[1].add_patch(
                Circle(
                    center[:2],
                    np.sqrt(r2),
                    fill=False,
                    edgecolor="black",
                    linewidth=1 if module["id"] == "m0" else 0.6,
                )
            )
            if module["id"] == "m0":
                axes[1].text(center[0] - 0.8, center[1] + 0.4, "m0", fontsize=10)
    axes[1].scatter(queries[:, 0], queries[:, 1], marker="+", color="black", s=55)
    for i, p in enumerate(queries):
        axes[1].annotate(f"q{i}", p[:2], xytext=(2, -15), textcoords="offset points", fontsize=10)
    axes[1].set(
        xlim=(q[0] - 3, q[0] + 3),
        ylim=(q[1] - 3, q[1] + 3),
        xlabel="x (unidades del generador)",
        ylabel="y (unidades del generador)",
        title=f"(b) Corte z = {q[2]:.5g}",
    )
    axes[1].set_aspect("equal")
    save(
        fig,
        "08-geometria",
        [
            "evidence/TU-P04-A/illustration-instance.json",
            "data/p04-camera.json",
            "data/p04-modules.csv",
            "data/p04-queries.csv",
        ],
        nature="archived input geometry, not a performance result",
        notes="First instance, initial revision, first two declared queries: center and boundary of m0; PyVista parallel projection plus analytical planar section.",
    )
