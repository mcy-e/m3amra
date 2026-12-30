
#? Edit distance dp impl for task C3.

from typing import Any

#& Helpers

def _validate_threshold(threshold: int) -> None:

    if threshold < 0:
        raise ValueError("threshold must be non-negative")

#& Public Algorithms

def edit_distance(source: str, target: str) -> tuple[tuple[int, list[tuple[str, str]]], dict[str, Any]]:

    """
    Compute Levenshtein distance and alignment between two strings.

    Returns:
        ((distance, alignment), metrics); "" in an alignment pair marks a gap.
    """

    rows, cols = len(source), len(target)
    memo: dict[tuple[int, int], int] = {}

    def _solve(i: int, j: int) -> int:

        #* Cost of turning the first i letters of source into the first j of target.
        #* Base case: one side is empty, so insert or delete everything left.
        if i == 0:
            return j
        if j == 0:
            return i

        if (i, j) in memo:
            return memo[(i, j)]

        sub_cost = 0 if source[i - 1] == target[j - 1] else 1
        replace_val = _solve(i - 1, j - 1) + sub_cost
        delete_val = _solve(i - 1, j) + 1
        insert_val = _solve(i, j - 1) + 1

        memo[(i, j)] = min(replace_val, delete_val, insert_val)
        return memo[(i, j)]

    distance = _solve(rows, cols)

    #* Walk backward and check which of the three choices gave each value.
    alignment: list[tuple[str, str]] = []
    i, j = rows, cols
    while i > 0 or j > 0:
        if i > 0 and j > 0 and _solve(i, j) == _solve(i - 1, j - 1) + (source[i - 1] != target[j - 1]):
            alignment.append((source[i - 1], target[j - 1]))
            i, j = i - 1, j - 1
        elif i > 0 and _solve(i, j) == _solve(i - 1, j) + 1:
            alignment.append((source[i - 1], ""))
            i -= 1
        else:
            alignment.append(("", target[j - 1]))
            j -= 1
    alignment.reverse()

    metrics: dict[str, Any] = {"algorithm": "edit_distance", "source_length": rows, "target_length": cols, "states_computed": len(memo)}
    return (distance, alignment), metrics

def find_duplicate_addresses(addresses: list[str], threshold: int) -> tuple[list[tuple[int, int, int]], dict[str, Any]]:

    """
    Flag address pairs within an edit-distance threshold.

    Returns:
        (list of (first_index, second_index, distance), metrics).
    """

    _validate_threshold(threshold)
    matches: list[tuple[int, int, int]] = []
    metrics: dict[str, Any] = {"algorithm": "find_duplicate_addresses", "n_addresses": len(addresses), "pairs_compared": 0, "pairs_pruned": 0, "states_computed": 0}

    for first in range(len(addresses)):
        for second in range(first + 1, len(addresses)):
            #* Length gap is a lower bound on distance, so skip hopeless pairs.
            if abs(len(addresses[first]) - len(addresses[second])) > threshold:
                metrics["pairs_pruned"] += 1
                continue
            (distance, _), pair_metrics = edit_distance(addresses[first], addresses[second])
            metrics["pairs_compared"] += 1
            metrics["states_computed"] += pair_metrics["states_computed"]
            if distance <= threshold:
                matches.append((first, second, distance))

    return matches, metrics