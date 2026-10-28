import asyncio
from dataclasses import replace

import pytest

from trinity.geometry import Sphere
from trinity.sid import (
    DemandState,
    Derivation,
    ExecutionBinding,
    SidEngine,
    SidPlan,
    SidStore,
    ValueType,
    VariableDefinition,
    VariableKey,
    compile_plan,
    default_registry,
)
from trinity.sid.cases import energy_case
from trinity.sid.ports import ExportPort, ImportBinding, PortCatalog
from trinity.sid.routes import BlockedRoute, Routes
from trinity.sid.types import UnitSpec


def interior_case():
    case = energy_case()
    case.registry.add_world("inner", "A")
    case.registry.add_module(Sphere("I", (-0.5, 0.0, 0.0), 0.1), "inner")
    outer = VariableKey("W", "source", "x")
    x, y = (VariableKey("inner", "local", n) for n in ("x", "y"))
    catalog = PortCatalog(
        (ExportPort("x-port", outer, "P", 1, ValueType.INTEGER, UnitSpec(), ("inner",)),),
        (ImportBinding(x, "x-port", 1),),
        ((outer, ()),),
    )
    plan = SidPlan(
        "inner",
        "local",
        1,
        "A",
        (
            VariableDefinition(x, "A", ValueType.INTEGER, role="imported"),
            VariableDefinition(y, "A", ValueType.INTEGER, role="derived"),
        ),
        (Derivation("double", "sum", (x, x), (y,)),),
    )
    return case, plan, catalog, outer, x, y


def test_import_identity_provenance_and_each_envelope():
    async def run():
        case, plan, catalog, outer, x, y = interior_case()
        store = SidStore()
        outer_plan = compile_plan(
            SidPlan(
                "W", "source", 1, "P", (VariableDefinition(outer, "P", ValueType.INTEGER),), ()
            ),
            default_registry(),
        )
        origin = store.source(outer_plan, outer, 5, authorizer_id="P")
        compiled = compile_plan(plan, default_registry(), catalog)
        imported = store.source(compiled, x, 5, authorizer_id="A", origin=origin)
        assert imported.key != origin.key
        engine = SidEngine(case.registry, store=store)
        before = case.registry.state
        async with engine:
            eid = engine.open_epoch(
                compiled,
                (imported,),
                outputs=(y,),
                bindings=(ExecutionBinding("double", "I", "A", "inner"),),
            )
            result = await engine.wait(eid)
            assert result.state == DemandState.COMPLETED, result.reason
            assert result.records[0].value == 10
            assert store.get(imported).origin == origin
            messages = [e["message"] for e in engine.events if e["kind"] == "DELIVERY"]
            assert any(m.sender_id == "P" and m.receiver_id == "A" for m in messages)
            assert any(m.sender_id == "A" and m.receiver_id == "I" for m in messages)
        assert case.registry.state == before
        routes = Routes(case.registry)
        with pytest.raises(BlockedRoute, match="import port"):
            routes.path("I", "H")
        assert routes.path("I", "H", boundary=True) == (("I", "A", "inner"), ("A", "H", "W"))

    asyncio.run(run())


@pytest.mark.parametrize("fault", ["missing", "cycle", "permission", "revision", "transformation"])
def test_unverifiable_or_invalid_imports_rejected(fault):
    case, plan, catalog, outer, x, y = interior_case()
    if fault == "missing":
        catalog = replace(catalog, summaries=())
    elif fault == "cycle":
        catalog = replace(catalog, summaries=((outer, (y,)),))
    elif fault == "permission":
        catalog = replace(
            catalog, exports=(replace(catalog.exports[0], allowed_worlds=("elsewhere",)),)
        )
    elif fault == "revision":
        catalog = replace(catalog, imports=(replace(catalog.imports[0], export_revision=2),))
    else:
        catalog = replace(
            catalog, imports=(replace(catalog.imports[0], transformation_revision=2),)
        )
    with pytest.raises(ValueError):
        compile_plan(plan, default_registry(), catalog)


def test_imported_kinetic_cannot_mix_with_new_outer_mass():
    from trinity.sid.cases import recursive_energy

    async def run():
        case = energy_case()
        engine = SidEngine(case.registry)
        async with engine:
            await recursive_energy(engine, case)
            outer = next(r for r in engine.runs.values() if r.compiled.plan.task_id == "energy")
            mass = engine.store.source(outer.compiled, case.keys[0], 3.0, authorizer_id="P")
            manifest = tuple(mass if ref.key == mass.key else ref for ref in outer.spec.sources)
            before = len(engine.runs)
            with pytest.raises(ValueError, match="transitive source revisions"):
                engine.open_epoch(
                    outer.compiled, manifest, outputs=outer.spec.outputs, bindings=outer.bindings
                )
            assert len(engine.runs) == before

    asyncio.run(run())
