"""Demand closures and incremental invalidation independent of transport."""


class Planner:
    def __init__(self, compiled):
        self.compiled = compiled
        self.producers = compiled.producers
        consumers = {key: [] for key in compiled.definitions}
        self._inputs = {d.operation_id: frozenset(d.inputs) for d in compiled.plan.derivations}
        for operation, inputs in self._inputs.items():
            for key in inputs:
                consumers[key].append(operation)
        self.consumers = {key: tuple(values) for key, values in consumers.items()}
        self._available = None
        self._missing = {}
        self._ready = set()

    def required(self, outputs):
        found, todo = set(), list(outputs)
        while todo:
            key = todo.pop()
            if key not in self.compiled.definitions:
                raise ValueError("unknown demanded output")
            if key not in found:
                found.add(key)
                if key in self.producers:
                    todo.extend(self.compiled.operations[self.producers[key]].inputs)
        return frozenset(found)

    def affected(self, changes):
        found, todo = set(changes), list(changes)
        while todo:
            for operation in self.consumers[todo.pop()]:
                for key in self.compiled.operations[operation].outputs:
                    if key not in found:
                        found.add(key)
                        todo.append(key)
        return frozenset(found)

    def ready(self, required, satisfied, pending):
        available = set(satisfied)
        if self._available is None or not self._available.issubset(available):
            self._missing = {op: len(inputs - available) for op, inputs in self._inputs.items()}
            self._ready = {op for op, count in self._missing.items() if count == 0}
        else:
            for key in available - self._available:
                for op in self.consumers.get(key, ()):
                    self._missing[op] -= 1
                    if self._missing[op] == 0:
                        self._ready.add(op)
        self._available = available
        return tuple(
            sorted(
                (
                    self.compiled.operations[operation]
                    for operation in self._ready.intersection(pending)
                    if any(k in required for k in self.compiled.operations[operation].outputs)
                ),
                key=lambda d: (
                    not any(k in required for k in d.outputs),
                    d.estimated_cost,
                    d.operation_id,
                ),
            )
        )
