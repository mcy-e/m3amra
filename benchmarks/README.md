# Benchmarking subsystem

Run everything from the folder that contains `benchmarks/`.

    pip install -r benchmarks/requirements.txt
    python -m unittest benchmarks.test_benchmarks -v
    python -m benchmarks.run_all            # registered experiments (none yet)
    python -m benchmarks.run_all --demo     # harness self-check
    python -m benchmarks.run_all --demo --seed 7 --output some/dir

## Files
| File | Purpose |
|---|---|
| `__init__.py` | Makes the folder a package |
| `helpers.py` | Shared utilities |
| `run_all.py` | Experiment registry, runner, reports |
| `test_benchmarks.py` | Unit tests |
| `requirements.txt` | Matplotlib |
| `results/` | `*_raw.csv`, `*_summary.csv`, `machine_*.json` |
| `figures/` | `*_loglog.png`, `*_semilog.png`, `*_hist.png` |

## helpers.py
| Function | Parameters | Returns |
|---|---|---|
| `time_function` | `func`, `repeats=5`, `warmup=1`, `setup=None` | `TimingResult(times, results)`, times in seconds |
| `set_seed` | `seed=42` | private `Random`; also seeds global `random` |
| `derive_seed` | `base_seed, *labels` | stable integer seed |
| `make_instance_rng` | `base_seed, *labels` | `Random` seeded from `derive_seed` |
| `write_csv` | `filename, rows, headers=None, directory` | path written (suffixed if taken) |
| `mean` | `values` | float |
| `sample_std` | `values` (2+) | float |
| `mean_ci95` | `values` (2+) | `(low, high)` |
| `proportion_ci95` | `successes, n` | `(low, high)`, clipped to [0, 1] |
| `plot_loglog`, `plot_semilog` | `series={label: (x, y)}, filename, title, xlabel, ylabel, directory` | path |
| `plot_histogram` | `values, filename, title, xlabel, ylabel, bins, directory` | path |

Invalid input raises `ValueError` or `TypeError`.

## run_all.py
- `Experiment(group, algorithm, sizes, make_input, run, metrics, repeats=30, same_input=False)`
- `run_experiment(experiment, seed)` returns raw rows.
- `report(group, rows, results_dir, figures_dir)` returns saved paths.
- `machine_info()` returns the current machine's specifications.
- `main(argv)` returns the exit code (1 if an experiment failed).

## Integrating a module
Once a module exists, import it in `run_all.py` and append to `EXPERIMENTS`.
The names below are placeholders, not an assumed interface:

    EXPERIMENTS.append(Experiment(
        group="mst", algorithm="kruskal", sizes=(100, 200, 400),
        make_input=lambda n, rng: (your_graph_generator(n, rng),),
        run=your_kruskal,
        metrics=lambda result: {"comparisons": result.comparisons}))

- B and D: give competing algorithms the same `group` and `make_input`.
- F1: `repeats=1000, same_input=True`; the algorithm should draw from `random`.
- F2: call `proportion_ci95(late_count, trials)` on the simulation counts.
- F3: `repeats=30` or more; return tour length through `metrics`.
- F4: generate the network inside `make_input` using the supplied `rng`.

## Limits
- The runner copies top-level lists, dicts and sets (shallow) before each run.
  An algorithm that mutates nested data or custom objects must copy them itself.
- Each trial does one warm-up plus one timed run, so `run` executes twice.
- Very fast functions (microseconds) are dominated by timer noise.
- The 1.96 intervals are approximate for small N.
