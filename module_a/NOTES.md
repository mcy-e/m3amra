# Module A Notes

## Tasks done or skipped
- **Done:**
  - **A2** (`closest_pair_bruteforce` in `module_a/closest_pair.py`)
  - **A1** (`closest_pair_dc` in `module_a/closest_pair.py`)
  - **A3** (`insertion_sort`, `merge_sort`, `quick_sort` in `module_a/sorting.py`)
  - **A4** (`count_inversions` in `module_a/inversions.py`)
- **Skipped:** None.

## Function interface
- `closest_pair_dc(points: list[tuple[float, float]]) -> tuple[tuple[tuple[float, float], tuple[float, float], float] | None, dict[str, Any]]`
- `closest_pair_bruteforce(points: list[tuple[float, float]]) -> tuple[tuple[tuple[float, float], tuple[float, float], float] | None, dict[str, Any]]`
- `insertion_sort(items: list[Any], key: Callable[[Any], Any] | None = None) -> tuple[list[Any], dict[str, Any]]`
- `merge_sort(items: list[Any], threshold: int = 0, key: Callable[[Any], Any] | None = None) -> tuple[list[Any], dict[str, Any]]`
- `quick_sort(items: list[Any], threshold: int = 0, key: Callable[[Any], Any] | None = None) -> tuple[list[Any], dict[str, Any]]`
- `count_inversions(items: list[Any], key: Callable[[Any], Any] | None = None, record_pairs: bool = False) -> tuple[int, dict[str, Any]]`

## Counters returned
- **A1 / A2:** `comparisons`, `distance_evals`
- **A3:** `comparisons`, `moves`, `cutoff_calls`
- **A4:** `comparisons`, `merges` (and optional `pairs` when `record_pairs=True`)

## Seeds used
- Unit tests (`tests/test_module_a.py`): `2026` (A1/A2 random oracle checks), `42` (A4 random checks)
- Benchmark runner (`benchmarks/run_all.py`): root seed `42` via `helpers.make_instance_rng`

## Edge cases tested
- **A1 / A2:** `n = 0`, `n = 1`, duplicate points (`dist = 0.0`), ties, sorted/reversed diagonal lines, random cross-checks against brute force.
- **A3:** `n = 0`, `n = 1`, duplicate keys/ties, already sorted, reverse-sorted, thresholds `0, 8, 16, 32`, `data/instance_n5.json` & `data/instance_n100.json` customer deadlines (`time_window[1]`).
- **A4:** `n = 0`, `n = 1`, all-equal elements (`0`), sorted (`0`), strictly reversed (`n(n-1)/2`), random cross-checks against $O(n^2)$ reference, customer deadlines (`time_window[1]`).

## Key numbers / observations
- **A1 Recurrence & Master Theorem:**
  - $T(n) = 2T(n/2) + \Theta(n)$ (with upfront $O(n \log n)$ sort by `(x, y)` and $O(n)$ `_merge_by_y`).
  - $a = 2, b = 2 \Rightarrow n^{\log_b a} = n$; since $f(n) = \Theta(n)$, Master Theorem Case 2 gives $T(n) = \Theta(n \log n)$.
- **A1 7-Neighbor Strip Proof:**
  1. Let $\Delta = \min(d_L, d_R)$ be the minimum distance found in the left and right halves.
  2. Any point $q \in \mathbb{R}^2$ with $y_q \ge y_p$ and $\sqrt{(x_p - x_q)^2 + (y_p - y_q)^2} < \Delta$ satisfies $\text{mid}_x - \Delta < x_q < \text{mid}_x + \Delta$ and $y_p \le y_q < y_p + \Delta$, so every such $q$ lies in the $2\Delta \times \Delta$ rectangle $R$.
  3. Partition $R$ into an $8$-square grid $S_1, \dots, S_8$ of size $(\Delta/2) \times (\Delta/2)$. Any two points in the same square $S_m$ belong to the same half and have distance at most the square diagonal $\Delta / \sqrt{2} < \Delta$, contradicting the recursive invariant that all same-half pairs have distance $\ge \Delta$.
  4. Therefore each square holds at most $1$ point, so $R$ contains at most $8$ points including $p$ (at most **7** other points to check above $p$).

  ![Handwritten A1 7-neighbor strip proof](proof_a1_7neighbors.jpg)

- **Measured Benchmark Summary (30 runs, seed `42`):**
  - **Closest Pair (`module_a_closest_pair_summary.csv`):**
    - `n = 1000`: brute force `0.1089 s` vs D&C `0.00322 s` (~33.9x faster).
    - `n = 10000`: D&C `0.03958 s` (still faster than brute force at `n = 1000`).
  - **Sorting & Inversions (`module_a_sorting_summary.csv`):**
    - `n = 50000`: `merge_sort` `0.1708 s` (`t=0`) vs `0.1417 s` (`t=16`, ~17% faster); `quick_sort` `0.2002 s` (`t=0`) vs `0.1929 s` (`t=16`); `count_inversions` `0.1366 s`.
- **A3 / A4 Recurrences:**
  - Merge sort & inversion counting: $T(n) = 2T(n/2) + \Theta(n) \Rightarrow \Theta(n \log n)$ worst case.
  - Quicksort: $\Theta(n \log n)$ expected/balanced, $\Theta(n^2)$ worst case.

## Open issues
- *(Optional for report)* Add `threshold=8` and `threshold=32` / `n=10^6` runs if needed for extra threshold table rows.
