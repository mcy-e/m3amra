#? TSP heuristics for task F3 (nearest neighbor, 2-opt, random restarts, simulated annealing).

#& Imports
from __future__ import annotations

import math
import random
from typing import Any


#& Helpers
def _validate_matrix(dist_matrix: list[list[float]]) -> int:

    if not dist_matrix:
        raise ValueError("dist_matrix must be non-empty.")

    n = len(dist_matrix)
    for row in dist_matrix:
        if len(row) != n:
            raise ValueError("dist_matrix must be square.")
        for value in row:
            if math.isnan(value):
                raise ValueError("dist_matrix cannot contain NaN values.")
    return n


def _tour_cost(dist_matrix: list[list[float]], tour: list[int]) -> float:

    if len(tour) < 2:
        raise ValueError("Tour must contain at least two nodes.")

    total = 0.0
    for idx in range(len(tour) - 1):
        u = tour[idx]
        v = tour[idx + 1]
        leg = dist_matrix[u][v]
        if math.isinf(leg):
            raise ValueError(f"Infeasible edge ({u} -> {v}) in tour.")
        total += leg
    return total


def _normalize_closed_tour(tour: list[int], n: int) -> list[int]:

    #* Rotate tour so it starts and ends at depot 0.
    if not tour:
        raise ValueError("Initial tour cannot be empty.")

    if len(tour) == n + 1 and tour[0] == tour[-1]:
        nodes = tour[:-1]
    elif len(tour) == n:
        nodes = list(tour)
    else:
        raise ValueError("Tour length does not match matrix size.")

    if sorted(nodes) != list(range(n)):
        raise ValueError("Tour must visit each city exactly once.")

    start_idx = nodes.index(0)
    rotated = nodes[start_idx:] + nodes[:start_idx]
    return rotated + [0]


def _reverse_two_opt_slice(tour: list[int], i: int, j: int) -> list[int]:

    candidate = list(tour)
    candidate[i : j + 1] = reversed(candidate[i : j + 1])
    return candidate


#& Public Algorithms
def tsp_nearest_neighbor(dist_matrix: list[list[float]], start: int = 0) -> tuple[tuple[float, list[int]], dict[str, Any]]:

    """
        Build a TSP tour using the greedy nearest neighbour heuristic.
    """

    n = _validate_matrix(dist_matrix)
    if not (0 <= start < n):
        raise ValueError("start node is out of range.")

    if n == 1:
        cost = dist_matrix[start][start]
        if math.isinf(cost):
            raise ValueError("Single-node tour is infeasible.")
        tour = [start, start]
        metrics = {
            "start": start,
            "steps": 0,
            "total_cost": float(cost),
        }
        return (float(cost), tour), metrics

    visited = {start}
    tour = [start]
    current = start
    steps = 0

    while len(visited) < n:
        best_next = -1
        best_edge = math.inf

        for candidate in range(n):
            if candidate in visited:
                continue
            edge_cost = dist_matrix[current][candidate]
            if not math.isinf(edge_cost) and edge_cost < best_edge:
                best_edge = edge_cost
                best_next = candidate

        if best_next == -1:
            raise ValueError(f"No feasible unvisited neighbor from node {current}.")

        tour.append(best_next)
        visited.add(best_next)
        current = best_next
        steps += 1

    return_edge = dist_matrix[current][start]
    if math.isinf(return_edge):
        raise ValueError(f"Cannot return from node {current} to start {start}.")

    tour.append(start)
    total_cost = _tour_cost(dist_matrix, tour)
    metrics = {
        "start": start,
        "steps": steps,
        "total_cost": total_cost,
    }
    return (total_cost, tour), metrics


def tsp_two_opt(dist_matrix: list[list[float]], initial_tour: list[int], max_iterations: int = 1000) -> tuple[tuple[float, list[int]], dict[str, Any]]:

    """
        Improve a TSP tour with best-improvement 2-opt local search.
    """

    n = _validate_matrix(dist_matrix)
    if max_iterations <= 0:
        raise ValueError("max_iterations must be positive.")

    current_tour = _normalize_closed_tour(initial_tour, n)
    current_cost = _tour_cost(dist_matrix, current_tour)
    initial_cost = current_cost

    iterations = 0
    swaps_accepted = 0
    infeasible_swaps_skipped = 0

    if n >= 4:
        while iterations < max_iterations:
            iterations += 1
            best_tour: list[int] | None = None
            best_cost = current_cost

            for i in range(1, n - 1):
                for j in range(i + 1, n):
                    candidate_tour = _reverse_two_opt_slice(current_tour, i, j)
                    try:
                        candidate_cost = _tour_cost(dist_matrix, candidate_tour)
                    except ValueError:
                        infeasible_swaps_skipped += 1
                        continue

                    if candidate_cost < best_cost:
                        best_cost = candidate_cost
                        best_tour = candidate_tour

            if best_tour is None:
                break

            current_tour = best_tour
            current_cost = best_cost
            swaps_accepted += 1

    metrics = {
        "initial_cost": initial_cost,
        "final_cost": current_cost,
        "iterations": iterations,
        "swaps_accepted": swaps_accepted,
        "infeasible_swaps_skipped": infeasible_swaps_skipped,
    }
    return (current_cost, current_tour), metrics


def tsp_random_restarts(dist_matrix: list[list[float]], num_restarts: int, seed: int | None = None, max_iterations: int = 1000) -> tuple[tuple[float, list[int]], dict[str, Any]]:

    """
        Run randomized restarts with 2-opt local search for TSP.
    """

    n = _validate_matrix(dist_matrix)
    if num_restarts <= 0:
        raise ValueError("num_restarts must be positive.")

    rng = random.Random(seed)
    valid_costs: list[float] = []
    failed_restarts = 0

    best_cost = math.inf
    best_tour: list[int] = []

    inner_nodes = list(range(1, n))

    for _ in range(num_restarts):
        if n == 1:
            start_tour = [0, 0]
        else:
            shuffled = list(inner_nodes)
            rng.shuffle(shuffled)
            start_tour = [0, *shuffled, 0]

        try:
            (cost, tour), _ = tsp_two_opt(dist_matrix, start_tour, max_iterations=max_iterations)
        except ValueError:
            failed_restarts += 1
            continue

        valid_costs.append(cost)
        if cost < best_cost:
            best_cost = cost
            best_tour = tour

    if not valid_costs:
        raise ValueError("All random restarts failed to produce a feasible tour.")

    metrics = {
        "num_restarts": num_restarts,
        "valid_tours": len(valid_costs),
        "failed_restarts": failed_restarts,
        "best_cost": best_cost,
        "average_cost": sum(valid_costs) / len(valid_costs),
    }
    return (best_cost, best_tour), metrics


def tsp_simulated_annealing(dist_matrix: list[list[float]], seed: int | None = None, initial_temp: float | None = None, alpha: float | None = None, steps: int | None = None) -> tuple[tuple[float, list[int]], dict[str, Any]]:

    """
        Approximate TSP with simulated annealing using 2-opt slice reversals.
    """

    n = _validate_matrix(dist_matrix)

    cooling = 0.99 if alpha is None else alpha
    if not (0.0 < cooling < 1.0):
        raise ValueError("alpha must be in (0, 1).")

    total_steps = max(1000, 100 * n * n) if steps is None else steps
    if total_steps <= 0:
        raise ValueError("steps must be positive.")

    rng = random.Random(seed)

    (current_cost, current_tour), _ = tsp_nearest_neighbor(dist_matrix, start=0)
    initial_cost = current_cost

    temp = max(1.0, initial_cost * 0.1) if initial_temp is None else initial_temp
    if temp <= 0.0 or math.isinf(temp):
        raise ValueError("initial_temp must be finite and positive.")

    best_cost = current_cost
    best_tour = list(current_tour)

    accepted_moves = 0
    uphill_accepted = 0
    rejected_infeasible = 0
    min_temp = 1e-12

    if n >= 4:
        for _ in range(total_steps):
            i = rng.randint(1, n - 2)
            j = rng.randint(i + 1, n - 1)
            candidate_tour = _reverse_two_opt_slice(current_tour, i, j)

            try:
                candidate_cost = _tour_cost(dist_matrix, candidate_tour)
            except ValueError:
                rejected_infeasible += 1
                temp = max(min_temp, temp * cooling)
                continue

            if candidate_cost <= current_cost:
                accept = True
                is_uphill = False
            else:
                increase = candidate_cost - current_cost
                acceptance_prob = math.exp(-increase / temp) if temp > min_temp else 0.0
                accept = rng.random() < acceptance_prob
                is_uphill = accept

            if accept:
                current_tour = candidate_tour
                current_cost = candidate_cost
                accepted_moves += 1
                if is_uphill:
                    uphill_accepted += 1

                if current_cost < best_cost:
                    best_cost = current_cost
                    best_tour = list(current_tour)

            temp = max(min_temp, temp * cooling)

    metrics = {
        "initial_cost": initial_cost,
        "best_cost": best_cost,
        "final_temp": temp,
        "accepted_moves": accepted_moves,
        "uphill_accepted": uphill_accepted,
        "rejected_infeasible": rejected_infeasible,
    }
    return (best_cost, best_tour), metrics

#* Tell me why like ahhh iam very hungry