"""Concurrent requests and failed deployments cannot partially change structure."""

import asyncio

import pytest

from trinity.geometry import Sphere
from trinity.growth import GrowthBudget, GrowthManager
from trinity.structure import StructuralRegistry


def fixture():
    r = StructuralRegistry(Sphere("root", (0, 0, 0), 4))
    r.add_world("main", "root")
    for name, x in (("a", -0.5), ("b", 0.5)):
        r.add_module(Sphere(name, (x, 0, 0), 1), "main")
    return r


def test_simultaneous_intent_is_one_birth_and_reused_at_capacity():
    async def scenario():
        registry = fixture()
        manager = GrowthManager(registry, GrowthBudget(max_modules=4))

        async def request(i):
            return await manager.request(
                "main",
                ("a", "b") if i % 2 else ("b", "a"),
                purpose="sum",
                child_id=f"h{i}",
                authorizer_id="root",
            )

        modules = await asyncio.gather(*(request(i) for i in range(20)))
        assert len({m.id for m in modules}) == 1
        assert len(registry.state.modules) == 4 and len(registry.state.births) == 1
        before = registry.state
        with pytest.raises(ValueError, match="budget"):
            await manager.request(
                "main", ("a", "b"), purpose="different", child_id="another", authorizer_id="root"
            )
        assert registry.state is before

    asyncio.run(scenario())


def test_conflicting_candidate_unauthorized_and_failed_growth_are_atomic():
    async def scenario():
        registry = fixture()
        manager = GrowthManager(registry)
        args = dict(purpose="sum", child_id="h", authorizer_id="root")
        with pytest.raises(PermissionError):
            await manager.request(
                "main", ("a", "b"), purpose="sum", child_id="h", authorizer_id="a"
            )
        before = registry.state
        with pytest.raises(ValueError):
            await manager.request("main", ("a", "b"), candidate=Sphere("h", (2, 0, 0), 1), **args)
        assert registry.state is before
        await manager.request("main", ("a", "b"), **args)
        before = registry.state
        with pytest.raises(ValueError, match="conflicting"):
            await manager.request("main", ("a", "b"), eta=0.25, **args)
        assert registry.state is before

    asyncio.run(scenario())


def test_deployment_depth_budget_and_invalid_last_member_roll_back_whole_seed():
    async def scenario():
        registry = fixture()
        manager = GrowthManager(registry, GrowthBudget(max_tier=1))
        before = registry.state
        with pytest.raises(ValueError, match="depth"):
            await manager.deploy_world("inside", "a", (), authorizer_id="a")
        assert registry.state is before
        manager = GrowthManager(registry)
        with pytest.raises(ValueError):
            await manager.deploy_world(
                "inside",
                "a",
                (Sphere("good", (-0.5, 0, 0), 0.1), Sphere("bad", (5, 0, 0), 1)),
                authorizer_id="a",
            )
        assert registry.state is before
        await manager.deploy_world(
            "inside", "a", (Sphere("good", (-0.5, 0, 0), 0.1),), authorizer_id="a"
        )
        assert registry.state.module("good").tier == 2

    asyncio.run(scenario())


def test_different_intents_keep_coincident_geometry_and_distinct_lineages():
    async def scenario():
        r = fixture()
        for name, y in (("c", -0.5), ("d", 0.5)):
            r.add_module(Sphere(name, (0, y, 0), 1), "main")
        m = GrowthManager(r)
        a, b = await asyncio.gather(
            m.request("main", ("a", "b"), purpose="ab", child_id="h", authorizer_id="root"),
            m.request("main", ("c", "d"), purpose="cd", child_id="j", authorizer_id="root"),
        )
        assert a.sphere.center == b.sphere.center and a.sphere.radius == b.sphere.radius
        assert a.id != b.id and len(r.state.births) == 2

    asyncio.run(scenario())


def test_released_capacity_reused_but_different_eta_requires_new_geometry():
    async def scenario():
        r = fixture()
        manager = GrowthManager(r, GrowthBudget(max_modules=4))
        first = await manager.request(
            "main", ("a", "b"), purpose="first", child_id="h", authorizer_id="root"
        )
        await manager.release("main", ("a", "b"), purpose="first", authorizer_id="root")
        before = r.state
        reused = await manager.request(
            "main", ("a", "b"), purpose="second", child_id="unused", authorizer_id="root"
        )
        assert reused.id == first.id and r.state is before
        with pytest.raises(ValueError, match="in use"):
            await manager.request(
                "main", ("a", "b"), purpose="first", child_id="h", authorizer_id="root"
            )
        await manager.release("main", ("a", "b"), purpose="second", authorizer_id="root")
        with pytest.raises(ValueError, match="budget"):
            await manager.request(
                "main",
                ("a", "b"),
                purpose="different-eta",
                child_id="new",
                authorizer_id="root",
                eta=0.25,
            )
        assert r.state is before

    asyncio.run(scenario())


def test_existing_structure_cannot_bypass_budget_on_reuse():
    r = fixture()
    with pytest.raises(ValueError, match="existing"):
        GrowthManager(r, GrowthBudget(max_modules=2))
    r.add_world("inside", "a")
    r.add_module(Sphere("deep", (-0.5, 0, 0), 0.1), "inside")
    with pytest.raises(ValueError, match="existing"):
        GrowthManager(r, GrowthBudget(max_tier=1))
