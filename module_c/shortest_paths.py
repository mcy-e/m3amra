
#? Shortest paths impl for task C2.

import heapq
from typing import Any

#& Helpers

def _validate_graph(num_nodes: int, edges: list[tuple[int, int, float]]) -> None:

    #* Check node count and that every edge endpoint exists.
    if num_nodes < 0:
        raise ValueError("num_nodes must be non-negative")
    for edge_idx, (start_node, end_node, _) in enumerate(edges):
        if not (0 <= start_node < num_nodes and 0 <= end_node < num_nodes):
            raise ValueError(f"edge {edge_idx} has a node out of range")

def _build_adjacency(num_nodes: int, edges: list[tuple[int, int, float]], directed: bool) -> list[list[tuple[int, float]]]:

    adjacency: list[list[tuple[int, float]]] = [[] for _ in range(num_nodes)]
    for start_node, end_node, weight in edges:
        #* Dijkstra is wrong with negative weights, so reject them.
        if weight < 0:
            raise ValueError("Dijkstra requires non-negative weights")
        adjacency[start_node].append((end_node, weight))
        if not directed:
            adjacency[end_node].append((start_node, weight))
    return adjacency

#& Public Algorithms

def reconstruct_path(parents: list[list[int | None]], start_node: int, end_node: int) -> list[int]:

    """
    Rebuild the path from start_node to end_node using an all-pairs parents matrix.

    Returns:
        [start_node, ..., end_node], or [] if end_node is unreachable.
    """

    if start_node == end_node:
        return [start_node]
    if parents[start_node][end_node] is None:
        return []

    path = [end_node]
    node = end_node
    #* Step back one parent at a time until we reach the start.
    while node != start_node:
        node = parents[start_node][node]
        path.append(node)
    path.reverse()
    return path

def floyd_warshall(num_nodes: int, edges: list[tuple[int, int, float]], directed: bool = False) -> tuple[tuple[list[list[float]], list[list[int | None]]], dict[str, Any]]:

    """
    Compute all-pairs shortest paths with Floyd-Warshall.

    Returns:
        ((distances, parents), metrics); parents[i][j] is the node before j on the path from i.
    """

    _validate_graph(num_nodes, edges)
    distances = [[float("inf")] * num_nodes for _ in range(num_nodes)]
    parents: list[list[int | None]] = [[None] * num_nodes for _ in range(num_nodes)]
    for node in range(num_nodes):
        distances[node][node] = 0.0

    for start_node, end_node, weight in edges:
        pairs = [(start_node, end_node)]
        if not directed:
            pairs.append((end_node, start_node))
        for from_node, to_node in pairs:
            #* Keeps the cheapest of parallel edges.
            if weight < distances[from_node][to_node]:
                distances[from_node][to_node] = weight
                parents[from_node][to_node] = from_node

    relaxations = 0
    for middle in range(num_nodes):
        #* A negative diagonal means a negative cycle.
        if any(distances[node][node] < 0 for node in range(num_nodes)):
            break
        for start_node in range(num_nodes):
            for end_node in range(num_nodes):
                candidate = distances[start_node][middle] + distances[middle][end_node]
                if candidate < distances[start_node][end_node]:
                    distances[start_node][end_node] = candidate
                    parents[start_node][end_node] = parents[middle][end_node]
                    relaxations += 1

    if any(distances[node][node] < 0 for node in range(num_nodes)):
        raise ValueError("graph contains a negative cycle")

    metrics: dict[str, Any] = {"algorithm": "floyd_warshall", "num_nodes": num_nodes, "relaxations": relaxations}
    return (distances, parents), metrics

def dijkstra_single_source(num_nodes: int, edges: list[tuple[int, int, float]], source: int, directed: bool = False) -> tuple[tuple[list[float], list[int | None]], dict[str, Any]]:

    """
    Compute single-source shortest paths with Dijkstra and a binary heap.

    Returns:
        ((distances, parents), metrics).
    """

    _validate_graph(num_nodes, edges)
    if not 0 <= source < num_nodes:
        raise ValueError("source out of range")
    adjacency = _build_adjacency(num_nodes, edges, directed)

    distances = [float("inf")] * num_nodes
    parents: list[int | None] = [None] * num_nodes
    distances[source] = 0.0
    queue: list[tuple[float, int]] = [(0.0, source)]
    heap_pops, relaxations = 0, 0

    while queue:
        current_dist, node = heapq.heappop(queue)
        heap_pops += 1
        #* Skip stale heap entries.
        if current_dist > distances[node]:
            continue
        for neighbor, weight in adjacency[node]:
            candidate = current_dist + weight
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                parents[neighbor] = node
                relaxations += 1
                heapq.heappush(queue, (candidate, neighbor))

    metrics: dict[str, Any] = {"algorithm": "dijkstra_single_source", "num_nodes": num_nodes, "heap_pops": heap_pops, "relaxations": relaxations}
    return (distances, parents), metrics

def dijkstra_all_pairs(num_nodes: int, edges: list[tuple[int, int, float]], directed: bool = False) -> tuple[tuple[list[list[float]], list[list[int | None]]], dict[str, Any]]:

    """
    Compute all-pairs shortest paths by running Dijkstra from every node.

    Returns:
        ((distances, parents), metrics).
    """

    _validate_graph(num_nodes, edges)
    distances: list[list[float]] = []
    parents: list[list[int | None]] = []
    metrics: dict[str, Any] = {"algorithm": "dijkstra_all_pairs", "num_nodes": num_nodes, "heap_pops": 0, "relaxations": 0}

    for source in range(num_nodes):
        (row_dist, row_parents), row_metrics = dijkstra_single_source(num_nodes, edges, source, directed)
        distances.append(row_dist)
        parents.append(row_parents)
        metrics["heap_pops"] += row_metrics["heap_pops"]
        metrics["relaxations"] += row_metrics["relaxations"]

    return (distances, parents), metrics