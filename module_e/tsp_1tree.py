"""TSP branch and bound 1-tree stub for task E2."""

from typing import Any


def tsp_bb_1tree(
    dist_matrix: list[list[float]],
    initial_upper_bound: float | None = None,
    strategy: str = "best_first",
) -> tuple[tuple[float, list[int]] | None, dict[str, Any]]:
    """Solve TSP branch and bound with 1-tree lower bound."""
    # TODO :: implement E2 TSP 1-tree branch and bound
    pass


def compare_root_bounds(
    dist_matrix: list[list[float]],
) -> dict[str, Any]:
    """Compare root lower bounds from E1 and E2."""
    # TODO :: implement E2 root bound comparison
    pass
