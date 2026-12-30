import random
import unittest
from module_b.interval_scheduling import interval_scheduling
from module_b.fractional_knapsack import fractional_knapsack
from module_b.mst import mst_kruskal, mst_prim
from module_b import counter_examples as ce


def brute_intervals(intervals):
    best = 0
    for mask in range(1 << len(intervals)):
        chosen = [intervals[i] for i in range(len(intervals)) if mask >> i & 1]
        ok = all(a[1] <= b[0] or b[1] <= a[0]
                 for k, a in enumerate(chosen) for b in chosen[k + 1:])
        if ok:
            best = max(best, len(chosen))
    return best


class TestModuleB(unittest.TestCase):
    def test_intervals_against_brute_force(self):
        rng = random.Random(1)
        for t in range(100):
            data = []
            for i in range(rng.randint(0, 8)):
                s = rng.randint(0, 10)
                data.append((s, s + rng.randint(1, 5)))
            self.assertEqual(len(interval_scheduling(data)[0]), brute_intervals(data))

    def test_intervals_touching_and_bad(self):
        self.assertEqual(interval_scheduling([(0, 1), (1, 2)])[0], [0, 1])
        self.assertRaises(ValueError, interval_scheduling, [(3, 1)])

    def test_fractional(self):
        (total, picked), _ = fractional_knapsack([10, 20, 30], [60, 100, 120], 50)
        self.assertAlmostEqual(total, 240)
        self.assertEqual(fractional_knapsack([], [], 5)[0], (0.0, []))
        self.assertRaises(ValueError, fractional_knapsack, [0], [1], 5)

    def test_kruskal_equals_prim(self):
        rng = random.Random(2)
        for t in range(100):
            n = rng.randint(1, 10)
            edges = [(i, rng.randrange(i), rng.randint(1, 9)) for i in range(1, n)]
            for i in range(n):
                for j in range(i + 1, n):
                    if rng.random() < 0.4:
                        edges.append((i, j, rng.randint(1, 9)))
            self.assertEqual(mst_kruskal(n, edges)[0][1], mst_prim(n, edges)[0][1])

    def test_mst_edge_cases(self):
        for f in (mst_kruskal, mst_prim):
            self.assertEqual(f(0, [])[0], ([], 0.0))
            self.assertEqual(f(1, [])[0], ([], 0.0))
            self.assertRaises(ValueError, f, 3, [(0, 1, 1)])

    def test_counter_examples(self):
        for example, key in ((ce.knapsack_greedy_counterexample(), "greedy"),
                             (ce.weighted_interval_greedy_counterexample(), "greedy_by_earliest_finish")):
            self.assertLess(example[key]["value"], example["optimal"]["value"])
        for f in (ce.measure_greedy_gaps, ce.measure_interval_gaps):
            self.assertLessEqual(max(f(100, 3)["ratios"]), 1.0)


if __name__ == "__main__":
    unittest.main()
