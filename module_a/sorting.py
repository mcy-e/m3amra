
#? Sorting algorithms for task A3.

from typing import Any, Callable

#& Helpers

def _key_fn(key: Callable[[Any], Any] | None) -> Callable[[Any], Any]:

    #* Return identity extractor when no custom key is provided.

    return key if key is not None else (lambda x: x)


def _new_metrics() -> dict[str, Any]:

    #* Initialize shared benchmark counters across all A3 functions.

    return {"comparisons": 0, "moves": 0, "cutoff_calls": 0}


def _extract_keys(items: list[Any], kf: Callable[[Any], Any]) -> list[Any]:

    #* Compute sort keys once so comparisons operate on projected values.

    return [kf(x) for x in items]

#& Sorting Functions

def insertion_sort(items: list[Any],key: Callable[[Any], Any] | None = None,) -> tuple[list[Any], dict[str, Any]]:

    """
    Sort items in ascending order using insertion sort.

    Args:
        items: Input sequence to sort (not mutated).
        key: Optional projection function used for ordering.

    Returns:
        (sorted_items, metrics) where metrics tracks comparisons, moves, and cutoff_calls.
    """
    metrics = _new_metrics()
    arr = list(items)
    kf = _key_fn(key)
    keys = _extract_keys(arr, kf)

    for i in range(1, len(arr)):
        cur_item = arr[i]
        cur_key = keys[i]
        j = i - 1
        while j >= 0:
            metrics["comparisons"] += 1
            if keys[j] <= cur_key:
                break
            arr[j + 1] = arr[j]
            keys[j + 1] = keys[j]
            metrics["moves"] += 1
            j -= 1
        arr[j + 1] = cur_item
        keys[j + 1] = cur_key
        metrics["moves"] += 1

    return arr, metrics


def merge_sort(items: list[Any],threshold: int = 0,key: Callable[[Any], Any] | None = None,) -> tuple[list[Any], dict[str, Any]]:
    """
    Sort items using merge sort with an insertion-sort cutoff for small slices.

    Args:
        items: Input sequence to sort (not mutated).
        threshold: Switch to insertion sort when len(sub) <= threshold (if > 1).
        key: Optional projection function used for ordering.

    Returns:
        (sorted_items, metrics) with cumulative counters including cutoff runs.
    """
    metrics = _new_metrics()
    if len(items) <= 1:
        return list(items), metrics

    kf = _key_fn(key)
    use_cutoff = threshold > 1

    def _merge(
        left: list[Any],
        left_keys: list[Any],
        right: list[Any],
        right_keys: list[Any],
    ) -> tuple[list[Any], list[Any]]:
        #* Zip two already-sorted halves using precomputed keys while keeping stability.
        out: list[Any] = []
        out_keys: list[Any] = []
        i = j = 0
        n_left = len(left)
        n_right = len(right)
        while i < n_left and j < n_right:
            metrics["comparisons"] += 1
            if left_keys[i] <= right_keys[j]:
                out.append(left[i])
                out_keys.append(left_keys[i])
                i += 1
            else:
                out.append(right[j])
                out_keys.append(right_keys[j])
                j += 1
            metrics["moves"] += 1
        if i < n_left:
            out.extend(left[i:])
            out_keys.extend(left_keys[i:])
            metrics["moves"] += n_left - i
        if j < n_right:
            out.extend(right[j:])
            out_keys.extend(right_keys[j:])
            metrics["moves"] += n_right - j
        return out, out_keys

    def _rec(sub: list[Any], sub_keys: list[Any]) -> tuple[list[Any], list[Any]]:
        if len(sub) <= 1:
            return list(sub), list(sub_keys)
        if use_cutoff and len(sub) <= threshold:
            #* Stop recursing on small slices and finish with insertion sort.
            metrics["cutoff_calls"] += 1
            sorted_sub, sub_m = insertion_sort(sub, key=key)
            metrics["comparisons"] += sub_m["comparisons"]
            metrics["moves"] += sub_m["moves"]
            return sorted_sub, _extract_keys(sorted_sub, kf)

        mid = len(sub) // 2
        left_arr, left_keys = _rec(sub[:mid], sub_keys[:mid])
        right_arr, right_keys = _rec(sub[mid:], sub_keys[mid:])
        return _merge(left_arr, left_keys, right_arr, right_keys)

    arr = list(items)
    keys = _extract_keys(arr, kf)
    result, _ = _rec(arr, keys)
    return result, metrics


def quick_sort(items: list[Any],threshold: int = 0,key: Callable[[Any], Any] | None = None,) -> tuple[list[Any], dict[str, Any]]:
    """
    Sort items using 3-way quicksort (middle-element pivot) with an insertion cutoff.

    Args:
        items: Input sequence to sort (not mutated).
        threshold: Switch to insertion sort on ranges of size <= threshold (if > 1).
        key: Optional projection function used for ordering.

    Returns:
        (sorted_items, metrics) with cumulative counters including cutoff ranges.
    """
    metrics = _new_metrics()
    n = len(items)
    if n <= 1:
        return list(items), metrics

    kf = _key_fn(key)
    use_cutoff = threshold > 1
    arr = list(items)
    keys = _extract_keys(arr, kf)

    def _insertion_range(low: int, high: int) -> None:
        #* In-place insertion sort on arr[low:high+1] so we avoid extra slice copies.
        metrics["cutoff_calls"] += 1
        for i in range(low + 1, high + 1):
            cur_item = arr[i]
            cur_key = keys[i]
            j = i - 1
            while j >= low:
                metrics["comparisons"] += 1
                if keys[j] <= cur_key:
                    break
                arr[j + 1] = arr[j]
                keys[j + 1] = keys[j]
                metrics["moves"] += 1
                j -= 1
            arr[j + 1] = cur_item
            keys[j + 1] = cur_key
            metrics["moves"] += 1

    def _partition_3way(low: int, high: int) -> tuple[int, int]:
        #* Partition arr[low:high+1] into < pivot, == pivot, and > pivot regions.
        mid = low + (high - low) // 2
        pivot = keys[mid]
        lt = low
        gt = high
        i = low

        while i <= gt:
            metrics["comparisons"] += 1
            if keys[i] < pivot:
                if i != lt:
                    arr[i], arr[lt] = arr[lt], arr[i]
                    keys[i], keys[lt] = keys[lt], keys[i]
                    metrics["moves"] += 2
                lt += 1
                i += 1
            else:
                metrics["comparisons"] += 1
                if keys[i] > pivot:
                    if i != gt:
                        arr[i], arr[gt] = arr[gt], arr[i]
                        keys[i], keys[gt] = keys[gt], keys[i]
                        metrics["moves"] += 2
                    gt -= 1
                else:
                    i += 1

        return lt, gt

    def _rec(low: int, high: int) -> None:
        if low >= high:
            return
        if use_cutoff and (high - low + 1) <= threshold:
            _insertion_range(low, high)
            return
        lt, gt = _partition_3way(low, high)
        _rec(low, lt - 1)
        _rec(gt + 1, high)

    _rec(0, n - 1)
    return arr, metrics