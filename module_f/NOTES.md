# Module F Notes

## Tasks done or skipped
- **Done:**
  - **F1** (`randomized_quicksort`, `randomized_closest_pair` in `module_f/las_vegas.py`)
  - **F2** (`estimate_late_probability` in `module_f/monte_carlo.py`)
  - **F3** (`tsp_nearest_neighbor`, `tsp_two_opt`, `tsp_random_restarts`, `tsp_simulated_annealing` in `module_f/tsp_heuristics.py`)
  - **F4** (`expected_shortest_path` in `module_f/probabilistic_graph.py`)
- **Skipped:** Optional tasks **F5**, **F6**, **F7**.

## Function interface
- `randomized_quicksort(items, seed, key=None) -> tuple[list[Any], dict[str, Any]]`
- `randomized_closest_pair(points, seed) -> tuple[tuple[Point, Point, float] | None, dict[str, Any]]`
- `estimate_late_probability(edge_distributions, deadline, num_trials, distribution, seed) -> tuple[dict[str, float], dict[str, Any]]`
- `tsp_nearest_neighbor(dist_matrix, start=0) -> tuple[tuple[float, list[int]], dict[str, Any]]`
- `tsp_two_opt(dist_matrix, initial_tour, max_iterations=1000) -> tuple[tuple[float, list[int]], dict[str, Any]]`
- `tsp_random_restarts(dist_matrix, num_restarts, seed=None, max_iterations=1000) -> tuple[tuple[float, list[int]], dict[str, Any]]`
- `tsp_simulated_annealing(dist_matrix, seed=None, initial_temp=None, alpha=None, steps=None) -> tuple[tuple[float, list[int]], dict[str, Any]]`
- `expected_shortest_path(num_nodes, edges, source, target, num_samples, seed, directed=False) -> tuple[dict[str, Any], dict[str, Any]]`

## Counters returned
- **F1:** `comparisons`, `moves` (`randomized_quicksort`); `comparisons`, `distance_evals` (`randomized_closest_pair`)
- **F2:** `num_trials`, `num_edges`, `late_count`, `clamped_samples`
- **F3:** `start`/`steps`/`total_cost` (`nearest_neighbor`); `initial_cost`/`final_cost`/`iterations`/`swaps_accepted` (`two_opt`); `num_restarts`/`valid_tours`/`best_cost`/`average_cost` (`random_restarts`); `initial_cost`/`best_cost`/`final_temp`/`accepted_moves`/`uphill_accepted` (`simulated_annealing`)
- **F4:** `deterministic_result` (`distance`, `path`) and `monte_carlo_result` (`expected_distance`, `std_distance`, `reachable_fraction`, `unreachable_samples`, `path_counts`)

## Seeds used
- Unit tests (`tests/test_module_f.py`): `1, 2, 3, 10, 11, 20, 23, 30`
- Data fixtures: `SEED = 23` (`instance_n8.json`, `instance_n12.json`)

## Edge cases tested
- **F1:** empty list, `n = 1`, all-equal elements, duplicate points (`dist = 0.0`), cross-check against `A2` (`closest_pair_bruteforce`) and Python `sorted`.
- **F2:** `normal`, `log_normal`, `exponential` distributions, CI bounds inside `[0, 1]`, CI width shrinking as $1/\sqrt{N}$, invalid inputs (`ValueError`).
- **F3:** `n = 1` (`[[0.0]]`), disconnected/infeasible tours (`ValueError`), closed tours starting/ending at `0`, approximation ratio $\ge 1.0$ vs `C5` (`held_karp_tsp`).
  - *Test catch & fix:* on the first test run, `tsp_simulated_annealing([[0.0]], seed=1)` failed because `initial_cost = 0.0` produced `temp = initial_cost * 0.1 = 0.0` and triggered `temp <= 0.0` validation; fixed by falling back to `max(1.0, initial_cost * 0.1)` when `initial_temp is None`.
- **F4:** `std_dev = 0.0` matching `C2` (`dijkstra_single_source`), `source == target` (`0.0`), and a parallel-path diamond graph where `expected_distance < deterministic_distance` due to $E[\min(X, Y)] < \min(E[X], E[Y])$.

## Key numbers / observations
- **Las Vegas vs. Monte Carlo:**
  - **F1 (Las Vegas):** always returns the exact sorted list / closest pair; only runtime and comparison counts vary randomly ($O(n \log n)$ expected time).
  - **F2 (Monte Carlo):** bounded $O(N \cdot |E|)$ runtime with probable correctness; 95% CI width halves every $4\times$ increase in $N$:
    - `N = 100`: `0.1946` -> `N = 400`: `0.0962` -> `N = 1600`: `0.0486` -> `N = 6400`: `0.0242` (matches $1/\sqrt{N}$).
- **F3 Simulated Annealing & Approximation Ratios (`instance_n12.json`, opt = `255.74`, 30 seeds `0..29`):**
  - Cooling schedule: $T_{k+1} = 0.99 \, T_k$ ($\alpha \in [0.95, 0.999]$), $T_0 = \max(1.0, 0.1 \cdot \text{initial\_cost})$, `steps = max(1000, 100 * n^2)`.
  - `tsp_random_restarts` (10 restarts): mean ratio `1.0`, max ratio `1.0`.
  - `tsp_simulated_annealing`: mean ratio `1.0`, max ratio `1.0`.

## Open issues
- **Measured Benchmark Summary (seed `42`):**
  - **F1 Las Vegas (1,000 runs on same input, `module_f_las_vegas_summary.csv`):**
    - `randomized_quicksort` (`n = 500`): mean `0.001420 s`, std `0.000811 s`, 95% CI `[0.001370, 0.001470]`.
    - `randomized_closest_pair` (`n = 200`): mean `0.001434 s`, std `0.000421 s`, 95% CI `[0.001408, 0.001460]`.
  - **F3 TSP Heuristics (30 runs, `module_f_tsp_heuristics_summary.csv`, `n = 20`):**
    - `tsp_random_restarts`: `0.06259 s` vs `tsp_simulated_annealing`: `0.09296 s` (vs exponential exact methods that cannot scale to `n = 20`).
