
#? Unit tests for Module A (A1/A2 closest pair, A3 sorting, A4 inversions).

from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Any

import pytest

from module_a.closest_pair import closest_pair_bruteforce, closest_pair_dc
from module_a.inversions import count_inversions
from module_a.sorting import insertion_sort, merge_sort, quick_sort

#& Helpers

def _fixture_path(name: str) -> Path:

    #* Resolve fixture files across common repo layouts.

    repo_root = Path(__file__).resolve().parents[1]
    candidates = [
        repo_root / "data" / name,
        repo_root / "fixtures" / name,
        repo_root / "module_a" / "data" / name,
        repo_root / name,
    ]
    for path in candidates:
        if path.exists():
            return path
    pytest.skip(f"Fixture {name} not found")


def _naive_inversions(items: list[Any], key=None) -> int:

    #* Reference O(n^2) counter for cross-checking A4.

    kf = key if key is not None else (lambda x: x)
    total = 0
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if kf(items[i]) > kf(items[j]):
                total += 1
    return total

#& A1 / A2 Closest Pair Tests

def test_closest_pair_empty_and_single() -> None:
    for fn in (closest_pair_bruteforce, closest_pair_dc):
        assert fn([])[0] is None
        assert fn([(1.0, 2.0)])[0] is None


def test_closest_pair_ties_and_duplicates() -> None:
    pts = [(0.0, 0.0), (0.0, 0.0), (3.0, 4.0), (6.0, 8.0)]
    bf_res, _ = closest_pair_bruteforce(pts)
    dc_res, _ = closest_pair_dc(pts)
    assert bf_res is not None and dc_res is not None
    assert math.isclose(bf_res[2], 0.0, abs_tol=1e-12)
    assert math.isclose(dc_res[2], 0.0, abs_tol=1e-12)


def test_closest_pair_sorted_and_reversed() -> None:
    asc = [(float(i), float(i)) for i in range(10)]
    desc = list(reversed(asc))
    for pts in (asc, desc):
        bf_res, _ = closest_pair_bruteforce(pts)
        dc_res, _ = closest_pair_dc(pts)
        assert bf_res is not None and dc_res is not None
        assert math.isclose(bf_res[2], dc_res[2], rel_tol=1e-9, abs_tol=1e-9)


def test_closest_pair_random_matches_bruteforce() -> None:
    rng = random.Random(2026)
    for _ in range(40):
        n = rng.randint(2, 120)
        pts = [(rng.uniform(-100, 100), rng.uniform(-100, 100)) for _ in range(n)]
        bf_res, _ = closest_pair_bruteforce(pts)
        dc_res, _ = closest_pair_dc(pts)
        assert bf_res is not None and dc_res is not None
        assert math.isclose(bf_res[2], dc_res[2], rel_tol=1e-9, abs_tol=1e-9)

#& A3 Sorting Tests

@pytest.mark.parametrize("threshold", [0, 8, 16, 32])
def test_sorting_edge_cases_and_ties(threshold: int) -> None:
    cases: list[list[tuple[int, str]]] = [
        [],
        [(1, "only")],
        [(5, "a"), (5, "b"), (5, "c"), (2, "d"), (2, "e")],
        [(i, f"x{i}") for i in range(25)],
        [(i, f"x{i}") for i in range(24, -1, -1)],
    ]
    key_fn = lambda row: row[0]

    for case in cases:
        expected = [row[0] for row in sorted(case, key=key_fn)]
        ins_out, _ = insertion_sort(case, key=key_fn)
        mrg_out, _ = merge_sort(case, threshold=threshold, key=key_fn)
        qck_out, _ = quick_sort(case, threshold=threshold, key=key_fn)

        assert [row[0] for row in ins_out] == expected
        assert [row[0] for row in mrg_out] == expected
        assert [row[0] for row in qck_out] == expected


def test_sorting_fixtures_deadlines() -> None:
    for name in ("instance_n5.json", "instance_n100.json"):
        data = json.loads(_fixture_path(name).read_text(encoding="utf-8"))
        orders = data["customers"]
        key_fn = lambda o: o["time_window"][1]
        expected = [o["time_window"][1] for o in sorted(orders, key=key_fn)]

        for algo_out, _ in (
            insertion_sort(orders, key=key_fn),
            merge_sort(orders, threshold=16, key=key_fn),
            quick_sort(orders, threshold=16, key=key_fn),
        ):
            assert [o["time_window"][1] for o in algo_out] == expected

#& A4 Inversions Tests

def test_inversions_edge_cases_and_random() -> None:
    assert count_inversions([])[0] == 0
    assert count_inversions([42])[0] == 0
    assert count_inversions([7, 7, 7, 7])[0] == 0
    assert count_inversions([1, 2, 3, 4])[0] == 0
    assert count_inversions([4, 3, 2, 1])[0] == 6

    rng = random.Random(42)
    for _ in range(30):
        arr = [rng.randint(-10, 10) for _ in range(80)]
        got, metrics = count_inversions(arr)
        assert got == _naive_inversions(arr)
        assert metrics["comparisons"] > 0


def test_inversions_fixtures_deadlines() -> None:
    for name in ("instance_n5.json", "instance_n100.json"):
        data = json.loads(_fixture_path(name).read_text(encoding="utf-8"))
        orders = data["customers"]
        key_fn = lambda o: o["time_window"][1]
        got, _ = count_inversions(orders, key=key_fn)
        assert got == _naive_inversions(orders, key=key_fn)