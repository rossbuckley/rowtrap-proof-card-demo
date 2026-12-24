# Rowtrap Proof Card demo

A small Flask and PostgreSQL app. In GitHub Actions, [Rowtrap](https://github.com/rossbuckley/rowtrap) [v1.4.3](https://github.com/rossbuckley/rowtrap/releases/tag/v1.4.3) checks its new migrations for dangerous locks and its tests for N+1 queries.

[Pull request #1](https://github.com/rossbuckley/rowtrap-proof-card-demo/pull/1), checked by Rowtrap v1.4.1, has two commits:

1. The first adds an N+1 query to `GET /orders`. The tests pass, but Rowtrap fails the check.
2. The second loads the same data with one batched query. The check passes.

## How the check works

On every pull request, [the workflow](.github/workflows/rowtrap.yml):

1. Applies the base branch's [migrations](migrations) with [`migrate.py`](migrate.py), so that the tables already exist.
2. Runs the new migrations and the tests behind Rowtrap: `rowtrap ci-gate --block-unsafe-ddl -- sh -c "python migrate.py && pytest -q"`.
3. Posts Rowtrap's report to the pull request as a new comment, exactly as Rowtrap wrote it, and uploads the structured `gate.json` report as an artifact.

## Green tests, two hidden regressions

This **constructed local example** combines Rowtrap with [Tookliberties](https://github.com/rossbuckley/tookliberties). The task is to add order items while keeping the ten newest orders and existing tests. The planted change returns the oldest orders, rewrites the expectation to match, and fetches items once per order. The tests pass. Tookliberties flags the changed test against the request; Rowtrap catches the N+1. A second version preserves the original expectation and batches the item query. The script runs both gates on both versions and checks their exit codes.

You need Python with this repository's `requirements.txt`, Git, Rowtrap v1.4.3, Tookliberties v0.7.0, and a **new, empty, disposable PostgreSQL database**. The script creates tables and inserts data in that database; it refuses to run if it finds existing tables in its public schema. It does not remove the data afterwards. It makes a temporary Git repository and does not change your checkout.

For example, after installing the requirements and downloading both tools:

```bash
python examples/green-tests/run.py \
  --rowtrap /path/to/rowtrap \
  --tookliberties /path/to/tookliberties \
  --database-url 'postgresql://postgres:postgres@127.0.0.1:5432/disposable_demo'
```

In one local run, the planted version passed two tests, Tookliberties reported the changed test, and Rowtrap reported ten child queries in one N+1 chain. The fixed version passed three tests and both gates. This demonstrates these particular signals, not that either tool finds every regression or proves correctness.
