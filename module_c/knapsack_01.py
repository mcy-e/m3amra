"""0/1 knapsack dynamic programming stubs for task C1."""

from typing import Any


def knapsack_bottom_up(
    weights: list[int],
    values: list[int],
    capacity: int,
) -> tuple[tuple[int, list[int]], dict[str, Any]]:
    """Solve 0/1 knapsack with bottom-up DP."""
    # TODO :: implement C1 bottom-up knapsack with reconstruction
    pass


def knapsack_top_down(
    weights: list[int],
    values: list[int],
    capacity: int,
) -> tuple[tuple[int, list[int]], dict[str, Any]]:
    """Solve 0/1 knapsack with top-down memoized DP."""
    # TODO :: implement C1 top-down knapsack
    pass


def knapsack_1d(
    weights: list[int],
    values: list[int],
    capacity: int,
) -> tuple[int, dict[str, Any]]:
    """Solve 0/1 knapsack with 1D memory-optimized DP."""
    # TODO :: implement C1 1D knapsack
    pass
