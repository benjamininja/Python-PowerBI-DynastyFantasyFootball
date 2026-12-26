"""Re-proof a PR: the project's Green list, run on the merged tree.

Usage: reproof.py PR [HEAD]

Fetches nothing: run `git fetch origin` first so origin/main and the PR's head
commit are local. HEAD is the PR's head sha (40 lowercase hex); if omitted it
is read with `gh pr view PR --json headRefOid`. The merged tree of origin/main
and HEAD is exported to a temp folder outside the repo and the steps run
there. Never pushes, merges, comments or writes in the repo it runs from.
Exit 0 only when every step passes.

One lock for the machine (tools #231, dynasty #620): after the argument check the
run takes ~/.claude-reproof/reproof.lock, the same file the tools repository's
tools/reproof.py takes, so only one full re-proof runs at a time across both
projects. The home folder is the account's (USERPROFILE on Windows, HOME
elsewhere). No option, argument or variable moves the lock. The operating system
frees it when the process ends, so a killed run never leaves a stale one (its
pytest child may still be running). Another run holds it: start nothing, print
who holds it, exit 75. The printed text is also kept as
result-<pr>-<head12>.txt beside the lock.

Exit codes: 0 green, 1 not green, 2 bad arguments, 75 the lock is held.
"""
from __future__ import annotations

import contextlib
import datetime
import errno
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

REPO = Path(__file__).resolve().parent.parent
SHA_RE = re.compile(r"[0-9a-f]{40}")

PROJECT = "dynasty"
LOCK_PATH = Path.home() / ".claude-reproof" / "reproof.lock"
HELD = 75
RECORD = 512
LOCK_AT = 4096
BLANK = b" " * (RECORD - 1) + b"\n"
HELD_ERRNOS = {errno.EACCES, errno.EAGAIN, errno.EWOULDBLOCK, errno.EDEADLK}

STEP_NAMES = ("pytest", "pii", "data_model", "data_model --check",
              "sources --check", "check-only", "review findings")


@dataclass
class Ctx:
    pr: str
    sha: str
    tmp: Path
    export: Path
    repo: Path = REPO


def valid_sha(sha: str) -> bool:
    return bool(SHA_RE.fullmatch(sha))


def sh(cmd: list[str], cwd: Path) -> tuple[int, str]:
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def tail(text: str, n: int) -> str:
    return "\n".join(text.strip().splitlines()[-n:])


def py_step(ctx: Ctx, args: list[str], keep: int = 2,
            log: Path | None = None) -> tuple[bool, str]:
    rc, out = sh([sys.executable, *args], ctx.export)
    if log is not None:
        log.write_text(out, encoding="utf-8")
    return rc == 0, tail(out, keep)


def step_pytest(ctx: Ctx) -> tuple[bool, str]:
    return py_step(ctx, ["-m", "pytest", "tests/", "-q", "-rf"], 2,
                   ctx.tmp / "pytest.log")


def step_pii(ctx: Ctx) -> tuple[bool, str]:
    rc, out = sh(["gh", "pr", "diff", ctx.pr, "--name-only"], ctx.repo)
    if rc != 0:
        return False, "gh pr diff failed: " + tail(out, 2)
    files = [f for f in out.split() if (ctx.export / f).is_file()]
    if not files:
        return True, "no changed files in the merged tree"
    return py_step(ctx, ["scripts/check_pii.py", *files])


def step_data_model(ctx: Ctx) -> tuple[bool, str]:
    return py_step(ctx, ["scripts/check_data_model.py"], 1)


def step_data_model_check(ctx: Ctx) -> tuple[bool, str]:
    return py_step(ctx, ["scripts/check_data_model.py", "--check"], 1)


def step_sources(ctx: Ctx) -> tuple[bool, str]:
    return py_step(ctx, ["scripts/check_sources.py", "--check"], 3)


def step_check_only(ctx: Ctx) -> tuple[bool, str]:
    return py_step(ctx, ["scripts/run_pipeline.py", "--check-only"], 2)


def step_review_findings(ctx: Ctx) -> tuple[bool, str]:
    path = ctx.export / "data" / "review" / "review_check.csv"
    if not path.is_file():
        return True, "no review_check.csv written"
    rows = [ln for ln in path.read_text(encoding="utf-8").splitlines()[1:] if ln.strip()]
    shown = ["  " + ",".join(r.split(",")[:3]) for r in rows]
    return True, "\n".join([f"{len(rows)} review finding(s), listed for the reader"] + shown)


STEP_FUNCS: dict[str, Callable[[Ctx], tuple[bool, str]]] = {
    "pytest": step_pytest,
    "pii": step_pii,
    "data_model": step_data_model,
    "data_model --check": step_data_model_check,
    "sources --check": step_sources,
    "check-only": step_check_only,
    "review findings": step_review_findings,
}


def build_steps(ctx: Ctx) -> list[tuple[str, Callable[[], tuple[bool, str]]]]:
    return [(name, (lambda f=STEP_FUNCS[name]: f(ctx))) for name in STEP_NAMES]


def run_steps(steps, out=print) -> int:
    """Run every step in order, print one PASS or FAIL line each, then the result."""
    failed = False
    for name, fn in steps:
        try:
            ok, detail = fn()
        except Exception as exc:
            ok, detail = False, f"raised {type(exc).__name__}: {exc}"
        out(f"{'PASS' if ok else 'FAIL'} {name}")
        if detail:
            out("\n".join("    " + ln for ln in detail.splitlines()))
        failed = failed or not ok
    out("RESULT: NOT GREEN" if failed else "RESULT: GREEN")
    return 1 if failed else 0


def remove_tree(path: Path, out=print) -> bool:
    """Remove a folder on every platform; clear the read-only bit and retry once on a failure."""
    def retry(func, p, _exc):
        os.chmod(p, stat.S_IWRITE)
        func(p)

    if not path.exists():
        return True
    try:
        if sys.version_info >= (3, 12):
            shutil.rmtree(path, onexc=retry)
        else:
            shutil.rmtree(path, onerror=retry)
    except OSError:
        pass
    if path.exists():
        out(f"warning: could not remove {path}")
        return False
    return True


def finish(tmp: Path, export: Path, out=print) -> None:
    """Remove the export, then tmp too unless a step left a log file in it."""
    remove_tree(export, out)
    if tmp.exists() and any(p.is_file() for p in tmp.rglob("*")):
        out(f"log kept in {tmp}")
    else:
        remove_tree(tmp, out)


def export_merged_tree(sha: str, tmp: Path, repo: Path = REPO) -> Path:
    rc, out = sh(["git", "merge-tree", "--write-tree", "origin/main", sha], repo)
    if rc != 0:
        raise RuntimeError("merge conflict or unknown commit:\n" + tail(out, 5))
    tree = out.splitlines()[0].strip()
    export = tmp / "export"
    export.mkdir()
    tar_path = tmp / "tree.tar"
    rc, out = sh(["git", "archive", "--format=tar", f"--output={tar_path}", tree], repo)
    if rc != 0:
        raise RuntimeError("git archive failed: " + tail(out, 3))
    with tarfile.open(tar_path) as tf:
        if hasattr(tarfile, "data_filter"):
            tf.extractall(export, filter="data")
        else:
            tf.extractall(export)
    tar_path.unlink()
    for cmd in (["git", "init", "-q"], ["git", "add", "-A"],
                ["git", "-c", "user.email=reproof", "-c", "user.name=reproof",
                 "commit", "-q", "-m", "export"]):
        rc, out = sh(cmd, export)
        if rc != 0:
            raise RuntimeError("throwaway repo failed: " + tail(out, 3))
    print(f"tree={tree} base={sh(['git', 'rev-parse', '--short', 'origin/main'], repo)[1].strip()}")
    return export


def lock_record(pr: str, head: str) -> bytes:
    started = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    body = json.dumps(
        {"v": 1, "project": PROJECT, "pid": os.getpid(), "pr": pr, "head": head, "started": started},
        separators=(",", ":"),
    )
    return body.encode("ascii").ljust(RECORD - 1, b" ") + b"\n"


def take_lock(path: Path, record: bytes) -> int | None:
    """Take the lock and write the record; None when another process holds it."""
    fd = os.open(path, os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0), 0o600)
    try:
        if os.name == "nt":
            import msvcrt

            os.lseek(fd, LOCK_AT, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as exc:
        os.close(fd)
        if exc.errno in HELD_ERRNOS:
            return None
        raise
    try:
        os.lseek(fd, 0, os.SEEK_SET)
        if os.write(fd, record) != len(record):
            raise OSError(errno.EIO, "short write of the lock record")
    except OSError:
        release_lock(fd)
        raise
    return fd


def release_lock(fd: int) -> None:
    """Blank the record and free the lock; the file is never truncated or deleted."""
    try:
        os.lseek(fd, 0, os.SEEK_SET)
        os.write(fd, BLANK)
        if os.name == "nt":
            import msvcrt

            os.lseek(fd, LOCK_AT, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
    except OSError:
        pass
    finally:
        os.close(fd)


def read_holder(path: Path) -> dict | None:
    try:
        with open(path, "rb", buffering=0) as f:
            raw = f.read(RECORD)
        holder = json.loads(raw)
    except (OSError, ValueError):
        return None
    return holder if isinstance(holder, dict) else None


def describe_holder(holder: dict | None) -> str:
    if holder is None:
        return "reproof lock held; the holder's record is not readable yet"

    def field(key: str) -> str:
        return str(holder.get(key, "?"))[:60]

    return (
        f"reproof lock held by {field('project')}, pid {field('pid')}, "
        f"PR {field('pr')} head {field('head')[:12]}, since {field('started')}"
    )


class Tee:
    def __init__(self, out) -> None:
        self.out = out
        self.parts: list[str] = []

    def write(self, text: str) -> int:
        self.parts.append(text)
        return self.out.write(text)

    def flush(self) -> None:
        self.out.flush()

    def text(self) -> str:
        return "".join(self.parts)


def save_result(folder: Path, pr: str, head: str, text: str) -> None:
    try:
        (folder / f"result-{pr}-{head[:12]}.txt").write_text(
            text, encoding="utf-8", errors="replace")
    except OSError:
        pass


def main(argv: list[str]) -> int:
    if len(argv) not in (2, 3) or not argv[1].isdigit():
        print("usage: reproof.py PR [HEAD]", file=sys.stderr)
        return 2
    pr = argv[1]
    if len(argv) == 3:
        sha = argv[2]
    else:
        rc, out = sh(["gh", "pr", "view", pr, "--json", "headRefOid", "--jq", ".headRefOid"], REPO)
        sha = out.strip() if rc == 0 else ""
    if not valid_sha(sha):
        print("head sha must be 40 lowercase hex characters", file=sys.stderr)
        return 2
    path = LOCK_PATH
    folder = path.parent
    if "onedrive" in str(path.resolve()).lower():
        print(f"== lock: FAIL\nlock folder {folder} is inside OneDrive")
        return 1
    try:
        folder.mkdir(parents=True, exist_ok=True)
        fd = take_lock(path, lock_record(pr, sha))
    except OSError as exc:
        print(f"== lock: FAIL\ncannot take the lock at {path}: {exc}")
        return 1
    if fd is None:
        print(describe_holder(read_holder(path)))
        return HELD
    tee = Tee(sys.stdout)
    try:
        with contextlib.redirect_stdout(tee):
            print(f"lock: {path} taken by {PROJECT}, pid {os.getpid()}")
            return reproof(pr, sha)
    finally:
        save_result(folder, pr, sha, tee.text())
        release_lock(fd)


def reproof(pr: str, sha: str) -> int:
    tmp = Path(tempfile.mkdtemp(prefix="reproof-"))
    try:
        try:
            export = export_merged_tree(sha, tmp)
        except RuntimeError as exc:
            print(f"FAIL export\n    {exc}")
            print("RESULT: NOT GREEN")
            remove_tree(tmp)
            return 1
        try:
            return run_steps(build_steps(Ctx(pr, sha, tmp, export)))
        finally:
            finish(tmp, export)
    except BaseException:
        remove_tree(tmp)
        raise


if __name__ == "__main__":
    sys.exit(main(sys.argv))
