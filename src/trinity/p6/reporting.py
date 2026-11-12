"""Rebuildable P6 tables, scientific figures and a bounded narrative report."""

from pathlib import Path

from trinity.qcd.audit import write_json

from .analysis import analyze, write_csv


def report(run) -> dict:
    run = Path(run)
    result = analyze(run)
    figures = run / "figures"
    figures.mkdir(exist_ok=True)
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plotted = [
        r
        for r in result["aggregates"]
        if r["phase"] == "pilot" and r["mode"] == "equal" and r["oracle_status"] == "solvable"
    ]
    write_csv(figures / "success_source.csv", plotted)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for arm in ("T-FULL", "C-MOD", "T-noQ", "T-noG", "T-noH"):
        items = sorted((r for r in plotted if r["arm_id"] == arm), key=lambda r: r["family"])
        ax.plot([r["family"] for r in items], [r["success_valid"] for r in items], "o-", label=arm)
    ax.set(
        ylabel="Valid success / episode",
        xlabel="Scenario family",
        ylim=(-0.02, 1.05),
        title="P6 pilot: descriptive paired outcomes",
    )
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(figures / "pilot_success.png", dpi=160)
    plt.close(fig)
    gate = result.get("gate") or {}
    lines = [
        "# Trinity P6 — informe de integración",
        "",
        f"Estado de campaña: `{result['campaign_status']}`.",
        "",
        f"Clasificación: `{result['classification']}`. Filas: {result['rows']}; "
        f"invalidaciones científicas: {result['invalid_rows']}.",
        "",
        "Puerta confirmatoria: "
        f"`{gate.get('reason', 'passed' if gate.get('pass') else 'not_evaluated')}`.",
        "",
        "![Éxito válido descriptivo del piloto](figures/pilot_success.png)",
        "",
        "## Alcance y mecanismos",
        "",
        "Simulación clásica de acciones simbólicas. La inferencia QCD coherente utiliza el "
        "modelo de tres ramas existente; sus matrices no representan actuadores físicos.",
        "",
        "H y el mediador plano actuales comparten decisiones, memoria y rutas. Esta campaña "
        "no atribuye una ventaja a H ni estima sinergias factoriales. La geometría informacional "
        "de intersecciones de campos queda identificada como no implementada.",
        "",
        "## Evidencia e interpretación",
        "",
        "`runs.csv` conserva calentamientos, repeticiones, fallos y unidades independientes; "
        "`coverage.csv` enumera todos los trabajos; `analysis.json` contiene contrastes, "
        "guardarraíles y cotas de seguridad por mundo.",
        "",
        "El éxito técnico no exige que Trinity gane. La ausencia de diferencia no demuestra "
        "equivalencia estadística; un piloto con techo/suelo no autoriza confirmación. "
        "Cero ejecuciones ilegales observadas no demuestra riesgo cero.",
        "",
        "La latencia separa decisión, preparación, actualización y episodio. El RSS procede "
        "de un proceso por brazo, con calentamiento incluido y muestreo de 25 ms. "
        "Los mensajes y bytes son lógicos, no tráfico físico.",
        "",
        "## Reproducción",
        "",
        "Las fuentes están archivadas con commit, cambios locales y hashes. El cierre exige "
        "reproducir el mundo piloto 0 de cada familia, con todos sus subestratos y brazos. "
        "Los tiempos no forman parte del hash lógico.",
        "",
        "## Datos",
        "",
        "| Fase | Familia | Brazo | Modo | Oráculo | Episodios | Éxito válido |",
        "|---|---|---|---|---|---:|---:|",
    ]
    for r in result["aggregates"]:
        lines.append(
            f"| {r['phase']} | {r['family']} | {r['arm_id']} | {r['mode']} | "
            f"{r['oracle_status']} | {r['episodes']} | {r['success_valid']:.3f} |"
        )
    (run / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    write_json(
        run / "report_index.json",
        {
            "report": "report.md",
            "analysis": "analysis.json",
            "figures": ["figures/pilot_success.png"],
        },
    )
    return result
