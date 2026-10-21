"""Equivalent integer work and real delivery accounting, without timing assertions."""

import asyncio

import pytest

import trinity.architecture_benchmark as benchmark


@pytest.mark.parametrize("size", [3, 16, 64, 256])
def test_models_have_same_exact_result_operator_count_and_resource_budgets(size):
    async def scenario():
        for model in benchmark.MODELS:
            row = await benchmark.measure_reduction(model, size)
            assert row["passed"], row
            assert row["value"] == size * (size + 1) // 2
            assert row["additions"] == size - 1 and row["leaked_tasks"] == 0
            assert row["peak_active"] <= size + 2 and row["peak_pending"] <= size * 2
            assert row["geometry_seconds"] <= row["seconds"] and row["python_peak_bytes"] > 0
            if model == "trinity":
                assert row["messages"] == 2 * size + 1
            elif model == "graph":
                assert row["messages"] == size + 1
            else:
                count, total = size, 1
                while count > 1:
                    total += count
                    count = (count + 3) // 4
                assert row["messages"] == total

    asyncio.run(scenario())


def test_custom_mesh_is_distinguished_and_all_repetitions_retained():
    result = asyncio.run(benchmark.run_benchmark(sizes=(3, 5), repetitions=2))
    assert result["passed"] and not result["canonical"]
    assert len(result["rows"]) == 12 and len(result["distributions"]) == 6
    assert all(g["runs"] == 2 and g["failures"] == 0 for g in result["distributions"])


def test_wrong_result_and_exceptions_are_recorded_without_leaks(monkeypatch):
    async def wrong(values, meter):
        return 0

    monkeypatch.setattr(benchmark, "_graph", wrong)
    row = asyncio.run(benchmark.measure_reduction("graph", 16))
    assert not row["passed"] and row["value"] == 0

    async def broken(values, meter):
        raise RuntimeError("injected comparator failure")

    monkeypatch.setattr(benchmark, "_graph", broken)
    row = asyncio.run(benchmark.measure_reduction("graph", 16))
    assert not row["passed"] and "injected" in row["error"] and row["leaked_tasks"] == 0


@pytest.mark.parametrize("sizes,repetitions", [((), 30), ((1,), 30), ((2, 2), 30), ((2,), 0)])
def test_invalid_comparison_configuration(sizes, repetitions):
    with pytest.raises(ValueError):
        asyncio.run(benchmark.run_benchmark(sizes=sizes, repetitions=repetitions))
