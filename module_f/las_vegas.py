
#? Las Vegas randomized algorithms for task F1 (quicksort and closest pair).

#& Imports
import math
import random
from typing import Any, Callable

Point = tuple[float, float]
ClosestResult = tuple[Point, Point, float]


#& Helpers
def _delta(p1: Point, p2: Point) -> float:

    #* Euclidean distance between two 2D points.
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])


def _merge_by_y(left_y: list[Point], right_y: list[Point], metrics: dict[str, Any]) -> list[Point]:

    #* Merge two y sorted halves in linear time.
    merged: list[Point] = []
    i = 0
    j = 0
    n_left = len(left_y)
    n_right = len(right_y)

    while i < n_left and j < n_right:
        metrics["comparisons"] += 1
        if left_y[i][1] <= right_y[j][1]:
            merged.append(left_y[i])
            i += 1
        else:
            merged.append(right_y[j])
            j += 1

    if i < n_left:
        merged.extend(left_y[i:])
    if j < n_right:
        merged.extend(right_y[j:])

    return merged


def _find_exact_duplicate(points: list[Point], metrics: dict[str, Any]) -> ClosestResult | None:

    #* Go kaboom on exact duplicate.
    seen: dict[Point, Point] = {}
    for p in points:
        metrics["comparisons"] += 1
        if p in seen:
            metrics["distance_evals"] += 1
            return (seen[p], p, 0.0)
        seen[p] = p
    return None


def _rand_dc_solve(points_x: list[Point], rng: random.Random, metrics: dict[str, Any]) -> tuple[ClosestResult | None, list[Point]]:

    #* Divide and conquer the jews with a random split.
    n = len(points_x)

    if n < 2:
        return None, list(points_x)

    if n <= 3:
        best_pair: ClosestResult | None = None
        best_dist = math.inf
        for i in range(n):
            for j in range(i + 1, n):
                d = _delta(points_x[i], points_x[j])
                metrics["distance_evals"] += 1
                metrics["comparisons"] += 1
                if d < best_dist:
                    best_dist = d
                    best_pair = (points_x[i], points_x[j], best_dist)
        return best_pair, sorted(points_x, key=lambda p: p[1])

    split_idx = rng.randint(1, n - 1)
    mid_x = points_x[split_idx][0]

    left_best, left_y = _rand_dc_solve(points_x[:split_idx], rng, metrics)
    right_best, right_y = _rand_dc_solve(points_x[split_idx:], rng, metrics)

    if left_best is None:
        best_pair = right_best
    elif right_best is None:
        best_pair = left_best
    else:
        metrics["comparisons"] += 1
        best_pair = left_best if left_best[2] <= right_best[2] else right_best

    delta = best_pair[2] if best_pair is not None else math.inf

    merged_y = _merge_by_y(left_y, right_y, metrics)
    strip = [p for p in merged_y if abs(p[0] - mid_x) < delta]

    strip_len = len(strip)
    for i in range(strip_len):
        pi = strip[i]
        for j in range(i + 1, strip_len):
            pj = strip[j]
            metrics["comparisons"] += 1
            if pj[1] - pi[1] >= delta:
                break
            d = _delta(pi, pj)
            metrics["distance_evals"] += 1
            metrics["comparisons"] += 1
            if d < delta:
                delta = d
                best_pair = (pi, pj, delta)

    return best_pair, merged_y


def _partition_3way_rand(arr: list[Any], keys: list[Any], low: int, high: int, rng: random.Random, metrics: dict[str, Any]) -> tuple[int, int]:

    #* 3 way handshake ahh partitioning around a random pivot.
    pivot_idx = rng.randint(low, high)
    pivot = keys[pivot_idx]

    lt = low
    i = low
    gt = high

    while i <= gt:
        metrics["comparisons"] += 1
        ki = keys[i]
        if ki < pivot:
            arr[lt], arr[i] = arr[i], arr[lt]
            keys[lt], keys[i] = keys[i], keys[lt]
            metrics["moves"] += 2
            lt += 1
            i += 1
        elif ki > pivot:
            arr[i], arr[gt] = arr[gt], arr[i]
            keys[i], keys[gt] = keys[gt], keys[i]
            metrics["moves"] += 2
            gt -= 1
        else:
            i += 1

    return lt, gt


def _quicksort_3way_rand(arr: list[Any], keys: list[Any], low: int, high: int, rng: random.Random, metrics: dict[str, Any]) -> None:

    if low >= high:
        return
    lt, gt = _partition_3way_rand(arr, keys, low, high, rng, metrics)
    _quicksort_3way_rand(arr, keys, low, lt - 1, rng, metrics)
    _quicksort_3way_rand(arr, keys, gt + 1, high, rng, metrics)


#& Public Algorithms
def randomized_quicksort(items: list[Any], seed: int, key: Callable[[Any], Any] | None = None) -> tuple[list[Any], dict[str, Any]]:

    """
        Sort items with randomized 3-way quicksort (Las Vegas).
    """

    metrics: dict[str, Any] = {"comparisons": 0, "moves": 0}

    arr = list(items)
    n = len(arr)
    if n < 2:
        return arr, metrics

    key_fn = key if key is not None else (lambda x: x)
    keys = [key_fn(item) for item in arr]
    rng = random.Random(seed)

    _quicksort_3way_rand(arr, keys, 0, n - 1, rng, metrics)
    return arr, metrics


def randomized_closest_pair(points: list[tuple[float, float]], seed: int) -> tuple[tuple[tuple[float, float], tuple[float, float], float] | None, dict[str, Any]]:

    """
        Find closest pair of points with a randomized Las Vegas D&C algorithm.
    """

    metrics: dict[str, Any] = {"comparisons": 0, "distance_evals": 0}

    pts = list(points)
    if len(pts) < 2:
        return None, metrics

    dup = _find_exact_duplicate(pts, metrics)
    if dup is not None:
        return dup, metrics

    rng = random.Random(seed)
    points_x = sorted(pts, key=lambda p: (p[0], p[1]))
    best_pair, _ = _rand_dc_solve(points_x, rng, metrics)
    return best_pair, metrics

#* al 3thab a sa7bi al 3thab chadid
#* weeee 200 lines bro i need help