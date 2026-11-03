"""Session history and atomic acceptance. Every check precedes the commit without await."""

from dataclasses import dataclass, field, fields
from time import monotonic, perf_counter
from types import MappingProxyType
from uuid import uuid4

from .model import TemporalValueRecord, ValidationRecord, ValueRecord, ValueRef
from .types import canonical, digest, validate_value
from .validity import is_valid_for_epoch, signature, source_contract


@dataclass(frozen=True, slots=True)
class Acceptance:
    epoch_id: str
    operation_id: str
    attempt_id: str
    refs: tuple[ValueRef, ...]
    statement: str


@dataclass(slots=True)
class _Epoch:
    compiled: object
    spec: object
    bindings: tuple
    active: bool = True
    attempts: dict = field(default_factory=dict)
    satisfied: dict = field(default_factory=dict)
    validity: dict = field(default_factory=dict)
    publications: int = 0


class SidStore:
    def __init__(
        self,
        *,
        max_records=100000,
        max_bytes=64 * 1024 * 1024,
        index_hash=digest,
        max_epochs=10000,
        max_messages=100000,
    ):
        if any(
            type(v) is not int or v < 1 for v in (max_records, max_bytes, max_epochs, max_messages)
        ):
            raise ValueError("positive history limits required")
        self.max_records, self.max_bytes, self.index_hash = max_records, max_bytes, index_hash
        self._records, self._revisions, self._epochs = {}, {}, {}
        self._index, self._acceptances, self._messages = {}, {}, {}
        self._reuse_candidates = set()
        self.bytes_used = 0
        self.publication_seconds = 0.0
        self.max_epochs, self.max_messages = max_epochs, max_messages

    @property
    def records(self):
        return MappingProxyType(self._records)

    @property
    def acceptances(self):
        return MappingProxyType(self._acceptances)

    def get(self, ref):
        record = self._records[ref.value_id]
        if record.ref != ref:
            raise ValueError("forged value reference")
        return record

    def _capacity(self, records):
        size = sum(len(canonical(r).encode()) for r in records)
        if (
            len(self._records) + len(records) > self.max_records
            or self.bytes_used + size > self.max_bytes
        ):
            raise ValueError("history budget exhausted")
        return size

    def source(self, compiled, key, value, *, authorizer_id, origin=None, previous=None):
        definition = compiled.definitions[key]
        if definition.role == "derived" or authorizer_id != definition.authority_id:
            raise PermissionError("source authority mismatch")
        validate_value(value, definition.value_type, definition.domain)
        if definition.role == "imported":
            if origin is None or compiled.ports is None:
                raise ValueError("import origin required")
            compiled.ports.validate_origin(compiled, key, self.get(origin), value)
        elif origin is not None:
            raise ValueError("ordinary source cannot claim an import")
        if previous is not None:
            prior = self.get(previous)
            prior_definition = compiled.definitions.get(previous.key)
            if (
                definition.role != "input"
                or prior_definition is None
                or prior.plan_digest != compiled.fingerprint
                or prior_definition.role != "derived"
                or not prior.validation.passed
                or (prior_definition.value_type, prior_definition.unit)
                != (definition.value_type, definition.unit)
                or canonical(prior.value) != canonical(value)
            ):
                raise ValueError("invalid temporal state origin")
        revision_key = (key, authorizer_id)
        revision = self._revisions.get(revision_key, 0) + 1
        ref = ValueRef(uuid4().hex, key, revision)
        producer = authorizer_id
        if definition.role == "imported":
            producer = compiled.ports.binding(key).representative_id or authorizer_id
        record = ValueRecord(
            ref,
            value,
            authorizer_id,
            producer,
            compiled.fingerprint,
            "source",
            "",
            "",
            (),
            tuple(sorted({ref, *self.get(origin).source_refs})) if origin is not None else (ref,),
            "",
            ValidationRecord("source-contract-v1", True, source_contract(compiled, key)),
            origin,
        )
        if previous is not None:
            record = TemporalValueRecord(
                **{f.name: getattr(record, f.name) for f in fields(record)}, previous=previous
            )
        size = self._capacity((record,))
        self._records[ref.value_id] = record
        self._revisions[revision_key] = revision
        self.bytes_used += size
        return ref

    def open_epoch(self, compiled, spec, bindings):
        if len(self._epochs) >= self.max_epochs:
            raise ValueError("epoch history budget exhausted")
        if spec.epoch_id in self._epochs or spec.plan_digest != compiled.fingerprint:
            raise ValueError("duplicate epoch or plan mismatch")
        if spec.owner_id != compiled.plan.owner_id:
            raise PermissionError("epoch owner mismatch")
        if not spec.outputs or any(key not in compiled.definitions for key in spec.outputs):
            raise ValueError("unknown or empty demand")
        sources = {ref.key: ref for ref in spec.sources}
        if len(sources) != len(spec.sources) or set(sources) != set(compiled.sources):
            raise ValueError("complete unique source manifest required")
        for key, ref in sources.items():
            record = self.get(ref)
            if (
                record.validation.statement != source_contract(compiled, key)
                or record.authority_id != compiled.definitions[key].authority_id
            ):
                raise PermissionError("source manifest context or authority mismatch")
        lineage = {}
        for ref in sources.values():
            for source in self.get(ref).source_refs:
                previous = lineage.setdefault(source.key, source)
                if previous != source:
                    raise ValueError("mixed transitive source revisions across import boundary")
        self._epochs[spec.epoch_id] = _Epoch(compiled, spec, tuple(bindings), satisfied=sources)

    def satisfied(self, epoch_id):
        return MappingProxyType(self._epochs[epoch_id].satisfied)

    def valid_for_epoch(self, epoch_id, record):
        epoch = self._epochs[epoch_id]
        return is_valid_for_epoch(self, epoch.compiled, epoch.spec, record, epoch.validity)

    def begin_attempt(self, epoch_id, operation_id):
        epoch = self._epochs[epoch_id]
        if not epoch.active or operation_id not in epoch.compiled.operations:
            raise ValueError("inactive epoch or unknown operation")
        attempt_id = uuid4().hex
        epoch.attempts[operation_id] = attempt_id
        return attempt_id

    def attempt_active(self, epoch_id, operation_id, attempt_id):
        epoch = self._epochs[epoch_id]
        return epoch.active and epoch.attempts.get(operation_id) == attempt_id

    def finish(self, epoch_id):
        epoch = self._epochs[epoch_id]
        epoch.active = False
        epoch.attempts.clear()

    def reuse(self, epoch_id, key, *, commit=True):
        epoch = self._epochs[epoch_id]
        if not epoch.active:
            raise ValueError("inactive epoch")
        operation = epoch.compiled.operations[epoch.compiled.producers[key]]
        if not all(k in epoch.satisfied for k in operation.inputs):
            return None
        inputs = tuple(epoch.satisfied[k] for k in operation.inputs)
        # Exact immutable keys are a negative filter, never an acceptance rule.
        # A fresh input tuple cannot match any recorded full signature. Retain
        # full canonical comparison and recursive validation for actual candidates.
        if (
            key,
            epoch.compiled.fingerprint,
            operation.operation_id,
            inputs,
        ) not in self._reuse_candidates:
            return None
        full = signature(epoch.compiled, operation, inputs)
        for value_id in reversed(self._index.get(self.index_hash(full), ())):
            record = self._records[value_id]
            if (
                record.ref.key == key
                and record.signature == full
                and is_valid_for_epoch(self, epoch.compiled, epoch.spec, record, epoch.validity)
            ):
                if commit:
                    epoch.satisfied[key] = record.ref
                return record
        return None

    def reuse_batch(self, epoch_id, keys):
        records = tuple(self.reuse(epoch_id, key, commit=False) for key in keys)
        if any(record is None for record in records):
            return None
        self._epochs[epoch_id].satisfied.update((record.ref.key, record.ref) for record in records)
        return records

    def publish_batch(self, *args, **kwargs):
        started = perf_counter()
        try:
            return self._publish_batch(*args, **kwargs)
        finally:
            self.publication_seconds += perf_counter() - started

    def _publish_batch(
        self,
        epoch_id,
        operation_id,
        attempt_id,
        inputs,
        values,
        *,
        producer_id,
        authorizer_id,
        message_id,
    ):
        epoch = self._epochs[epoch_id]
        compiled = epoch.compiled
        operation = compiled.operations[operation_id]
        inputs, values = tuple(inputs), tuple(values)
        full = signature(compiled, operation, inputs)
        index_key = self.index_hash(full)
        statement = canonical(
            (epoch_id, operation_id, attempt_id, inputs, values, producer_id, authorizer_id)
        )
        if message_id not in self._messages and len(self._messages) >= self.max_messages:
            raise ValueError("message history budget exhausted")
        if message_id in self._messages and self._messages[message_id] != statement:
            raise ValueError("message identity collision")
        acceptance_key = (
            compiled.plan.world_id,
            compiled.plan.task_id,
            compiled.plan.revision,
            epoch_id,
            operation_id,
        )
        existing = self._acceptances.get(acceptance_key)
        if existing is not None:
            if existing.statement != statement:
                raise ValueError("semantic publication conflict")
            self._messages[message_id] = statement
            return existing
        if not epoch.active or epoch.attempts.get(operation_id) != attempt_id:
            raise ValueError("inactive epoch or obsolete attempt")
        if monotonic() >= epoch.spec.deadline:
            raise ValueError("epoch deadline expired")
        if epoch.publications >= epoch.spec.max_operations:
            raise ValueError("epoch operation budget exhausted")
        if (
            operation_id,
            producer_id,
        ) not in epoch.bindings or authorizer_id != compiled.plan.owner_id:
            raise PermissionError("execution delegation or plan authority mismatch")
        if tuple(ref.key for ref in inputs) != operation.inputs or any(
            epoch.satisfied.get(key) != ref
            for key, ref in zip(operation.inputs, inputs, strict=True)
        ):
            raise ValueError("exact epoch reads required")
        if any(
            not is_valid_for_epoch(self, compiled, epoch.spec, self.get(ref), epoch.validity)
            for ref in inputs
        ):
            raise ValueError("mixed or invalid source revisions")
        if len(values) != len(operation.outputs) or any(
            key in epoch.satisfied for key in operation.outputs
        ):
            raise ValueError("incomplete batch or variable already accepted")
        for key, value in zip(operation.outputs, values, strict=True):
            definition = compiled.definitions[key]
            validate_value(value, definition.value_type, definition.domain)
        operator = compiled.operators.get(operation.operator_id, operation.operator_revision)
        if not operator.validate(
            tuple(self.get(ref).value for ref in inputs), values, operation.parameters
        ):
            raise ValueError("independent validation failed")
        sources = tuple(sorted({source for ref in inputs for source in self.get(ref).source_refs}))
        records = []
        for key, value in zip(operation.outputs, values, strict=True):
            authority = compiled.definitions[key].authority_id
            revision = self._revisions.get((key, authority), 0) + 1
            ref = ValueRef(uuid4().hex, key, revision)
            records.append(
                ValueRecord(
                    ref,
                    value,
                    authority,
                    producer_id,
                    compiled.fingerprint,
                    epoch_id,
                    operation_id,
                    attempt_id,
                    inputs,
                    sources,
                    full,
                    ValidationRecord(operator.validator_id, True, full),
                )
            )
        size = self._capacity(records)
        acceptance = Acceptance(
            epoch_id, operation_id, attempt_id, tuple(r.ref for r in records), statement
        )
        # Commit: no checks, callbacks, operator code or awaits below this line.
        for record in records:
            self._records[record.ref.value_id] = record
            self._revisions[record.ref.key, record.authority_id] = record.ref.revision
            epoch.satisfied[record.ref.key] = record.ref
            epoch.validity[record.ref] = True
            self._index.setdefault(index_key, []).append(record.ref.value_id)
            self._reuse_candidates.add(
                (record.ref.key, record.plan_digest, record.operation_id, record.inputs)
            )
        self.bytes_used += size
        self._acceptances[acceptance_key] = acceptance
        self._messages[message_id] = statement
        epoch.publications += 1
        return acceptance
