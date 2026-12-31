
#? 0/1 Knapsack Branch & Bound (E4) using B3 as the bound.

import heapq
from typing import Any

from module_a.sorting import merge_sort
from module_b.fractional_knapsack import fractional_knapsack


#& Upper Bound Helper
def _upper_bound(rem_weights: list[int], rem_values: list[int], capacity_left: int,value_so_far: int,) -> float:
    """Return value_so_far + the fractional greedy knapsack of remaining items."""
    if not rem_weights or capacity_left <= 0:
        return float(value_so_far)
    (frac_value, _), _ = fractional_knapsack(rem_weights, rem_values, capacity_left)  
    return value_so_far + frac_value


#& E4 Solver
def knapsack_bb(weights: list[int], values: list[int], capacity: int,) -> tuple[tuple[int, list[int]], dict[str, Any]]:
    """Solve exact 0/1 knapsack with best-first B&B."""
    if len(weights) != len(values) or capacity < 0:
        raise ValueError("invalid input")
    for w, v in zip(weights, values):
        if w < 0 or v < 0:
            raise ValueError("weights and values must be >= 0")

    metrics: dict[str, Any] = {
        "nodes_explored": 0,
        "nodes_pruned": 0,
        "peak_frontier": 0,
        "root_bound": 0.0,
    }

    #* Handle zero-weight items before calling B3.
    free_value = 0
    free_indices: list[int] = []
    items: list[tuple[int, int, int]] = []

    for idx, (w, v) in enumerate(zip(weights, values)):
        if w == 0:
            if v > 0:
                free_value += v
                free_indices.append(idx)
        else:
            items.append((idx, w, v))

    #* Sort positive-weight items by descending value/weight ratio using module_a.
    items, _ = merge_sort(items, key=lambda item: -(item[2] / item[1])) 
    m = len(items)

    pos_weights = [item[1] for item in items]
    pos_values = [item[2] for item in items]

    if m == 0 or capacity == 0:
        metrics["root_bound"] = float(free_value)
        return (free_value, sorted(free_indices)), metrics

    root_ub = _upper_bound(pos_weights, pos_values, capacity, free_value)
    metrics["root_bound"] = root_ub

    best_value = free_value
    best_chosen = list(free_indices)

    if root_ub <= best_value:
        metrics["nodes_pruned"] = 1
        return (best_value, sorted(best_chosen)), metrics

    node_id = 0
    heap: list[tuple[float, int, int, int, int, tuple[int, ...]]] = [
        (-root_ub, node_id, 0, capacity, free_value, ())
    ]
    node_id += 1
    metrics["peak_frontier"] = 1

    while heap:
        neg_ub, _, idx, cap_left, val_so_far, chosen = heapq.heappop(heap)
        ub = -neg_ub

        #* Prune
        if ub <= best_value:
            metrics["nodes_pruned"] += 1
            continue

        metrics["nodes_explored"] += 1

        if idx == m:
            if val_so_far > best_value:
                best_value = val_so_far
                best_chosen = free_indices + [items[i][0] for i in chosen]
            continue

        _, w, v = items[idx]
        nxt = idx + 1
        rem_w = pos_weights[nxt:]
        rem_v = pos_values[nxt:]

        #* Branch 1 we take da item (only if it fits).
        if w <= cap_left:
            take_val = val_so_far + v
            take_cap = cap_left - w
            take_chosen = chosen + (idx,)
            if take_val > best_value:
                best_value = take_val
                best_chosen = free_indices + [items[i][0] for i in take_chosen]
            take_ub = _upper_bound(rem_w, rem_v, take_cap, take_val)
            if take_ub > best_value:
                heapq.heappush(heap, (-take_ub, node_id, nxt, take_cap, take_val, take_chosen))
                node_id += 1
            else:
                metrics["nodes_pruned"] += 1
        else:
            metrics["nodes_pruned"] += 1

        #* Branch 2 we skip da item.
        skip_ub = _upper_bound(rem_w, rem_v, cap_left, val_so_far)
        if skip_ub > best_value:
            heapq.heappush(heap, (-skip_ub, node_id, nxt, cap_left, val_so_far, chosen))
            node_id += 1
        else:
            metrics["nodes_pruned"] += 1

        if len(heap) > metrics["peak_frontier"]:
            metrics["peak_frontier"] = len(heap)

    return (best_value, sorted(best_chosen)), metrics