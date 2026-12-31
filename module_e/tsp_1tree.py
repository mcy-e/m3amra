#? TSP Branch & Bound with 1-tree lower bound for task E2.

from __future__ import annotations

from collections import deque
import heapq
import math
from typing import Any

from module_b.mst import mst_prim
from module_e.tsp_rcm import tsp_bb_rcm

INF = float("inf")


#& 1-Tree Bound
def _bound(d: list[list[float]], city: int, cost: float, visited: set[int]) -> float:

    """Cost paid + MST of unvisited + min in + min out."""
    unvisited = [c for c in range(len(d)) if c not in visited]
    if not unvisited:
        ret = d[city][0]
        return INF if math.isinf(ret) and ret > 0 else cost + ret

    #* MST ignores direction, so we take the cheaper one.
    edges = []
    for a in range(len(unvisited)):
        for b in range(a + 1, len(unvisited)):
            u, v = unvisited[a], unvisited[b]
            w = min(d[u][v], d[v][u])
            if not (math.isinf(w) and w > 0):
                edges.append((a, b, w))
    try:
        (_, tree), _ = mst_prim(len(unvisited), edges)
    except ValueError:
        return INF


    if len(visited) == 1 and len(unvisited) >= 2:
        incident = sorted(min(d[0][u], d[u][0]) for u in unvisited)
        if any(math.isinf(x) and x > 0 for x in incident[:2]):
            return INF
        return cost + tree + incident[0] + incident[1]

    way_in = min(d[city][u] for u in unvisited)
    way_home = min(d[u][0] for u in unvisited)
    if (math.isinf(way_in) and way_in > 0) or (math.isinf(way_home) and way_home > 0):
        return INF
    return cost + tree + way_in + way_home


#& E2 Solver
def tsp_bb_1tree(dist_matrix: list[list[float]], initial_upper_bound: float | None = None,strategy: str = "best_first",) -> tuple[tuple[float, list[int]] | None, dict[str, Any]]:
    
    """Solve exact TSP from depot 0 using 1 tree B&B."""
    if strategy not in {"best_first", "dfs", "bfs"}:
        raise ValueError(f"Unsupported strategy: {strategy!r}")

    n = len(dist_matrix)
    metrics: dict[str, Any] = {
        "nodes_explored": 0,
        "nodes_pruned": 0,
        "peak_frontier": 0,
        "root_bound": INF,
    }
    if n == 0:
        metrics["root_bound"] = 0.0
        return None, metrics
    if any(len(row) != n for row in dist_matrix):
        raise ValueError("dist_matrix must be square")

    best_cost = INF if initial_upper_bound is None else float(initial_upper_bound)
    best_tour: list[int] | None = None

    if n == 1:
        metrics["root_bound"] = 0.0
        if best_cost <= 0.0:
            metrics["nodes_pruned"] = 1
            return None, metrics
        metrics["nodes_explored"] = 1
        return (0.0, [0, 0]), metrics

    root_bound = _bound(dist_matrix, 0, 0.0, {0})
    metrics["root_bound"] = root_bound
    if root_bound >= best_cost:
        metrics["nodes_pruned"] = 1
        return None, metrics

    node_id = 0
    root = (root_bound, node_id, 0, 0.0, {0}, [0])
    head: Any = [root] if strategy == "best_first" else deque([root])
    metrics["peak_frontier"] = 1

    while head:
        if strategy == "best_first":
            lb, _, city, cost, visited, path = heapq.heappop(head)
        elif strategy == "dfs":
            lb, _, city, cost, visited, path = head.pop()
        else:
            lb, _, city, cost, visited, path = head.popleft()

        if lb >= best_cost:
            metrics["nodes_pruned"] += 1
            continue
        metrics["nodes_explored"] += 1

        if len(visited) == n:
            ret = dist_matrix[city][0]
            if math.isinf(ret) and ret > 0:
                metrics["nodes_pruned"] += 1
                continue
            total = cost + ret
            if total < best_cost:
                best_cost, best_tour = total, path + [0]
            continue

        for nxt in range(n):
            if nxt in visited:
                continue
            edge = dist_matrix[city][nxt]
            if math.isinf(edge) and edge > 0:
                metrics["nodes_pruned"] += 1
                continue
            new_cost = cost + edge
            new_visited = visited | {nxt}
            child_bound = _bound(dist_matrix, nxt, new_cost, new_visited)
            if child_bound >= best_cost:
                metrics["nodes_pruned"] += 1
                continue
            node_id += 1
            child = (child_bound, node_id, nxt, new_cost, new_visited, path + [nxt])
            if strategy == "best_first":
                heapq.heappush(head, child)
            else:
                head.append(child)
            metrics["peak_frontier"] = max(metrics["peak_frontier"], len(head))

    if best_tour is None:
        return None, metrics
    return (best_cost, best_tour), metrics


#& Root Bound Comparison
def compare_root_bounds(dist_matrix: list[list[float]]) -> dict[str, Any]:

    """Compare E1 and E2 root bounds against the optimum."""
    result, rcm = tsp_bb_rcm(dist_matrix)
    _, tree = tsp_bb_1tree(dist_matrix)
    optimum = None if result is None else result[0]

    def gap(bound: float) -> float | None:
        return None if optimum is None or bound <= 0 or math.isinf(bound) else optimum / bound

    return {
        "optimum": optimum,
        "rcm_root_bound": rcm["root_bound"],
        "one_tree_root_bound": tree["root_bound"],
        "rcm_gap": gap(rcm["root_bound"]),
        "one_tree_gap": gap(tree["root_bound"]),
    }