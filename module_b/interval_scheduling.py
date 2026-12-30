# B1: choose the maximum number of delivery slots that don't overlap.
from module_a.sorting import merge_sort


def interval_scheduling(intervals):
    # intervals is a list of (start, finish)
    numbered = []
    for i in range(len(intervals)):
        start, finish = intervals[i]
        if finish < start:
            raise ValueError("finish cannot be before start")
        numbered.append((finish, start, i))

    # sort by finish time (then start time if two finish together)
    ordered, sort_stats = merge_sort(numbered, key=lambda x: (x[0], x[1]))

    selected = []
    last_finish = float("-inf")
    comparisons = 0

    for finish, start, index in ordered:
        comparisons += 1
        if start >= last_finish:
            selected.append(index)
            last_finish = finish

    return selected, {"comparisons": comparisons, "intervals": len(intervals)}
