#!/usr/bin/env python3
"""Find tests that every AI attempt failed.

When all attempts fail the same test, the test may be wrong. Review it
before calling the task hard.

Usage: python3 tools/audit_failures.py results/before_fix.json
"""
import json
import sys


def audit(data):
    """Return pass counts and the tests that every attempt failed."""
    total = data["total_tests"]
    failed = {name: set(tests) for name, tests in data["attempts"].items()}
    if not failed:
        raise ValueError("no attempts to audit")
    return {
        "passed": {name: total - len(tests) for name, tests in failed.items()},
        "full_passes": sum(1 for tests in failed.values() if not tests),
        "failed_by_all": sorted(set.intersection(*failed.values())),
    }


def report(data):
    result = audit(data)
    lines = [f"{name}: {count} of {data['total_tests']} passed"
             for name, count in result["passed"].items()]
    lines.append(f"Full passes: {result['full_passes']} of {len(result['passed'])}")
    if result["failed_by_all"]:
        lines.append("Every attempt failed these tests. Check that they are fair:")
        lines += [f"  {test}" for test in result["failed_by_all"]]
    else:
        lines.append("No test was failed by every attempt.")
    return "\n".join(lines)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1]) as f:
        print(report(json.load(f)))
