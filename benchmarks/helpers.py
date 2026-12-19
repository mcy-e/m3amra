"""Shared benchmark timing, statistics, and plotting stubs."""

from pathlib import Path
from typing import Any, Callable


def measure_runtime(
    func: Callable[..., Any],
    *args: Any,
    warmup: int = 1,
    repeats: int = 1,
    **kwargs: Any,
) -> dict[str, Any]:
    """Measure function runtime using a monotonic clock with warm-up."""
    # TODO :: implement timing helper
    pass


def summarize_samples(values: list[float]) -> dict[str, float]:
    """Compute mean, standard deviation, and 95 percent confidence interval."""
    # TODO :: implement summary statistics helper
    pass


def save_results_json(results: dict[str, Any], path: Path) -> None:
    """Save benchmark results to a JSON file."""
    # TODO :: implement results export
    pass


def save_figure(fig: Any, path: Path) -> None:
    """Save a matplotlib figure to disk."""
    # TODO :: implement figure export
    pass
