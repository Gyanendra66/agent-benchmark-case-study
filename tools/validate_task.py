#!/usr/bin/env python3
"""Grade a benchmark task in Docker with networking turned off.

Each run starts a new container from the task image. The tests are copied in
only after the code change is applied, so the solver could never see them.

Usage:
  python3 tools/validate_task.py IMAGE TASK_DIR OUT_DIR empty reference [NAME=PATCH ...]

  empty       leaves the code untouched, so it must get reward 0
  reference   runs solution/solve.sh, so it must get reward 1
  NAME=PATCH  applies the code change from one AI attempt

Exits with 1 if a run breaks, or if empty or reference gets the wrong reward.
"""
import concurrent.futures
import json
import pathlib
import subprocess
import sys
import uuid

EXPECTED = {"empty": "0", "reference": "1"}


def docker(*args, stdin=None, check=True):
    done = subprocess.run(["docker", *args], input=stdin, capture_output=True, timeout=4000)
    output = (done.stdout + done.stderr).decode(errors="replace")
    if check and done.returncode != 0:
        raise RuntimeError(f"docker {args[0]} failed: {output[-1000:]}")
    return output


def grade(image, task, out, spec):
    """Run one case and return its reward."""
    name, _, patch = spec.partition("=")
    if name not in EXPECTED and not patch:
        raise ValueError(f"{name}: give a patch file, as NAME=PATCH")
    container = f"validate-{name}-{uuid.uuid4().hex[:8]}"
    logs = out / name
    logs.mkdir()
    try:
        docker("run", "-d", "--network", "none", "--name", container, image, "sleep", "9000")
        if name == "reference":
            docker("cp", str(task / "solution"), f"{container}:/solution")
            docker("exec", container, "bash", "/solution/solve.sh")
        elif patch:
            docker("exec", "-i", container, "git", "apply", "-",
                   stdin=pathlib.Path(patch).read_bytes())
        docker("cp", str(task / "tests"), f"{container}:/tests")
        log = docker("exec", container, "bash", "/tests/test.sh", check=False)
        (logs / "test.log").write_text(log)
        docker("cp", f"{container}:/logs/verifier/reward.txt", str(logs / "reward.txt"))
        return {"run": name, "reward": (logs / "reward.txt").read_text().strip()}
    except Exception as error:
        return {"run": name, "error": str(error)}
    finally:
        docker("rm", "-f", container, check=False)


def problems(results):
    """List the runs that broke or got a reward they should not get."""
    found = []
    for result in results:
        want = EXPECTED.get(result["run"])
        if "error" in result:
            found.append(f"{result['run']}: {result['error']}")
        elif want is not None and result["reward"] != want:
            found.append(f"{result['run']}: reward {result['reward']}, expected {want}")
    return found


def main(argv):
    if len(argv) < 4:
        sys.exit(__doc__)
    image, task, out, specs = argv[0], pathlib.Path(argv[1]), pathlib.Path(argv[2]), argv[3:]
    out.mkdir(parents=True)
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        results = list(pool.map(lambda spec: grade(image, task, out, spec), specs))
    (out / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    for result in results:
        print(f"{result['run']}: reward {result.get('reward', 'none')}")
    found = problems(results)
    for problem in found:
        print("PROBLEM", problem)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
