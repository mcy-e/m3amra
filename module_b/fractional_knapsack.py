# B3: fractional knapsack (we can take a part of a parcel).
from module_a.sorting import merge_sort


def fractional_knapsack(weights, values, capacity):
    if len(weights) != len(values) or capacity < 0:
        raise ValueError("invalid input")
    for i in range(len(weights)):
        if weights[i] <= 0 or values[i] < 0:
            raise ValueError("weights must be > 0 and values >= 0")

    # best value per kg first (the minus sign makes the order descending)
    order, sort_stats = merge_sort(list(range(len(weights))), key=lambda i: -values[i] / weights[i])

    remaining = capacity
    total = 0.0
    picked = []  # (item index, fraction taken)

    for i in order:
        if remaining <= 0:
            break
        if weights[i] <= remaining:
            fraction = 1.0
            remaining -= weights[i]
        else:
            fraction = remaining / weights[i]
            remaining = 0
        picked.append((i, fraction))
        total += values[i] * fraction

    stats = {"items_considered": len(picked), "capacity_used": capacity - remaining}
    return (total, picked), stats
