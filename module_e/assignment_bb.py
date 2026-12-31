
#? Assignment Problem Branch & Bound (E3).

from collections import deque
import heapq
import math
from typing import Any

INF = float("inf")


#& Row Reduction Bound
def _assignment_bound(cost_matrix: list[list[float]],next_worker: int,cost_so_far: float,used_cols: set[int],n: int,) -> float:
    """Return cost_so_far + row mins, or INF if any remaining row/col is infeasible."""
    remaining_workers = list(range(next_worker, n))
    remaining_cols = [c for c in range(n) if c not in used_cols]

    if not remaining_workers:
        return cost_so_far

    #* Every remaining job must still have at least one reachable worker.
    for c in remaining_cols:
        col_low = min(cost_matrix[r][c] for r in remaining_workers)
        if math.isinf(col_low) and col_low > 0:
            return INF

    #* Sum of minimum costs for remaining workers.
    reduction = 0.0
    for r in remaining_workers:
        low = min(cost_matrix[r][c] for c in remaining_cols)
        if math.isinf(low) and low > 0:
            return INF
        reduction += low

    return cost_so_far + reduction


#& E3 Solver
def assignment_bb(cost_matrix: list[list[float]],initial_upper_bound: float | None = None,strategy: str = "best_first",) -> tuple[tuple[float, list[tuple[int, int]]] | None, dict[str, Any]]:
    """Solve exact 1-to-1 assignment using Branch & Bound."""
    if strategy not in {"best_first", "dfs", "bfs"}:
        raise ValueError(f"Unsupported strategy: {strategy!r}")

    n = len(cost_matrix)
    metrics: dict[str, Any] = {
        "nodes_explored": 0,
        "nodes_pruned": 0,
        "peak_frontier": 0,
        "root_bound": INF,
    }

    if n == 0:
        metrics["root_bound"] = 0.0
        return (0.0, []), metrics
    if any(len(row) != n for row in cost_matrix):
        raise ValueError("cost_matrix must be square")

    best_cost = INF if initial_upper_bound is None else float(initial_upper_bound)
    best_assignments: list[tuple[int, int]] | None = None

    if n == 1:
        entry = cost_matrix[0][0]
        metrics["root_bound"] = INF if math.isinf(entry) and entry > 0 else float(entry)
        if (math.isinf(entry) and entry > 0) or entry >= best_cost:
            metrics["nodes_pruned"] = 1
            return None, metrics
        metrics["nodes_explored"] = 1
        return (float(entry), [(0, 0)]), metrics

    empty_used: set[int] = set()
    root_lb = _assignment_bound(cost_matrix, 0, 0.0, empty_used, n)
    metrics["root_bound"] = root_lb
    if math.isinf(root_lb) or root_lb >= best_cost:
        metrics["nodes_pruned"] = 1
        return None, metrics

    node_id = 0
    root = (root_lb, node_id, 0, 0.0, empty_used, ())
    node_id += 1
    head: Any = [root] if strategy == "best_first" else deque([root])
    metrics["peak_frontier"] = 1

    while head:
        if strategy == "best_first":
            lb, _, worker, cost_so_far, used_cols, assignments = heapq.heappop(head)
        elif strategy == "dfs":
            lb, _, worker, cost_so_far, used_cols, assignments = head.pop()
        else:
            lb, _, worker, cost_so_far, used_cols, assignments = head.popleft()

        #* Prune boing
        if lb >= best_cost:
            metrics["nodes_pruned"] += 1
            continue

        metrics["nodes_explored"] += 1

        if worker == n:
            if cost_so_far < best_cost:
                best_cost = cost_so_far
                best_assignments = list(assignments)
            continue

        for job in range(n):
            if job in used_cols:
                continue
            edge = cost_matrix[worker][job]
            if math.isinf(edge) and edge > 0:
                metrics["nodes_pruned"] += 1
                continue

            new_cost = cost_so_far + edge
            new_used = used_cols | {job}
            child_lb = _assignment_bound(cost_matrix, worker + 1, new_cost, new_used, n)
            if math.isinf(child_lb) or child_lb >= best_cost:
                metrics["nodes_pruned"] += 1
                continue

            child = (child_lb,node_id,worker + 1,new_cost,new_used,assignments + ((worker, job),))
            node_id += 1

            if strategy == "best_first":
                heapq.heappush(head, child)
            else:
                head.append(child)

            if len(head) > metrics["peak_frontier"]:
                metrics["peak_frontier"] = len(head)

    if best_assignments is None:
        return None, metrics
    return (best_cost, best_assignments), metrics