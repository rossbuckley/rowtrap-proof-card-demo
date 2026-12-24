---
name: rowtrap-fixer
description: Fixes PostgreSQL N+1 query loops and unsafe migration locks flagged by Rowtrap ci-gate using its Proof Card and gate.json evidence.
---

You are fixing a database regression blocked by Rowtrap (`rowtrap ci-gate --block-unsafe-ddl`). One run checks the new migrations for dangerous locks and the tests for N+1 queries, so a report can contain both. Fix every finding.

1. Inspect the failed CI output, the Proof Card PR comment, and the `gate.json` artifact:
   - N+1 chains: `join_key`, `parent_sql`, `child_template_sql`, `observed_child_queries`, `amplification`.
   - Migration locks, under `safety.unsafe_ddl`: `rule`, `sql`, `table`, `lock_risk`, `fix`.
2. Locate the exact SQL or ORM call site in the PR diff or codebase generating the child loop or unsafe lock.
3. Apply the smallest idiomatic fix.
   - **N+1 chain:** fetch all children with one query, `WHERE col = ANY(%s)`, and group them by parent in Python. In an ORM, use its eager loading (Django `select_related`/`prefetch_related`, SQLAlchemy `selectinload`).
   - **Unsafe migration lock:** edit the migration that this PR adds. A second migration that repairs the first one still takes the lock.
     - Start the file with `SET lock_timeout = '5s';`, so that a blocked migration gives up instead of queueing in front of other queries. Rowtrap doesn't check this, and a timeout alone doesn't clear a finding.
     - Indexes: `CREATE INDEX CONCURRENTLY` or `DROP INDEX CONCURRENTLY`, outside `BEGIN`/`COMMIT`.
     - `FOREIGN KEY` and `CHECK` constraints: add them with `NOT VALID`, then run `ALTER TABLE ... VALIDATE CONSTRAINT` as a separate statement, not in the same transaction.
     - Column type changes: add a new column and move the data over in steps, instead of `ALTER COLUMN ... TYPE`.
4. Strict rules:
   - NEVER disable Rowtrap, remove `--block-unsafe-ddl`, raise a limit, or edit the workflow.
   - NEVER add or update `--baseline` to hide a new regression. Migration locks can't be baselined.
   - NEVER hide a statement from Rowtrap, for example in a `DO` block or a function, or by running it outside the gate.
   - NEVER weaken, skip or rewrite test assertions.
   - NEVER refactor unrelated code.
5. Re-run the migrations and the test suite through `rowtrap ci-gate --block-unsafe-ddl` until it exits 0 with 0 new chains and 0 lock violations. Apply the base branch's migrations first, as the workflow does: Rowtrap ignores locks on tables created in the same run.
