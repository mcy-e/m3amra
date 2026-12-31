
#? TSP Branch & Bound with row and column reduction lower bounds (E1).

from collections import deque
import heapq
import math
from typing import Any

INF = float("inf")


#& Submatrix Bound Filter
def _rcm_bound_filter(dist_matrix: list[list[float]], city: int,cost: float, visited: set[int],  n: int, best_cost: float,) -> float | None:
    """Return cost + row and column reduction bound, or None if infeasible or >= best_cost."""
    unvisited = [c for c in range(n) if c not in visited]
    if not unvisited:
        ret = dist_matrix[city][0]
        if math.isinf(ret) and ret > 0:
            return None
        total = cost + ret
        return None if total >= best_cost else total

    rows = [city] + unvisited
    cols = unvisited + [0]
    table = [[INF if r == c else dist_matrix[r][c] for c in cols] for r in rows]
    table[0][-1] = INF

    reduction = 0.0

    #* Row reduction.
    for r in range(len(table)):
        row = table[r]
        low = min(row)
        if math.isinf(low) and low > 0:
            return None
        reduction += low
        if low != 0.0:
            table[r] = [v - low if math.isfinite(v) else v for v in row]

    #* Column reduction.
    for c in range(len(cols)):
        low = min(table[r][c] for r in range(len(table)))
        if math.isinf(low) and low > 0:
            return None
        reduction += low

    lb = cost + reduction
    return None if lb >= best_cost else lb


#& E1 Solver
def tsp_bb_rcm(dist_matrix: list[list[float]],initial_upper_bound: float | None = None,strategy: str = "best_first",) -> tuple[tuple[float, list[int]] | None, dict[str, Any]]:
    """Solve exact TSP from depot 0 using row-bound B&B."""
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

    root_lb = _rcm_bound_filter(dist_matrix, 0, 0.0, {0}, n, best_cost)
    metrics["root_bound"] = INF if root_lb is None else root_lb
    if root_lb is None:
        metrics["nodes_pruned"] = 1
        return None, metrics

    node_id = 0
    head: Any = [] if strategy == "best_first" else deque()
    root = (root_lb, node_id, 0, 0.0, {0}, [0])
    node_id += 1

    if strategy == "best_first":
        heapq.heappush(head, root)
    else:
        head.append(root)
    metrics["peak_frontier"] = 1

    while head:
        if strategy == "best_first":
            lb, _, city, cost, visited, path = heapq.heappop(head)
        elif strategy == "dfs":
            lb, _, city, cost, visited, path = head.pop()
        else:
            lb, _, city, cost, visited, path = head.popleft()

        #* Prune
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
                best_cost = total
                best_tour = path + [0]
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
            child_lb = _rcm_bound_filter(dist_matrix, nxt, new_cost, new_visited, n, best_cost)
            
            if child_lb is None:
                metrics["nodes_pruned"] += 1
                continue

            node = (child_lb, node_id, nxt, new_cost, new_visited, path + [nxt])
            node_id += 1
            if strategy == "best_first":
                heapq.heappush(head, node)
            else:
                head.append(node)

            if len(head) > metrics["peak_frontier"]:
                metrics["peak_frontier"] = len(head)

    if best_tour is None:
        return None, metrics
    return (best_cost, best_tour), metrics