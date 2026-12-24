# Rowtrap Proof Card demo

A small Flask and PostgreSQL app, with [Rowtrap](https://github.com/rossbuckley/rowtrap) [v1.4.3](https://github.com/rossbuckley/rowtrap/releases/tag/v1.4.3) checking its tests for N+1 queries in GitHub Actions.

The [open pull request](https://github.com/rossbuckley/rowtrap-proof-card-demo/pulls) has two commits:

1. The first adds an N+1 query to `GET /orders`. The tests pass, but Rowtrap fails the check.
2. The second loads the same data with one batched query. The check passes.

After each run, [the workflow](.github/workflows/rowtrap.yml) posts Rowtrap's report to the pull request as a new comment, exactly as Rowtrap wrote it.
The workflow also uploads the structured `gate.json` report as an artifact.
