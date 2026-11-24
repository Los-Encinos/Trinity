"""TVS monochrome figures with source tables; scientific runs are never launched."""
# ruff: noqa: E501

import shlex
import subprocess
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, Rectangle
from matplotlib.path import Path as PlotPath

LABELS = {
    "fifo": "FIFO",
    "critical": "Ruta crítica",
    "successors": "Sucesores",
    "sid": "SID",
    "sid_crc": "SID+CRC",
    "milp": "MILP",
    "full": "Completa",
    "dirty": "Dirty-bit",
    "memo": "Memo",
    "sid_no_reuse": "SID sin reúso",
    "qcd": "QCD coherente",
    "scalar": "QCD escalar",
    "linear": "Lineal",
    "heuristic": "Heurístico",
    "softmax": "Softmax",
    "scan": "Escaneo",
    "bvh": "BVH",
    "compiled": "Compilado",
    "region_map": "Mapa espacial",
    "dijkstra": "Dijkstra",
    "hierarchical": "Jerárquico",
    "edf": "EDF",
    "weighted": "Valor/duración",
    "restart": "Reinicio",
    "checkpoint": "Checkpoint",
    "incremental": "Incremental",
}


def spatial_scene(public, destination):
    """Render archived geometry with original Heros labels and explicit view limits."""
    import pyvista as pv
    import vtk

    font_file = subprocess.check_output(
        ["kpsewhich", "texgyreheros-regular.otf"], text=True, encoding="utf-8"
    ).strip()
    if not Path(font_file).is_file():
        raise ValueError("original Heros font required for the geometric figure")
    modules = public["modules"][:64]
    centers = np.array([m["center"] for m in modules])
    radii = np.array([m["radius"] for m in modules])[:, None]
    lower, upper = (centers - radii).min(axis=0), (centers + radii).max(axis=0)
    bounds = tuple(v for pair in zip(lower, upper, strict=True) for v in pair)
    plot = pv.Plotter(off_screen=True, window_size=(1500, 900))
    plot.set_background("white")
    for module in modules:
        sphere = pv.Sphere(
            radius=module["radius"], center=module["center"], theta_resolution=16, phi_resolution=16
        )
        plot.add_mesh(sphere, color="gray", opacity=0.18, show_edges=True, edge_color="black")
    queries = np.asarray(public["queries"], dtype=float)
    inside = np.all((queries >= lower) & (queries <= upper), axis=1)
    if inside.any():
        plot.add_points(queries[inside], color="black", point_size=7, render_points_as_spheres=True)
    plot.view_isometric()
    plot.reset_camera(bounds=bounds)
    axes = plot.show_bounds(
        bounds=bounds,
        xtitle="x",
        ytitle="y",
        ztitle="z",
        n_xlabels=3,
        n_ylabels=3,
        n_zlabels=3,
        color="black",
        font_size=28,
        bold=False,
        location="outer",
        ticks="outside",
        fmt="%.1f",
        grid="back",
        all_edges=False,
    )
    for axis in range(3):
        for prop in (axes.GetTitleTextProperty(axis), axes.GetLabelTextProperty(axis)):
            prop.SetFontFamily(vtk.VTK_FONT_FILE)
            prop.SetFontFile(font_file)
    axes.SetLabelOffset(40)
    axes.SetTitleOffset((30, 30))
    plot.reset_camera(bounds=bounds)
    plot.camera.zoom(0.8)
    plot.screenshot(str(destination))
    plot.close()
    return {
        "modules_shown": len(modules),
        "modules_total": len(public["modules"]),
        "camera_bounds": bounds,
        "queries_shown": int(inside.sum()),
        "queries_outside_module_bounds": int((~inside).sum()),
        "scope": "Local module bounds; exterior queries omitted only from this illustration",
        "label_font": "TeX Gyre Heros Regular, original OTF via vtkTextProperty font file",
    }


def create(output, profiles, summary, units, mechanisms, phases, common):
    destination = output / "figures"
    destination.mkdir()
    records = []

    def save(fig, slug, caption, alt, source):
        fig.tight_layout()
        fig.savefig(destination / (slug + ".png"), dpi=260)
        fig.savefig(destination / (slug + ".pdf"))
        plt.close(fig)
        source.to_csv(output / "data" / (slug + ".csv"), index=False)
        records.append({"slug": slug, "caption": caption, "alt": alt, "source": slug + ".csv"})

    def one(profile, metric, axis, title, scale=1):
        p = next(p for p in profiles if p["profile"] == profile)
        rows = (
            summary[(summary.profile == profile) & (summary.metric == metric)]
            .set_index("control")
            .reindex(p["controls"])
            .dropna(subset=["mean"])
        )
        ys = np.arange(len(rows))
        axis.hlines(ys, rows.q25 * scale, rows.q75 * scale, color=".6", linewidth=3)
        axis.scatter(rows["mean"] * scale, ys, marker="D", s=17, color="black", zorder=3)
        axis.set_yticks(ys, [LABELS.get(c, c) for c in rows.index], fontsize=8.5)
        axis.invert_yaxis()
        axis.set_title(title, fontsize=10)
        axis.grid(axis="x", alpha=0.2)
        axis.set_xlim(left=0)
        return rows.reset_index()

    # Conceptual architecture, with explicit authority and private evaluator.
    dot = """digraph G {
      rankdir=TB; graph[bgcolor="white",nodesep=.55,ranksep=.45];
      node[shape=box,fontname="Helvetica",fontsize=11,margin=".12,.08"];
      edge[fontname="Helvetica",fontsize=9];
      obs[label="Observación\\npública"];pol[label="Política"];
      gate[label="Dominio: admisión\\ny validación"];
      res[label="Resultados\\npublicados"];eval[label="Evaluador\\nindependiente"];
      {rank=same;obs;pol;} {rank=same;res;eval;}
      obs->pol[label="contexto"];pol->gate[label="propuesta"];
      gate->res[label="contrato válido"];res->eval;
    }"""
    (destination / "01-arquitectura.dot").write_text(dot, encoding="utf-8")
    (output / "data/01-arquitectura.dot").write_text(dot, encoding="utf-8")
    dotexe = Path("C:/Program Files/Graphviz/bin/dot.exe")
    # Graphviz lays out relationships; Matplotlib draws original audited Heros
    # glyphs, avoiding a silent Pango fallback to system fonts on Windows.
    layout = subprocess.check_output(
        [str(dotexe), "-Tplain", str(destination / "01-arquitectura.dot")],
        encoding="utf-8",
    )
    (destination / "01-arquitectura.plain").write_text(layout, encoding="utf-8")
    fig, ax = plt.subplots(figsize=(6.1, 2.8))
    nodes = {}
    for line in layout.splitlines():
        fields = shlex.split(line)
        if not fields:
            continue
        if fields[0] == "graph":
            width, height = map(float, fields[2:4])
            ax.set(xlim=(-0.12, width + 0.12), ylim=(-0.10, height + 0.10))
        elif fields[0] == "node":
            x, y, width, height = map(float, fields[2:6])
            nodes[fields[1]] = (x, y, width, height)
            ax.add_patch(
                Rectangle(
                    (x - width / 2, y - height / 2),
                    width,
                    height,
                    facecolor="white",
                    edgecolor="black",
                    lw=0.8,
                )
            )
            ax.text(x, y, fields[6].replace("\\n", "\n"), ha="center", va="center", fontsize=10)
        elif fields[0] == "edge":
            n = int(fields[3])
            points = np.array(fields[4 : 4 + 2 * n], dtype=float).reshape(-1, 2)
            nx, ny, nw, nh = nodes[fields[2]]
            dx, dy = points[-1] - (nx, ny)
            ratio = min(
                nw / (2 * abs(dx)) if dx else float("inf"),
                nh / (2 * abs(dy)) if dy else float("inf"),
            )
            points[-1] = (nx + ratio * dx, ny + ratio * dy)
            codes = [PlotPath.MOVETO] + [PlotPath.CURVE4] * (n - 1)
            ax.add_patch(
                FancyArrowPatch(
                    path=PlotPath(points, codes),
                    arrowstyle="-|>",
                    mutation_scale=8,
                    color="black",
                    lw=0.8,
                )
            )
            rest = fields[4 + 2 * n :]
            if len(rest) >= 5:
                ax.text(
                    float(rest[1]), float(rest[2]), rest[0], ha="center", va="center", fontsize=8.5
                )
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(destination / "01-arquitectura.png", dpi=300)
    fig.savefig(destination / "01-arquitectura.pdf")
    plt.close(fig)
    records.append(
        {
            "slug": "01-arquitectura",
            "caption": "Flujo conceptual de responsabilidad. La política propone; el dominio autoriza y valida. El evaluador conserva información que no se entrega a la política. No representa tiempos ni hardware.",
            "alt": "Observación pública, política, dominio, publicación y evaluador independiente.",
            "source": "01-arquitectura.dot",
        }
    )
    coverage = pd.DataFrame(
        [
            {
                "profile": p["profile"],
                "valid": p["valid"],
                "planned": p["attempts"],
                "success": float(
                    summary[(summary.profile == p["profile"]) & (summary.metric == "success")][
                        "mean"
                    ].mean()
                ),
            }
            for p in profiles
        ]
    )
    fig, axes = plt.subplots(1, 2, figsize=(6.1, 4.3), sharey=True)
    y = np.arange(len(coverage))
    axes[0].barh(y, 100 * coverage.valid / coverage.planned, color=".45")
    axes[1].barh(y, 100 * coverage.success, color=".7")
    axes[0].set_yticks(y, coverage.profile, fontsize=8)
    axes[0].invert_yaxis()
    for a in axes:
        a.set_xlim(0, 105)
        a.grid(axis="x", alpha=0.2)
        a.set_xlabel("%")
    axes[0].set_title("Intentos válidos / previstos", fontsize=9)
    axes[1].set_title("Éxito definido por adaptador", fontsize=9)
    save(
        fig,
        "02-cobertura",
        "Cobertura íntegra y criterio de éxito por perfil. Incluye calentamientos en la cobertura; las definiciones de éxito son propias de cada dominio. T07 conserva validez contractual sin alcanzar el objetivo global.",
        "Dos paneles separan validez y éxito; T07 tiene éxito cero.",
        coverage,
    )
    costs = pd.DataFrame(
        [{"profile": p["profile"], "campaign_h": p["elapsed_s"] / 3600} for p in profiles]
    )
    fig, ax = plt.subplots(figsize=(6.1, 3.6))
    ax.barh(costs.profile, costs.campaign_h, color=".45")
    ax.invert_yaxis()
    ax.set_xlabel("Tiempo completo de campaña (h)")
    ax.grid(axis="x", alpha=0.2)
    save(
        fig,
        "03-coste",
        "Tiempo de las once campañas principales, incluidos preparación, intentos y cierre del runner. No se suma a sus subprocesos, ni incluye desarrollo o pilotos históricos.",
        "Horas por campaña principal.",
        costs,
    )
    # P01: three families, same size; no scaling interpretation.
    fig, axes = plt.subplots(1, 3, figsize=(6.1, 3.1), sharey=True)
    for ax, fam in zip(axes, ["layered", "fork", "reconvergent"], strict=True):
        one(
            "TU-P01/" + fam,
            "makespan",
            ax,
            {"layered": "Capas", "fork": "Bifurcación", "reconvergent": "Reconvergencia"}[fam],
        )
        ax.set_xlabel("Ticks simulados")
    save(
        fig,
        "04-p01",
        "P01, 32 tareas: media entre instancias y rango intercuartílico descriptivo por control. Las familias se mantienen separadas. MILP aporta óptimos certificados de este problema pequeño.",
        "Makespan por control en las tres familias.",
        summary[summary.profile.str.startswith("TU-P01")],
    )
    fig, axes = plt.subplots(1, 2, figsize=(6.1, 3.2))
    one("TU-P02", "evaluations", axes[0], "Operaciones puras")
    one("TU-P02", "wall_s", axes[1], "Proceso completo")
    axes[0].set_xlabel("Evaluaciones")
    axes[1].set_xlabel("Segundos")
    save(
        fig,
        "05-p02",
        "P02, 1000 nodos enteros y veinte actualizaciones: menos evaluaciones no implica menor tiempo. SID, dirty-bit y memoización conservan el mismo trabajo medio reutilizado, con costes de software distintos. Media e intervalo intercuartílico descriptivos.",
        "Evaluaciones y tiempo completo por control incremental.",
        summary[summary.profile == "TU-P02"],
    )
    fig, axes = plt.subplots(1, 2, figsize=(6.1, 3.1))
    one("TU-P03-B", "regret", axes[0], "Selección: regret")
    one("TU-P03-B", "worker_s", axes[1], "Tiempo operativo", 1000)
    axes[0].set_xlabel("Utilidad esperada perdida / episodio")
    axes[1].set_xlabel("Milisegundos")
    save(
        fig,
        "06-p03",
        "P03-B, cuatro candidatos y familia aditiva: calidad y coste interno. Coherente y escalar ejecutan el mismo modelo. Media e intervalo intercuartílico entre instancias; no son IC de diferencias.",
        "Regret y tiempo operativo de los cinco selectores.",
        summary[summary.profile == "TU-P03-B"],
    )
    a = summary[(summary.profile == "TU-P03") & (summary.metric == "functional_equivalence_error")]
    fig, ax = plt.subplots(figsize=(6.1, 2.2))
    ax.scatter(np.arange(len(a)), a["mean"], c="black")
    ax.set_xticks(np.arange(len(a)), [LABELS.get(c, c) for c in a.control], fontsize=8)
    ax.axhline(1e-10, color="black", ls=":")
    ax.set_ylim(-0.04e-10, 1.1e-10)
    ax.set_ylabel("Error absoluto")
    ax.text(0.03, 0.76, "Tolerancia 1e-10", transform=ax.transAxes, fontsize=9)
    save(
        fig,
        "07-paridad",
        "P03-A: error de equivalencia coherente/escalar frente a la tolerancia contractual. Todos los trabajos verificaron su propio lote; el gráfico muestra medias por control. No mide ventaja cuántica.",
        "Errores numéricos muy inferiores a la tolerancia.",
        a,
    )
    fig, axes = plt.subplots(1, 2, figsize=(6.1, 2.8))
    one("TU-P04-A", "amortized_query_s", axes[0], "Amortización", 1e6)
    one("TU-P04-A", "wall_s", axes[1], "Proceso completo")
    axes[0].set_xlabel("Microsegundos / consulta")
    axes[1].set_xlabel("Segundos")
    save(
        fig,
        "08-cobertura-espacial",
        "P04-A, 64 módulos uniformes: el coste amortizado incluye construcción y mantenimiento de índices, excluyendo el oráculo externo. El compilado responde al conjunto finito declarado; BVH y mapa espacial admiten consultas generales.",
        "Coste amortizado y tiempo completo espacial.",
        summary[summary.profile == "TU-P04-A"],
    )
    example = next(p for p in profiles if p["profile"] == "TU-P04-A")
    bundle = __import__("json").loads(
        (output / "frozen" / example["condition"] / "illustrations/instance.json").read_text(
            encoding="utf-8-sig"
        )
    )
    view = spatial_scene(bundle["public"], destination / "09-geometria.png")
    view["archived_input"] = "frozen/" + example["condition"] + "/illustrations/instance.json"
    from extract import write

    write(output / "data/09-geometria.json", view)
    records.append(
        {
            "slug": "09-geometria",
            "caption": f"Entrada inicial de una principal P04-A: {view['modules_shown']} esferas y {view['queries_shown']} consultas dentro del encuadre local, en unidades del generador. Las {view['queries_outside_module_bounds']} consultas exteriores se conservan en el archivo y en la evaluación. Es una ilustración de entrada, no una medición de rendimiento.",
            "alt": "Esferas estructurales y consultas de una entrada archivada.",
            "source": "09-geometria.json",
        }
    )
    fig, axes = plt.subplots(1, 2, figsize=(6.1, 2.5))
    one("TU-P04-B", "route_cost", axes[0], "Coste de rutas")
    one("TU-P04-B", "query_s", axes[1], "Consultas acumuladas", 1000)
    axes[0].set_xlabel("Peso de enlaces; destinos alcanzables")
    axes[1].set_xlabel("Milisegundos")
    save(
        fig,
        "10-rutas",
        "P04-B, 64 nodos dispersos: costes equivalentes y tiempos de consulta acumulados. Los destinos no alcanzables no reciben coste cero; su frecuencia se informa aparte. Media y rango intercuartílico entre instancias.",
        "Coste y tiempo de Dijkstra y búsqueda jerárquica.",
        summary[summary.profile == "TU-P04-B"],
    )
    fig, axes = plt.subplots(1, 2, figsize=(6.1, 2.8))
    one("TU-P05", "utility", axes[0], "Utilidad")
    one("TU-P05", "policy_s", axes[1], "Política y control MILP", 1000)
    axes[0].set_xlabel("Utilidad ponderada")
    axes[1].set_xlabel("Milisegundos")
    save(
        fig,
        "11-contratos",
        "P05, ocho solicitudes de carga baja: políticas con calidad prácticamente coincidente y costes diferentes. El MILP está incluido como control pequeño; el tiempo de su resolución permanece visible.",
        "Utilidad y coste de política en contratos.",
        summary[summary.profile == "TU-P05"],
    )
    fig, axes = plt.subplots(1, 2, figsize=(6.1, 3.0))
    one("TU-P06", "wasted_work", axes[0], "Trabajo desperdiciado")
    one("TU-P06", "recovery_ticks", axes[1], "Recuperación observada")
    axes[0].set_xlabel("Unidades de trabajo simulado")
    axes[1].set_xlabel("Ticks simulados")
    save(
        fig,
        "12-recuperacion",
        "P06, 100 tareas y perturbación leve: trabajo perdido y recuperación. La recuperación media está condicionada a observación; los registros censurados se conservan y se contabilizan aparte.",
        "Trabajo desperdiciado y tiempo de recuperación por control.",
        summary[summary.profile == "TU-P06"],
    )
    u = summary[(summary.profile == "TU-T07") & (summary.metric == "utility")].set_index("control")
    t = summary[(summary.profile == "TU-T07") & (summary.metric == "policy_s")].set_index("control")
    fig, ax = plt.subplots(figsize=(6.1, 3.2))
    offsets = {
        "B0": (5, -12),
        "B1": (-22, -14),
        "C1": (8, 3),
        "C2": (4, 4),
        "C3": (-30, 4),
        "C4": (5, 5),
        "C5": (5, 5),
        "C6": (-28, -14),
    }
    for c in u.index:
        ax.scatter(t.loc[c, "mean"] * 1000, u.loc[c, "mean"], color="black", marker="o")
        ax.annotate(
            c,
            (t.loc[c, "mean"] * 1000, u.loc[c, "mean"]),
            xytext=offsets.get(c, (4, 4)),
            textcoords="offset points",
            fontsize=9,
        )
    ax.set_xlabel("Tiempo de política (ms)")
    ax.set_ylabel("Utilidad al horizonte")
    ax.grid(alpha=0.2)
    ax.margins(0.12)
    save(
        fig,
        "13-integral",
        "T07-S: utilidad de ejecuciones contractualmente válidas frente a coste de política. Ningún brazo completó el objetivo global; estos valores no son calidad condicionada a resolución completa. B2 no está admitido en esta escala.",
        "Utilidad de horizonte frente a coste para los ocho brazos admitidos.",
        summary[summary.profile == "TU-T07"],
    )
    selected = ["pure_reuses", "qcd_predictions", "geometric_predicates", "growth_commits"]
    heat = (
        mechanisms[mechanisms.profile == "TU-T07"]
        .groupby("control")[selected]
        .mean()
        .reindex(["B0", "B1", "C1", "C2", "C3", "C4", "C5", "C6"])
    )
    if heat.isna().any().any():
        raise ValueError("T07 activity missing: do not turn missing measurements into zeros")
    norm = heat / heat.max().replace(0, 1)
    fig, ax = plt.subplots(figsize=(6.1, 3.0))
    ax.imshow(norm, cmap="Greys", vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(
        range(4),
        ["Reutilizaciones", "Inferencias QCD", "Predicados geom.", "Crecimientos"],
        fontsize=8.5,
    )
    ax.set_yticks(range(len(heat)), heat.index)
    for i in range(len(heat)):
        for j in range(4):
            ax.text(
                j,
                i,
                f"{heat.iloc[i, j]:.1f}",
                ha="center",
                va="center",
                color="white" if norm.iloc[i, j] > 0.65 else "black",
                fontsize=8,
            )
    save(
        fig,
        "14-intervencion",
        "Actividad efectiva T07, primera repetición medida por instancia. Cada columna se normaliza por su propio máximo para el tono; las etiquetas muestran conteos medios originales. No se comparan unidades entre columnas.",
        "Conteos de reutilización, QCD, geometría y crecimiento por brazo.",
        heat.reset_index(),
    )
    import json

    comparisons = json.loads(
        (output / "data/program-comparisons.json").read_text(encoding="utf-8-sig")
    )
    mapping = {p["condition"]: p["profile"] for p in profiles}
    fig, axes = plt.subplots(2, 2, figsize=(6.1, 5.2))
    forest = []
    for ax, (profile, metric, unit) in zip(
        axes.flat,
        [
            ("TU-P02", "update_s", "Segundos de actualización"),
            ("TU-P03-B", "regret", "Regret por episodio"),
            ("TU-P06", "wasted_work", "Trabajo simulado"),
            ("TU-T07", "utility", "Utilidad al horizonte"),
        ],
        strict=True,
    ):
        rows = [c for c in comparisons if mapping.get(c["id"]) == profile and c["metric"] == metric]
        for i, c in enumerate(rows):
            forest.append(
                {
                    "profile": profile,
                    "variant": c["variant"],
                    "metric": metric,
                    "estimate": c["estimate"],
                    "ci_low": c["ci95"][0] if c["ci95"] else None,
                    "ci_high": c["ci95"][1] if c["ci95"] else None,
                    "n": c["n"],
                    "program_p_holm": c.get("program_p_holm"),
                }
            )
            if c["ci95"]:
                lo, hi = c["ci95"]
                ax.hlines(i, lo, hi, color="black", lw=1.3)
                ax.plot(c["estimate"], i, "ko", ms=3)
            else:
                ax.text(0.55, i, "Sin pares", transform=ax.get_yaxis_transform(), fontsize=7.5)
        ax.set_yticks(
            range(len(rows)), [LABELS.get(c["variant"], c["variant"]) for c in rows], fontsize=8
        )
        ax.invert_yaxis()
        ax.axvline(0, color=".6", ls=":")
        ax.set_title(profile, fontsize=10)
        ax.set_xlabel(unit, fontsize=8.5)
        ax.grid(axis="x", alpha=0.15)
    save(
        fig,
        "15-contrastes",
        "Diferencias pareadas de cada variante respecto del control base, con IC 95 % de 10000 remuestreos de instancias. Cada panel tiene su propia unidad. T07 muestra utilidad parcial de horizonte; B2 conserva la ausencia de pares. Holm del programa se mantiene en el CSV y en las tablas, sin reducir la familia al corte editorial.",
        "Intervalos de diferencias pareadas en cuatro dominios.",
        pd.DataFrame(forest),
    )
    return records
