"""Probabilistic road network stubs for task F4."""

from typing import Any


def expected_shortest_path(
    num_nodes: int,
    edges: list[tuple[int, int, float, float]],
    source: int,
    target: int,
    num_samples: int,
    seed: int,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Compare expected shortest path against deterministic Dijkstra on means."""
    # TODO :: implement F4 probabilistic road network comparison
    pass
