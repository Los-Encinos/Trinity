"""Pure P6 inference DAGs: stable sources, optional SID, independent admission."""

import asyncio
from dataclasses import asdict, replace

import numpy as np

from trinity.p6.policies import Predictor
from trinity.poisson_spec import NumericArray
from trinity.qcd.audit import digest
from trinity.qcd.training import evaluate_model
from trinity.sid import (
    Derivation,
    ExecutionBinding,
    SidEngine,
    SidPlan,
    VariableDefinition,
    VariableKey,
    compile_plan,
)
from trinity.sid.operators import Operator, OperatorRegistry
from trinity.sid.types import ValueType

from .topology import (
    LogicalResponsibilities,
    compile_structure,
    declared_registry,
    declared_routes,
)
from .work import FullWorkProvider


class ScoringService:
    def __init__(
        self,
        kind,
        parameters,
        *,
        dependencies="full",
        policy="sid",
        geometry="spherical",
        executor="coherent",
    ):
        from trinity.geometry import Sphere
        from trinity.sid.routes import Routes
        from trinity.structure import StructuralRegistry

        self.kind = kind
        self.parameters = np.array(parameters, dtype=float, copy=True)
        self.parameters.flags.writeable = False
        self._predictor = Predictor(kind, self.parameters)
        self._predictor.spec = replace(self._predictor.spec, executor=executor)
        self.spec = self._predictor.spec
        self.model_hash = digest(
            {
                "kind": kind,
                "parameters": self.parameters,
                "spec": asdict(self.spec),
                "encoder": "p6-feature-pair-v1",
            }
        )
        self.dependencies, self.policy = dependencies, policy
        registry = StructuralRegistry(Sphere("owner", (0, 0, 0), 4))
        registry.add_world("scores", "owner")
        registry.add_module(Sphere("worker", (0, 0, 0), 1), "scores")
        self.topology = compile_structure(registry)
        if geometry == "compiled":
            registry = declared_registry(self.topology)
            routes = declared_routes(registry, self.topology)
        else:
            routes = Routes(registry)
        self.runner = asyncio.Runner()
        self.engine = (
            SidEngine(
                registry,
                routes=routes,
                capacity=1,
                selection_policy=policy,
                responsibility_provider=LogicalResponsibilities(),
            )
            if dependencies == "sid"
            else None
        )
        self.full = FullWorkProvider(policy=policy)
        self.routes = routes
        self.plans, self.sources = {}, {}
        self.executions = self.reuses = self.calls = 0
        self.closed = False

    def _vector(self, inputs):
        trace = self._predictor.trace(inputs)
        if self.kind == "qcd":
            return np.array([trace["scores"][0], *trace["weights"][0], *trace["phases"][0]])
        return np.array([trace["scores"][0]])

    def _compile(self, ids):
        identity = tuple(sorted(ids))
        if len(identity) != len(set(identity)) or not identity:
            raise ValueError("unique nonempty candidate IDs required")
        if identity in self.plans:
            return self.plans[identity]
        if len(self.plans) >= 256:
            raise ValueError("scoring plan history budget exhausted")
        task = "scoring:" + digest((identity, self.model_hash))

        def contract(inputs, outputs, parameters):
            if (
                parameters != (("model", self.model_hash),)
                or len(inputs) != 1
                or len(outputs) != 1
                or any(v.value_type != ValueType.FLOAT64_ARRAY for v in (*inputs, *outputs))
            ):
                raise ValueError("immutable scoring array/model contract required")

        def execute(values, parameters):
            x = values[0].array()
            if x.shape != (2,):
                raise ValueError("P6 encoder requires two features")
            return (NumericArray.pack(self._vector(x.reshape(1, 2))),)

        def validate(values, results, parameters):
            actual = results[0].array()
            if self.kind == "qcd":
                expected = evaluate_model(
                    self.parameters,
                    values[0].array().reshape(1, 2),
                    replace(self.spec, executor="scalar"),
                )[0]
            else:
                expected = self._predictor.scores(values[0].array().reshape(1, 2))[0]
            return (
                actual.shape == ((7,) if self.kind == "qcd" else (1,))
                and np.isfinite(actual).all()
                and abs(actual[0] - expected) <= 1e-10
            )

        operators = OperatorRegistry(
            (Operator("p6-score", 1, contract, execute, validate, "p6-independent-score-v1"),)
        )
        variables, operations, bindings = [], [], []
        keys = {}
        for identifier in identity:
            source = VariableKey("scores", task, "features:" + identifier)
            output = VariableKey("scores", task, "score:" + identifier)
            keys[identifier] = (source, output)
            variables.extend(
                (
                    VariableDefinition(source, "owner", ValueType.FLOAT64_ARRAY),
                    VariableDefinition(output, "owner", ValueType.FLOAT64_ARRAY, role="derived"),
                )
            )
            name = "score:" + identifier
            operations.append(
                Derivation(
                    name,
                    "p6-score",
                    (source,),
                    (output,),
                    parameters=(("model", self.model_hash),),
                    estimated_cost=0.001,
                )
            )
            bindings.append(ExecutionBinding(name, "worker", "owner", "scores"))
        compiled = compile_plan(
            SidPlan("scores", task, 1, "owner", tuple(variables), tuple(operations)), operators
        )
        result = compiled, tuple(bindings), keys
        self.plans[identity] = result
        return result

    async def _score(self, x, ids):
        compiled, bindings, keys = self._compile(ids)
        values = {keys[i][0]: NumericArray.pack(row) for i, row in zip(ids, x, strict=True)}
        outputs = tuple(keys[i][1] for i in ids)
        if self.engine is None:
            before = self.full.executions
            results = await self.full.execute(
                compiled, values, bindings, outputs, routes=self.routes
            )
            self.executions += self.full.executions - before
        else:
            refs = self.sources.setdefault(compiled.fingerprint, {})
            for key, value in values.items():
                old = refs.get(key)
                if old is None or self.engine.store.get(old).value != value:
                    refs[key] = self.engine.store.source(
                        compiled, key, value, authorizer_id="owner"
                    )
            epoch = self.engine.open_epoch(
                compiled,
                tuple(refs[k] for k in compiled.sources),
                outputs=outputs,
                bindings=bindings,
                timeout=30,
            )
            result = await self.engine.wait(epoch)
            if result.state != "COMPLETED":
                raise ValueError("scoring DAG failed: " + result.reason)
            results = tuple(r.value for r in result.records)
            self.executions += result.executions
            self.reuses += result.reuses
        return np.array([r.array() for r in results])

    def trace_batch(self, inputs, ids):
        if self.closed:
            raise RuntimeError("closed scoring service")
        x = np.asarray(inputs, dtype=float).reshape(-1, 2)
        if not np.isfinite(x).all() or len(x) != len(ids):
            raise ValueError("invalid scoring batch")
        ids = tuple(str(i) for i in ids)
        self.calls += 1
        result = self.runner.run(self._score(x, ids))
        trace = {"model": self.kind, "inputs": x.tolist(), "scores": result[:, 0].tolist()}
        if self.kind == "qcd":
            trace.update(weights=result[:, 1:4].tolist(), phases=result[:, 4:7].tolist())
        return trace

    def accounting(self):
        events = self.engine.events if self.engine else self.full.events
        return {
            "score_calls": self.calls,
            "score_executions": self.executions,
            "score_reuses": self.reuses,
            "score_plans": len(self.plans),
            "dispatch_order": [e["work"].operation_id for e in events if e["kind"] == "DISPATCH"],
            "crc_effect_may_be_degenerate": True,
            "model_hash": self.model_hash,
        }

    def close(self):
        if not self.closed:
            if self.engine:
                self.runner.run(self.engine.close())
            self.runner.close()
            self.closed = True

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
