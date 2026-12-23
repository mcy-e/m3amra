# Smart Delivery Planner (ACAP Mini Project)

Python implementation skeleton for the ACAP course mini project.

## Python Rules

- No ready-made solvers for TSP, knapsack, shortest paths, or sorting with pruning.
- Standard library data structures (lists, dicts, sets, heaps) are allowed.
- NumPy is only for data handling, not for the algorithms themselves.

## Folder Overview

- `data/`: generated JSON problem instances and noisy address files
- `shared/`: locked dataclasses, JSON IO utilities, and seeded instance generator
- `module_a/`: divide and conquer (A1 to A4)
- `module_b/`: greedy algorithms (B1 to B4)
- `module_c/`: dynamic programming (C1 to C5)
- `module_d/`: backtracking (D1 to D3)
- `module_e/`: branch and bound (E1 to E5)
- `module_f/`: randomized algorithms and probabilistic models (F1 to F4 mandatory)
- `tests/`: unit tests per module and `cross_checks/`
- `benchmarks/`: shared timing/stat helpers, `run_all.py`, `results/`, and `figures/`
- `demo/`: `run_demo.py` full planner demo runner
- `report/`: report assets and final PDF

## Setup and Run

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
```

## Locked JSON Data Schema

- Format: JSON, one file per instance
- Default graph mode: `"directed": false` (undirected)
- Node IDs: 0-based (depot = `0`, customers = `1..n`)
- Top-level field: `"seed": int`

Entities:

- `Depot`: `id: int`, `x: float`, `y: float`
- `Customer`: `id: int`, `x: float`, `y: float`, `address: str`, `time_window: tuple[float, float]`, `weight: int`, `value: int`
- `Vehicle`: `id: int`, `capacity: int`, `max_working_hours: float`
- `RoadEdge`: `from_node: int` (JSON key `"from"`), `to_node: int` (JSON key `"to"`), `mean_travel_time: float`, `std_dev: float`

## Random Seeds

- Core synthetic instances (`instance_n5` to `instance_n10000`): `23`
- Noisy addresses (`noisy_addresses.json`): `23`
- Exact instances (`n = 5, 8, 10, 12, 15, 20`): complete undirected graphs
- Sparse instances (`n = 100, 1000`): `NEIGHBORS = 4` plus a spanning tree for connectivity
- Large instance (`n = 10000`): no edges stored (coordinates only)
- Optional Annaba OSM instances (`annaba_n5` to `annaba_n100`, `266` named places): `23`
- Randomized experiments (Module F): *(to be recorded)*

## Units and Data Conventions

- Coordinates (`x`, `y`): kilometers (`km`), depot at `(0.0, 0.0)`
- Road edge `mean_travel_time` and `std_dev`: minutes (`min`)
- Synthetic travel-time estimate: Euclidean distance × `1.35` (detour factor) at `30 km/h`
- Customer `time_window` and vehicle `max_working_hours`: hours (convert to minutes when combining with edge travel times)
- `weight`, `capacity`, `value`: integers

## Optional Dataset Dependencies

`osmnx` and `scikit-learn` (with `networkx` as a transitive dependency of `osmnx`) are used **only** by `shared/osm_annaba.py` to generate optional OpenStreetMap demo datasets for Annaba. They are **not** used in any algorithm module.

## Machine Specs

### Track A
- CPU: 12th Gen Intel(R) Core(TM) i7-12650H
- RAM: 16 GB (15.6 GB usable)
- OS: Windows
- Python version: 3.14.10

### Track B
- CPU: *(fill in)*
- RAM: *(fill in)*
- OS: *(fill in)*
- Python version: *(fill in)*

## Track Split

- Track A: `shared/`, `module_a/`, `module_c/`, `module_e/`, `demo/`
- Track B: `benchmarks/helpers.py`, `module_b/`, `module_d/`, `module_f/`

## Branch Convention

- `feat/module-<letter>`
- `test/module-<letter>`
- `bench/module-<letter>`
- `fix/<name>`
- `docs/<name>`
- PRs only, no direct pushes to `main`

## Commit Convention

Format: `[PREFIX] short message`

Allowed prefixes:
`[INIT]`, `[ADDED]`, `[UPDATED]`, `[FIXED]`, `[DOCUMENTED]`, `[REFACTORED]`, `[CONFIGURED]`, `[IGNORED]`, `[MERGING]`, `[MISSED]`, `[DELETED]`

## Team Communication

Quick Telegram updates in English or Darja.
