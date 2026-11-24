"""Read-only evidence extraction for the TU pilot results publication."""
# Long descriptive strings are stored intact in provenance metadata.
# ruff: noqa: E501

import hashlib
import json
import shutil
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def collect(output):
    evidence, data = output / "evidence", output / "data"
    evidence.mkdir()
    data.mkdir()
    inputs, selected = {}, {}

    def retain(source, relative):
        source = Path(source)
        target = output / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        assert sha(source) == sha(target)
        inputs[source.relative_to(ROOT).as_posix()] = {
            "sha256": sha(source),
            "archived_as": relative,
        }
        return target

    catalog_path = ROOT / "experiments/tu/pilot_evidence_20261113_v002.json"
    catalog = read(retain(catalog_path, "evidence/catalog.json"))
    assert sha(catalog["report"]["path"]) == catalog["report"]["sha256"]
    retain(catalog["report"]["path"], "evidence/technical-report.md")
    retain(ROOT / "experiments/tu/protocol.md", "evidence/protocol.md")
    retain(ROOT / "experiments/tu/metrics.json", "evidence/metrics.json")
    retain(ROOT / "references/SISTEMA_EDITORIAL_OFICIAL.md", "evidence/editorial-system.md")
    retain(ROOT / "docs/Trinity_TVS_Guia_Operacion.md", "evidence/tvs-guide.md")
    retain(
        ROOT / "results/tu_pilots_20261113_run03/main_budgets.json", "evidence/main-budgets.json"
    )
    retain(
        ROOT / "results/tu_pilots_20261113_run03/main_launches.json", "evidence/main-launches.json"
    )
    retain(catalog["regression"]["path"], "evidence/regression.json")
    retain(
        Path(catalog["regression"]["path"]).parent / "regression/stdout.log",
        "evidence/regression.log",
    )
    frames, units, curve_frames, coverage, comparisons, interactions, availability = (
        [],
        [],
        [],
        [],
        [],
        [],
        [],
    )
    states, locations = [], {}
    names = [
        "TU-P01",
        "TU-P02",
        "TU-P03",
        "TU-P03-B",
        "TU-P04-A",
        "TU-P04-B",
        "TU-P05",
        "TU-P06",
        "TU-T07",
    ]
    for name in names:
        item = next(i for i in catalog["pilots"] if i["pilot"] == name)
        root = (
            ROOT
            / "results"
            / ("tu_pilots_20261113_run04" if name == "TU-P02" else "tu_pilots_20261113_run03")
            / name
        )
        locations[name] = root
        assert sha(root / "manifest.json") == item["manifest_sha256"]
        assert sha(root / "audit.json") == item["audit_sha256"]
        assert read(root / "audit.json")["pass"]
        assert read(root / "provenance.json")["source_hash"] == item["source_hash"]
        prefix = f"evidence/{name}"
        for file in [
            "manifest.json",
            "audit.json",
            "provenance.json",
            "config.json",
            "pilot-evidence.json",
            "plan.json",
        ]:
            retain(root / file, f"{prefix}/{file}")
        replay = (
            "replay/replay.json"
            if (root / "replay/replay.json").exists()
            else "replay-valid-subset/replay.json"
        )
        assert read(root / replay)["pass"]
        retain(root / replay, f"{prefix}/replay.json")
        for file in [
            "analysis.json",
            "attempts.csv",
            "curves.csv",
            "coverage.csv",
            "metrics.csv",
            "latencies.csv",
        ]:
            retain(root / "analysis/v001" / file, f"{prefix}/analysis/{file}")
        frame = pd.read_csv(root / "analysis/v001/attempts.csv")
        frame.insert(0, "experiment", name)
        frames.append(frame)
        group = frame[frame.status == "COMPLETED_VALID"].groupby(
            ["experiment", "instance", "control"], sort=False
        )
        for keys, rows in group:
            if len(rows) != 3 or set(rows.repeat) != {0, 1, 2}:
                continue
            row = dict(zip(["experiment", "instance", "control"], keys, strict=True))
            for column in rows.select_dtypes(include="number").columns:
                if column not in {"instance", "repeat", "size"}:
                    row[column] = rows[column].mean()
            units.append(row)
        cf = pd.read_csv(root / "analysis/v001/curves.csv")
        cf.insert(0, "experiment", name)
        curve_frames.append(cf)
        af = read(root / "analysis/v001/analysis.json")
        comparisons += [{"experiment": name, **x} for x in af["comparisons"]]
        interactions += [{"experiment": name, **x} for x in af["interactions"]]
        coverage += [{"experiment": name, **x} for x in af["coverage"]]
        config, manifest = read(root / "config.json"), read(root / "manifest.json")
        counts = (
            pd.Series([a["status"] for a in manifest["attempts"].values()]).value_counts().to_dict()
        )
        states.append(
            {
                "experiment": name,
                "size": config["sizes"][0],
                "family": config["families"][0],
                "valid": counts.get("COMPLETED_VALID", 0),
                "timeout": counts.get("TIMEOUT", 0),
                "planned": len(read(root / "plan.json")["work"]),
                "controls": len(config["controls"]),
                "source_hash": item["source_hash"],
                "main_prepared": name != "TU-P01",
            }
        )
        metric = pd.read_csv(root / "analysis/v001/metrics.csv")
        for code, rows in metric.groupby("code"):
            availability.append(
                {
                    "experiment": name,
                    "code": code,
                    "available_records": int(rows.value.notna().sum()),
                    "total_records": len(rows),
                }
            )
        # Freeze an explicit, stable representative for illustrations, not for inference.
        control = {"TU-P01": "critical", "TU-P04-A": "scan", "TU-T07": "C6"}.get(name)
        if control:
            row = next(
                x
                for x in read(root / "plan.json")["work"]
                if not x["warmup"]
                and x["repeat"] == 0
                and x["instance"] == 0
                and x["control"] == control
            )
            raw = root / "raw" / row["id"]
            job = read(raw / "job.json")
            bundle_path = Path(job["bundle"]["path"])
            assert sha(bundle_path) == job["bundle"]["sha256"]
            selected[name] = {
                "row": row,
                "bundle": read(retain(bundle_path, f"{prefix}/illustration-instance.json")),
                "result": read(retain(raw / "result.json", f"{prefix}/illustration-result.json")),
            }
    attempts = pd.concat(frames, ignore_index=True)
    individual = pd.DataFrame(units)
    individual.to_csv(data / "instance-means.csv", index=False)
    attempts.to_csv(data / "measured-attempts.csv", index=False)
    pd.concat(curve_frames).to_csv(data / "canonical-curves.csv", index=False)
    pd.DataFrame(states).to_csv(data / "coverage-summary.csv", index=False)
    pd.DataFrame(availability).to_csv(data / "metric-availability.csv", index=False)
    pd.DataFrame(coverage).to_csv(data / "control-coverage.csv", index=False)
    write(data / "canonical-comparisons.json", comparisons)
    write(data / "canonical-interactions.json", interactions)
    # Phase A score pairs: all five instances, first measured repetition.
    pairs = []
    root = locations["TU-P03"]
    plan = read(root / "plan.json")["work"]
    for instance in range(5):
        records = {}
        for control in ["qcd", "scalar"]:
            row = next(
                x
                for x in plan
                if x["instance"] == instance
                and x["repeat"] == 0
                and x["control"] == control
                and not x["warmup"]
            )
            path = root / "raw" / row["id"] / "result.json"
            records[control] = read(
                retain(path, f"evidence/TU-P03/scores/{instance}-{control}.json")
            )["logical"]["scores"]
        assert len(records["qcd"]) == len(records["scalar"])
        pairs += [
            {
                "instance": instance,
                "candidate": i,
                "coherent": x,
                "scalar": y,
                "absolute_error": abs(x - y),
            }
            for i, (x, y) in enumerate(zip(records["qcd"], records["scalar"], strict=True))
        ]
    pd.DataFrame(pairs).to_csv(data / "qcd-score-pairs.csv", index=False)
    assert sum(s["valid"] for s in states) == 933 and sum(s["timeout"] for s in states) == 7
    assert len(attempts) == 705
    assert all(individual.groupby(["experiment", "control"]).size().drop(("TU-P01", "milp")) == 5)
    assert (
        individual[(individual.experiment == "TU-P01") & (individual.control == "milp")].shape[0]
        == 2
    )
    write(output / "input-inventory.json", inputs)
    write(
        data / "extraction-method.json",
        {
            "independent_unit": "instance within size/family; repeats averaged, no warmups",
            "complete_repeat_count": 3,
            "measured_attempts": 705,
            "warmups": 235,
            "pilot_comparisons_marked_primary": sum(bool(c.get("primary")) for c in comparisons),
            "pilot_holm_values_present": sum(c.get("p_holm") is not None for c in comparisons),
            "illustration_selection": "instance 0, first measured repetition; not selected by outcome",
        },
    )
    return individual, pd.DataFrame(states), selected, comparisons, interactions
