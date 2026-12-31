
#? Tests for Module E (Branch & Bound), checked against brute force.

import itertools
import math
import random

import pytest

from module_e.assignment_bb import assignment_bb
from module_e.exploration import compare_strategies
from module_e.knapsack_bb import knapsack_bb
from module_e.tsp_1tree import compare_root_bounds, tsp_bb_1tree
from module_e.tsp_rcm import tsp_bb_rcm

INF = float("inf")
STRATEGIES = ["dfs", "bfs", "best_first"]
MODES = ["none", "greedy", "2-opt"]
SOLVERS = [tsp_bb_rcm, tsp_bb_1tree]

SQUARE = [[INF, 10, 15, 20], [10, INF, 35, 25], [15, 35, INF, 30], [20, 25, 30, INF]]


#& Brute Force Helpers
def _random_matrix(n: int, seed: int) -> list[list[float]]:
    rng = random.Random(seed)
    return [[INF if rng.random() < 0.15 else rng.randint(1, 50) for _ in range(n)] for _ in range(n)]


def _tour_cost(d, tour):
    return sum(d[a][b] for a, b in zip(tour, tour[1:]))


def _brute_tsp(d):
    perms = itertools.permutations(range(1, len(d)))
    return min(_tour_cost(d, (0, *p, 0)) for p in perms)


#& E1 and E2 TSP
@pytest.mark.parametrize("solver", SOLVERS)
@pytest.mark.parametrize("strategy", STRATEGIES)
def test_tsp_matches_brute_force(solver, strategy):
    for seed in range(100):
        d = _random_matrix(2 + seed % 5, seed) 
        result, _ = solver(d, strategy=strategy)
        best = _brute_tsp(d)

        if math.isinf(best):
            assert result is None
            continue

        cost, tour = result
        assert cost == best
        assert tour[0] == tour[-1] == 0
        assert sorted(tour[:-1]) == list(range(len(d)))
        assert _tour_cost(d, tour) == cost


@pytest.mark.parametrize("solver", SOLVERS)
def test_tsp_edge_cases(solver):
    assert solver([])[0] is None
    assert solver([[0]])[0] == (0.0, [0, 0])
    assert solver([[0, 3], [4, 0]])[0] == (7.0, [0, 1, 0])
    assert solver([[0, INF], [INF, 0]])[0] is None


def test_root_bounds_never_exceed_optimum():
    report = compare_root_bounds(SQUARE)
    assert report["optimum"] == 80
    assert report["rcm_root_bound"] <= 80
    assert report["one_tree_root_bound"] <= 80


#& E3 Assignment
@pytest.mark.parametrize("strategy", STRATEGIES)
def test_assignment_matches_brute_force(strategy):
    for seed in range(100):
        n = 1 + seed % 5
        m = _random_matrix(n, seed)
        best = min(sum(m[r][c] for r, c in enumerate(p)) for p in itertools.permutations(range(n)))
        result, _ = assignment_bb(m, strategy=strategy)

        if math.isinf(best):
            assert result is None
            continue

        cost, pairs = result
        assert cost == best
        assert sorted(c for _, c in pairs) == list(range(n))
        assert sum(m[r][c] for r, c in pairs) == cost


def test_assignment_empty():
    assert assignment_bb([])[0] == (0.0, [])


#& E4 Knapsack
def test_knapsack_matches_brute_force():
    for seed in range(200):
        rng = random.Random(seed)
        n = rng.randint(0, 8)
        weights = [rng.randint(0, 10) for _ in range(n)]  
        values = [rng.randint(0, 20) for _ in range(n)]
        capacity = rng.randint(0, 30)

        best = max(
            sum(values[i] for i in combo)
            for k in range(n + 1)
            for combo in itertools.combinations(range(n), k)
            if sum(weights[i] for i in combo) <= capacity
        )
        (value, chosen), _ = knapsack_bb(weights, values, capacity)

        assert value == best
        assert len(set(chosen)) == len(chosen)
        assert sum(values[i] for i in chosen) == value
        assert sum(weights[i] for i in chosen) <= capacity


def test_knapsack_rejects_bad_input():
    with pytest.raises(ValueError):
        knapsack_bb([1, 2], [3], 5)
    with pytest.raises(ValueError):
        knapsack_bb([-1], [3], 5)


#& E5 Exploration
def test_exploration_all_runs_agree():
    runs = compare_strategies(SQUARE, STRATEGIES, MODES)["runs"]
    assert len(runs) == 9
    assert all(run["cost"] == 80 for run in runs)
    assert all(_tour_cost(SQUARE, run["tour"]) == 80 for run in runs)