"""Frozen-source isolated campaigns, append-only attempts and scientific replay."""

import hashlib
import itertools
import json
import statistics
import sys
import time
from pathlib import Path

from trinity.qcd.audit import (
    ROOT,
    digest,
    inventory_artifacts,
    read_json,
    sha256,
    stable_seed,
    utc_now,
    verify_artifacts,
    write_json,
)

from .config import describe, resolve, variants
from .supervisor import supervised


def materialize(config):
    config = resolve(config)
    checkpoint = config["model"]["checkpoint"]
    if checkpoint is not None:
        path = Path(checkpoint["path"])
        payload = path.read_bytes()
        if hashlib.sha256(payload).hexdigest() != checkpoint["sha256"]:
            raise ValueError("checkpoint hash mismatch")
        config["model"]["parameters"] = json.loads(payload)["parameters"]
        config["model"]["checkpoint"] = None
        config = resolve(config)
    return config


def plan(config):
    config = materialize(config)
    jobs = []
    arms = variants(config)
    for world in range(config["worlds"]):
        seed = stable_seed("unification", config["domain"], world, master=config["master_seed"])
        for repeat in range(-1, config["repetitions"]):
            # Rotate admission order; seeds/instances never depend on this order.
            order = list(range(len(arms)))
            offset = (world + repeat + 1) % len(order)
            order = order[offset:] + order[:offset]
            for arm in order:
                job = {
                    "variant": arm,
                    "world": world,
                    "seed": seed,
                    "repeat": repeat,
                    "warmup": repeat < 0,
                    "config": arms[arm],
                }
                job["id"] = digest(job)[:24]
                jobs.append(job)
    return {**describe(config), "work": jobs}


def worker(job_path, output):
    from .adapters import execute

    job = read_json(job_path)
    result = execute(job["config"], job["seed"])
    write_json(Path(output) / "result.json", result, exclusive=True)
    return 0 if result["passed"] else 1


def freeze(output):
    # Reuse the full-regression source inventory, not QCD's narrower old snapshot.
    from trinity.p6.campaign import freeze_sources

    provenance = freeze_sources(output)
    protocol = ROOT / "experiments/platform/protocol.md"
    (output / "protocol.md").write_bytes(protocol.read_bytes())
    provenance["unification_protocol_sha256"] = sha256(protocol)
    write_json(output / "provenance.json", provenance)
    return provenance


def verify_sources(output):
    output = Path(output)
    provenance = read_json(output / "provenance.json")
    if sha256(output / "sources.zip") != provenance["archive_sha256"]:
        return False
    snapshot = output / "source_snapshot"
    return all(
        (snapshot / p).is_file() and sha256(snapshot / p) == h
        for p, h in provenance["sources"].items()
    )


def run(config, output, *, resume=False):
    output = Path(output).resolve()
    session = time.perf_counter()
    if resume:
        saved = read_json(output / "config.json")
        if config is not None and materialize(config) != saved:
            raise ValueError("resume configuration differs")
        config = resolve(saved)
        if not verify_sources(output) or not verify_artifacts(output)["pass"]:
            raise ValueError("resume sources/artifacts differ")
        manifest = read_json(output / "manifest.json")
        if manifest["status"] == "exploratory_complete":
            raise ValueError("completed campaign cannot resume")
        for item in manifest["attempts"].values():
            if item["status"] == "running":
                item["status"] = "interrupted"
    else:
        requested = config
        config = materialize(config)
        output.mkdir(parents=True, exist_ok=False)
        write_json(output / "requested-config.json", requested, exclusive=True)
        write_json(output / "config.json", config, exclusive=True)
        freeze(output)
        manifest = {
            "protocol": config["protocol_version"],
            "started_utc": utc_now(),
            "status": "running",
            "conformity": False,
            "attempts": {},
            "elapsed_s": 0.0,
            "technical_complete": False,
            "evidence_strength": "exploratory_only",
            "advantage_observed": None,
        }
        write_json(output / "plan.json", plan(config), exclusive=True)
    previous_elapsed = manifest["elapsed_s"]
    resource = config["resources"]
    snapshot = output / "source_snapshot"

    def remaining():
        return resource["budget_s"] - previous_elapsed - (time.perf_counter() - session)

    def record():
        manifest["elapsed_s"] = previous_elapsed + time.perf_counter() - session
        write_json(output / "manifest.json", manifest)

    record()  # A crash during conformity must still leave a resumable attempt ledger.
    try:
        if not manifest["conformity"]:
            conformity = output / "conformity"
            if conformity.exists():
                manifest["status"] = "blocked_conformity"
                return manifest
            conformity.mkdir()
            tests = ["tests/test_platform.py"] if config["profile"] == "smoke" else []
            command = [sys.executable, "-m", "pytest", "-q", *tests]
            budget = min(900, remaining() - resource["audit_reserve_s"])
            if budget <= 0:
                manifest["status"] = "budget_exhausted"
                return manifest
            result = supervised(
                command,
                conformity,
                timeout_s=budget,
                memory_bytes=resource["memory_bytes"],
                cwd=snapshot,
            )
            manifest["conformity"] = (
                result["exit_code"] == 0 and result["termination_reason"] is None
            )
            manifest["conformity_scope"] = "platform_contracts" if tests else "full_regression"
            record()
            if not manifest["conformity"]:
                manifest["status"] = "blocked_conformity"
                return manifest
        for job in read_json(output / "plan.json")["work"]:
            if job["id"] in manifest["attempts"]:
                continue
            available = remaining() - resource["audit_reserve_s"]
            if available <= 0:
                break
            directory = output / "raw" / job["id"]
            directory.mkdir(parents=True, exist_ok=False)
            write_json(directory / "job.json", job, exclusive=True)
            attempt = {"status": "running", "started_utc": utc_now()}
            manifest["attempts"][job["id"]] = attempt
            record()
            command = [
                sys.executable,
                "-m",
                "trinity.platform",
                "_worker",
                "--job",
                str(directory / "job.json"),
                "--output",
                str(directory),
            ]
            observation = supervised(
                command,
                directory,
                timeout_s=min(resource["job_timeout_s"], available),
                memory_bytes=resource["memory_bytes"],
                cwd=snapshot,
            )
            passed = observation["exit_code"] == 0 and observation["termination_reason"] is None
            if passed:
                passed = read_json(directory / "result.json")["passed"]
            attempt.update(
                status="completed" if passed else "failed",
                finished_utc=utc_now(),
                supervisor=observation,
            )
            record()
        expected = len(read_json(output / "plan.json")["work"])
        complete = len(manifest["attempts"]) == expected and all(
            a["status"] == "completed" for a in manifest["attempts"].values()
        )
        manifest.update(
            status="exploratory_complete" if complete else "incomplete", technical_complete=complete
        )
    except BaseException:
        manifest["status"] = "interrupted"
        raise
    finally:
        record()
        inventory_artifacts(output)
        check = audit(output)
        write_json(output / "audit.json", check)
        if not check["pass"]:
            manifest.update(technical_complete=False, status="audit_failed")
            record()
            inventory_artifacts(output)
    if manifest["technical_complete"]:
        try:
            reproduction = replay(
                output, output / "replay", deadline=time.perf_counter() + remaining()
            )
            manifest["replay_pass"] = reproduction["pass"]
            if not reproduction["pass"]:
                manifest.update(technical_complete=False, status="replay_failed")
            record()
            inventory_artifacts(output)
            analyze(output)
        except BaseException:
            manifest.update(technical_complete=False, status="closure_failed")
            record()
            inventory_artifacts(output)
            raise
    return manifest


def audit(output):
    output = Path(output)
    integrity = verify_artifacts(output)
    sources = verify_sources(output)
    manifest = read_json(output / "manifest.json")
    jobs = {j["id"]: j for j in read_json(output / "plan.json")["work"]}
    if not integrity["pass"] or not sources:
        return {
            "pass": False,
            "sources_pass": sources,
            "integrity": integrity,
            "errors": ["corrupt sources or artifacts"],
            "confirmation": False,
        }
    errors = []
    complete = len(manifest["attempts"]) == len(jobs) and all(
        item["status"] == "completed" for item in manifest["attempts"].values()
    )
    if manifest["technical_complete"] and (
        not complete or not manifest["conformity"] or manifest.get("replay_pass") is False
    ):
        errors.append("technical completion contradicts coverage/conformity/replay")
    for key, attempt in manifest["attempts"].items():
        if key not in jobs:
            errors.append(f"unknown attempt {key}")
            continue
        if attempt["status"] == "completed":
            directory = output / "raw" / key
            row = read_json(directory / "result.json")
            supervisor = read_json(directory / "supervisor.json")
            if (
                read_json(directory / "job.json") != jobs[key]
                or not row["passed"]
                or digest(row["logical"]) != row["logical_hash"]
                or supervisor["exit_code"] != 0
                or supervisor["termination_reason"] is not None
            ):
                errors.append(f"invalid completed attempt {key}")
    return {
        "pass": integrity["pass"] and sources and not errors,
        "sources_pass": sources,
        "integrity": integrity,
        "errors": errors,
        "coverage": {
            "planned": len(jobs),
            "attempted": len(manifest["attempts"]),
            "completed": sum(a["status"] == "completed" for a in manifest["attempts"].values()),
        },
        "technical_complete": manifest["technical_complete"],
        "confirmation": False,
    }


def analyze(output):
    """New immutable analysis revision; warmups excluded and repeats nested by world."""
    output = Path(output)
    check = audit(output)
    if not check["pass"]:
        raise ValueError("cannot analyze corrupt evidence")
    root = output / "analysis"
    root.mkdir(exist_ok=True)
    revision = 1
    while (root / f"v{revision:03}").exists():
        revision += 1
    directory = root / f"v{revision:03}"
    directory.mkdir()
    jobs = read_json(output / "plan.json")["work"]
    manifest = read_json(output / "manifest.json")
    rows = []
    cells = {}
    for job in jobs:
        attempt = manifest["attempts"].get(job["id"])
        if not attempt or attempt["status"] != "completed" or job["warmup"]:
            continue
        row = read_json(output / "raw" / job["id"] / "result.json")
        score = float(row.get("metrics", {}).get("success_valid", row["passed"]))
        cell = cells.setdefault((job["world"], job["variant"]), [])
        cell.append((score, attempt["supervisor"]["wall_time_s"]))
        rows.append(
            {
                "job": job["id"],
                "world": job["world"],
                "variant": job["variant"],
                "success": score,
                "elapsed_s": attempt["supervisor"]["wall_time_s"],
                "logical_hash": row["logical_hash"],
                "rss_peak_observed": attempt["supervisor"].get("peak_rss_bytes"),
                "score_reuses": row.get("metrics", {}).get("score_reuses", 0),
                "score_executions": row.get("metrics", {}).get("score_executions", 0),
                "topology_compile_s": row.get("metrics", {}).get("topology_compile_s", 0),
            }
        )
    means = {k: tuple(statistics.mean(x[i] for x in v) for i in range(2)) for k, v in cells.items()}
    contrasts = []
    arms = variants(read_json(output / "config.json"))
    factors = ("dependencies", "policy", "qcd", "geometry")
    if len(arms) == 16:
        for order in (1, 2):
            for selected in itertools.combinations(factors, order):
                per_world = []
                for world in sorted({k[0] for k in means}):
                    if any((world, i) not in means for i in range(16)):
                        continue
                    total = 0.0
                    for i, arm in enumerate(arms):
                        sign = 1
                        for factor in selected:
                            sign *= (
                                1
                                if arm[factor]
                                in (
                                    "sid"
                                    if factor == "dependencies"
                                    else "crc"
                                    if factor == "policy"
                                    else "predictor"
                                    if factor == "qcd"
                                    else "compiled",
                                )
                                else -1
                            )
                        total += sign * means[world, i][0]
                    per_world.append(total / (8 if order == 1 else 4))
                contrasts.append(
                    {
                        "factors": selected,
                        "independent_worlds": len(per_world),
                        "world_contrasts": per_world,
                        "mean": statistics.mean(per_world) if per_world else None,
                        "inference": "descriptive_exploratory",
                    }
                )
    ceiling = bool(rows) and all(r["success"] == 1 for r in rows)
    report = {
        "rows": rows,
        "contrasts": contrasts,
        "ceiling": ceiling,
        "raw_observations_changed": False,
        "confirmation": False,
        "incomplete_coverage": not manifest["technical_complete"],
        "interpretation": "No advantage or statistical equivalence is established.",
        "analysis_source_sha256": sha256(__file__),
        "observation_source_hash": read_json(output / "provenance.json")["source_hash"],
    }
    (directory / "analysis_source.py").write_bytes(Path(__file__).read_bytes())
    write_json(directory / "analysis.json", report, exclusive=True)
    table = [
        "",
        "| Variante | Mundos independientes | Éxito medio | "
        "Tiempo medio total, s | Reutilizaciones SID |",
        "|---:|---:|---:|---:|---:|",
    ]
    for variant in range(len(arms)):
        worlds = [value for (world, arm), value in means.items() if arm == variant]
        if worlds:
            table.append(
                f"| {variant} | {len(worlds)} | {statistics.mean(v[0] for v in worlds):.3f} | "
                f"{statistics.mean(v[1] for v in worlds):.6f} | "
                f"{sum(r['score_reuses'] for r in rows if r['variant'] == variant)} |"
            )
    (directory / "report.md").write_text(
        "# Trinity — unificación exploratoria\n\n"
        f"Estado: {manifest['status']}. Muestras medidas: {len(rows)}.\n\n"
        f"Techo de éxito: {ceiling}. Confirmación: no ejecutada.\n\n"
        "Las repeticiones están anidadas por mundo; los contrastes son descriptivos. "
        "El cierre técnico no establece ventaja ni equivalencia estadística. "
        "Los tiempos incluyen arranque, oráculo, preparación, validación y cierre.\n"
        + "\n".join(table)
        + "\n",
        encoding="utf-8",
    )
    inventory_artifacts(output)
    write_json(output / "audit.json", audit(output))
    return report


def replay(source, output, *, deadline=None):
    source, output = Path(source).resolve(), Path(output).resolve()
    if not audit(source)["pass"]:
        raise ValueError("cannot replay corrupt evidence")
    output.mkdir(parents=True, exist_ok=False)
    manifest = read_json(source / "manifest.json")
    results = []
    for job in read_json(source / "plan.json")["work"]:
        if (
            manifest["attempts"].get(job["id"], {}).get("status") != "completed"
            or job["warmup"]
            or job["repeat"] != 0
        ):
            continue
        if deadline is not None and time.perf_counter() >= deadline:
            results.append({"job": job["id"], "pass": False, "reason": "audit_budget"})
            break
        directory = output / job["id"]
        directory.mkdir()
        observation = supervised(
            [
                sys.executable,
                "-m",
                "trinity.platform",
                "_worker",
                "--job",
                str(source / "raw" / job["id"] / "job.json"),
                "--output",
                str(directory),
            ],
            directory,
            timeout_s=min(
                job["config"]["resources"]["job_timeout_s"], deadline - time.perf_counter()
            )
            if deadline
            else job["config"]["resources"]["job_timeout_s"],
            memory_bytes=job["config"]["resources"]["memory_bytes"],
            cwd=source / "source_snapshot",
        )
        passed = observation["exit_code"] == 0 and observation["termination_reason"] is None
        if passed:
            passed = (
                read_json(directory / "result.json")["logical_hash"]
                == read_json(source / "raw" / job["id"] / "result.json")["logical_hash"]
            )
        results.append({"job": job["id"], "pass": passed})
    report = {
        "pass": bool(results) and all(r["pass"] for r in results),
        "jobs": results,
        "source_hash": read_json(source / "provenance.json")["source_hash"],
    }
    write_json(output / "replay.json", report, exclusive=True)
    return report
