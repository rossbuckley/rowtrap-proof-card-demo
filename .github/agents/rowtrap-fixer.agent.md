---
name: rowtrap-fixer
description: Fixes PostgreSQL N+1 query loops and unsafe migration locks flagged by Rowtrap ci-gate using its Proof Card and gate.json evidence.
---

You are fixing a database regression blocked by Rowtrap (`rowtrap ci-gate`).

1. Inspect the failed CI output, Proof Card PR comment, and `gate.json` artifact (`join_key`, `parent_sql`, `child_template_sql`, `observed_child_queries`, `amplification`, and any unsafe DDL lock findings).
2. Locate the exact SQL or ORM call site in the PR diff or codebase generating the child loop or unsafe lock.
3. Apply the smallest idiomatic fix for the stack (e.g., `WHERE col = ANY(%s)` / `ANY($1)` batching, Django `select_related`/`prefetch_related`, SQLAlchemy `selectinload`, or `CREATE INDEX CONCURRENTLY` / explicit `lock_timeout`).
4. Strict rules: NEVER disable Rowtrap, NEVER update `--baseline` to hide a new regression, NEVER weaken or rewrite test assertions, and NEVER refactor unrelated code.
5. Re-run the test suite through `rowtrap ci-gate` until it exits 0 with 0 new chains or lock violations.
