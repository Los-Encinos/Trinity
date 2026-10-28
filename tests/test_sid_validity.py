from dataclasses import replace

import pytest
from test_sid_store import pair_fixture

from trinity.sid.model import EpochSpec
from trinity.sid.validity import is_valid_for_epoch


def test_same_number_new_provenance_does_not_reuse():
    store, compiled, epoch, ref, attempt = pair_fixture()
    acceptance = store.publish_batch(
        "e", "pair", attempt, (ref,), (2, 3), producer_id="A", authorizer_id="P", message_id="one"
    )
    newer = store.source(compiled, ref.key, 2, authorizer_id="P")
    next_epoch = replace(epoch, epoch_id="next", sources=(newer,))
    store.open_epoch(compiled, next_epoch, (("pair", "A"),))
    assert not is_valid_for_epoch(store, compiled, next_epoch, store.get(acceptance.refs[0]))
    assert store.reuse_batch("next", compiled.operations["pair"].outputs) is None


def test_source_revision_mixing_and_no_partial_reuse():
    store, compiled, epoch, ref, attempt = pair_fixture()
    store.publish_batch(
        "e", "pair", attempt, (ref,), (2, 3), producer_id="A", authorizer_id="P", message_id="one"
    )
    newer = store.source(compiled, ref.key, 5, authorizer_id="P")
    store.open_epoch(compiled, replace(epoch, epoch_id="next", sources=(newer,)), (("pair", "A"),))
    next_attempt = store.begin_attempt("next", "pair")
    with pytest.raises(ValueError, match="reads"):
        store.publish_batch(
            "next",
            "pair",
            next_attempt,
            (ref,),
            (2, 3),
            producer_id="A",
            authorizer_id="P",
            message_id="mix",
        )
    store.open_epoch(compiled, replace(epoch, epoch_id="same"), (("pair", "A"),))
    # Force an index miss for the second output, without changing accepted history.
    index = store._index[
        store.index_hash(store.get(next(iter(store.acceptances.values())).refs[0]).signature)
    ]
    removed = index.pop()
    assert store.reuse_batch("same", compiled.operations["pair"].outputs) is None
    assert len(store.satisfied("same")) == 1
    index.append(removed)


def test_initially_undemanded_output_is_computed_without_source_changes():
    # A complete manifest is never mistaken for a complete demand.
    store, compiled, epoch, ref, attempt = pair_fixture()
    assert store.reuse_batch("e", compiled.operations["pair"].outputs) is None
    assert set(store.satisfied("e")) == {ref.key}
    store.publish_batch(
        "e", "pair", attempt, (ref,), (2, 3), producer_id="A", authorizer_id="P", message_id="one"
    )
    assert len(store.satisfied("e")) == 3


def test_manifest_is_fixed_and_requires_every_source():
    store, compiled, epoch, ref, _ = pair_fixture()
    with pytest.raises(ValueError, match="manifest"):
        store.open_epoch(
            compiled,
            EpochSpec("missing", compiled.fingerprint, (), epoch.outputs, "P", epoch.deadline),
            (("pair", "A"),),
        )
    assert store.satisfied("e")[ref.key] == ref
