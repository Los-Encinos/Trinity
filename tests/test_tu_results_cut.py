"""Small editorial aggregation checks; no model fitting or scientific runner."""

import importlib.util
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "cut_extract", Path(__file__).parents[1] / "publication/tu/results_20261114_v001/extract.py"
)
edition = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(edition)


class EditorialUnits(unittest.TestCase):
    def rows(self):
        return [
            {
                "condition": "case",
                "control": "method",
                "instance": "0",
                "profile": "profile",
                "status": "COMPLETED_VALID",
                "logical_hash": "same",
                "repeat": str(i),
                "wall_s": str(i + 1),
                "success": "False",
                "correct": "True",
            }
            for i in range(3)
        ]

    def test_repeats_remain_nested_and_booleans_preserved(self):
        units = edition.instance_means(self.rows())
        self.assertEqual(len(units), 1)
        self.assertEqual(units[0]["wall_s"], 2)
        self.assertEqual(units[0]["success"], 0)
        self.assertEqual(units[0]["correct"], 1)

    def test_incomplete_repetitions_not_smaller_sample(self):
        with self.assertRaisesRegex(ValueError, "incomplete"):
            edition.instance_means(self.rows()[:2])

    def test_changed_scientific_hash_rejected(self):
        rows = self.rows()
        rows[-1]["logical_hash"] = "different"
        with self.assertRaisesRegex(ValueError, "unstable"):
            edition.instance_means(rows)


if __name__ == "__main__":
    unittest.main()
