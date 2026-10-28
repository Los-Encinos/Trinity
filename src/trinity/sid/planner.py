"""Demand closures and incremental invalidation independent of transport."""


class Planner:
    def __init__(self, compiled):
        self.compiled = compiled
        self.producers = compiled.producers
        self.consumers = {
            key: tuple(d.operation_id for d in compiled.plan.derivations if key in d.inputs)
            for key in compiled.definitions
        }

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
        return tuple(
            sorted(
                (
                    d
                    for d in self.compiled.plan.derivations
                    if d.operation_id in pending
                    and any(k in required for k in d.outputs)
                    and all(k in satisfied for k in d.inputs)
                ),
                key=lambda d: (
                    not any(k in required for k in d.outputs),
                    d.estimated_cost,
                    d.operation_id,
                ),
            )
        )
