"""
    Benchmark runner. Usage from repo root: python -m benchmarks.run_all
"""

#& Imports
from __future__ import annotations

import argparse
import json
import os
import platform
import random
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

#* allow running directly as a script as well as python -m benchmarks.run_all
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from benchmarks import helpers
from module_a.closest_pair import closest_pair_bruteforce, closest_pair_dc
from module_a.inversions import count_inversions
from module_a.sorting import merge_sort, quick_sort
from module_b.fractional_knapsack import fractional_knapsack
from module_b.interval_scheduling import interval_scheduling
from module_b.mst import mst_kruskal, mst_prim
from module_c.held_karp import held_karp_tsp
from module_c.shortest_paths import dijkstra_all_pairs, floyd_warshall
from module_e.tsp_1tree import tsp_bb_1tree
from module_e.tsp_rcm import tsp_bb_rcm
from module_f.las_vegas import randomized_closest_pair, randomized_quicksort
from module_f.tsp_heuristics import tsp_random_restarts, tsp_simulated_annealing


#! Experiment Registry
@dataclass(frozen=True)
class Experiment:

    """
        Definition of one benchmarked algorithm across multiple input sizes.

        - Fields :
            - group: plot/CSV group name (competing algos share a group)
            - algorithm: label for this specific algorithm
            - sizes: sequence of input sizes n
            - make_input: callable(n, rng) returning positional args tuple
            - run: algorithm callable receiving *args
            - metrics: optional callable(result) returning counter dict
            - repeats: trials per size (default 30 per PDF protocol)
            - same_input: reuse one instance across repeats (e.g. Las Vegas F1)
    """

    group: str
    algorithm: str
    sizes: Sequence[int]
    make_input: Callable[..., tuple]
    run: Callable[..., Any]
    metrics: Callable[[Any], Mapping[str, Any]] | None = None
    repeats: int = 30
    same_input: bool = False


def _make_points(n: int, rng: Any) -> tuple:
    return ([(rng.uniform(-15.0, 15.0), rng.uniform(-15.0, 15.0)) for _ in range(n)],)


def _make_numbers(n: int, rng: Any) -> tuple:
    return ([rng.random() for _ in range(n)],)


def _make_sparse_graph(n: int, rng: Any) -> tuple:
    edges = [(i, (i + 1) % n, round(rng.uniform(1.0, 20.0), 2)) for i in range(n)]
    for _ in range(2 * n):
        u, v = rng.randrange(n), rng.randrange(n)
        if u != v:
            edges.append((u, v, round(rng.uniform(1.0, 20.0), 2)))
    return (n, edges, False)


def _make_dense_graph(n: int, rng: Any) -> tuple:
    edges = [
        (i, j, round(rng.uniform(1.0, 20.0), 2))
        for i in range(n)
        for j in range(i + 1, n)
    ]
    return (n, edges, False)


def _extract_metrics(res: tuple[Any, dict[str, Any]]) -> dict[str, Any]:
    reserved = {"algorithm", "group", "n", "trial", "seed", "execution_time_s"}
    return {k: v for k, v in res[1].items() if k not in reserved}
def _make_dist_matrix(n: int, rng: Any) -> tuple:
    matrix = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            d = round(rng.uniform(1.0, 50.0), 2)
            matrix[i][j] = d
            matrix[j][i] = d
    return (matrix,)


def _make_intervals(n: int, rng: Any) -> tuple:
    intervals = []
    for _ in range(n):
        s = rng.randint(0, 10 * n)
        intervals.append((s, s + rng.randint(1, 50)))
    return (intervals,)


def _make_knapsack(n: int, rng: Any) -> tuple:
    weights = [rng.randint(1, 50) for _ in range(n)]
    values = [rng.randint(1, 100) for _ in range(n)]
    return (weights, values, 10 * n)


def _make_mst_graph(n: int, rng: Any) -> tuple:
    edges = [(i, rng.randrange(i), rng.random()) for i in range(1, n)]
    for _ in range(3 * n):
        edges.append((rng.randrange(n), rng.randrange(n), rng.random()))
    return (n, edges)


EXPERIMENTS: list[Experiment] = [
    Experiment(
        group="module_a_closest_pair",
        algorithm="closest_pair_bruteforce",
        sizes=(100, 250, 500, 1000),
        make_input=_make_points,
        run=closest_pair_bruteforce,
        metrics=lambda res: res[1],
    ),
    Experiment(
        group="module_a_closest_pair",
        algorithm="closest_pair_dc",
        sizes=(100, 250, 500, 1000, 5000, 10000),
        make_input=_make_points,
        run=closest_pair_dc,
        metrics=lambda res: res[1],
    ),
    Experiment(
        group="module_a_sorting",
        algorithm="merge_sort_t0",
        sizes=(1000, 5000, 10000, 50000),
        make_input=_make_numbers,
        run=lambda items: merge_sort(items, threshold=0),
        metrics=lambda res: res[1],
    ),
    Experiment(
        group="module_a_sorting",
        algorithm="merge_sort_t16",
        sizes=(1000, 5000, 10000, 50000),
        make_input=_make_numbers,
        run=lambda items: merge_sort(items, threshold=16),
        metrics=lambda res: res[1],
    ),
    Experiment(
        group="module_a_sorting",
        algorithm="quick_sort_t0",
        sizes=(1000, 5000, 10000, 50000),
        make_input=_make_numbers,
        run=lambda items: quick_sort(items, threshold=0),
        metrics=lambda res: res[1],
    ),
    Experiment(
        group="module_a_sorting",
        algorithm="quick_sort_t16",
        sizes=(1000, 5000, 10000, 50000),
        make_input=_make_numbers,
        run=lambda items: quick_sort(items, threshold=16),
        metrics=lambda res: res[1],
    ),
    Experiment(
        group="module_a_sorting",
        algorithm="count_inversions",
        sizes=(1000, 5000, 10000, 50000),
        make_input=_make_numbers,
        run=count_inversions,
        metrics=lambda res: res[1],
    ),
    Experiment(
        group="module_c_shortest_paths_sparse",
        algorithm="floyd_warshall",
        sizes=(20, 40, 80, 120),
        make_input=_make_sparse_graph,
        run=floyd_warshall,
        metrics=_extract_metrics,
    ),
    Experiment(
        group="module_c_shortest_paths_sparse",
        algorithm="dijkstra_all_pairs",
        sizes=(20, 40, 80, 120),
        make_input=_make_sparse_graph,
        run=dijkstra_all_pairs,
        metrics=_extract_metrics,
    ),
    Experiment(
        group="module_c_shortest_paths_dense",
        algorithm="floyd_warshall",
        sizes=(20, 40, 80, 120),
        make_input=_make_dense_graph,
        run=floyd_warshall,
        metrics=_extract_metrics,
    ),
    Experiment(
        group="module_c_shortest_paths_dense",
        algorithm="dijkstra_all_pairs",
        sizes=(20, 40, 80, 120),
        make_input=_make_dense_graph,
        run=dijkstra_all_pairs,
        metrics=_extract_metrics,
    ),
    Experiment(
        group="module_c_held_karp",
        algorithm="held_karp_tsp",
        sizes=(6, 8, 10, 12, 14),
        make_input=_make_dist_matrix,
        run=held_karp_tsp,
        metrics=_extract_metrics,
    ),
    Experiment(
        group="module_b_greedy",
        algorithm="interval_scheduling",
        sizes=(100, 500, 1000, 5000),
        make_input=_make_intervals,
        run=interval_scheduling,
        metrics=_extract_metrics,
    ),
    Experiment(
        group="module_b_greedy",
        algorithm="fractional_knapsack",
        sizes=(100, 500, 1000, 5000),
        make_input=_make_knapsack,
        run=fractional_knapsack,
        metrics=_extract_metrics,
    ),
    Experiment(
        group="module_b_mst",
        algorithm="mst_kruskal",
        sizes=(100, 500, 1000, 2000),
        make_input=_make_mst_graph,
        run=mst_kruskal,
        metrics=_extract_metrics,
    ),
    Experiment(
        group="module_b_mst",
        algorithm="mst_prim",
        sizes=(100, 500, 1000, 2000),
        make_input=_make_mst_graph,
        run=mst_prim,
        metrics=_extract_metrics,
    ),
    Experiment(
        group="module_e_tsp",
        algorithm="tsp_bb_rcm",
        sizes=(6, 8, 10, 12),
        make_input=_make_dist_matrix,
        run=tsp_bb_rcm,
        metrics=_extract_metrics,
    ),
    Experiment(
        group="module_e_tsp",
        algorithm="tsp_bb_1tree",
        sizes=(6, 8, 10, 12),
        make_input=_make_dist_matrix,
        run=tsp_bb_1tree,
        metrics=_extract_metrics,
    ),
    Experiment(
        group="module_e_tsp",
        algorithm="held_karp_tsp",
        sizes=(6, 8, 10, 12),
        make_input=_make_dist_matrix,
        run=held_karp_tsp,
        metrics=_extract_metrics,
    ),
    Experiment(
        group="module_e_strategies",
        algorithm="rcm_best_first",
        sizes=(5, 7, 9),
        make_input=_make_dist_matrix,
        run=lambda m: tsp_bb_rcm(m, strategy="best_first"),
        metrics=_extract_metrics,
    ),
    Experiment(
        group="module_e_strategies",
        algorithm="rcm_dfs",
        sizes=(5, 7, 9),
        make_input=_make_dist_matrix,
        run=lambda m: tsp_bb_rcm(m, strategy="dfs"),
        metrics=_extract_metrics,
    ),
    Experiment(
        group="module_e_strategies",
        algorithm="rcm_bfs",
        sizes=(5, 7, 9),
        make_input=_make_dist_matrix,
        run=lambda m: tsp_bb_rcm(m, strategy="bfs"),
        metrics=_extract_metrics,
    ),
    Experiment(
        group="module_f_las_vegas",
        algorithm="randomized_quicksort",
        sizes=(500,),
        make_input=_make_numbers,
        run=lambda items: randomized_quicksort(items, seed=random.randrange(10**9)),
        metrics=_extract_metrics,
        repeats=1000,
        same_input=True,
    ),
    Experiment(
        group="module_f_las_vegas",
        algorithm="randomized_closest_pair",
        sizes=(200,),
        make_input=_make_points,
        run=lambda pts: randomized_closest_pair(pts, seed=random.randrange(10**9)),
        metrics=_extract_metrics,
        repeats=1000,
        same_input=True,
    ),
    Experiment(
        group="module_f_tsp_heuristics",
        algorithm="tsp_random_restarts",
        sizes=(8, 12, 16, 20),
        make_input=_make_dist_matrix,
        run=lambda m: tsp_random_restarts(m, num_restarts=10, seed=random.randrange(10**9)),
        metrics=_extract_metrics,
        repeats=30,
    ),
    Experiment(
        group="module_f_tsp_heuristics",
        algorithm="tsp_simulated_annealing",
        sizes=(8, 12, 16, 20),
        make_input=_make_dist_matrix,
        run=lambda m: tsp_simulated_annealing(m, seed=random.randrange(10**9)),
        metrics=_extract_metrics,
        repeats=30,
    ),
]


#? Harness Self-Check
def _demo_experiments() -> list[Experiment]:

    """
        Tiny self-check experiment (not part of any ACAP module).
    """

    def make_input(n: int, rng: Any) -> tuple:
        return ([rng.random() for _ in range(n)],)

    def insertion_sort(data: list[float]) -> int:
        data, comparisons = list(data), 0
        for i in range(1, len(data)):
            key, j = data[i], i - 1
            while j >= 0:
                comparisons += 1
                if data[j] <= key:
                    break
                data[j + 1] = data[j]
                j -= 1
            data[j + 1] = key
        return comparisons

    return [
        Experiment(
            "demo_sorting",
            "insertion_sort",
            (50, 100, 200, 400),
            make_input,
            insertion_sort,
            lambda count: {"comparisons": count},
        )
    ]


#! Runner and Reporting
def run_experiment(experiment: Experiment, seed: int) -> list[dict[str, Any]]:

    """
        Execute all (size, trial) combinations and return raw result rows.

        - Inputs :
            - experiment: Experiment config
            - seed: root seed for reproducible instance and run RNGs

        - Returns :
            - list of row dicts ready for CSV export and summary aggregation
    """

    rows = []

    for n in experiment.sizes:

        def instance(trial: int) -> tuple:
            #* same_input=True freezes the input so only algorithm randomness varies
            key = 0 if experiment.same_input else trial
            rng = helpers.make_instance_rng(seed, experiment.group, n, key)
            return experiment.make_input(n, rng)

        for trial in range(experiment.repeats):
            args = instance(trial)
            run_seed = helpers.derive_seed(seed, experiment.group, n, "run", trial)

            def setup(args=args, run_seed=run_seed) -> tuple:
                #* shallow-copy top-level containers so in-place mutators don't poison warm-ups
                helpers.set_seed(run_seed)
                return tuple(
                    a.copy() if isinstance(a, (list, dict, set)) else a
                    for a in args
                )

            timed = helpers.time_function(experiment.run, repeats=1, setup=setup)
            row = {
                "group": experiment.group,
                "algorithm": experiment.algorithm,
                "n": n,
                "trial": trial,
                "seed": seed,
                "execution_time_s": timed.times[0],
            }

            if experiment.metrics:
                extra = dict(experiment.metrics(timed.results[0]))
                if set(extra) & set(row):
                    raise ValueError(f"reserved metric name: {set(extra) & set(row)}")
                row.update(extra)

            rows.append(row)

    return rows


def machine_info() -> dict[str, Any]:

    """
        Collect basic specs of the current machine (None where OS omits them).
    """

    try:
        ram = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
    except (AttributeError, ValueError, OSError):
        ram = None

    cpu = platform.processor() or None
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                cpu = line.split(":", 1)[1].strip()
                break
    except OSError:
        pass

    return {
        "os": platform.platform(),
        "cpu": cpu,
        "logical_cpus": os.cpu_count(),
        "ram_bytes": ram,
        "python": platform.python_version(),
        "recorded_at": datetime.now().astimezone().isoformat(),
    }


def report(group: str, rows: list[dict], results_dir: Path, figures_dir: Path) -> list[Path]:

    """
        Save raw CSV, summary CSV, log-log plot, semi-log plot, and histogram.

        - Inputs :
            - group: experiment group name
            - rows: raw rows from run_experiment
            - results_dir: directory for CSV files
            - figures_dir: directory for PNG figures

        - Returns :
            - list of saved file paths
    """

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    name = f"{group}_{stamp}"
    summary, series = [], {}

    #* aggregate mean, sample std, and 95% CI per (algorithm, n)
    for algorithm in dict.fromkeys(r["algorithm"] for r in rows):
        mine = [r for r in rows if r["algorithm"] == algorithm]
        for n in sorted({r["n"] for r in mine}):
            times = [r["execution_time_s"] for r in mine if r["n"] == n]
            many = len(times) > 1
            low, high = helpers.mean_ci95(times) if many else (None, None)
            summary.append(
                {
                    "algorithm": algorithm,
                    "n": n,
                    "runs": len(times),
                    "mean_s": helpers.mean(times),
                    "std_s": helpers.sample_std(times) if many else None,
                    "ci95_low_s": low,
                    "ci95_high_s": high,
                }
            )
            xs, ys = series.setdefault(algorithm, ([], []))
            xs.append(n)
            ys.append(summary[-1]["mean_s"])

    paths = [
        helpers.write_csv(f"{name}_raw.csv", rows, directory=results_dir),
        helpers.write_csv(f"{name}_summary.csv", summary, directory=results_dir),
    ]

    labels = {
        "xlabel": "Input size n (items)",
        "ylabel": "Mean execution time (s)",
        "directory": figures_dir,
    }
    for kind, plot in (("loglog", helpers.plot_loglog), ("semilog", helpers.plot_semilog)):
        paths.append(
            plot(series, f"{name}_{kind}.png", title=f"{group}: runtime ({kind})", **labels)
        )

    first = rows[0]["algorithm"]
    largest = max(r["n"] for r in rows if r["algorithm"] == first)
    paths.append(
        helpers.plot_histogram(
            [
                r["execution_time_s"] * 1000
                for r in rows
                if r["n"] == largest and r["algorithm"] == first
            ],
            f"{name}_hist.png",
            title=f"{group}: {first}, n={largest}",
            xlabel="Execution time (ms)",
            directory=figures_dir,
        )
    )

    return paths


#! CLI Entrypoint
def main(argv: Sequence[str] | None = None) -> int:

    """
        Run all registered experiments and export results, plots, and machine info.

        - Returns :
            - 0 on success, 1 if any experiment raised an exception
    """

    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--demo", action="store_true", help="run the self-check")
    parser.add_argument("--group", action="append", help="filter to specific experiment group(s)")
    parser.add_argument(
        "--output",
        type=Path,
        default=helpers.BASE_DIR,
        help="directory receiving results/ and figures/",
    )
    args = parser.parse_args(argv)

    if args.demo:
        experiments = _demo_experiments()
    elif args.group:
        allowed = set(args.group)
        experiments = [e for e in EXPERIMENTS if e.group in allowed]
    else:
        experiments = EXPERIMENTS
    if not experiments:
        print("No experiments registered. Use --demo to check the harness.")
        return 0

    results_dir, figures_dir = args.output / "results", args.output / "figures"
    groups: dict[str, list[dict]] = {}
    failed = False

    #* run each experiment without letting one crash kill the whole batch
    for experiment in experiments:
        try:
            groups.setdefault(experiment.group, []).extend(
                run_experiment(experiment, args.seed)
            )
        except Exception as error:
            failed = True
            print(f"FAILED {experiment.algorithm}: {error!r}", file=sys.stderr)

    for group, rows in groups.items():
        for path in report(group, rows, results_dir, figures_dir):
            print("saved", path)

    results_dir.mkdir(parents=True, exist_ok=True)
    spec = results_dir / f"machine_{datetime.now():%Y%m%d_%H%M%S_%f}.json"
    spec.write_text(json.dumps(machine_info(), indent=2), encoding="utf-8")
    print("saved", spec)

    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
