"""Independent fixtures and numerical references; never imported by the engine."""

from dataclasses import dataclass

from trinity.geometry import Sphere
from trinity.structure import StructuralRegistry

from .compiler import compile_plan
from .model import Derivation, SidPlan, VariableDefinition, VariableKey
from .operators import ACCELERATION, ENERGY, LENGTH, MASS, VELOCITY, default_registry
from .routes import ExecutionBinding
from .types import Domain


@dataclass(frozen=True, slots=True)
class EnergyCase:
    registry: StructuralRegistry
    compiled: object
    bindings: tuple
    keys: tuple[VariableKey, ...]


def energy_case(*, create_h=False):
    registry = StructuralRegistry(Sphere("P", (0.0, 0.0, 0.0), 2.0))
    registry.add_world("W", "P")
    registry.add_module(Sphere("A", (-0.5, 0.0, 0.0), 1.0), "W")
    registry.add_module(Sphere("B", (0.5, 0.0, 0.0), 1.0), "W")
    child = Sphere("H", (0.0, 0.0, 0.0), 0.25)
    if not create_h:
        registry.create_child(child, "W", ("A", "B"))
    keys = tuple(
        VariableKey("W", "energy", name) for name in ("m", "v", "h", "g", "other", "K", "U", "E")
    )
    m, v, h, g, other, k, u, e = keys
    variables = tuple(
        VariableDefinition(
            key,
            "P",
            unit=unit,
            role="derived" if key in (k, u, e) else "input",
            domain=Domain(positive=True) if key == m else Domain(),
        )
        for key, unit in zip(
            keys,
            (MASS, VELOCITY, LENGTH, ACCELERATION, LENGTH, ENERGY, ENERGY, ENERGY),
            strict=True,
        )
    )
    plan = SidPlan(
        "W",
        "energy",
        1,
        "P",
        variables,
        (
            Derivation("K", "kinetic", (m, v), (k,)),
            Derivation("U", "potential", (m, g, h), (u,)),
            Derivation("E", "sum-energy", (k, u), (e,)),
        ),
    )
    bindings = (
        ExecutionBinding("K", "A", "P", "W"),
        ExecutionBinding("U", "B", "P", "W"),
        ExecutionBinding("E", "H", "P", "W", ("A", "B"), child if create_h else None),
    )
    return EnergyCase(registry, compile_plan(plan, default_registry()), bindings, keys)


def energy_reference(m, v, h, g):
    k, u = m * v * v / 2, m * g * h
    return k, u, k + u


async def recursive_energy(engine, case):
    """Delegate K to A's interior; return it through A's explicit export port."""
    from dataclasses import replace

    from .ports import ExportPort, ImportBinding, PortCatalog

    registry, store = case.registry, engine.store
    registry.add_world("A-inner", "A")
    registry.add_module(Sphere("A-worker", (-0.5, 0.0, 0.0), 0.1), "A-inner")
    m, v, _, _, _, k, _, _ = case.keys
    outer_sources = compile_plan(
        replace(case.compiled.plan, variables=case.compiled.plan.variables[:5], derivations=()),
        default_registry(),
    )
    source_refs = tuple(
        store.source(outer_sources, key, value, authorizer_id="P")
        for key, value in zip(case.keys[:5], (2.0, 3.0, 4.0, 10.0, 0.0), strict=True)
    )
    im, iv, ik = tuple(VariableKey("A-inner", "kinetic", name) for name in ("m", "v", "K"))
    inner_ports = PortCatalog(
        (
            ExportPort(
                "mass", m, "P", 1, case.compiled.definitions[m].value_type, MASS, ("A-inner",)
            ),
            ExportPort(
                "speed", v, "P", 1, case.compiled.definitions[v].value_type, VELOCITY, ("A-inner",)
            ),
        ),
        (ImportBinding(im, "mass", 1), ImportBinding(iv, "speed", 1)),
        ((m, ()), (v, ())),
    )
    inner_plan = SidPlan(
        "A-inner",
        "kinetic",
        1,
        "A",
        (
            VariableDefinition(im, "A", unit=MASS, domain=Domain(positive=True), role="imported"),
            VariableDefinition(iv, "A", unit=VELOCITY, role="imported"),
            VariableDefinition(ik, "A", unit=ENERGY, role="derived"),
        ),
        (Derivation("K-inner", "kinetic", (im, iv), (ik,)),),
    )
    inner = compile_plan(inner_plan, default_registry(), inner_ports)
    imports = (
        store.source(inner, im, 2.0, authorizer_id="A", origin=source_refs[0]),
        store.source(inner, iv, 3.0, authorizer_id="A", origin=source_refs[1]),
    )
    inner_id = engine.open_epoch(
        inner,
        imports,
        outputs=(ik,),
        bindings=(ExecutionBinding("K-inner", "A-worker", "A", "A-inner"),),
    )
    inner_result = await engine.wait(inner_id)
    if not inner_result.records:
        raise ValueError("interior kinetic calculation failed: " + inner_result.reason)
    ports = PortCatalog(
        (
            ExportPort(
                "kinetic", ik, "A", 1, case.compiled.definitions[k].value_type, ENERGY, ("W",)
            ),
        ),
        (ImportBinding(k, "kinetic", 1, representative_id="A"),),
        ((ik, (im, iv)), (im, (m,)), (iv, (v,)), (m, ()), (v, ())),
    )
    outer_plan = replace(
        case.compiled.plan,
        revision=2,
        variables=tuple(
            replace(var, role="imported") if var.key == k else var
            for var in case.compiled.plan.variables
        ),
        derivations=case.compiled.plan.derivations[1:],
    )
    outer = compile_plan(outer_plan, default_registry(), ports)
    manifest = source_refs
    imported_k = store.source(
        outer,
        k,
        inner_result.records[0].value,
        authorizer_id="P",
        origin=inner_result.records[0].ref,
    )
    outer_id = engine.open_epoch(
        outer, (*manifest, imported_k), outputs=(case.keys[-1],), bindings=case.bindings[1:]
    )
    return inner_result, await engine.wait(outer_id)
