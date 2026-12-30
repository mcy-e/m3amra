
#? 0/1 knapsack dp impl for task C1.

from typing import Any

#& Helpers

def _validate_inputs(weights: list[int], values: list[int], capacity: int) -> int:

    #* Check that package lists match in length and capacity is not negative.

    n = len(weights)
    if n != len(values):
        raise ValueError("weights and values must have the same length")
    if capacity < 0:
        raise ValueError("capacity must be non-negative")
    if any(weight < 0 for weight in weights):
        raise ValueError("weights must be non-negative")
    return n

#& Public Algorithms

def knapsack_bottom_up(weights: list[int],values: list[int],capacity: int,) -> tuple[tuple[int, list[int]], dict[str, Any]]:

    """
    Solve 0/1 knapsack with a bottom-up DP table and reconstruct chosen package indices.

    Args:
        weights: Package weights.
        values: Package values.
        capacity: Maximum total weight allowed.

    Returns:
        ((best_value, chosen_indices), metrics) with state counts and leftover capacity.
    """

    n = _validate_inputs(weights, values, capacity)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        w_pkg = weights[i - 1]
        v_pkg = values[i - 1]
        for w_total in range(capacity + 1):
            best = dp[i - 1][w_total]
            #* Only check taking this package if it fits in w_total.
            if w_pkg <= w_total:
                take_val = v_pkg + dp[i - 1][w_total - w_pkg]
                if take_val > best:
                    best = take_val
            dp[i][w_total] = best

    chosen: list[int] = []
    w_total = capacity
    for i in range(n, 0, -1):
        w_pkg = weights[i - 1]
        v_pkg = values[i - 1]
        #* Walk backward and see if taking this package was the thing that we did above and got us from there.
        if w_pkg <= w_total and dp[i][w_total] == v_pkg + dp[i - 1][w_total - w_pkg]:
            chosen.append(i - 1)
            w_total -= w_pkg
    chosen.reverse()

    metrics: dict[str, Any] = {
        "algorithm": "knapsack_bottom_up",
        "n": n,
        "capacity": capacity,
        "states_computed": n * (capacity + 1),
        "remaining_capacity": w_total,
    }
    return (dp[n][capacity], chosen), metrics


def knapsack_top_down(weights: list[int],values: list[int],capacity: int,) -> tuple[tuple[int, list[int]], dict[str, Any]]:

    """
    Solve 0/1 knapsack with top-down memoized recursion and reconstruct chosen indices.

    Args:
        weights: Package weights.
        values: Package values.
        capacity: Maximum total weight allowed.

    Returns:
        ((best_value, chosen_indices), metrics) with memo size and leftover capacity.
    """

    n = _validate_inputs(weights, values, capacity)
    memo: dict[tuple[int, int], int] = {}
    take_choice: dict[tuple[int, int], bool] = {}

    def _solve(idx: int, rem_w_total: int) -> int:

        if idx == n:
            return 0
        
        state = (idx, rem_w_total)
        
        if state in memo:
            return memo[state]

        #* Skip taking this package
        best = _solve(idx + 1, rem_w_total)
        picked = False

        w_pkg = weights[idx]
        if w_pkg <= rem_w_total:
            #* Take this package
            take_val = values[idx] + _solve(idx + 1, rem_w_total - w_pkg)
            if take_val > best:
                best = take_val
                picked = True

        memo[state] = best
        take_choice[state] = picked
        return best

    opt_value = _solve(0, capacity)

    chosen: list[int] = []
    idx, rem_w_total = 0, capacity
    while idx < n:
        if take_choice.get((idx, rem_w_total), False):
            chosen.append(idx)
            rem_w_total -= weights[idx]
        idx += 1

    metrics: dict[str, Any] = {
        "algorithm": "knapsack_top_down",
        "n": n,
        "capacity": capacity,
        "memo_entries": len(memo),
        "remaining_capacity": rem_w_total,
    }
    return (opt_value, chosen), metrics


def knapsack_1d(weights: list[int],values: list[int],capacity: int,) -> tuple[int, dict[str, Any]]:

    """
    Solve 0/1 knapsack with a 1D DP array.

    Args:
        weights: Package weights.
        values: Package values.
        capacity: Maximum total weight allowed.

    Returns:
        (best_value, metrics) with table width and update count.
    """

    n = _validate_inputs(weights, values, capacity)
    dp = [0] * (capacity + 1)
    updates = 0

    for i in range(n):
        w_pkg = weights[i]
        v_pkg = values[i]
        #* Loop backward on w_total so we avoid reusing same package twice.
        for w_total in range(capacity, w_pkg - 1, -1):
            candidate = v_pkg + dp[w_total - w_pkg]
            if candidate > dp[w_total]:
                dp[w_total] = candidate
                updates += 1

    metrics: dict[str, Any] = {
        "algorithm": "knapsack_1d",
        "n": n,
        "capacity": capacity,
        "table_width": capacity + 1,
        "updates": updates,
    }
    return dp[capacity], metrics