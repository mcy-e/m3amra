
#? Probabilistic road network comparison for task F4 wiou.

#& Imports
from __future__ import annotations

import math
import random
from typing import Any

from module_c.shortest_paths import dijkstra_single_source


#& Helpers
def _validate_inputs(num_nodes: int, edges: list[tuple[int, int, float, float]], source: int, target: int, num_samples: int) -> None:

    if num_nodes <= 0:
        raise ValueError("num_nodes must be positive.")
    if num_samples <= 0:
        raise ValueError("num_samples must be positive.")
    if not (0 <= source < num_nodes):
        raise ValueError("source node is out of range.")
    if not (0 <= target < num_nodes):
        raise ValueError("target node is out of range.")

    for u, v, mean, std in edges:
        if not (0 <= u < num_nodes and 0 <= v < num_nodes):
            raise ValueError(f"Edge ({u}, {v}) has out-of-range node index.")
        if math.isnan(mean) or math.isnan(std):
            raise ValueError("Edge mean and std cannot be NaN.")
        if std < 0.0 or math.isinf(std):
            raise ValueError("Edge std must be finite and non-negative.")


def _deduplicate_edges(edges: list[tuple[int, int, float, float]], directed: bool) -> list[tuple[int, int, float, float]]:

    #* Keep min mean edge per pair.
    best_by_pair: dict[tuple[int, int], tuple[float, float]] = {}

    for u, v, mean, std in edges:
        if math.isinf(mean) or mean < 0.0:
            continue
        key = (u, v) if directed or u <= v else (v, u)
        if key not in best_by_pair or mean < best_by_pair[key][0]:
            best_by_pair[key] = (mean, std)

    return [(u, v, mean, std) for (u, v), (mean, std) in best_by_pair.items()]


def _dijkstra_via_module_c(num_nodes: int, weighted_edges: list[tuple[int, int, float]], source: int, target: int, directed: bool) -> tuple[float, list[int]]:

    #* Delegate shortest-path search to Module C2.
    (distances, parents), _ = dijkstra_single_source(
        num_nodes,
        weighted_edges,
        source,
        directed=directed,
    )

    target_dist = distances[target]
    if math.isinf(target_dist):
        return math.inf, []

    if source == target:
        return 0.0, [source]

    path: list[int] = []
    curr: int | None = target
    while curr is not None:
        path.append(curr)
        if curr == source:
            break
        curr = parents[curr]

    if not path or path[-1] != source:
        return math.inf, []

    path.reverse()
    return target_dist, path


#& Public Algorithm
def expected_shortest_path(num_nodes: int, edges: list[tuple[int, int, float, float]], source: int, target: int, num_samples: int, seed: int, directed: bool = False) -> tuple[dict[str, Any], dict[str, Any]]:

    """
        Compare expected shortest path against deterministic Dijkstra on means.
    """

    _validate_inputs(num_nodes, edges, source, target, num_samples)
    clean_edges = _deduplicate_edges(edges, directed=directed)

    det_distance, det_path = _dijkstra_via_module_c(
        num_nodes,
        [(u, v, mean) for u, v, mean, _ in clean_edges],
        source,
        target,
        directed=directed,
    )
    deterministic_result: dict[str, Any] = {
        "distance": det_distance,
        "path": det_path,
    }

    rng = random.Random(seed)
    reachable_distances: list[float] = []
    unreachable_samples = 0
    path_counts: dict[tuple[int, ...], int] = {}

    for _ in range(num_samples):
        sampled_edges: list[tuple[int, int, float]] = []
        for u, v, mean, std in clean_edges:
            weight = mean if std == 0.0 else max(0.0, rng.gauss(mean, std))
            sampled_edges.append((u, v, weight))

        trial_distance, trial_path = _dijkstra_via_module_c(
            num_nodes,
            sampled_edges,
            source,
            target,
            directed=directed,
        )
        if math.isinf(trial_distance):
            unreachable_samples += 1
            continue

        reachable_distances.append(trial_distance)
        path_key = tuple(trial_path)
        path_counts[path_key] = path_counts.get(path_key, 0) + 1

    reachable_count = len(reachable_distances)
    reachable_fraction = reachable_count / num_samples

    if reachable_count == 0:
        expected_distance = math.inf
        std_distance = math.inf
    else:
        expected_distance = sum(reachable_distances) / reachable_count
        variance = sum((d - expected_distance) ** 2 for d in reachable_distances) / reachable_count
        std_distance = math.sqrt(variance)

    monte_carlo_result: dict[str, Any] = {
        "expected_distance": expected_distance,
        "std_distance": std_distance,
        "reachable_fraction": reachable_fraction,
        "unreachable_samples": unreachable_samples,
        "path_counts": path_counts,
    }

    return deterministic_result, monte_carlo_result
