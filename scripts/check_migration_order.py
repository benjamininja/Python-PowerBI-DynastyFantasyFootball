"""Fail when a new migration sorts at or before the newest migration on the base ref.

Reads git and the migrations folder only; it never reaches a database.

    python scripts/check_migration_order.py [--base origin/main] [--repo .]
    python scripts/check_migration_order.py --base <main sha> --stale-prs prs.txt

The second form (#826) is run by migrate.yml's stale-prs job on a push to main. It
lists the open PRs whose own migration now sorts at or before the newest on main.
"""

import argparse
import subprocess
import sys
from pathlib import Path

MIGRATIONS = "supabase/migrations"
REPO_ROOT = Path(__file__).resolve().parent.parent


def base_files(repo: Path, base: str) -> set[str]:
    out = subprocess.run(
        ["git", "ls-tree", "--name-only", f"{base}:{MIGRATIONS}/"],
        cwd=repo, capture_output=True, text=True,
    )
    if out.returncode != 0:
        if "not a valid object name" in out.stderr or "Not a valid object name" in out.stderr:
            check_ref = subprocess.run(
                ["git", "rev-parse", "--verify", "--quiet", f"{base}^{{commit}}"],
                cwd=repo, capture_output=True, text=True,
            )
            if check_ref.returncode == 0:
                return set()
        raise SystemExit(f"cannot read {MIGRATIONS} on {base}: {out.stderr.strip()}")
    return {n for n in out.stdout.splitlines() if n.endswith(".sql")}


def tree_files(repo: Path) -> set[str]:
    folder = repo / MIGRATIONS
    if not folder.is_dir():
        return set()
    return {p.name for p in folder.glob("*.sql")}


def version(name: str) -> str:
    return name.split("_", 1)[0]


def out_of_order(base: set[str], tree: set[str]) -> list[str]:
    if not base:
        return []
    newest = max(version(f) for f in base)
    return sorted(f for f in tree - base if version(f) <= newest)


def git_ok(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)


def added_files(repo: Path, base: str, head: str) -> set[str] | None:
    """Migration files the head adds since its merge base with base; None if head is unreadable."""
    if git_ok(repo, "cat-file", "-e", f"{head}^{{commit}}").returncode != 0:
        return None
    out = git_ok(
        repo, "diff", "--no-renames", "--diff-filter=A", "--name-only",
        f"{base}...{head}", "--", f"{MIGRATIONS}/",
    )
    if out.returncode != 0:
        return None
    return {Path(n).name for n in out.stdout.splitlines() if n.endswith(".sql")}


def read_prs(path: Path) -> list[tuple[str, str]]:
    prs = []
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) == 2:
            prs.append((parts[0], parts[1]))
    return prs


def stale_prs(repo: Path, base: str, prs: list[tuple[str, str]]) -> list[tuple[str, str, str]]:
    """(number, head, file) for each open PR whose new migration now sorts at or before the newest on base."""
    on_base = base_files(repo, base)
    stale = []
    for number, head in prs:
        added = added_files(repo, base, head)
        if added is None:
            print(f"skipped PR {number}: head {head} cannot be read", file=sys.stderr)
            continue
        stale.extend((number, head, name) for name in out_of_order(on_base, added | on_base))
    return stale


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--repo", type=Path, default=REPO_ROOT)
    ap.add_argument(
        "--stale-prs", type=Path, metavar="FILE",
        help="lines of '<PR number> <head sha>'; print 'number<TAB>head<TAB>file' for each PR now out of order",
    )
    args = ap.parse_args(argv)

    if args.stale_prs:
        for number, head, name in stale_prs(args.repo, args.base, read_prs(args.stale_prs)):
            print(f"{number}\t{head}\t{name}")
        return 0

    base = base_files(args.repo, args.base)
    bad = out_of_order(base, tree_files(args.repo))
    if not bad:
        print(f"migration order OK against {args.base}")
        return 0
    newest = max(base)
    for name in bad:
        print(f"{MIGRATIONS}/{name} sorts at or before {newest}, the newest on {args.base}")
    print("Regenerate the migration so its stamp is after the newest on the base; never rename by hand.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
