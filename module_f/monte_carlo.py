
#? Monte Carlo late delivery estimation for task F2.

#& Imports
import math
import random
from typing import Any

from benchmarks.helpers import proportion_ci95


#& Sampling Helper
def _sample_edge(mean: float, std_dev: float, distribution: str, rng: random.Random, metrics: dict[str, Any]) -> float:

    #* Draw one simulated tt for a road seg.
    if distribution == "normal":
        draw = rng.gauss(mean, std_dev)
        if draw < 0.0:
            metrics["clamped_samples"] += 1
            return 0.0
        return draw

    if distribution == "log_normal":
        if std_dev == 0.0:
            return mean
        sigma_sq = math.log(1.0 + (std_dev * std_dev) / (mean * mean))
        mu = math.log(mean) - 0.5 * sigma_sq
        return rng.lognormvariate(mu, math.sqrt(sigma_sq))

    #* Expo ignores std and uses 1 over mean.
    return rng.expovariate(1.0 / mean)


#& Public Algorithm
def estimate_late_probability(edge_distributions: list[tuple[float, float]], deadline: float, num_trials: int, distribution: str, seed: int) -> tuple[dict[str, float], dict[str, Any]]:

    """
        Estimate probability of late delivery with a 95 percent confidence interval.
    """

    if not edge_distributions:
        raise ValueError("edge_distributions must not be empty")
    if isinstance(num_trials, bool) or not isinstance(num_trials, int) or num_trials <= 0:
        raise ValueError("num_trials must be a positive integer")
    if isinstance(deadline, bool) or not math.isfinite(deadline) or deadline <= 0.0:
        raise ValueError("deadline must be a positive finite number")

    dist_name = distribution.strip().lower()
    if dist_name not in {"normal", "log_normal", "exponential"}:
        raise ValueError(f"unsupported distribution: {distribution!r}")

    edges: list[tuple[float, float]] = []
    for m, s in edge_distributions:
        if (
            isinstance(m, bool)
            or isinstance(s, bool)
            or not (math.isfinite(m) and math.isfinite(s))
            or s < 0.0
        ):
            raise ValueError("edge parameters must be finite with std_dev >= 0")
        if dist_name in {"log_normal", "exponential"} and m <= 0.0:
            raise ValueError(f"{dist_name} requires mean > 0")
        edges.append((float(m), float(s)))

    rng = random.Random(seed)
    metrics: dict[str, Any] = {
        "num_trials": num_trials,
        "num_edges": len(edges),
        "late_count": 0,
        "clamped_samples": 0,
    }

    late_count = 0
    for _ in range(num_trials):
        total_time = 0.0
        for mean, std_dev in edges:
            total_time += _sample_edge(mean, std_dev, dist_name, rng, metrics)
        if total_time > deadline:
            late_count += 1

    metrics["late_count"] = late_count
    late_prob = late_count / num_trials
    lower_ci, higher_ci = proportion_ci95(late_count, num_trials)

    estimate = {
        "late_estimated_prob": late_prob,
        "lower_ci": lower_ci,
        "higher_ci": higher_ci,
        "width_ci": higher_ci - lower_ci,
    }
    return estimate, metrics