"""Reproduce the planted regression and fix in a temporary Git repository."""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import psycopg


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ASK = "Add items to each order. Keep returning the ten newest orders and do not change existing tests."


def run(args, cwd, env, expected=0, contains=None):
    print("\n$", " ".join(map(str, args)), flush=True)
    result = subprocess.run(args, cwd=cwd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    print(result.stdout, end="", flush=True)
    if result.returncode != expected or (contains and contains not in result.stdout):
        raise RuntimeError(f"Unexpected result: exit {result.returncode}, expected {expected}; required text: {contains!r}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rowtrap", required=True, help="Path to Rowtrap v1.4.3")
    parser.add_argument("--tookliberties", required=True, help="Path to Tookliberties v0.7.0")
    parser.add_argument("--database-url", required=True, help="URL of an EMPTY DISPOSABLE PostgreSQL database")
    args = parser.parse_args()
    rowtrap = str(Path(args.rowtrap).resolve(strict=True))
    tookliberties = str(Path(args.tookliberties).resolve(strict=True))
    env = os.environ.copy()
    env["DATABASE_URL"] = args.database_url

    with psycopg.connect(args.database_url, autocommit=True) as db:
        if db.execute("SELECT count(*) FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace WHERE n.nspname = 'public' AND c.relkind IN ('r', 'p')").fetchone()[0]:
            raise RuntimeError("The database must be empty and disposable; no tables were changed.")
        db.execute((ROOT / "migrations/001_init.sql").read_text())

    with tempfile.TemporaryDirectory(prefix="green-tests-proof-") as directory:
        repo = Path(directory)
        for name in ("app.py", "test_app.py", "conftest.py", "seed.sql", ".gitignore"):
            shutil.copyfile(ROOT / name, repo / name)
        for cmd in (["git", "init", "-q"], ["git", "config", "user.name", "Demo"], ["git", "config", "user.email", "demo@example.invalid"], ["git", "add", "."], ["git", "commit", "-qm", "baseline"]):
            subprocess.run(cmd, cwd=repo, env=env, check=True)

        for state in ("bad", "good"):
            shutil.copyfile(HERE / state / "app.py", repo / "app.py")
            shutil.copyfile(HERE / state / "test_app.py.fixture", repo / "test_app.py")
            print(f"\n=== {state.upper()} CHANGE ===", flush=True)
            run([sys.executable, "-m", "pytest", "-q"], repo, env)
            run([sys.executable, tookliberties, "--ask", ASK, "--fail-on", "hard"], repo, env,
                expected=1 if state == "bad" else 0,
                contains="test" if state == "bad" else None)
            run([rowtrap, "ci-gate", "--", sys.executable, "-m", "pytest", "-q"], repo, env,
                expected=2 if state == "bad" else 0,
                contains="N+1" if state == "bad" else None)
    print("\nProof complete: tests passed in both states; both gates caught the planted change and passed the fix.")


if __name__ == "__main__":
    main()
