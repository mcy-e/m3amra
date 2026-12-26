"""
    Unit tests for the benchmarking subsystem.
"""

#& Imports
from __future__ import annotations

import csv
import math
import tempfile
import unittest
from pathlib import Path

from benchmarks import helpers, run_all


#! Timing and Seeding Tests
class TestTimingAndSeeds(unittest.TestCase):

    """
        Verify warm-up/repeat timing behavior, validation, and seed derivation.
    """

    def test_time_function_runs_warmup_and_repeats(self) -> None:
        calls = 0

        def work(value: int) -> int:
            nonlocal calls
            calls += 1
            return value * 2

        #* 2 warmups + 3 timed runs should equal 5 total calls
        result = helpers.time_function(
            work,
            repeats=3,
            warmup=2,
            setup=lambda: (21,),
        )
        self.assertEqual(calls, 5)
        self.assertEqual(len(result.times), 3)
        self.assertEqual(result.results, [42, 42, 42])
        self.assertTrue(all(t >= 0.0 for t in result.times))

    def test_time_function_validation(self) -> None:
        with self.assertRaises(TypeError):
            helpers.time_function("not_callable")
        with self.assertRaises(ValueError):
            helpers.time_function(lambda: 1, repeats=0)
        with self.assertRaises(ValueError):
            helpers.time_function(lambda: 1, warmup=0)

    def test_derive_seed_is_deterministic(self) -> None:
        s1 = helpers.derive_seed(42, "mst", 100, 0)
        s2 = helpers.derive_seed(42, "mst", 100, 0)
        s3 = helpers.derive_seed(42, "mst", 100, 1)
        self.assertEqual(s1, s2)
        self.assertNotEqual(s1, s3)


#! Stats and CSV Tests
class TestStatsAndCsv(unittest.TestCase):

    """
        Verify summary statistics, confidence intervals, and safe CSV writes.
    """

    def test_mean_std_and_ci95(self) -> None:
        values = [10.0, 12.0, 14.0, 16.0]
        self.assertAlmostEqual(helpers.mean(values), 13.0)
        self.assertAlmostEqual(helpers.sample_std(values), math.sqrt(20.0 / 3.0))
        low, high = helpers.mean_ci95(values)
        self.assertLess(low, 13.0)
        self.assertGreater(high, 13.0)

    def test_proportion_ci95_bounds(self) -> None:
        low, high = helpers.proportion_ci95(0, 100)
        self.assertEqual((low, high), (0.0, 0.0))
        low2, high2 = helpers.proportion_ci95(100, 100)
        self.assertEqual((low2, high2), (1.0, 1.0))
        with self.assertRaises(ValueError):
            helpers.proportion_ci95(5, 4)

    def test_write_csv_never_overwrites(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            rows = [{"n": 10, "time": 0.1}, {"n": 20, "time": 0.2}]

            #* writing the same filename twice should produce two distinct paths
            p1 = helpers.write_csv("out.csv", rows, directory=tmp_dir)
            p2 = helpers.write_csv("out.csv", rows, directory=tmp_dir)
            self.assertNotEqual(p1, p2)
            self.assertTrue(p1.exists() and p2.exists())

            with p1.open(encoding="utf-8") as handle:
                loaded = list(csv.DictReader(handle))
            self.assertEqual(len(loaded), 2)


#! Plotting and Runner Tests
class TestPlotsAndRunner(unittest.TestCase):

    """
        Verify matplotlib figure exports and end-to-end --demo CLI run.
    """

    def test_plot_helpers_create_pngs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            series = {"algo": ([10, 100], [0.01, 0.1])}
            p1 = helpers.plot_loglog(
                series,
                "loglog.png",
                title="Log-log",
                xlabel="n",
                ylabel="t",
                directory=tmp_dir,
            )
            p2 = helpers.plot_semilog(
                series,
                "semilog.png",
                title="Semi-log",
                xlabel="n",
                ylabel="t",
                directory=tmp_dir,
            )
            p3 = helpers.plot_histogram(
                [1.0, 2.0, 2.5, 3.0],
                "hist.png",
                title="Hist",
                xlabel="ms",
                directory=tmp_dir,
            )
            for path in (p1, p2, p3):
                self.assertTrue(path.exists())
                self.assertGreater(path.stat().st_size, 0)

    def test_run_all_demo_to_temp_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            code = run_all.main(["--demo", "--seed", "7", "--output", tmp])
            self.assertEqual(code, 0)
            out = Path(tmp)
            self.assertTrue(list((out / "results").glob("*_raw.csv")))
            self.assertTrue(list((out / "results").glob("*_summary.csv")))
            self.assertTrue(list((out / "results").glob("machine_*.json")))
            self.assertTrue(list((out / "figures").glob("*.png")))


if __name__ == "__main__":
    unittest.main()
