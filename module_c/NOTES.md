# Module C Notes

## Tasks done or skipped
- **Done:**
  - **C1** (`knapsack_bottom_up`, `knapsack_top_down`, `knapsack_1d` in `module_c/knapsack_01.py`)
  - **C2** (`floyd_warshall`, `dijkstra_single_source`, `dijkstra_all_pairs` in `module_c/shortest_paths.py`)
  - **C3** (`edit_distance`, `find_duplicate_addresses` in `module_c/edit_distance.py`)
  - **C4** (`weighted_interval_scheduling` in `module_c/weighted_intervals.py`)
  - **C5** (`held_karp_tsp` in `module_c/held_karp.py`)
- **Skipped:** None.

## Function interface
- `knapsack_bottom_up(weights: list[int], values: list[int], capacity: int) -> tuple[tuple[int, list[int]], dict[str, Any]]`
- `knapsack_top_down(weights: list[int], values: list[int], capacity: int) -> tuple[tuple[int, list[int]], dict[str, Any]]`
- `knapsack_1d(weights: list[int], values: list[int], capacity: int) -> tuple[int, dict[str, Any]]`
- `floyd_warshall(num_nodes: int, edges: list[tuple[int, int, float]], directed: bool = False) -> tuple[tuple[list[list[float]], list[list[int | None]]], dict[str, Any]]`
- `dijkstra_single_source(num_nodes: int, edges: list[tuple[int, int, float]], source: int, directed: bool = False) -> tuple[tuple[list[float], list[int | None]], dict[str, Any]]`
- `dijkstra_all_pairs(num_nodes: int, edges: list[tuple[int, int, float]], directed: bool = False) -> tuple[tuple[list[list[float]], list[list[int | None]]], dict[str, Any]]`
- `edit_distance(source: str, target: str) -> tuple[tuple[int, list[tuple[str, str]]], dict[str, Any]]`
- `find_duplicate_addresses(addresses: list[str], threshold: int) -> tuple[list[tuple[int, int, int]], dict[str, Any]]`
- `weighted_interval_scheduling(intervals: list[tuple[float, float, float]]) -> tuple[tuple[float, list[int]], dict[str, Any]]`
- `held_karp_tsp(dist_matrix: list[list[float]]) -> tuple[tuple[float, list[int]], dict[str, Any]]`

## Counters returned
- **C1:** `states_computed`, `remaining_capacity` (bottom-up); `memo_entries`, `remaining_capacity` (top-down); `table_width`, `updates` (1D)
- **C2:** `relaxations` (Floyd-Warshall); `heap_pops`, `relaxations` (Dijkstra)
- **C3:** `source_length`, `target_length`, `states_computed` (`edit_distance`); `pairs_compared`, `pairs_pruned`, `states_computed` (`find_duplicate_addresses`)
- **C4:** `n_intervals`, `sort_metrics`, `binary_search_steps`, `dp_transitions`
- **C5:** `n_cities`, `states_computed`, `transitions`

## Seeds used
- Unit tests (`tests/test_module_c.py`): `1` (C1), `2` (C2), `3` (C3), `4` (C4), `5` (C5)
- Data fixtures: `SEED = 23` (`instance_n5.json`, `instance_n8.json`, `instance_n20.json`, `noisy_addresses.json`)

## Edge cases tested
- **C1:** `n = 0`, `capacity = 0`, all items heavier than `capacity`, ties, `weight = 0`, negative weight (`ValueError`), 3-way agreement (`bottom_up == top_down == 1d`) on random inputs and `instance_n5` / `instance_n20`.
- **C2:** `num_nodes = 0`, `num_nodes = 1`, disconnected nodes (`inf`), negative cycle (`ValueError` in Floyd-Warshall), negative weight (`ValueError` in Dijkstra), `floyd_warshall == dijkstra_all_pairs` + path reconstruction on random directed/undirected graphs and `instance_n5` / `instance_n8`.
- **C3:** empty strings, identical strings, alignment verification, all `(original, noisy)` pairs in `data/noisy_addresses.json` (observed edit distances `1..10`).
- **C4:** empty, `n = 1`, touching endpoints (`end <= start`), zero weight, ties, and $O(2^n)$ brute-force cross-check.
- **C5:** `n = 0`, `n = 1`, infeasible (`inf`), and $O(n!)$ brute-force cross-check on random matrices and `instance_n5` / `instance_n8`.

## Key numbers / observations
- **DP formulations (for report):**
  - **C1 (0/1 Knapsack):**
    - Subproblem: $dp[i][w]$ = max value using first $i$ items with capacity $w$.
    - Recurrence: $dp[i][w] = \max(dp[i-1][w], v_i + dp[i-1][w - w_i])$ if $w_i \le w$ else $dp[i-1][w]$.
    - Base cases: $dp[0][w] = 0$, $dp[i][0] = 0$. Order: $i = 1..n$, $w = 0..W$ (1D loops $w = W..w_i$ backward).
    - Pseudo-polynomial: $O(nW)$ is polynomial in the numeric value $W$, which is exponential in the input bit-length $\lceil \log_2 W \rceil$.
  - **C2 (Floyd-Warshall):**
    - Subproblem: $d^{(k)}[i][j]$ = shortest path from $i$ to $j$ using intermediate vertices in $\{0, \dots, k-1\}$.
    - Recurrence: $d^{(k)}[i][j] = \min(d^{(k-1)}[i][j], d^{(k-1)}[i][k] + d^{(k-1)}[k][j])$.
    - Base cases: $d^{(0)}[i][i] = 0$, $d^{(0)}[i][j] = w(i, j)$ for edges, $\infty$ otherwise. Order: outer loop $k = 0..V-1$.
  - **C3 (Levenshtein Edit Distance):**
    - Subproblem: $dp[i][j]$ = min edits between `source[:i]` and `target[:j]`.
    - Recurrence: $dp[i][j] = \min(dp[i-1][j-1] + \mathbb{1}_{s_{i-1} \ne t_{j-1}}, dp[i-1][j] + 1, dp[i][j-1] + 1)$.
    - Base cases: $dp[0][j] = j$, $dp[i][0] = i$. Order: top-down memoized from $(|s|, |t|)$.
  - **C4 (Weighted Interval Scheduling):**
    - Sort by finish time; let $p(i)$ be the largest index $< i$ with $f_{p(i)} \le s_i$ (found via binary search).
    - Subproblem: $dp[i]$ = max weight among first $i$ sorted intervals.
    - Recurrence: $dp[i] = \max(dp[i-1], w_i + dp[p(i)])$. Base case: $dp[-1] = 0$. Order: $i = 0..n-1$.
  - **C5 (Held-Karp TSP):**
    - Subproblem: $dp(c, S)$ = min cost to visit unvisited set $S$ starting at $c$ and returning to depot `0`.
    - Recurrence: $dp(c, S) = \min_{u \in S} (d[c][u] + dp(u, S \setminus \{u\}))$.
    - Base case: $dp(c, \emptyset) = d[c][0]$. Order: top-down memoized from $(0, \{1, \dots, n\})$.
- **Noisy addresses:** `data/noisy_addresses.json` has edit distances from `1` to `10` (due to street abbreviations like `Boulevard` -> `Bd` combined with typos).
- **Measured Benchmark Summary (30 runs, seed `42`):**
  - **C2 Sparse (`m ≈ 3V`, `module_c_shortest_paths_sparse_summary.csv`):** at `n = 120`, `dijkstra_all_pairs` (`0.01639 s`) is ~5.9x faster than `floyd_warshall` (`0.09705 s`).
  - **C2 Dense (`m = V(V-1)/2`, `module_c_shortest_paths_dense_summary.csv`):** at `n = 120`, `floyd_warshall` (`0.09992 s`) is ~2.37x faster than `dijkstra_all_pairs` (`0.23666 s`).
  - **C5 Held-Karp (`module_c_held_karp_summary.csv`):** `n = 6` (`0.000092 s`), `n = 8` (`0.000673 s`), `n = 10` (`0.00465 s`), `n = 12` (`0.02907 s`), `n = 14` (`0.16508 s`) — clear exponential growth on the semi-log plot.

## Open issues
- Consider replacing `frozenset` with an `int` bitmask in `held_karp_tsp` if benchmarking up to `n = 20`.
