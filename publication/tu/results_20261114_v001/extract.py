"""Frozen editorial evidence for the eleven authorized main conditions."""

import csv
import hashlib
import json
import shutil
import statistics
from collections import Counter, defaultdict
from pathlib import Path


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def sha(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")


def csv_write(path, rows):
    fields = sorted({k for r in rows for k in r})
    with path.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields or ["condition"])
        writer.writeheader()
        writer.writerows(rows)


def collect(program, output):
    from trinity.platform.tu.campaign import audit
    from trinity.platform.tu.program import analyze

    program, output = Path(program), Path(output)
    closure = program / "scope-closure"
    if not (closure / "closure.json").exists():
        raise ValueError("safe campaign closure required before heavy editorial work")
    scope, state, definition = (
        read(closure / "report-scope.json"),
        read(program / "registry.json"),
        read(program / "program.json"),
    )
    if state["status"] != "CLOSED_BY_SCOPE" or len(scope["primary_ids"]) != 11:
        raise ValueError("unexpected report scope or active dispatcher")
    output.mkdir(parents=True, exist_ok=False)
    frozen, data = output / "frozen", output / "data"
    frozen.mkdir()
    data.mkdir()
    inventory = {}

    def copy(source, target):
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        inventory[str(Path(source).resolve())] = {
            "sha256": sha(source),
            "archived_as": target.relative_to(output).as_posix(),
        }
        if sha(target) != sha(source):
            raise ValueError("editorial copy mismatch")

    for filename in ("program.json", "registry.json", "software-verification.json"):
        copy(program / filename, frozen / filename)
    for filename in (
        "report-scope.json",
        "closure.json",
        "handoff.json",
        "registry-before.json",
        "close_scope_source.py",
    ):
        copy(closure / filename, frozen / filename)
    for phase in ("audit", "replay", "analyze"):
        for path in (closure / phase).glob("*"):
            if path.is_file() and path.suffix in (".json", ".log"):
                copy(path, frozen / "scope-exports" / phase / path.name)
    supplementary = Path(read(closure / "closure.json")["supplementary"])
    for name in (
        "config.json",
        "manifest.json",
        "plan.json",
        "provenance.json",
        "artifacts.json",
        "pilot-evidence.json",
        "audit.json",
        "replay/replay.json",
    ):
        if (supplementary / name).exists():
            copy(supplementary / name, frozen / "supplementary" / name)
    aggregation = Path(analyze(program)["analysis"])
    for filename in ("comparisons.json", "coverage.csv", "processes.csv", "realized.csv"):
        copy(aggregation / filename, data / ("program-" + filename))
    summaries, attempts, coverages, phases, counts, examples, certificates = (
        [],
        [],
        [],
        [],
        [],
        {},
        [],
    )
    profiles, audits = [], []
    for row in definition["rows"]:
        ident = row["id"]
        if ident not in scope["primary_ids"]:
            continue
        root = Path(state["rows"][ident]["main"])
        report = audit(root)
        if not report["pass"] or not report["technical_complete"]:
            raise ValueError(f"primary evidence corrupt or incomplete: {ident}")
        audits.append({"condition": ident, **report})
        config, manifest, plan = (
            read(root / "config.json"),
            read(root / "manifest.json"),
            read(root / "plan.json"),
        )
        label = config["experiment_id"] + ("-B" if config["training"]["selection_phase"] else "")
        if config["experiment_id"] == "TU-P01":
            label += "/" + config["families"][0]
        dest = frozen / ident
        files = (
            "config.json",
            "manifest.json",
            "plan.json",
            "provenance.json",
            "preregister.json",
            "artifacts.json",
            "sources.zip",
            "metrics.json",
            "protocol.md",
            "replay/replay.json",
            "pilot_evidence.json",
        )
        for name in files:
            if (root / name).exists():
                copy(root / name, dest / name)
        for p in (root / "frozen_models").glob("*.json"):
            copy(p, dest / "frozen_models" / p.name)
        analysis = sorted((root / "analysis").glob("*/analysis.json"))[-1].parent
        for p in analysis.iterdir():
            if p.is_file() and p.suffix in (".json", ".csv", ".py"):
                copy(p, dest / "analysis" / p.name)
        native = read(analysis / "analysis.json")
        with (analysis / "curves.csv").open(encoding="utf-8", newline="") as f:
            summaries.extend({"condition": ident, "profile": label, **v} for v in csv.DictReader(f))
        with (analysis / "attempts.csv").open(encoding="utf-8", newline="") as f:
            attempts.extend({"condition": ident, "profile": label, **v} for v in csv.DictReader(f))
        coverages.extend({"condition": ident, "profile": label, **v} for v in native["coverage"])
        totals = Counter(a["status"] for a in manifest["attempts"].values())
        runner_records = []
        for p in root.parent.glob("*.process/supervisor.json"):
            record = read(p)
            args = record.get("command", [])
            if len(args) > 3 and args[3] == "run":
                runner_records.append(record)
                copy(p, dest / "runner" / p.parent.name / "supervisor.json")
        if not runner_records:
            raise ValueError("full campaign process accounting unavailable")
        profiles.append(
            {
                "condition": ident,
                "profile": label,
                "experiment": config["experiment_id"],
                "size": config["sizes"][0],
                "family": config["families"][0],
                "instances": config["instances"],
                "repetitions": config["repetitions"],
                "controls": config["controls"],
                "attempts": len(plan["work"]),
                "warmups": sum(j["warmup"] for j in plan["work"]),
                "valid": totals["COMPLETED_VALID"],
                "statuses": dict(totals),
                "manifest_elapsed_s": manifest["elapsed_s"],
                "elapsed_s": sum(v["wall_time_s"] for v in runner_records),
                "source_hash": read(root / "provenance.json")["source_hash"],
                "original_bundle": str(root),
                "primary_metrics": row["design"]["primary_metrics"],
                "simulation": config["simulation"],
            }
        )
        for j in plan["work"]:
            if j["warmup"] or j["repeat"] != 0:
                continue
            path = root / "raw" / j["id"] / "result.json"
            x = read(path)
            for phase, seconds in x["measurements"]["wall_s"].items():
                phases.append(
                    {
                        "condition": ident,
                        "profile": label,
                        "control": j["control"],
                        "instance": j["instance"],
                        "phase": phase,
                        "seconds": seconds,
                    }
                )
            count = {
                "condition": ident,
                "profile": label,
                "control": j["control"],
                "instance": j["instance"],
                **x["measurements"]["counts"],
            }
            if config["experiment_id"] == "TU-T07":
                count["growth_commits"] = sum(t.get("kind") == "grow" for t in x["trace"])
            count["nodes_actual"] = x.get("dimensions", {}).get("nodes")
            if "results" in x["logical"]:
                count["final_results"] = len(x["logical"]["results"])
            if config["experiment_id"] == "TU-P04-B":
                queries = x["logical"]["queries"]
                count["reachable_fraction"] = sum(v["cost"] is not None for v in queries) / len(
                    queries
                )
            if config["experiment_id"] == "TU-P06":
                count["recoveries_total"] = len(x["logical"]["recovery"])
                count["recoveries_censored"] = sum(v["censored"] for v in x["logical"]["recovery"])
            counts.append(count)
            if config["experiment_id"] == "TU-P01" and j["control"] == "milp":
                sol = x["solver"]
                if not sol["optimal"] or sol["status"] != 0:
                    raise ValueError("P01 reference lacks optimum certificate")
                certificates.append(
                    {
                        "condition": ident,
                        "profile": label,
                        "instance": j["instance"],
                        **{
                            k: sol[k]
                            for k in ("objective", "bound", "gap", "status", "optimal", "variables")
                        },
                    }
                )
            if j["instance"] == 0:
                copy(path, dest / "illustrations" / (j["control"] + "-result.json"))
                source = root / "preparation/instances" / (j["bundle_id"] + ".json")
                target = dest / "illustrations" / "instance.json"
                if not target.exists():
                    copy(source, target)
                examples.setdefault(
                    label, {"condition": ident, "instance": target.relative_to(output).as_posix()}
                )
    if len(profiles) != 11:
        raise ValueError("report primary count differs from authorized cut")
    for name, rows in (
        ("summary", summaries),
        ("attempts", attempts),
        ("coverage", coverages),
        ("phases", phases),
        ("mechanisms", counts),
        ("optima", certificates),
    ):
        csv_write(data / (name + ".csv"), rows)
    write(data / "profiles.json", profiles)
    write(data / "examples.json", examples)
    write(data / "audits.json", audits)
    write(output / "input-inventory.json", inventory)
    return profiles


def instance_means(attempts):
    groups = defaultdict(list)
    for r in attempts:
        if r["status"] == "COMPLETED_VALID":
            groups[r["condition"], r["control"], r["instance"]].append(r)
    units = []
    for (condition, control, instance), rows in groups.items():
        if len(rows) != 3 or len({r["logical_hash"] for r in rows}) != 1:
            raise ValueError("incomplete or unstable scientific repetitions")
        common = set.intersection(*(set(r) for r in rows))
        values = {}
        for k in common:
            if k in ("id", "instance", "size", "repeat", "logical_hash"):
                continue
            try:
                values[k] = statistics.mean(
                    float(r[k] == "True") if r[k] in ("True", "False") else float(r[k])
                    for r in rows
                )
            except (ValueError, TypeError):
                pass
        units.append(
            {
                "condition": condition,
                "control": control,
                "instance": int(instance),
                "profile": rows[0]["profile"],
                **values,
            }
        )
    return units
