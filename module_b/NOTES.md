# Module B Notes

## Tasks done or skipped
- **Done:**
  - **B1** (`interval_scheduling` in `module_b/interval_scheduling.py`)
  - **B2** (`mst_kruskal`, `mst_prim` in `module_b/mst.py`)
  - **B3** (`fractional_knapsack` in `module_b/fractional_knapsack.py`)
  - **B4** (`knapsack_greedy_counterexample`, `weighted_interval_greedy_counterexample`, `measure_greedy_gaps`, `measure_interval_gaps` in `module_b/counter_examples.py`)
- **Skipped:** None.

## Function interface
- `interval_scheduling(intervals) -> tuple[list[int], dict]`
- `mst_kruskal(num_nodes, edges) -> tuple[tuple[list[tuple], float], dict]`
- `mst_prim(num_nodes, edges) -> tuple[tuple[list[tuple], float], dict]`
- `fractional_knapsack(weights, values, capacity) -> tuple[tuple[float, list[tuple[int, float]]], dict]`
- `knapsack_greedy_counterexample() -> dict`
- `weighted_interval_greedy_counterexample() -> dict`
- `measure_greedy_gaps(num_instances, seed) -> dict`
- `measure_interval_gaps(num_instances, seed) -> dict`

## Counters returned
- **B1:** `comparisons`, `intervals`
- **B2:** `edge_checks`, `edges_selected`
- **B3:** `items_considered`, `capacity_used`
- **B4:** `seed`, `instances`, `mean_ratio`, `minimum_ratio`, `ratios`

## Seeds used
- Unit tests (`tests/test_module_b.py`): `1` (B1), `2` (B2), `3` (B4)
- Benchmarks & B4 gap summary: root seed `42`

## Edge cases tested
- **B1:** brute-force cross-check on 100 random instances, touching endpoints (`start >= last_finish`), invalid `finish < start` (`ValueError`).
- **B2:** `mst_kruskal == mst_prim` total weight on 100 random connected graphs, `n = 0`, `n = 1`, disconnected graph (`ValueError`).
- **B3:** classic fractional example (`240`), empty input, zero weight (`ValueError`).
- **B4:** explicit counter-examples where greedy < optimal, plus 100-instance ratio bounds (`<= 1.0`).

## Key numbers / observations
- **Measured Benchmark Summary (30 runs, seed `42`):**
  - **Greedy (`module_b_greedy_summary.csv`):**
    - `n = 5000`: `interval_scheduling` `0.01691 s` vs `fractional_knapsack` `0.01384 s`.
  - **MST (`module_b_mst_summary.csv`, `m ≈ 4n`):**
    - `n = 2000`: `mst_prim` (`0.00623 s`) is ~4.1x faster than `mst_kruskal` (`0.02576 s`), largely because Kruskal sorts all edges via Python `merge_sort` while Prim uses C-backed `heapq`.
- **B4 Counter-Example Gaps (200 random instances, seed `42`):**
  - **0/1 Knapsack (greedy / optimal):** mean ratio `0.9734`, worst ratio `0.4615`.
  - **Weighted Intervals (greedy / optimal):** mean ratio `0.8499`, worst ratio `0.2800`.

## Open issues
- Optional: swap the two internal DP helpers in `module_b/counter_examples.py` to call `module_c.knapsack_01.knapsack_1d` and `module_c.weighted_intervals.weighted_interval_scheduling` during final cross-check integration.
- Remember to write the exchange-argument proof (B1) and fractional-knapsack proof (B3) for the report.
