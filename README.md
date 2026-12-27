# When every AI attempt fails, check the test

This is a case study from a coding task I built to test AI agents. It includes two small Python tools and an example you can run.

## The task

The agent works in [RocksDB](https://github.com/facebook/rocksdb), a large C++ storage engine. It must add range deletes to transactions, so that one call removes every key between two keys. The change has to work with savepoints, rollbacks, two-phase commit and several write policies.

A solution is graded by 68 feature tests and 13 regression tests. It earns a reward of 1 only if all 81 pass.

## What went wrong

I graded six AI attempts, and none passed. That looked like a good, hard task.

| Attempt | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Feature tests passed, out of 68 | 63 | 63 | 65 | 65 | 65 | 62 |

But all six attempts failed the same three tests. Those tests covered this situation:

1. Transaction Y writes key `b` and keeps its lock on it.
2. Transaction X asks to delete a range that includes `b`.
3. Y commits.

The tests expected step 2 to succeed. The task said that a range delete should handle conflicts like any other write, so waiting for the lock and timing out was also correct. The tests rejected a valid solution.

## The fix

The tests now accept a timeout or a "busy" result in step 2. They then roll X back, check that Y's value of `b` survives, and try the delete again. Losing Y's value is still a failure.

I graded four attempts again. Attempts 1 and 2 were left out because they used an older version of the task description.

| Attempt | 3 | 4 | 5 | 6 |
|---|---|---|---|---|
| Feature tests passed, out of 68 | 65 | 68 | 68 | 68 |

Three attempts now passed everything. Attempt 3 still failed because it had a real bug: it lost Y's write. The task was fair, but easier than I wanted.

## How the task was checked

| Run | Regression tests | Feature tests | Reward |
|---|---|---|---|
| Original code | 13 of 13 | 0 of 68 | 0 |
| Reference solution | 13 of 13 | 68 of 68 | 1 |

Both runs gave the same results on x86 and ARM in [Harbor](https://github.com/harbor-framework/harbor), a tool for running agent tasks. Grading happens in a separate container with no network access.

## Try the tools

`audit_failures.py` lists the tests that every attempt failed:

```bash
python3 tools/audit_failures.py results/before_fix.json
```

`validate_task.py` grades a task in Docker. The example is a tiny Python task with one wrong attempt:

```bash
docker build -t example-task example/environment
python3 tools/validate_task.py example-task example out empty reference wrong_tie=example/attempts/wrong_tie.patch
```

The empty run and the wrong attempt get 0, and the reference gets 1.

Run the unit tests with `python3 -m unittest discover -s tests`.

## What is here

- `task/`: the settings and Dockerfile of the RocksDB task
- `results/`: the feature tests that each attempt failed, before and after the fix
- `tools/`: the two Python tools
- `example/`: the small task you can run

The RocksDB tests and reference solution are not published, because agents could then learn the answers. The Dockerfile in `task/` also needs a source archive that is not included, so it won't build on its own.

## How I used AI

I directed AI coding agents (Claude Code and OpenAI Codex). They wrote most of the code, including the reference solution, the tests and the tools here. I made the decisions about the task and checked the work through tests and independent runs.

## License

The tools and example are under the [MIT License](LICENSE). RocksDB has its own license.
