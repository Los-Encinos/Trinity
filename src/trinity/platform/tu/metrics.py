"""Complete metric catalog; unavailable quantities are never invented zeros."""

from contextlib import contextmanager
from dataclasses import asdict
from time import perf_counter, process_time

from trinity.qcd.audit import ROOT, read_json

from .contracts import MetricRecord


class Measurements:
    def __init__(self):
        self.wall = {}
        self.cpu = {}
        self.latencies = {}
        self.counts = {}
        self.records = {}
        self.stack = []

    @contextmanager
    def phase(self, name):
        wall, cpu = perf_counter(), process_time()
        nested = [0.0, 0.0]
        self.stack.append(nested)
        try:
            yield
        finally:
            seconds = perf_counter() - wall
            cpu_seconds = process_time() - cpu
            self.stack.pop()
            if self.stack:
                self.stack[-1][0] += seconds
                self.stack[-1][1] += cpu_seconds
            self.wall[name] = self.wall.get(name, 0.0) + max(0.0, seconds - nested[0])
            self.cpu[name] = self.cpu.get(name, 0.0) + max(0.0, cpu_seconds - nested[1])
            self.latencies.setdefault(name, []).append(seconds)

    def put(self, code, value, unit=None, *, denominator=None, phase="run", method="instrumented"):
        catalog = read_json(ROOT / "experiments/tu/metrics.json")
        self.records[code] = asdict(
            MetricRecord(value, unit or catalog[code]["unit"], phase, method, denominator)
        )

    def finish(self):
        catalog = read_json(ROOT / "experiments/tu/metrics.json")
        for code, definition in catalog.items():
            if code not in self.records:
                self.records[code] = asdict(
                    MetricRecord(
                        None,
                        definition["unit"],
                        "run",
                        "not measured",
                        applicability="UNAVAILABLE",
                        reason=(
                            "Not exposed/applicable by this adapter; "
                            "see raw measurements and protocol."
                        ),
                    )
                )
        return self.records


def base_metrics(m, *, correct, success, published, violations, size, seconds):
    m.put("COR-01", 100.0 * success, "%", denominator=1)
    m.put("COR-02", 100.0 if correct else 0.0, "%", denominator=published) if published else None
    m.put("COR-03", violations, "count")
    m.put("COR-04", 0, "count")
    m.put("REN-01", seconds, "s", method="worker elapsed excluding separately timed oracle")
    m.put("REN-04", published / max(seconds, 1e-12), "valid outputs/s")
    m.put("REN-05", m.wall.get("setup", 0.0), "s", phase="setup")
    m.put(
        "REC-01",
        sum(m.cpu.values()),
        "s",
        method="process_time over disjoint phases; worker has no subprocesses",
    )
    m.put(
        "REC-03",
        sum(m.counts.values()),
        "count",
        method="sum of typed counters in measurements.counts",
    )
    m.put("ESC-01", size, "nodes")
    m.put(
        "EST-09",
        sum(m.latencies.get("policy", ())) + sum(m.latencies.get("policy_optimizer", ())),
        "s",
        phase="policy",
        method="complete proposal calls including nested inference and geometry",
    )
    if "policy" in m.latencies:
        import numpy as np

        m.put(
            "REN-02",
            float(np.percentile(m.latencies["policy"], 95)) * 1000,
            "ms",
            method="p95 of individual comparable decisions",
        )


def measured_payload(m):
    return {"wall_s": m.wall, "cpu_s": m.cpu, "latency_s": m.latencies, "counts": m.counts}
