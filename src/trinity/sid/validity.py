"""Full signatures and memoized recursive provenance checks; hashes are only indexes."""

from .types import CODEC, canonical


def signature(compiled, derivation, inputs):
    return canonical(
        (
            CODEC,
            compiled.fingerprint,
            derivation,
            tuple(compiled.definitions[k] for k in derivation.outputs),
            tuple(inputs),
        )
    )


def source_contract(compiled, key):
    definition = compiled.definitions[key]
    binding = compiled.ports.binding(key) if definition.role == "imported" else None
    port = compiled.ports.export(binding) if binding is not None else None
    return canonical((CODEC, definition, binding, port))


def is_valid_for_epoch(store, compiled, epoch, record, memo=None):
    memo = {} if memo is None else memo
    if store.get(record.ref) != record:
        return False
    if record.ref in memo:
        return memo[record.ref]
    visiting, stack = set(), [(record, False)]
    sources = set(epoch.sources)
    source_keys = set(compiled.sources)
    while stack:
        current, expanded = stack.pop()
        if current.ref in memo:
            continue
        if expanded:
            expected = tuple(
                sorted({source for ref in current.inputs for source in store.get(ref).source_refs})
            )
            memo[current.ref] = (
                all(memo.get(ref, False) for ref in current.inputs)
                and current.source_refs == expected
            )
            visiting.discard(current.ref)
            continue
        if current.ref in visiting:
            memo[current.ref] = False
            continue
        key = current.ref.key
        definition = compiled.definitions.get(key)
        if (
            store.get(current.ref) != current
            or not current.validation.passed
            or definition is None
            or current.authority_id != definition.authority_id
        ):
            memo[current.ref] = False
            continue
        if key in source_keys:
            memo[current.ref] = (
                current.ref in sources
                and current.validation.statement == source_contract(compiled, key)
            )
            continue
        operation = compiled.operations.get(current.operation_id)
        if (
            operation is None
            or current.plan_digest != compiled.fingerprint
            or key not in operation.outputs
            or tuple(ref.key for ref in current.inputs) != operation.inputs
            or current.signature != signature(compiled, operation, current.inputs)
        ):
            memo[current.ref] = False
            continue
        visiting.add(current.ref)
        stack.append((current, True))
        stack.extend((store.get(ref), False) for ref in reversed(current.inputs))
    return memo[record.ref]
