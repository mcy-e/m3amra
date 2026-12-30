# B4: show that greedy is not always optimal.
# The two small DP functions give the optimal value. They can be replaced
# by the Module C functions when they are ready.
import random
from module_a.sorting import merge_sort
from module_b.interval_scheduling import interval_scheduling


def greedy_knapsack(weights, values, capacity):
    order, sort_stats = merge_sort(list(range(len(weights))), key=lambda i: -values[i] / weights[i])
    picked = []
    total = 0
    for i in order:
        if weights[i] <= capacity:
            capacity -= weights[i]
            total += values[i]
            picked.append(i)
    return total, picked


def best_knapsack(weights, values, capacity):
    table = [0] * (capacity + 1)
    for i in range(len(weights)):
        for c in range(capacity, weights[i] - 1, -1):
            table[c] = max(table[c], table[c - weights[i]] + values[i])
    return table[capacity]


def best_weighted_intervals(intervals):
    # intervals is a list of (start, finish, value)
    items, sort_stats = merge_sort(intervals, key=lambda x: (x[1], x[0]))
    best = [0] * (len(items) + 1)
    for i in range(len(items)):
        start, finish, value = items[i]
        j = i  # number of earlier intervals that end before this one starts
        while j > 0 and items[j - 1][1] > start:
            j -= 1
        best[i + 1] = max(best[i], best[j] + value)
    return best[len(items)]


def greedy_weighted_intervals(intervals):
    times = []
    for start, finish, value in intervals:
        times.append((start, finish))
    selected, stats = interval_scheduling(times)
    total = 0
    for i in selected:
        total += intervals[i][2]
    return total, selected


def knapsack_greedy_counterexample():
    weights = [5, 3, 3]
    values = [9, 5, 5]
    capacity = 6
    value, picked = greedy_knapsack(weights, values, capacity)
    return {"weights": weights, "values": values, "capacity": capacity,
            "greedy": {"indices": picked, "value": value},
            "optimal": {"indices": [1, 2], "value": best_knapsack(weights, values, capacity)}}


def weighted_interval_greedy_counterexample():
    intervals = [(0, 3, 5), (3, 6, 5), (0, 6, 11)]
    value, picked = greedy_weighted_intervals(intervals)
    return {"intervals": intervals,
            "greedy_by_earliest_finish": {"indices": picked, "value": value},
            "optimal": {"indices": [2], "value": best_weighted_intervals(intervals)}}


def summary(seed, ratios):
    return {"seed": seed, "instances": len(ratios), "mean_ratio": sum(ratios) / len(ratios),
            "minimum_ratio": min(ratios), "ratios": ratios}


def measure_greedy_gaps(num_instances, seed):
    # 0/1 knapsack: greedy value / optimal value
    if num_instances < 1:
        raise ValueError("num_instances must be positive")
    rng = random.Random(seed)
    ratios = []
    for k in range(num_instances):
        n = rng.randint(4, 10)
        weights = []
        values = []
        for i in range(n):
            weights.append(rng.randint(1, 12))
            values.append(rng.randint(1, 30))
        capacity = rng.randint(5, 25)
        greedy, picked = greedy_knapsack(weights, values, capacity)
        best = best_knapsack(weights, values, capacity)
        if best == 0:
            ratios.append(1.0)
        else:
            ratios.append(greedy / best)
    return summary(seed, ratios)


def measure_interval_gaps(num_instances, seed):
    # weighted interval scheduling: greedy value / optimal value
    if num_instances < 1:
        raise ValueError("num_instances must be positive")
    rng = random.Random(seed)
    ratios = []
    for k in range(num_instances):
        intervals = []
        for i in range(rng.randint(4, 12)):
            start = rng.randint(0, 20)
            intervals.append((start, start + rng.randint(1, 8), rng.randint(1, 30)))
        greedy, picked = greedy_weighted_intervals(intervals)
        ratios.append(greedy / best_weighted_intervals(intervals))
    return summary(seed, ratios)
