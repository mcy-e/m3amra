"""
    Shared benchmarking utilities: timing, seeding, CSV, statistics, and plotting.
"""

#& Imports
from __future__ import annotations

import csv
import hashlib
import math
import random
import statistics
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Sequence

from matplotlib.figure import Figure


#! Paths and Constants
BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"
FIGURES_DIR = BASE_DIR / "figures"
Z_95 = 1.96

Series = Mapping[str, tuple[Sequence[float], Sequence[float]]]


@dataclass(frozen=True)
class TimingResult:

    """
        Container for measured runtimes and their return values.

        - Fields :
            - times: list of elapsed seconds per measured run
            - results: list of values returned by each measured run
    """

    times: list[float]
    results: list[Any]


#! Timing and Seeding
def time_function(func: Callable[..., Any], *, repeats: int = 5, warmup: int = 1, setup: Callable[[], tuple] | None = None) -> TimingResult:

    """
        Measure function runtime with a monotonic clock after warm-up runs.

        - Inputs :
            - func: callable to benchmark
            - repeats: number of timed runs (at least 1)
            - warmup: number of untimed warm-up runs (at least 1)
            - setup: optional callable returning fresh positional args per call

        - Returns :
            - TimingResult holding seconds per run and return values

        - Errors :
            - TypeError if func/setup are not callable or counts are not ints
            - ValueError if repeats or warmup is less than 1
    """

    #* guard against bad callables or non-integer counts
    if not callable(func) or (setup is not None and not callable(setup)):
        raise TypeError("func and setup must be callable")
    for name, value in (("repeats", repeats), ("warmup", warmup)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} must be an integer")
        if value < 1:
            raise ValueError(f"{name} must be at least 1")

    def arguments() -> tuple:
        return setup() if setup else ()

    #* wake up caches/JIT before the real clock starts ticking
    for _ in range(warmup):
        func(*arguments())

    #* run the timed repetitions
    times, results = [], []
    for _ in range(repeats):
        args = arguments()
        start = time.perf_counter()
        result = func(*args)
        times.append(time.perf_counter() - start)
        results.append(result)

    return TimingResult(times, results)


def set_seed(seed: int = 42) -> random.Random:

    """
        Seed the global random module and return a private Random instance.

        - Inputs :
            - seed: integer seed

        - Returns :
            - private random.Random(seed)
    """

    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed must be an integer")
    random.seed(seed)
    return random.Random(seed)


def derive_seed(base_seed: int, *labels: object) -> int:

    """
        Derive a deterministic integer seed from a base seed and labels.

        - Inputs :
            - base_seed: root seed for the experiment
            - labels: extra tags (module, n, trial) to keep streams independent

        - Returns :
            - stable 64-bit integer seed (unlike Python's salted hash())
    """

    text = repr((base_seed, *labels)).encode("utf-8")
    return int.from_bytes(hashlib.sha256(text).digest()[:8], "big")


def make_instance_rng(base_seed: int, *labels: object) -> random.Random:

    """
        Create an isolated Random generator for one experiment slice.

        - Inputs :
            - base_seed: root seed
            - labels: identifiers for this slice

        - Returns :
            - private random.Random seeded via derive_seed
    """

    return random.Random(derive_seed(base_seed, *labels))


#! CSV Export
def _unused_path(path: Path) -> Path:

    """
        Return path if free, otherwise append _1, _2, ... so nothing gets clobbered.
    """

    candidate, counter = path, 0
    while candidate.exists():
        counter += 1
        candidate = path.with_name(f"{path.stem}_{counter}{path.suffix}")
    return candidate


def write_csv(filename: str | Path,rows: Iterable[Mapping[str, Any]],headers: Sequence[str] | None = None,directory: str | Path = RESULTS_DIR,) -> Path:

    """
        Write row dicts to a brand-new CSV file without overwriting existing files.

        - Inputs :
            - filename: target CSV name
            - rows: non-empty iterable of row dictionaries
            - headers: optional column order (defaults to keys in order of appearance)
            - directory: output folder

        - Returns :
            - Path to the written CSV file
    """

    rows = list(rows)
    if not rows:
        raise ValueError("rows must not be empty")

    #* collect headers and reject rows with mystery keys
    fields = list(headers) if headers else list(dict.fromkeys(k for r in rows for k in r))
    extra = {k for r in rows for k in r} - set(fields)
    if not fields or extra:
        raise ValueError(f"invalid headers; unlisted keys: {sorted(extra)}")

    path = Path(directory) / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path = _unused_path(path)

    #* open with "x" so an accidental race still refuses to overwrite
    with path.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    return path


#! Statistics
def _finite(values: Iterable[float], minimum: int = 1) -> list[float]:

    """
        Convert values to floats and verify count and finiteness.
    """

    data = [float(v) for v in values]
    if len(data) < minimum:
        raise ValueError(f"need at least {minimum} value(s), got {len(data)}")
    if not all(math.isfinite(v) for v in data):
        raise ValueError("values must be finite")
    return data


def mean(values: Iterable[float]) -> float:

    """
        Compute the arithmetic mean of a non-empty collection of finite numbers.
    """

    return statistics.fmean(_finite(values))


def sample_std(values: Iterable[float]) -> float:

    """
        Compute sample standard deviation (N - 1 denominator; needs 2+ values).
    """

    return statistics.stdev(_finite(values, 2))


def mean_ci95(values: Iterable[float]) -> tuple[float, float]:

    """
        Compute the 95 percent confidence interval for a sample mean.

        - Returns :
            - (low, high) = mean +/- 1.96 * s / sqrt(N)
    """

    data = _finite(values, 2)
    centre = mean(data)
    half = Z_95 * sample_std(data) / math.sqrt(len(data))
    return centre - half, centre + half


def proportion_ci95(successes: int, n: int) -> tuple[float, float]:

    """
        Compute the 95 percent Wald confidence interval for a proportion (for F2).

        - Inputs :
            - successes: number of positive outcomes (0 <= successes <= n)
            - n: total number of trials (n >= 1)

        - Returns :
            - (low, high) clipped to [0.0, 1.0]
    """

    for value in (successes, n):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError("successes and n must be integers")
    if n < 1 or not 0 <= successes <= n:
        raise ValueError("require n >= 1 and 0 <= successes <= n")

    p = successes / n
    half = Z_95 * math.sqrt(p * (1 - p) / n)
    return max(0.0, p - half), min(1.0, p + half)


#! Plotting
def _save(figure: Figure, filename: str, directory: str | Path) -> Path:

    """
        Tight-layout and save a matplotlib Figure to disk without overwriting.
    """

    path = Path(directory) / filename
    path.parent.mkdir(parents=True, exist_ok=True)
    path = _unused_path(path)
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    return path


def _line_plot(series: Series, filename: str, title: str, xlabel: str, ylabel: str, directory: str | Path, loglog: bool) -> Path:

    """
        Shared helper for log-log and semi-log line plots.
    """

    if not series:
        raise ValueError("series must not be empty")

    figure = Figure(figsize=(7, 4.5))
    axes = figure.subplots()

    #* validate positive values because log(<=0) is math sadness
    for label, (xs, ys) in series.items():
        x, y = _finite(xs), _finite(ys)
        if len(x) != len(y):
            raise ValueError(f"{label}: x and y lengths differ")
        if min(y) <= 0 or (loglog and min(x) <= 0):
            raise ValueError(f"{label}: log axes require positive values")
        axes.plot(x, y, marker="o", label=label)

    if loglog:
        axes.set_xscale("log")
    axes.set_yscale("log")
    axes.set(title=title, xlabel=xlabel, ylabel=ylabel)
    axes.grid(True, which="both", alpha=0.3)
    axes.legend()

    return _save(figure, filename, directory)


def plot_loglog(series: Series, filename: str, *, title: str, xlabel: str, ylabel: str, directory: str | Path = FIGURES_DIR) -> Path:

    """
        Save a log-log plot (use to check polynomial slopes like O(n log n)).
    """

    return _line_plot(series, filename, title, xlabel, ylabel, directory, True)


def plot_semilog(series: Series,filename: str,*,title: str,xlabel: str,ylabel: str,directory: str | Path = FIGURES_DIR,) -> Path:

    """
        Save a semi-log plot (linear x, log y; use for exponential growth).
    """

    return _line_plot(series, filename, title, xlabel, ylabel, directory, False)


def plot_histogram(values: Iterable[float], filename: str, *, title: str, xlabel: str, ylabel: str = "Frequency (runs)", bins: int | str = "auto", directory: str | Path = FIGURES_DIR) -> Path:

    """
        Save a histogram of finite values with a dashed red mean line.
    """

    data = _finite(values)
    if isinstance(bins, int) and bins < 1:
        raise ValueError("bins must be at least 1")

    figure = Figure(figsize=(7, 4.5))
    axes = figure.subplots()
    axes.hist(data, bins=bins, edgecolor="black")
    axes.axvline(mean(data), color="red", linestyle="--", label="mean")
    axes.set(title=title, xlabel=xlabel, ylabel=ylabel)
    axes.legend()

    return _save(figure, filename, directory)
