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
