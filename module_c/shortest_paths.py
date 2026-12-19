"""Shortest paths stubs for task C2."""

from typing import Any


def floyd_warshall(
    num_nodes: int,
    edges: list[tuple[int, int, float]],
    directed: bool = False,
) -> tuple[tuple[list[list[float]], list[list[int | None]]], dict[str, Any]]:
    """Compute all-pairs shortest paths with Floyd-Warshall."""
    # TODO :: implement C2 Floyd-Warshall with path reconstruction
    pass


def dijkstra_single_source(
    num_nodes: int,
    edges: list[tuple[int, int, float]],
    source: int,
    directed: bool = False,
) -> tuple[tuple[list[float], list[int | None]], dict[str, Any]]:
    """Compute single-source shortest paths with Dijkstra."""
    # TODO :: implement C2 single-source Dijkstra
    pass


def dijkstra_all_pairs(
    num_nodes: int,
    edges: list[tuple[int, int, float]],
    directed: bool = False,
) -> tuple[tuple[list[list[float]], list[list[int | None]]], dict[str, Any]]:
    """Compute all-pairs shortest paths via repeated Dijkstra."""
    # TODO :: implement C2 all-pairs Dijkstra comparison
    pass
