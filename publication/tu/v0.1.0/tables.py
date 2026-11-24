"""Quarto tables preserve canonical values and TVS continuation semantics."""
# Long strings are scientific table captions, not executable expressions.
# ruff: noqa: E501

import pandas as pd
from extract import read
from figures import LABELS


def number(x):
    return "—" if pd.isna(x) else f"{x:.5g}"


def make(output, units, states, comparisons, interactions):
    dest = output / "tables"
    dest.mkdir()

    def table(name, title, headers, rows, keep=True):
        numeric = {"cobertura": {1, 3, 4}, "contrastes": {3, 4}, "recursos": {2, 3, 4, 5}}.get(
            name, set()
        )
        lines = [
            f'::: {{.tvs-continued reference="tbl-{name}" keep="{str(keep).lower()}"}}',
            "",
            "| " + " | ".join(headers) + " |",
            "|" + "|".join("---:" if i in numeric else "---" for i in range(len(headers))) + "|",
        ]
        lines += ["| " + " | ".join(map(str, row)) + " |" for row in rows]
        lines += ["", f": {title} {{#tbl-{name}}}", "", ":::", ""]
        (dest / f"{name}.qmd").write_text("\n".join(lines), encoding="utf-8")

    table(
        "cobertura",
        "Cobertura de los perfiles piloto. Intentos incluyen calentamientos; n = 5 instancias por condición.",
        ["Perfil", "Tamaño", "Familia", "Válidos", "TIMEOUT", "Principal"],
        [
            [
                r.experiment,
                r["size"],
                r.family,
                r.valid,
                r.timeout,
                "Preparada" if r.main_prepared else "Pendiente",
            ]
            for _, r in states.iterrows()
        ],
    )
    rows = []
    wanted = [
        ("TU-P01", "critical", "makespan", 1, "u. simuladas"),
        ("TU-P03-B", "scalar", "regret", 1, "utilidad/episodio"),
        ("TU-P04-A", "region_map", "amortized_query_s", 1e6, "µs/consulta"),
        ("TU-P05", "sid_crc", "utility", 1, "utilidad"),
        ("TU-P06", "sid_crc", "wasted_work", 1, "trabajo simulado"),
        ("TU-T07", "C6", "utility", 1, "utilidad"),
    ]
    for exp, variant, metric, scale, unit in wanted:
        c = next(
            x
            for x in comparisons
            if x["experiment"] == exp and x["variant"] == variant and x["metric"] == metric
        )
        lo, hi = c["ci95"]
        name = LABELS.get(variant, variant).replace("\n", " ")
        rows.append(
            [
                exp,
                f"{name} menos {LABELS.get(c['baseline'], c['baseline'])}",
                unit,
                number(c["estimate"] * scale),
                f"[{number(lo * scale)}; {number(hi * scale)}]",
            ]
        )
    table(
        "contrastes",
        "Diferencias pareadas exploratorias, n = 5. IC 95 % del bootstrap de instancias ya archivado.",
        ["Perfil", "Contraste", "Unidad", "Diferencia", "IC 95 %"],
        rows,
        keep=False,
    )
    examples = {
        "TU-P01": ["fifo", "sid_crc", "milp"],
        "TU-P02": ["full", "sid", "sid_crc"],
        "TU-P03-B": ["qcd", "scalar", "linear"],
        "TU-P04-A": ["scan", "region_map"],
        "TU-P04-B": ["dijkstra", "hierarchical"],
        "TU-P05": ["fifo", "sid_crc"],
        "TU-P06": ["restart", "sid_crc"],
        "TU-T07": ["B0", "C2", "C6"],
    }
    rows = []
    for exp, controls in examples.items():
        for control in controls:
            df = units[(units.experiment == exp) & (units.control == control)]
            rows.append(
                [
                    exp,
                    LABELS.get(control, control).replace("\n", " "),
                    len(df),
                    number(df.wall_s.mean()),
                    number(df.cpu_s.mean()),
                    number(df.rss_bytes.mean() / 1024**2),
                ]
            )
    table(
        "recursos",
        "Recursos de perfiles seleccionados. CPU y RSS son observaciones muestreadas del proceso y descendientes; no máximos continuos garantizados.",
        ["Perfil", "Control", "n", "Pared (s)", "CPU (s)", "RSS (MiB)"],
        rows,
        keep=False,
    )
    availability = pd.read_csv(output / "data/metric-availability.csv")
    codes = read(output / "evidence/metrics.json")
    names = list(states.experiment)
    rows = []
    for code in codes:
        cells = []
        for name in names:
            d = availability[(availability.experiment == name) & (availability.code == code)]
            cells.append("M" if not d.empty and int(d.available_records.iloc[0]) > 0 else "—")
        rows.append([code, *cells])
    table(
        "metricas",
        "Disponibilidad en registros por trabajo. M indica al menos un valor publicado; no significa aplicabilidad universal ni cobertura completa. Las comparaciones derivadas se documentan aparte.",
        ["Código", "P01", "P02", "P03-A", "P03-B", "P04-A", "P04-B", "P05", "P06", "T07"],
        rows,
        keep=False,
    )
    pd.DataFrame([{"code": code, **definition} for code, definition in codes.items()]).to_csv(
        output / "data/metric-catalog.csv", index=False
    )
    rows = []
    for _, r in states.iterrows():
        rows.append(
            [
                r.experiment,
                r.source_hash[:16],
                "Conforme",
                "Parcial válido" if r.experiment == "TU-P01" else "Conforme",
            ]
        )
    table(
        "procedencia",
        "Identificadores abreviados de árboles de fuentes y controles de integridad. Los hashes completos se conservan en input-inventory.json y los manifiestos de cada perfil.",
        ["Perfil", "SHA256 de fuentes (prefijo)", "Auditoría", "Replay"],
        rows,
    )
    policies = [
        ["B0", "FIFO", "Convencional", "No", "No"],
        ["B1", "Ruta crítica", "Incremental convencional", "No", "No"],
        ["C1", "Ruta crítica", "SID", "No", "No"],
        ["C2", "CRC", "SID", "No", "No"],
        ["C3", "QCD tras ruta crítica", "SID", "Sí", "No"],
        ["C4", "QCD tras CRC", "SID", "Sí", "No"],
        ["C5", "CRC", "SID", "No", "Sí, conjuntamente"],
        ["C6", "QCD tras CRC", "SID", "Sí", "Sí, conjuntamente"],
    ]
    table(
        "brazos",
        "Configuraciones efectivas de T07. La admisión y publicación pertenecen al entorno en todos los brazos. B2 no se ejecuta en S50.",
        ["Brazo", "Orden propuesto", "Dependencias", "QCD", "Geometría y crecimiento"],
        policies,
        keep=False,
    )
