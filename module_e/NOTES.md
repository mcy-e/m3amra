# Module E Notes

## Tasks done or skipped
- **Done:**
  - **E1** (`tsp_bb_rcm` in `module_e/tsp_rcm.py`) — row and column reduction
  - **E2** (`tsp_bb_1tree`, `compare_root_bounds` in `module_e/tsp_1tree.py`) — 1-tree lower bound reusing `module_b.mst.mst_prim`
  - **E3** (`assignment_bb` in `module_e/assignment_bb.py`)
  - **E4** (`knapsack_bb` in `module_e/knapsack_bb.py`) — fractional relaxation bound reusing `module_b.fractional_knapsack.fractional_knapsack`
  - **E5** (`compare_strategies` in `module_e/exploration.py`) — DFS, BFS, best-first with `none`, `greedy`, and `2-opt` initial upper bounds
- **Skipped:** None.

## Function interface
- `tsp_bb_rcm(dist_matrix, initial_upper_bound=None, strategy="best_first") -> tuple[tuple[float, list[int]] | None, dict[str, Any]]`
- `tsp_bb_1tree(dist_matrix, initial_upper_bound=None, strategy="best_first") -> tuple[tuple[float, list[int]] | None, dict[str, Any]]`
- `compare_root_bounds(dist_matrix) -> dict[str, Any]`
- `assignment_bb(cost_matrix, initial_upper_bound=None, strategy="best_first") -> tuple[tuple[float, list[tuple[int, int]]] | None, dict[str, Any]]`
- `knapsack_bb(weights, values, capacity) -> tuple[tuple[int, list[int]], dict[str, Any]]`
- `compare_strategies(dist_matrix, strategies, upper_bound_modes) -> dict[str, Any]`

## Counters returned
- **E1 / E2 / E3 / E4:** `nodes_explored`, `nodes_pruned`, `peak_frontier`, `root_bound`
- **E5:** `strategy`, `upper_bound_mode`, `initial_upper_bound`, `cost`, `tour`, `nodes_explored`, `nodes_pruned`, `peak_frontier`, `runtime_seconds`

## Seeds used
- Unit tests (`tests/test_module_e.py`): seeds `0..99` (E1/E2/E3 random matrices), `0..199` (E4 random knapsack)
- Data fixtures: `SEED = 23` (`instance_n5.json`, `instance_n8.json`, `instance_n10.json`, `instance_n20.json`)

## Edge cases tested
- **E1 / E2:** `n = 0`, `n = 1`, `n = 2`, infeasible (`INF` edges), asymmetric matrices, all three strategies (`dfs`, `bfs`, `best_first`) cross-checked against brute-force permutations and `C5` (`held_karp_tsp`).
- **E3:** `n = 0`, `n = 1`, infeasible rows/columns (`INF`), all three strategies cross-checked against brute-force permutations.
- **E4:** `n = 0`, `capacity = 0`, zero-weight items, mismatched lengths / negative inputs (`ValueError`), cross-checked against brute force and `C1` (`knapsack_bottom_up` on `instance_n20.json`, both `243`).
- **E5:** all 9 `(strategy, upper_bound_mode)` combinations agree on optimal cost/tour, including when `2-opt` already equals the optimum.

## Key numbers / observations
- **Bound Validity Proofs (for report):**
  - **E1 (Reduced Cost Matrix):** Every tour leaves each remaining row once and enters each remaining column once. Subtracting row minimums and then column minimums leaves all entries $\ge 0$ and reduces every feasible completion by the exact sum subtracted, so `cost + reduction` never overestimates the optimal tour.
  - **E2 (1-Tree):** Removing depot `0` from any tour leaves a spanning tree on `1..n` plus two edges incident to `0`. Thus `MST(1..n) + two cheapest depot edges` is $\le$ any tour; at internal nodes, `cost + MST(unvisited) + min_out(city) + min_to_depot(unvisited)` never overestimates any completion.
  - **E3 (Assignment Row Bound):** Every valid assignment picks one distinct column per unassigned worker. Summing the minimum available entry per remaining worker relaxes the distinct-column constraint, so it never overestimates.
  - **E4 (Fractional Knapsack Upper Bound):** Allowing fractional items strictly enlarges the feasible set of 0/1 knapsack, so `val_so_far + fractional_knapsack(remaining)` never underestimates the best 0/1 completion.
- **Root Bound Comparison (E1 vs E2):**
  - `instance_n5.json` (`opt = 215.58`): RCM `179.08` (gap `1.204`, `15` nodes) vs 1-tree `158.99` (gap `1.356`, `32` nodes).
  - `instance_n8.json` (`opt = 237.49`): RCM `173.45` (gap `1.369`, `189` nodes) vs 1-tree `183.55` (gap `1.294`, `309` nodes).
  - `instance_n10.json` (`opt = 250.19`): RCM `180.41` (gap `1.387`, `743` nodes) vs 1-tree `197.40` (gap `1.267`, `499` nodes).
- **E5 Exploration & Memory Usage (`instance_n8.json`):**
  - `none`: `dfs` (`276` explored, peak `29`), `bfs` (`69,296` explored, peak `40,320`), `best_first` (`189` explored, peak `669`).
  - `greedy`: `bfs` drops to `3,298` explored (peak `870`); `best_first` stays `189` (peak `543`).
  - `2-opt`: all three explore `189` nodes; `dfs` peak frontier drops to `12` vs `best_first` `72` (best-first expands fewest nodes without a tight initial bound, but holds $O(b^d)$ frontier nodes in its priority queue).

## Open issues
- **Measured Benchmark Summary (30 runs, seed `42`):**
  - **TSP Exact Comparison (`module_e_tsp_summary.csv`, `n = 12`):** `tsp_bb_1tree` (`0.0983 s`) is faster than `held_karp_tsp` (`0.1241 s`) and `tsp_bb_rcm` (`0.1440 s`) as the tighter 1-tree bound prunes more at larger `n`.
  - **Strategy Scaling (`module_e_strategies_summary.csv`, `n = 9`):** `rcm_best_first` (`0.0153 s`) vs `rcm_dfs` (`0.0267 s`) vs `rcm_bfs` (`1.1877 s` — ~77x slower than best-first).
