
#? Count inversions via merge-sort counting for task A4.

from typing import Any, Callable

#& Helpers

def _key_fn(key: Callable[[Any], Any] | None) -> Callable[[Any], Any]:

    #* Return identity extractor when no custom key is provided.
    return key if key is not None else (lambda x: x)

#& Inversion Counting

def count_inversions(items: list[Any],key: Callable[[Any], Any] | None = None,record_pairs: bool = False,) -> tuple[int, dict[str, Any]]:
    """
    Count inversions (i < j with key(items[i]) > key(items[j])) using merge sort.

    Args:
        items: Input sequence to analyze (not mutated).
        key: Optional projection function used for ordering.
        record_pairs: If True, attach original-index pairs in metrics (O(n^2) worst case).

    Returns:
        (inversion_count, metrics) with comparisons, merges, and optional pairs.
    """
    metrics: dict[str, Any] = {"comparisons": 0, "merges": 0}
    pairs: list[tuple[int, int]] = [] if record_pairs else []
    n = len(items)
    if n <= 1:
        if record_pairs:
            metrics["pairs"] = pairs
        return 0, metrics

    kf = _key_fn(key)

    #* Pair each item with its original index so cross-merge counts stay tied to input positions.
    tagged = [(item, kf(item), idx) for idx, item in enumerate(items)]

    def _sort_and_count(arr: list[tuple[Any, Any, int]]) -> tuple[list[tuple[Any, Any, int]], int]:
        m = len(arr)
        if m <= 1:
            return arr, 0

        mid = m // 2
        left, inv_l = _sort_and_count(arr[:mid])
        right, inv_r = _sort_and_count(arr[mid:])

        merged: list[tuple[Any, Any, int]] = []
        i = j = 0
        cross = 0
        n_l, n_r = len(left), len(right)

        while i < n_l and j < n_r:
            metrics["comparisons"] += 1
            if left[i][1] > right[j][1]:
                #* Every remaining elem in left > right.
                rem = n_l - i
                cross += rem
                if record_pairs:
                    for k in range(i, n_l):
                        pairs.append((left[k][2], right[j][2]))
                merged.append(right[j])
                j += 1
            else:
                merged.append(left[i])
                i += 1

        if i < n_l:
            merged.extend(left[i:])
        if j < n_r:
            merged.extend(right[j:])

        metrics["merges"] += 1
        return merged, inv_l + inv_r + cross

    _, total = _sort_and_count(tagged)
    if record_pairs:
        metrics["pairs"] = pairs
    return total, metrics