import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

from audit_failures import audit, report
from validate_task import problems


def load(name):
    return json.loads((ROOT / "results" / name).read_text())


class AuditTest(unittest.TestCase):
    def test_before_fix_no_attempt_passes_and_three_tests_are_flagged(self):
        result = audit(load("before_fix.json"))
        self.assertEqual(list(result["passed"].values()), [63, 63, 65, 65, 65, 62])
        self.assertEqual(result["full_passes"], 0)
        self.assertEqual(len(result["failed_by_all"]), 3)

    def test_after_fix_three_attempts_pass_and_nothing_is_flagged(self):
        result = audit(load("after_fix.json"))
        self.assertEqual(list(result["passed"].values()), [65, 68, 68, 68])
        self.assertEqual(result["full_passes"], 3)
        self.assertEqual(result["failed_by_all"], [])

    def test_report_names_the_test_to_check(self):
        text = report({"total_tests": 2, "attempts": {"a": ["x", "y"], "b": ["y"]}})
        self.assertIn("  y", text)
        self.assertNotIn("  x", text)

    def test_no_attempts_is_an_error(self):
        with self.assertRaises(ValueError):
            audit({"total_tests": 1, "attempts": {}})


class ValidateTest(unittest.TestCase):
    def test_correct_rewards_have_no_problems(self):
        runs = [{"run": "empty", "reward": "0"}, {"run": "reference", "reward": "1"},
                {"run": "attempt", "reward": "0"}]
        self.assertEqual(problems(runs), [])

    def test_empty_run_that_passes_is_a_problem(self):
        self.assertEqual(len(problems([{"run": "empty", "reward": "1"}])), 1)

    def test_broken_run_is_a_problem(self):
        self.assertEqual(len(problems([{"run": "attempt", "error": "no patch"}])), 1)


if __name__ == "__main__":
    unittest.main()
