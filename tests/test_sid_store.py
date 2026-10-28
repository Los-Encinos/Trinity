from dataclasses import replace
from time import monotonic

import pytest

from trinity.sid import (
    Derivation,
    EpochSpec,
    Operator,
    OperatorRegistry,
    SidPlan,
    SidStore,
    ValueType,
    VariableDefinition,
    VariableKey,
    compile_plan,
)
from trinity.sid.types import canonical


def pair_fixture(store=None):
    x, y, z = tuple(VariableKey("W", "pair", n) for n in ("x", "y", "z"))
    plan = SidPlan(
        "W",
        "pair",
        1,
        "P",
        (
            VariableDefinition(x, "P", ValueType.INTEGER),
            VariableDefinition(y, "P", ValueType.INTEGER, role="derived"),
            VariableDefinition(z, "P", ValueType.INTEGER, role="derived"),
        ),
        (Derivation("pair", "pair", (x,), (y, z)),),
    )
    operator = Operator(
        "pair",
        1,
        lambda i, o, p: None,
        lambda v, p: (v[0], v[0] + 1),
        lambda v, r, p: r == (v[0], v[0] + 1),
        "pair-independent-v1",
    )
    compiled = compile_plan(plan, OperatorRegistry((operator,)))
    store = store if store is not None else SidStore()
    ref = store.source(compiled, x, 2, authorizer_id="P")
    epoch = EpochSpec("e", compiled.fingerprint, (ref,), (y, z), "P", monotonic() + 10)
    store.open_epoch(compiled, epoch, (("pair", "A"),))
    attempt = store.begin_attempt("e", "pair")
    return store, compiled, epoch, ref, attempt


@pytest.mark.parametrize(
    "fault",
    ["authority", "producer", "attempt", "reads", "partial", "type", "value", "inactive", "budget"],
)
def test_batch_rejection_is_atomic(fault):
    store, compiled, epoch, ref, attempt = pair_fixture()
    kwargs = dict(producer_id="A", authorizer_id="P", message_id="message")
    values, inputs = (2, 3), (ref,)
    if fault == "authority":
        kwargs["authorizer_id"] = "evil"
    elif fault == "producer":
        kwargs["producer_id"] = "B"
    elif fault == "attempt":
        attempt = "obsolete"
    elif fault == "reads":
        inputs = ()
    elif fault == "partial":
        values = (2,)
    elif fault == "type":
        values = (2, 3.0)
    elif fault == "value":
        values = (2, 999)
    elif fault == "inactive":
        store.finish("e")
    elif fault == "budget":
        store.max_records = 2
    before = canonical(tuple(store.records.values())), store.bytes_used, dict(store.satisfied("e"))
    with pytest.raises((ValueError, PermissionError)):
        store.publish_batch("e", "pair", attempt, inputs, values, **kwargs)
    assert (
        canonical(tuple(store.records.values())),
        store.bytes_used,
        dict(store.satisfied("e")),
    ) == before
    assert not store.acceptances and not store._messages


def test_acceptance_dedup_conflict_and_obsolete_retry():
    store, compiled, epoch, ref, attempt = pair_fixture()
    kwargs = dict(producer_id="A", authorizer_id="P")
    store.begin_attempt("e", "pair")
    with pytest.raises(ValueError, match="obsolete"):
        store.publish_batch("e", "pair", attempt, (ref,), (2, 3), message_id="old", **kwargs)
    current = store.begin_attempt("e", "pair")
    first = store.publish_batch("e", "pair", current, (ref,), (2, 3), message_id="one", **kwargs)
    assert (
        store.publish_batch("e", "pair", current, (ref,), (2, 3), message_id="two", **kwargs)
        == first
    )
    assert len(store.records) == 3 and len(store.acceptances) == 1
    with pytest.raises(ValueError, match="conflict"):
        store.publish_batch("e", "pair", current, (ref,), (2, 4), message_id="three", **kwargs)
    with pytest.raises(ValueError, match="collision"):
        store.publish_batch("e", "pair", current, (ref,), (2, 4), message_id="one", **kwargs)


def test_source_authority_and_revision_scope():
    store, compiled, epoch, ref, _ = pair_fixture()
    with pytest.raises(PermissionError):
        store.source(compiled, ref.key, 3, authorizer_id="evil")
    new = store.source(compiled, ref.key, 2, authorizer_id="P")
    assert new.revision == 2 and new.value_id != ref.value_id
    assert store.get(ref).value == 2
    with pytest.raises(ValueError, match="forged"):
        store.get(replace(ref, revision=99))


def test_plan_change_invalidates_cache_but_accepts_identical_source_contract():
    store, compiled, epoch, ref, attempt = pair_fixture()
    store.publish_batch(
        "e", "pair", attempt, (ref,), (2, 3), producer_id="A", authorizer_id="P", message_id="one"
    )
    changed = compile_plan(replace(compiled.plan, revision=2), compiled.operators)
    store.open_epoch(
        changed, replace(epoch, epoch_id="new", plan_digest=changed.fingerprint), (("pair", "A"),)
    )
    assert store.reuse_batch("new", changed.operations["pair"].outputs) is None
