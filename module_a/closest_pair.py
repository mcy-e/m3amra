
#? Closest pair of points implementations for tasks A1 and A2.

import math
from typing import Any

Point = tuple[float, float]
ClosestResult = tuple[Point, Point, float]

#& Helpers

def _delta(p1: Point, p2: Point) -> float:

    #* Computes 2D Euclidean distance between two points.

    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])


def _merge_by_y(left_y: list[Point], right_y: list[Point], metrics: dict[str, Any]) -> list[Point]:

    #* Merges two y-sorted halves in linear time while tracking y comparisons.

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


def _dc_solve(points_x: list[Point], metrics: dict[str, Any]) -> tuple[ClosestResult | None, list[Point]]:

    #* Recursively solves closest pair on x-sorted points and returns (best_pair, y_sorted_points).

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

    mid = n // 2
    mid_x = points_x[mid][0]

    left_best, left_y = _dc_solve(points_x[:mid], metrics)
    right_best, right_y = _dc_solve(points_x[mid:], metrics)

    if left_best is None:
        best_pair = right_best
    elif right_best is None:
        best_pair = left_best
    else:
        metrics["comparisons"] += 1
        best_pair = left_best if left_best[2] <= right_best[2] else right_best

    delta = best_pair[2] if best_pair is not None else math.inf

    merged_y = _merge_by_y(left_y, right_y, metrics)
    #* Only points within delta of the dividing line can form a closer cross-pair.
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

#& Public Algorithms

def closest_pair_dc(points: list[Point]) -> tuple[ClosestResult | None, dict[str, Any]]:

    """
    Find the closest pair of points using divide and conquer.

    Args:
        points: Sequence of 2D (x, y) coordinates.

    Returns:
        ((p1, p2, dist), metrics) or (None, metrics) if fewer than 2 points exist.
    """

    metrics: dict[str, Any] = {"comparisons": 0, "distance_evals": 0}

    if len(points) < 2:
        return None, metrics

    points_x = sorted(points, key=lambda p: (p[0], p[1]))
    best_pair, _ = _dc_solve(points_x, metrics)

    return best_pair, metrics


def closest_pair_bruteforce(points: list[Point]) -> tuple[ClosestResult | None, dict[str, Any]]:

    """
    Find the closest pair of points by checking all pairs exhaustively.

    Args:
        points: Sequence of 2D (x, y) coordinates.

    Returns:
        ((p1, p2, dist), metrics) or (None, metrics) if fewer than 2 points exist.
    """

    metrics: dict[str, Any] = {"comparisons": 0, "distance_evals": 0}
    n = len(points)
    if n < 2:
        return None, metrics

    best_pair: ClosestResult | None = None
    best_dist = math.inf

    for i in range(n):
        p1 = points[i]
        for j in range(i + 1, n):
            p2 = points[j]
            d = _delta(p1, p2)
            metrics["distance_evals"] += 1
            metrics["comparisons"] += 1
            if d < best_dist:
                best_dist = d
                best_pair = (p1, p2, best_dist)

    return best_pair, metrics