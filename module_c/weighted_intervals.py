
#? Weighted interval scheduling dp impl for task C4.

from typing import Any

from module_a.sorting import merge_sort

#& Helpers

def _validate_intervals(intervals: list[tuple[float, float, float]]) -> int:

    #* Check that every interval has valid bounds before sorting or DP.
    n_schedule = len(intervals)
    for idx, (start_t, end_t, _) in enumerate(intervals):
        if start_t > end_t:
            raise ValueError(f"interval {idx} has start ({start_t}) > end ({end_t})")
    return n_schedule

#& Public Algorithms

def weighted_interval_scheduling(intervals: list[tuple[float, float, float]],) -> tuple[tuple[float, list[int]], dict[str, Any]]:

    """
    Solve weighted interval scheduling with end-time sorting, binary search, and 1D DP.

    Args:
        intervals: List of (start, end, weight) schedules.

    Returns:
        ((best_weight, chosen_indices), metrics) with sort, binary-search, and DP counts.
    """

    n_schedule = _validate_intervals(intervals)
    metrics: dict[str, Any] = {
        "algorithm": "weighted_interval_scheduling",
        "n_intervals": n_schedule,
        "sort_metrics": {"comparisons": 0, "moves": 0, "cutoff_calls": 0},
        "binary_search_steps": 0,
        "dp_transitions": 0,
    }
    
    if n_schedule == 0:
        return (0.0, []), metrics

    #* Keep original indices so reconstructed picks match the caller's input order.
    indexed_schedules = [
        (orig_idx, item[0], item[1], item[2])
        for orig_idx, item in enumerate(intervals)
    ]
    ordered, sort_metrics = merge_sort(indexed_schedules, key=lambda item: item[2])
    metrics["sort_metrics"] = sort_metrics

    start_times = [item[1] for item in ordered]
    end_times = [item[2] for item in ordered]
    weights = [item[3] for item in ordered]

    #* Implementing binary search to get the none overlapping time schedules indexes
    prev_idx = [-1] * n_schedule
    for idx in range(n_schedule):
        low, high = 0, idx
        best_pos = -1
        while low < high:
            metrics["binary_search_steps"] += 1
            mid = (low + high) // 2
            if end_times[mid] <= start_times[idx]:
                best_pos = mid
                low = mid + 1
            else:
                high = mid
        prev_idx[idx] = best_pos

    #* Setting up the dp tabulation
    dp = [0.0] * n_schedule
    take_choice = [False] * n_schedule

    for idx in range(n_schedule):
        metrics["dp_transitions"] += 1

        skip_val = dp[idx - 1] if idx > 0 else 0.0
        prev_val = dp[prev_idx[idx]] if prev_idx[idx] != -1 else 0.0
        take_val = weights[idx] + prev_val

        #* Prefer taking only when strictly better so ties keeps the earliest.
        if take_val > skip_val:
            dp[idx] = take_val
            take_choice[idx] = True
        else:
            dp[idx] = skip_val
            take_choice[idx] = False

    chosen: list[int] = []
    cur = n_schedule - 1
    while cur >= 0:
        if take_choice[cur]:
            chosen.append(ordered[cur][0])
            cur = prev_idx[cur]
        else:
            cur -= 1
    chosen.reverse()

    return (float(dp[-1]), chosen), metrics