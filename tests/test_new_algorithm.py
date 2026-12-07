import unittest

from algorithms.new_algorithm import INF, base_case, new_algorithm


class NewAlgorithmTests(unittest.TestCase):
    def test_base_case_returns_exclusive_cutoff(self):
        graph = {"s": [("a", 0), ("b", 3)], "a": [("b", 1)]}
        distances = {"s": 0}
        predecessors = {}
        self.assertEqual(
            base_case(graph, distances, predecessors, 3, {"s"}, 1),
            (1, {"s", "a"}),
        )
        self.assertEqual(distances["b"], 1)
        self.assertEqual(predecessors["b"], "a")

    def test_zero_weight_cycle_and_unreachable_vertex(self):
        graph = {
            "s": [(1, 0), ("end", 9)],
            1: [(2, 0)],
            2: [(1, 0), ("end", 2)],
            "unreachable": [],
        }
        self.assertEqual(
            new_algorithm(graph, "s"),
            {"s": 0, 1: 0, 2: 0, "end": 2, "unreachable": INF},
        )

    def test_isolated_source(self):
        self.assertEqual(new_algorithm({"s": []}, "s"), {"s": 0})

    def test_negative_weights_are_rejected(self):
        with self.assertRaises(ValueError):
            new_algorithm({"s": [("t", -1)]}, "s")
