
#? Exploration Strategies & Initial Upper Bound (E5).

import math
import time
from typing import Any

from module_e.tsp_rcm import tsp_bb_rcm

INF = float("inf")


#& Tour Cost Helper
def _tour_cost(dist_matrix: list[list[float]], tour: list[int],) -> float:
    """Return the sum of the roads along the tour."""
    return sum(dist_matrix[a][b] for a, b in zip(tour, tour[1:]))


#& Greedy Upper Bound (nearest neighbour)
def _greedy_tour(dist_matrix: list[list[float]],) -> list[int] | None:
    """Always go to the closest unvisited city, or None if we get stuck."""
    n = len(dist_matrix)
    if n < 2:
        return None

    city = 0
    tour = [0]
    visited = {0}

    while len(visited) < n:
        options = [c for c in range(n) if c not in visited]
        nxt = min(options, key=lambda c: dist_matrix[city][c])
        if math.isinf(dist_matrix[city][nxt]):
            return None

        tour.append(nxt)
        visited.add(nxt)
        city = nxt

    #* No road back to the depot means no tour.
    if math.isinf(dist_matrix[city][0]):
        return None
    return tour + [0]


#& 2-opt Improvement
def _two_opt(dist_matrix: list[list[float]], tour: list[int],) -> list[int]:
    """Reverse pieces of the tour while that makes it cheaper."""
    best_tour = tour
    improved = True

    while improved:
        improved = False
        #* Start at 1 and stop before the end so city 0 never moves.
        for i in range(1, len(best_tour) - 2):
            for j in range(i + 1, len(best_tour) - 1):
                new_tour = best_tour[:i] + best_tour[i:j + 1][::-1] + best_tour[j + 1:]
                if _tour_cost(dist_matrix, new_tour) < _tour_cost(dist_matrix, best_tour):
                    best_tour = new_tour
                    improved = True

    return best_tour


#& E5 Comparison
def compare_strategies(dist_matrix: list[list[float]], strategies: list[str], upper_bound_modes: list[str],) -> dict[str, Any]:
    """Run E1 for every (upper bound mode, strategy) pair and collect the metrics."""
    greedy = _greedy_tour(dist_matrix)
    tours = {
        "none": None,
        "greedy": greedy,
        "2-opt": None if greedy is None else _two_opt(dist_matrix, greedy),
    }

    runs: list[dict[str, Any]] = []

    for mode in upper_bound_modes:
        if mode not in tours:
            raise ValueError(f"Unsupported upper bound mode: {mode!r}")

        guess = tours[mode]
        bound = None if guess is None else _tour_cost(dist_matrix, guess)

        for strategy in strategies:
            start = time.perf_counter()
            result, metrics = tsp_bb_rcm(dist_matrix, bound, strategy)
            runtime = time.perf_counter() - start

            #* None from E1 means nothing was cheaper than our guess.
            if result is not None:
                cost, tour = result
            elif guess is not None:
                cost, tour = bound, guess
            else:
                cost, tour = None, None

            runs.append({
                "strategy": strategy,
                "upper_bound_mode": mode,
                "initial_upper_bound": bound,
                "cost": cost,
                "tour": tour,
                "nodes_explored": metrics["nodes_explored"],
                "nodes_pruned": metrics["nodes_pruned"],
                "peak_frontier": metrics["peak_frontier"],
                "runtime_seconds": runtime,
            })

    return {"n": len(dist_matrix), "runs": runs}