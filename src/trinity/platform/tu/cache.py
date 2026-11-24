"""Real SID store adapter and independent full/dirty/memo implementations."""

from time import monotonic


class ConventionalCache:
    def __init__(self, mode, *, numeric_type="integer"):
        self.mode = mode
        self.numeric_type = numeric_type
        self.records = {}
        self.memo = {}
        self.revision = 0
        self.hits = self.misses = self.evaluations = 0

    def epoch(self, sources):
        self.sources = dict(sources)
        self.current = {}

    def evaluate(self, task, deps, source, version):
        signature = (tuple((name, self.current[name][1]) for name in deps), source, version)
        key = (task, signature)
        record = self.memo.get(key) if self.mode == "memo" else self.records.get(task)
        if self.mode != "full" and record is not None and record[0] == signature:
            self.hits += 1
            self.current[task] = (record[1], record[2])
            return record[1]
        self.misses += 1
        self.evaluations += 1
        self.revision += 1
        total = sum(self.current[d][0] for d in deps) + source
        value = total % 1009 if self.numeric_type == "integer" else total / (len(deps) + 1)
        record = (signature, value, self.revision)
        self.records[task] = record
        self.memo[key] = record
        self.current[task] = (value, self.revision)
        return value


class SidCache:
    def __init__(self, tasks, *, reuse=True, numeric_type="integer", max_bytes=256 * 1024**2):
        from trinity.sid import Derivation, SidPlan, VariableDefinition, VariableKey, compile_plan
        from trinity.sid.operators import Operator, OperatorRegistry
        from trinity.sid.store import SidStore
        from trinity.sid.types import ValueType

        if numeric_type not in ("integer", "float64"):
            raise ValueError("unsupported numeric codec")
        value_type = ValueType.INTEGER if numeric_type == "integer" else ValueType.FLOAT64
        operator_id = "tu-modular-sum" if numeric_type == "integer" else "tu-mean"
        self.tasks = tuple(tasks)
        self.reuse = reuse
        self.keys = {}
        sources = sorted({t.source for t in tasks})
        self.sources = {s: VariableKey("TU", "workload", "source:" + s) for s in sources}
        definitions = [VariableDefinition(k, "owner", value_type) for k in self.sources.values()]
        for task in tasks:
            key = VariableKey("TU", "workload", task.id)
            self.keys[task.id] = key
            definitions.append(VariableDefinition(key, "owner", value_type, role="derived"))

        def contract(inputs, outputs, parameters):
            if (
                parameters
                or len(outputs) != 1
                or any(v.value_type != value_type for v in (*inputs, *outputs))
            ):
                raise ValueError("TU modular sum numeric contract")

        def compute(values, parameters):
            return (sum(values) % 1009 if numeric_type == "integer" else sum(values) / len(values),)

        def verify(values, result, parameters):
            if numeric_type == "float64":
                import math

                return len(result) == 1 and math.isclose(
                    result[0], math.fsum(values) / len(values), rel_tol=1e-12, abs_tol=1e-12
                )
            accumulator = 0
            for value in values:
                accumulator = (accumulator + value) % 1009
            return result == (accumulator,)

        registry = OperatorRegistry(
            (Operator(operator_id, 1, contract, compute, verify, "tu-independent-numeric-v1"),)
        )
        plan = SidPlan(
            "TU",
            "workload",
            1,
            "owner",
            tuple(definitions),
            tuple(
                Derivation(
                    t.id,
                    operator_id,
                    tuple(self.keys[d] for d in t.deps) + (self.sources[t.source],),
                    (self.keys[t.id],),
                )
                for t in tasks
            ),
        )
        self.compiled = compile_plan(plan, registry)
        self.store = SidStore(max_records=max(100000, len(tasks) * 100), max_bytes=max_bytes)
        self.refs = {}
        self.epoch_id = None
        self.counter = 0
        self.hits = self.misses = self.evaluations = 0

    def epoch(self, sources):
        from trinity.sid.model import EpochSpec

        if self.epoch_id is not None:
            self.store.finish(self.epoch_id)
        for name, value in sources.items():
            old = self.refs.get(name)
            if old is None or self.store.get(old).value != value:
                self.refs[name] = self.store.source(
                    self.compiled, self.sources[name], value, authorizer_id="owner"
                )
        self.counter += 1
        self.epoch_id = f"epoch-{self.counter}"
        spec = EpochSpec(
            self.epoch_id,
            self.compiled.fingerprint,
            tuple(self.refs[name] for name in sorted(self.sources)),
            tuple(self.keys.values()),
            "owner",
            monotonic() + 86400,
            max_operations=len(self.tasks),
        )
        self.store.open_epoch(self.compiled, spec, tuple((t.id, "worker") for t in self.tasks))

    def evaluate(self, task, deps, source, version):
        key = self.keys[task]
        satisfied = self.store.satisfied(self.epoch_id)
        if key in satisfied:
            return self.store.get(satisfied[key]).value
        record = self.store.reuse(self.epoch_id, key) if self.reuse else None
        if record is not None:
            self.hits += 1
            return record.value
        self.misses += 1
        self.evaluations += 1
        operation = self.compiled.operations[task]
        inputs = tuple(satisfied[k] for k in operation.inputs)
        operator = self.compiled.operators.get(operation.operator_id, 1)
        values = operator.execute(tuple(self.store.get(r).value for r in inputs), ())
        attempt = self.store.begin_attempt(self.epoch_id, task)
        self.store.publish_batch(
            self.epoch_id,
            task,
            attempt,
            inputs,
            values,
            producer_id="worker",
            authorizer_id="owner",
            message_id=f"{self.epoch_id}:{task}",
        )
        return self.store.get(self.store.satisfied(self.epoch_id)[key]).value

    def close(self):
        if self.epoch_id is not None:
            self.store.finish(self.epoch_id)
