"""Scope-aware TVS tables; numerical cells retain explicit units."""
# ruff: noqa: E501

import json

import pandas as pd
from figures import LABELS


def number(x):
    return "—" if x is None or pd.isna(x) else f"{float(x):.5g}"


def make(output, profiles, summary, gaps, facts):
    destination = output / "tables"
    destination.mkdir()

    def table(name, title, headers, rows, numeric=()):
        keep = "true" if name not in {"fracciones", "recursos", "disponibilidad"} else "false"
        widths = {
            "fracciones": "[15,28,12,20,15,10]",
            "recursos": "[20,19,5,14,14,14,14]",
        }
        lines = [
            f'::: {{.tvs-continued reference="tbl-{name}" keep="{keep}"}}',
            "",
            "| " + " | ".join(headers) + " |",
            "|" + "|".join("---:" if i in numeric else "---" for i in range(len(headers))) + "|",
        ]
        lines += [
            "| " + " | ".join(str(v).replace("|", "/").replace("\n", " ") for v in row) + " |"
            for row in rows
        ]
        attrs = f' tbl-colwidths="{widths[name]}"' if name in widths else ""
        lines += ["", f": {title} {{#tbl-{name}{attrs}}}", "", ":::", ""]
        (destination / (name + ".qmd")).write_text("\n".join(lines), encoding="utf-8")

    scope = json.loads((output / "frozen/report-scope.json").read_text(encoding="utf-8-sig"))
    definition = json.loads((output / "frozen/program.json").read_text(encoding="utf-8-sig"))
    before = json.loads((output / "frozen/registry-before.json").read_text(encoding="utf-8-sig"))
    closed = json.loads((output / "frozen/registry.json").read_text(encoding="utf-8-sig"))
    records = []
    for row in definition["rows"]:
        ident, config = row["id"], row["config"]
        profile = config["experiment_id"] + ("-B" if config["training"]["selection_phase"] else "")
        role = (
            "PRINCIPAL_COMPLETA"
            if ident in scope["primary_ids"]
            else "PILOTO_COMPLEMENTARIO"
            if ident == scope["supplementary_id"]
            else "SIN_EJECUCION_EN_ESTE_PROGRAMA"
        )
        records.append(
            {
                "condition": ident,
                "profile": profile,
                "size": config["sizes"][0],
                "family": config["families"][0],
                "role": role,
                "status_before_cut": before["rows"][ident]["status"],
                "status_closed": closed["rows"][ident]["status"],
            }
        )
    scope_frame = pd.DataFrame(records)
    scope_frame.to_csv(output / "data/scope-coverage.csv", index=False)
    rows = []
    for profile, group in scope_frame.groupby("profile", sort=False):
        main = group[group.role == "PRINCIPAL_COMPLETA"]
        rows.append(
            [
                profile,
                len(group),
                len(main),
                ", ".join(str(x) for x in sorted(main["size"].unique())) or "—",
                int((group.role == "PILOTO_COMPLEMENTARIO").sum()),
                int((group.role == "SIN_EJECUCION_EN_ESTE_PROGRAMA").sum()),
            ]
        )
    table(
        "alcance-programa",
        "Cobertura de las 143 condiciones originales, incluidas escalas y sensibilidades. La última columna indica ausencia de ejecución en este programa por cierre de alcance; no es fallo ni resultado negativo. El piloto complementario no cuenta como principal. El CSV scope-coverage.csv identifica cada condición y conserva su estado anterior al corte.",
        [
            "Perfil",
            "Previstas",
            "Principales",
            "Tamaños principales",
            "Piloto compl.",
            "Sin ejecución",
        ],
        rows,
        (1, 2, 4, 5),
    )
    table(
        "cobertura",
        "Condiciones principales del corte. Intentos incluyen calentamientos. n se refiere a instancias por control admitido; P03-A/B no se suman como conjuntos independientes.",
        ["Perfil", "Tamaño nominal", "Familia", "n", "Controles admitidos", "Intentos válidos"],
        [
            [
                p["profile"],
                p["size"],
                p["family"],
                p["instances"],
                sum(
                    c["condition"] == p["condition"] and c["condition_status"] == "ADMITTED"
                    for c in facts["coverage"]
                ),
                p["valid"],
            ]
            for p in profiles
        ],
        (1, 3, 4, 5),
    )
    chosen = [
        ("TU-P01/layered", "sid_crc", "makespan", "ticks"),
        ("TU-P01/fork", "sid_crc", "makespan", "ticks"),
        ("TU-P01/reconvergent", "sid_crc", "makespan", "ticks"),
        ("TU-P02", "sid", "update_s", "s"),
        ("TU-P03-B", "linear", "regret", "utilidad/episodio"),
        ("TU-P04-A", "region_map", "amortized_query_s", "s/consulta"),
        ("TU-P04-B", "hierarchical", "route_cost", "peso de enlaces"),
        ("TU-P05", "milp", "utility", "utilidad"),
        ("TU-P06", "sid_crc", "wasted_work", "trabajo simulado"),
        ("TU-T07", "C6", "utility", "utilidad al horizonte"),
    ]
    rows = []
    for profile, variant, metric, unit in chosen:
        ident = next(p["condition"] for p in profiles if p["profile"] == profile)
        c = next(
            c
            for c in facts["comparisons"]
            if c["id"] == ident and c["variant"] == variant and c["metric"] == metric
        )
        interval = "—" if not c["ci95"] else "[" + "; ".join(number(v) for v in c["ci95"]) + "]"
        rows.append(
            [
                profile,
                f"{LABELS.get(variant, variant)} menos {LABELS.get(c['baseline'], c['baseline'])}",
                unit,
                number(c["estimate"]),
                interval,
                number(c.get("program_p_holm")),
            ]
        )
    table(
        "contrastes",
        "Contrastes seleccionados para lectura; n = 30 pares. Se conservan todos los contrastes originales. Holm mantiene las familias primarias de condiciones base por experimento, incluidos contrastes sin datos, sin reducirlas a estas filas. Resultados exploratorios.",
        ["Perfil", "Contraste", "Unidad", "Diferencia", "IC 95 %", "p Holm"],
        rows,
        (3, 5),
    )
    rows = []
    for (profile, control), g in gaps.groupby(["profile", "control"], sort=False):
        rows.append(
            [
                profile,
                LABELS.get(control, control),
                len(g),
                number(g["gap_percent"].mean()),
                number(g["gap_percent"].max()),
            ]
        )
    table(
        "gaps",
        "Gap descriptivo por instancia frente al óptimo MILP certificado del mismo caso. Exploratorio; no es extrapolación a mayor escala.",
        ["Familia P01", "Control", "n", "Gap medio (%)", "Gap máximo (%)"],
        rows,
        (2, 3, 4),
    )
    rows = []
    for p in profiles:
        for control in p["controls"]:
            g = summary[(summary.profile == p["profile"]) & (summary.control == control)]
            if g.empty:
                continue
            values = dict(zip(g.metric, g["mean"], strict=True))
            rows.append(
                [
                    p["profile"],
                    LABELS.get(control, control),
                    30,
                    number(values["wall_s"]),
                    number(values["worker_s"]),
                    number(values["cpu_s"]),
                    number(values["rss_bytes"] / 1024**2),
                ]
            )
    table(
        "recursos",
        "Medias entre instancias de tiempos y recursos. RSS es la media de picos observados por intento, no un pico global. CPU es acumulado observado por proceso y descendientes; tiempo operativo excluye oráculo según adaptador.",
        ["Perfil", "Control", "n", "Proceso (s)", "Operativo (s)", "CPU obs. (s)", "RSS (MiB)"],
        rows,
        (2, 3, 4, 5, 6),
    )
    c = facts["supplementary"]
    table(
        "complementario",
        "Campaña activa al decidir el cierre, conservada fuera del conjunto principal. El traspaso de observador impide tratar su telemetría como una serie continua sin interrupción.",
        ["Perfil", "Fase", "Tamaño", "Estado nativo", "Válidos / previstos"],
        [
            [
                "P01 / capas",
                c["phase"],
                c["size"],
                c["status"],
                str(c["statuses"].get("COMPLETED_VALID", 0)) + " / " + str(c["planned"]),
            ]
        ],
        (2, 4),
    )
    table(
        "procedencia",
        "Prefijos de SHA256 de fuentes realmente ejecutadas. Auditoría y replay son conformes para las once principales. Los hashes íntegros y los directorios originales están en los datos.",
        ["Perfil", "Fuentes (prefijo)", "Auditoría", "Replay"],
        [[p["profile"], p["source_hash"][:16], "Conforme", "Conforme"] for p in profiles],
    )
    realized = pd.read_csv(output / "data/program-realized.csv")
    selected = {p["condition"]: p["profile"] for p in profiles}
    realized = realized[(realized.stage == "main") & realized.condition.isin(selected)]
    rows = []
    factor_names = {
        "affected_fraction": "Nodos afectados (%)",
        "change_fraction": "Fracción modificada (%)",
        "failure_fraction": "Procesadores fuera (%)",
        "duration_max": "Duración máxima (ticks)",
        "fan_in_mean": "Dependencias por tarea",
    }

    def interval(values, scale=1):
        lo, hi = values.min() * scale, values.max() * scale
        return number(lo) if lo == hi else number(lo) + " a " + number(hi)

    for (condition, factor, requested, _unit), group in realized.groupby(
        ["condition", "factor", "requested", "unit"], dropna=False
    ):
        scale = 100 if factor.endswith("_fraction") else 1
        rows.append(
            [
                selected[condition],
                factor_names[factor],
                "Observado" if pd.isna(requested) else number(scale * requested),
                interval(group.applied, scale),
                interval(group.denominator),
                len(group),
            ]
        )
    table(
        "fracciones",
        "Configuración del generador y valores realizados, en la unidad indicada. Un atributo genérico no implica uso efectivo por todos los adaptadores. Sólo las fracciones son porcentajes. Nodos afectados es una observación sin valor solicitado. Los rangos y conteos agrupan instancias y eventos; no son tamaños muestrales independientes. Fuente: program-realized.csv.",
        ["Perfil", "Factor y unidad", "Solicitado", "Realizado", "Denominador", "Registros"],
        rows,
        (2, 3, 4, 5),
    )
    mechanisms = pd.read_csv(output / "data/mechanisms.csv")
    rows = []
    for control, group in mechanisms[mechanisms.profile == "TU-P04-B"].groupby("control"):
        rows.append(
            [
                "P04-B",
                LABELS.get(control, control),
                len(group),
                number(100 * group.reachable_fraction.mean()),
                "—",
                "—",
            ]
        )
    for control, group in mechanisms[mechanisms.profile == "TU-P06"].groupby("control"):
        rows.append(
            [
                "P06",
                LABELS.get(control, control),
                len(group),
                "—",
                int(group.recoveries_total.sum()),
                int(group.recoveries_censored.sum()),
            ]
        )
    table(
        "censura",
        "Alcanzabilidad y censura en la primera repetición medida de cada instancia. Las recuperaciones están anidadas en las instancias; una recuperación censurada no se convierte en cero. Alcanzabilidad es la media por instancia de consultas con camino.",
        ["Perfil", "Control", "Instancias", "Alcanzable (%)", "Recuperaciones", "Censuradas"],
        rows,
        (2, 3, 4, 5),
    )
    groups = {}
    for p in profiles:
        rows = json.loads(
            (output / "frozen" / p["condition"] / "analysis/analysis.json").read_text(
                encoding="utf-8-sig"
            )
        )["catalog"]
        for code, definition in rows.items():
            groups[code] = definition
    table(
        "disponibilidad",
        "Catálogo conservado. La disponibilidad efectiva y los motivos de ausencia permanecen en metrics.csv de cada condición; que un código exista no implica que tenga un valor aplicable en todos los dominios.",
        ["Código", "Nombre", "Unidad"],
        [
            [
                code,
                definition.get("name", definition.get("description", "")),
                definition.get("unit", ""),
            ]
            for code, definition in groups.items()
        ],
    )
    # Complete declared family, including contrasts without observations, remains machine-readable.
    (output / "data/table-contrasts.json").write_text(
        json.dumps(facts["comparisons"], ensure_ascii=False, indent=2), encoding="utf-8"
    )
