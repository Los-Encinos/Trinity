"""Freeze the documentary corpus once; subsequent calls only check integrity."""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCES = {
    "F": "references/Trinity_QCD_v0.2/Trinity_QCD_Formalizacion_v0.2.md",
    "N": "references/Trinity_QCD_v0.2/Trinity_QCD_Agenda_Necesidades_Definitorias.md",
    "A1": "docs/Trinity_QCD_Ampliacion_v0_2_A1_Nubes_Relevancia_Aprendizaje.md",
    "RF": "docs/Trinity_QCD_Reformulacion_Referencias_Relevancia_ND01_ND19_v0_2.md",
    "OLD": "docs/Trinity_QCD_Propuestas_Fundamentadas_ND01_ND19_v0_1.md",
    "B": "references/Trinity_Comportamiento_v0_1.md",
    "ERR": "docs/Trinity_Plan_Resolucion_Discrepancias_v0_1.md",
    "R1": "docs/Trinity_Protocolo_Recursividad_R1_v0_1.md",
    "SID": "docs/Trinity_SID_CRC_v0_2.md",
    "CRC": (
        "references/Trinity_Campo_de_Relevancia_Computacional_"
        "Propuesta_y_Definiciones_Pendientes_v0.1.md"
    ),
    "TVS": "publication/tvs/IDENTIDAD_EDITORIAL.md",
    "ED": "references/SISTEMA_EDITORIAL_OFICIAL.md",
    "OPS": "docs/Trinity_TVS_Guia_Operacion.md",
    "LOGO": "references/Trinity_Negro_sobre_Blanco.png",
    "TVS-LOGO": "publication/tvs/assets/logo.png",
    "TVS-THEME": "src/trinity/viz/resources/trinity.mplstyle",
    "TVS-HTML": "publication/tvs/styles/tvs.scss",
    "TVS-TYP": "publication/tvs/templates/autoral.typ",
    "LOCK": "uv.lock",
    "A1-MATH": "artifacts/qcd_clouds_v0_2_a1/math_review.json",
    "A1-PROV": "artifacts/qcd_clouds_v0_2_a1/provenance.json",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_inventory(inventory, overrides, reader):
    """Check scientific pins and the explicit editorial-only migration chain."""
    allowed = {
        "TVS",
        "OPS",
        "TVS-RULES",
        "TVS-COMPOSITION",
        "TVS-EDITORIAL",
        "TVS-HEADER",
        "TVS-FILTER",
        "TVS-APPLY",
        "TVS-TYP",
        "TVS-HTML",
    }
    by_id = {entry["id"]: entry for entry in overrides}
    if len(by_id) != len(overrides) or set(by_id) - allowed:
        raise ValueError("Only explicitly recorded editorial inputs may be migrated")
    for item in inventory["sources"]:
        path = item["path"]
        expected = item["sha256"]
        if item["id"] in by_id:
            entry = by_id[item["id"]]
            snapshot = Path(entry["snapshot"])
            if (
                not snapshot.parts
                or snapshot.parts[0] != "editorial-history"
                or ".." in snapshot.parts
                or snapshot.is_absolute()
                or entry["path"] != item["path"]
                or entry["previous"] != expected
                or hashlib.sha256(
                    reader("publication/qcd/v0.3.0/" + snapshot.as_posix())
                ).hexdigest()
                != expected
                or not entry["reason"].strip()
            ):
                raise ValueError(f"Invalid editorial migration: {item['id']}")
            expected = entry["current"]
        if hashlib.sha256(reader(path)).hexdigest() != expected:
            raise ValueError(f"Source changed: {item['id']}: {path}")
    return inventory


def check(root=ROOT):
    inventory = json.loads((HERE / "source_inventory.json").read_text(encoding="utf-8"))
    migration = HERE / "edition_overrides.json"
    overrides = json.loads(migration.read_text(encoding="utf-8")) if migration.exists() else []
    return verify_inventory(inventory, overrides, lambda name: (root / name).read_bytes())


def check_archive(archive):
    prefix = "publication/qcd/v0.3.0/"
    inventory = json.loads(archive.read(prefix + "source_inventory.json"))
    migration = prefix + "edition_overrides.json"
    overrides = json.loads(archive.read(migration)) if migration in archive.namelist() else []
    return verify_inventory(inventory, overrides, archive.read)


if __name__ == "__main__":
    destination = HERE / "source_inventory.json"
    if destination.exists():
        print(f"Unchanged: {len(check()['sources'])} sources")
    else:
        inventory = {
            "schema_version": 1,
            "edition": "0.3.0-propuesta",
            "document_date": "2026-11-10",
            "timezone": "America/Mexico_City",
            "sources": [
                {"id": key, "path": path, "sha256": sha(ROOT / path)}
                for key, path in SOURCES.items()
            ],
        }
        destination.write_text(
            json.dumps(inventory, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(f"Frozen: {len(inventory['sources'])} sources")
