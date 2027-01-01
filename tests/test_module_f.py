#? Unit tests for Module F (F1 Las Vegas, F2 Monte Carlo, F3 TSP heuristics, F4 probabilistic graph).

#& Imports
from pathlib import Path
import math
import random

import pytest

from module_a.closest_pair import closest_pair_bruteforce
from module_c.held_karp import held_karp_tsp
from module_c.shortest_paths import dijkstra_single_source
from module_f.las_vegas import randomized_closest_pair, randomized_quicksort
from module_f.monte_carlo import estimate_late_probability
from module_f.probabilistic_graph import expected_shortest_path
from module_f.tsp_heuristics import (
    tsp_nearest_neighbor,
    tsp_random_restarts,
    tsp_simulated_annealing,
    tsp_two_opt,
)
from shared.io_utils import distance_matrix, load_instance

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
INF = float("inf")


#& Helpers
def _tour_cost(matrix: list[list[float]], tour: list[int]) -> float:

    return sum(matrix[a][b] for a, b in zip(tour, tour[1:]))


#& F1: Las Vegas
def test_randomized_quicksort_edge_cases_and_ties():

    assert randomized_quicksort([], seed=1)[0] == []
    assert randomized_quicksort([7], seed=1)[0] == [7]
    assert randomized_quicksort([5, 5, 5, 5], seed=1)[0] == [5, 5, 5, 5]

    rng = random.Random(10)
    data = [rng.randint(-20, 20) for _ in range(80)]
    expected = sorted(data)
    for s in (1, 2, 3):
        out, metrics = randomized_quicksort(data, seed=s)
        assert out == expected
        assert metrics["comparisons"] > 0


def test_randomized_closest_pair_matches_bruteforce():

    assert randomized_closest_pair([], seed=1)[0] is None
    assert randomized_closest_pair([(1.0, 2.0)], seed=1)[0] is None

    dup = [(0.0, 0.0), (3.0, 4.0), (0.0, 0.0)]
    assert randomized_closest_pair(dup, seed=1)[0][2] == 0.0

    rng = random.Random(11)
    pts = [(rng.uniform(-50.0, 50.0), rng.uniform(-50.0, 50.0)) for _ in range(45)]
    bf_res, _ = closest_pair_bruteforce(pts)
    assert bf_res is not None

    for s in (10, 20, 30):
        lv_res, _ = randomized_closest_pair(pts, seed=s)
        assert lv_res is not None
        assert math.isclose(lv_res[2], bf_res[2], rel_tol=1e-9, abs_tol=1e-9)


#& F2: Monte Carlo
@pytest.mark.parametrize("dist", ["normal", "log_normal", "exponential"])
def test_monte_carlo_distributions_and_bounds(dist):

    est, metrics = estimate_late_probability([(10.0, 2.0), (15.0, 3.0)], 26.0, 500, dist, seed=23)
    assert 0.0 <= est["lower_ci"] <= est["late_estimated_prob"] <= est["higher_ci"] <= 1.0
    assert math.isclose(est["width_ci"], est["higher_ci"] - est["lower_ci"], abs_tol=1e-12)
    assert metrics["num_trials"] == 500


def test_monte_carlo_ci_shrinks_and_validation():

    edges = [(10.0, 3.0), (10.0, 3.0)]
    small_est, _ = estimate_late_probability(edges, 20.0, 100, "normal", seed=23)
    large_est, _ = estimate_late_probability(edges, 20.0, 4000, "normal", seed=23)
    assert large_est["width_ci"] < small_est["width_ci"]

    with pytest.raises(ValueError):
        estimate_late_probability([], 10.0, 100, "normal", seed=1)
    with pytest.raises(ValueError):
        estimate_late_probability(edges, 10.0, 0, "normal", seed=1)
    with pytest.raises(ValueError):
        estimate_late_probability(edges, 10.0, 100, "gamma", seed=1)


#& F3: TSP Heuristics
def test_tsp_heuristics_edge_cases():

    assert tsp_nearest_neighbor([[0.0]])[0] == (0.0, [0, 0])
    assert tsp_two_opt([[0.0]], [0, 0])[0] == (0.0, [0, 0])
    assert tsp_random_restarts([[0.0]], num_restarts=3, seed=1)[0] == (0.0, [0, 0])
    assert tsp_simulated_annealing([[0.0]], seed=1)[0] == (0.0, [0, 0])

    with pytest.raises(ValueError):
        tsp_nearest_neighbor([[0.0, INF], [INF, 0.0]])


def test_tsp_heuristics_approx_ratio_on_instance_n8():

    matrix = distance_matrix(load_instance(DATA_DIR / "instance_n8.json"))
    (opt_cost, _), _ = held_karp_tsp(matrix)

    (nn_cost, nn_tour), _ = tsp_nearest_neighbor(matrix)
    (opt2_cost, opt2_tour), _ = tsp_two_opt(matrix, nn_tour)
    (rr_cost, rr_tour), _ = tsp_random_restarts(matrix, num_restarts=10, seed=23)
    (sa_cost, sa_tour), _ = tsp_simulated_annealing(matrix, seed=23)

    for cost, tour in ((nn_cost, nn_tour), (opt2_cost, opt2_tour), (rr_cost, rr_tour), (sa_cost, sa_tour)):
        assert tour[0] == tour[-1] == 0
        assert sorted(tour[:-1]) == list(range(len(matrix)))
        assert math.isclose(_tour_cost(matrix, tour), cost, rel_tol=1e-9)
        assert cost >= opt_cost - 1e-9


#& F4: Probabilistic Road Network
def test_expected_shortest_path_zero_std_and_same_node():

    edges = [(0, 1, 5.0, 0.0), (1, 2, 7.0, 0.0), (0, 2, 15.0, 0.0)]
    det, mc = expected_shortest_path(3, edges, 0, 2, num_samples=50, seed=23, directed=False)
    (c2_dist, _), _ = dijkstra_single_source(3, [(u, v, m) for u, v, m, _ in edges], 0, directed=False)

    assert math.isclose(det["distance"], c2_dist[2])
    assert math.isclose(mc["expected_distance"], det["distance"])
    assert math.isclose(mc["std_distance"], 0.0)

    det_same, mc_same = expected_shortest_path(3, edges, 0, 0, num_samples=20, seed=23)
    assert det_same["distance"] == 0.0 and mc_same["expected_distance"] == 0.0


def test_expected_shortest_path_differs_from_mean_dijkstra():

    #* Two parallel routes from 0 -> 2: deterministic picks mean 10, while random delays make E[min(X, Y)] < 10.
    edges = [
        (0, 1, 5.0, 3.0),
        (1, 2, 5.0, 3.0),
        (0, 3, 5.0, 3.0),
        (3, 2, 5.0, 3.0),
    ]
    det, mc = expected_shortest_path(4, edges, 0, 2, num_samples=1000, seed=23, directed=True)
    assert math.isclose(det["distance"], 10.0)
    assert mc["expected_distance"] < det["distance"]
    assert mc["std_distance"] > 0.0
