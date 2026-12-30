
#? Tests for Module C dp.

import json
import math
import random
from itertools import combinations, permutations
from pathlib import Path

import pytest

from module_c.edit_distance import edit_distance, find_duplicate_addresses
from module_c.held_karp import held_karp_tsp
from module_c.knapsack_01 import knapsack_1d, knapsack_bottom_up, knapsack_top_down
from module_c.shortest_paths import dijkstra_all_pairs, dijkstra_single_source, floyd_warshall
from module_c.weighted_intervals import weighted_interval_scheduling
from shared.io_utils import distance_matrix, load_instance

#& Helpers

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
NOISY_THRESHOLD = 10


def _load_json(file_name):
    with open(DATA_DIR / file_name, encoding="utf-8") as file:
        return json.load(file)


def _load_knapsack(file_name):
    #* Assumed schema: customers[i].weight / .value and vehicles[0].capacity.
    instance = _load_json(file_name)
    weights = [customer["weight"] for customer in instance["customers"]]
    values = [customer["value"] for customer in instance["customers"]]
    return weights, values, instance["vehicles"][0]["capacity"]


def _load_matrix(file_name):
    #* Load Instance dataclass via load_instance before building the distance matrix.
    return distance_matrix(load_instance(DATA_DIR / file_name))


def _matrix_to_edges(matrix):
    size = len(matrix)
    return [(i, j, matrix[i][j]) for i in range(size) for j in range(size) if i != j]


def _random_edges(rng, num_nodes):
    return [
        (rng.randrange(num_nodes), rng.randrange(num_nodes), rng.randint(0, 20))
        for _ in range(rng.randint(0, 2 * num_nodes))
    ]


def _check_knapsack(weights, values, capacity):
    (best_up, chosen_up), _ = knapsack_bottom_up(weights, values, capacity)
    (best_down, chosen_down), _ = knapsack_top_down(weights, values, capacity)
    best_1d, _ = knapsack_1d(weights, values, capacity)
    assert best_up == best_down == best_1d

    for best_value, chosen in ((best_up, chosen_up), (best_down, chosen_down)):
        assert len(chosen) == len(set(chosen))
        assert sum(weights[i] for i in chosen) <= capacity
        assert sum(values[i] for i in chosen) == best_value


def _check_paths(distances, parents, edges, directed):
    #* Cheapest weight per step, so parallel edges are handled.
    cheapest = {}
    for start_node, end_node, weight in edges:
        pairs = [(start_node, end_node)]
        if not directed:
            pairs.append((end_node, start_node))
        for pair in pairs:
            cheapest[pair] = min(weight, cheapest.get(pair, math.inf))

    size = len(distances)
    for start_node in range(size):
        for end_node in range(size):
            if start_node == end_node or math.isinf(distances[start_node][end_node]):
                continue
            total, node, steps = 0.0, end_node, 0
            while node != start_node:
                previous = parents[start_node][node]
                assert previous is not None and (previous, node) in cheapest
                total += cheapest[(previous, node)]
                node = previous
                steps += 1
                assert steps < size
            assert total == pytest.approx(distances[start_node][end_node])


def _check_alignment(source, target, distance, alignment):
    assert "".join(a for a, _ in alignment) == source
    assert "".join(b for _, b in alignment) == target
    assert sum(a != b for a, b in alignment) == distance


def _overlaps(first, second):
    return first[0] < second[1] and second[0] < first[1]


def _is_compatible(intervals, chosen):
    return all(not _overlaps(intervals[i], intervals[j]) for i, j in combinations(chosen, 2))


def _brute_intervals(intervals):
    best = 0.0
    for size in range(1, len(intervals) + 1):
        for subset in combinations(range(len(intervals)), size):
            if _is_compatible(intervals, subset):
                best = max(best, sum(intervals[i][2] for i in subset))
    return best


def _tour_cost(matrix, tour):
    return sum(matrix[a][b] for a, b in zip(tour, tour[1:]))


def _check_tsp(matrix):
    (best_cost, tour), _ = held_karp_tsp(matrix)
    size = len(matrix)
    brute = min(_tour_cost(matrix, (0, *order, 0)) for order in permutations(range(1, size)))

    assert best_cost == pytest.approx(brute)
    assert tour[0] == 0 and tour[-1] == 0
    assert sorted(tour[1:-1]) == list(range(1, size))
    assert _tour_cost(matrix, tour) == pytest.approx(best_cost)


#& C1: 0/1 Knapsack

@pytest.mark.parametrize(
    "weights, values, capacity",
    [([], [], 10), ([2, 3], [4, 5], 0), ([11, 12], [5, 6], 10)],
)
def test_knapsack_empty_results(weights, values, capacity):
    assert knapsack_bottom_up(weights, values, capacity)[0] == (0, [])
    assert knapsack_top_down(weights, values, capacity)[0] == (0, [])
    assert knapsack_1d(weights, values, capacity)[0] == 0


def test_knapsack_ties():
    _check_knapsack([5, 5, 5], [10, 10, 10], 10)


def test_knapsack_zero_weight():
    _check_knapsack([0, 2], [7, 3], 0)
    assert knapsack_top_down([0, 2], [7, 3], 0)[0] == (7, [0])


def test_knapsack_negative_weight():
    for solver in (knapsack_bottom_up, knapsack_top_down, knapsack_1d):
        with pytest.raises(ValueError):
            solver([-1], [5], 10)


def test_knapsack_random():
    rng = random.Random(1)
    for _ in range(200):
        size = rng.randint(0, 10)
        weights = [rng.randint(0, 15) for _ in range(size)]
        values = [rng.randint(0, 30) for _ in range(size)]
        _check_knapsack(weights, values, rng.randint(0, 40))


@pytest.mark.parametrize("file_name", ["instance_n5.json", "instance_n20.json"])
def test_knapsack_instances(file_name):
    _check_knapsack(*_load_knapsack(file_name))


#& C2: Shortest paths

def test_paths_no_nodes():
    assert floyd_warshall(0, [])[0] == ([], [])
    assert dijkstra_all_pairs(0, [])[0] == ([], [])


def test_paths_one_node():
    assert floyd_warshall(1, [])[0] == ([[0.0]], [[None]])
    assert dijkstra_all_pairs(1, [])[0] == ([[0.0]], [[None]])
    assert dijkstra_single_source(1, [], 0)[0] == ([0.0], [None])


def test_paths_disconnected():
    edges = [(0, 1, 3)]
    (distances, parents), _ = floyd_warshall(3, edges)
    assert math.isinf(distances[0][2]) and parents[0][2] is None
    assert dijkstra_all_pairs(3, edges)[0][0] == distances


def test_floyd_negative_cycle():
    with pytest.raises(ValueError):
        floyd_warshall(2, [(0, 1, 1), (1, 0, -2)], directed=True)


def test_dijkstra_negative_weight():
    with pytest.raises(ValueError):
        dijkstra_single_source(2, [(0, 1, -1)], 0, directed=True)
    with pytest.raises(ValueError):
        dijkstra_all_pairs(2, [(0, 1, -1)], directed=True)


@pytest.mark.parametrize("directed", [False, True])
def test_paths_random(directed):
    rng = random.Random(2)
    for _ in range(100):
        num_nodes = rng.randint(1, 8)
        edges = _random_edges(rng, num_nodes)
        (floyd_dist, floyd_parents), _ = floyd_warshall(num_nodes, edges, directed)
        (dij_dist, dij_parents), _ = dijkstra_all_pairs(num_nodes, edges, directed)
        assert floyd_dist == dij_dist
        _check_paths(floyd_dist, floyd_parents, edges, directed)
        _check_paths(dij_dist, dij_parents, edges, directed)


@pytest.mark.parametrize("file_name", ["instance_n5.json", "instance_n8.json"])
def test_paths_instances(file_name):
    matrix = _load_matrix(file_name)
    edges = _matrix_to_edges(matrix)
    (floyd_dist, floyd_parents), _ = floyd_warshall(len(matrix), edges, directed=True)
    (dij_dist, dij_parents), _ = dijkstra_all_pairs(len(matrix), edges, directed=True)
    for floyd_row, dij_row in zip(floyd_dist, dij_dist):
        assert floyd_row == pytest.approx(dij_row)
    _check_paths(floyd_dist, floyd_parents, edges, True)
    _check_paths(dij_dist, dij_parents, edges, True)


#& C3: Edit distance

@pytest.mark.parametrize(
    "source, target, expected",
    [("", "", 0), ("", "abc", 3), ("abc", "", 3), ("same", "same", 0), ("cat", "cut", 1), ("kitten", "sitting", 3)],
)
def test_edit_distance_cases(source, target, expected):
    (distance, alignment), _ = edit_distance(source, target)
    assert distance == expected
    _check_alignment(source, target, distance, alignment)


def test_edit_distance_random():
    rng = random.Random(3)
    for _ in range(200):
        source, target = ("".join(rng.choices("abc -", k=rng.randint(0, 10))) for _ in range(2))
        (distance, alignment), _ = edit_distance(source, target)
        _check_alignment(source, target, distance, alignment)


def test_noisy_addresses():
    #* Assumed schema: a list of {"original": str, "noisy": str}.
    for pair in _load_json("noisy_addresses.json"):
        addresses = [pair["original"], pair["noisy"]]
        matches, _ = find_duplicate_addresses(addresses, NOISY_THRESHOLD)
        assert [(first, second) for first, second, _ in matches] == [(0, 1)], addresses


#& C4: Weighted interval scheduling

def test_intervals_empty():
    assert weighted_interval_scheduling([])[0] == (0.0, [])


def test_intervals_single():
    assert weighted_interval_scheduling([(1, 4, 7)])[0] == (7.0, [0])


def test_intervals_touching():
    (best_weight, chosen), _ = weighted_interval_scheduling([(0, 5, 10), (5, 10, 10)])
    assert best_weight == 20.0
    assert sorted(chosen) == [0, 1]


def test_intervals_zero_weight():
    assert weighted_interval_scheduling([(0, 5, 0)])[0] == (0.0, [])


def test_intervals_tie():
    (best_weight, chosen), _ = weighted_interval_scheduling([(0, 5, 10), (0, 5, 10)])
    assert best_weight == 10.0
    assert len(chosen) == 1


def test_intervals_random():
    rng = random.Random(4)
    for _ in range(100):
        intervals = []
        for _ in range(rng.randint(0, 12)):
            start = rng.randint(0, 30)
            intervals.append((start, start + rng.randint(1, 10), rng.randint(0, 20)))
        (best_weight, chosen), _ = weighted_interval_scheduling(intervals)
        assert best_weight == pytest.approx(_brute_intervals(intervals))
        assert len(chosen) == len(set(chosen))
        assert _is_compatible(intervals, chosen)
        assert sum(intervals[i][2] for i in chosen) == pytest.approx(best_weight)


#& C5: Held-Karp TSP

def test_tsp_empty():
    assert held_karp_tsp([])[0] == (0.0, [])


def test_tsp_one_city():
    assert held_karp_tsp([[0]])[0] == (0.0, [0, 0])


def test_tsp_infeasible():
    inf = math.inf
    assert held_karp_tsp([[0, 1, inf], [1, 0, inf], [inf, inf, 0]])[0] == (inf, [])


def test_tsp_random():
    rng = random.Random(5)
    for _ in range(50):
        size = rng.randint(2, 7)
        matrix = [[0 if i == j else rng.randint(1, 50) for j in range(size)] for i in range(size)]
        _check_tsp(matrix)


@pytest.mark.parametrize("file_name", ["instance_n5.json", "instance_n8.json"])
def test_tsp_instances(file_name):
    _check_tsp(_load_matrix(file_name))