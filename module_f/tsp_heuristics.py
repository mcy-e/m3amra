"""Randomized TSP heuristic stubs for task F3."""

from typing import Any


def tsp_nearest_neighbor(
    dist_matrix: list[list[float]],
    start: int = 0,
) -> tuple[tuple[float, list[int]], dict[str, Any]]:
    """Build a TSP tour using nearest neighbour heuristic."""
    # TODO :: implement F3 nearest neighbour TSP
    pass


def tsp_two_opt(
    dist_matrix: list[list[float]],
    initial_tour: list[int],
) -> tuple[tuple[float, list[int]], dict[str, Any]]:
    """Improve a TSP tour with 2-opt local search."""
    # TODO :: implement F3 2-opt local search
    pass


def tsp_random_restarts(
    dist_matrix: list[list[float]],
    num_restarts: int,
    seed: int,
) -> tuple[tuple[float, list[int]], dict[str, Any]]:
    """Run randomized restarts with local search for TSP."""
    # TODO :: implement F3 random restarts TSP
    pass


def tsp_simulated_annealing(
    dist_matrix: list[list[float]],
    seed: int,
    initial_temp: float | None = None,
    alpha: float | None = None,
    steps: int | None = None,
) -> tuple[tuple[float, list[int]], dict[str, Any]]:
    """Approximate TSP with simulated annealing."""
    # TODO :: implement F3 simulated annealing TSP
    pass
