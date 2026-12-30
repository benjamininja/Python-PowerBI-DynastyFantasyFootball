"""The two files of the monthly hand load, between the owner's private repository and
the runner (#1006).

The owner drops the two files of the league's Transactions history page (view
CLAIM_DROP and view TRADE) into a private repository. The workflow Owner steps
brings them to the runner with `fetch`, runs `scripts/hand_load.py` on the folder,
and puts back with `save` the loader's two lists: the owner's list of team names
(review_team_names.csv) and the list of the rows the load left out
(review_txn_history.csv). `fetch` brings each when the repository holds one, so a list
missing at `save` was removed by the load, and a load that stopped early leaves it as it
was:

    python scripts/hand_load_files.py fetch --to FOLDER
    python scripts/hand_load_files.py save

It reaches GitHub only through `gh api`, with the token in `GH_TOKEN` and the
repository (`owner/name`) in `HAND_LOAD_REPO`.

The run log of the workflow is public, and the league's name stands in the two
files' names. So this script prints the fixed name of a view, a time, where the
time came from and counts, and a refusal in plain words: never a file's name,
a cell, a player or a team. What `gh` answers is never printed, only its HTTP
status, and nothing but a sentence of this file reaches the log, a traceback
included.
"""
import argparse
import base64
import csv
import datetime
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import load_fantrax_history as loader
from etl_helpers import TEAM_NAME_REVIEW_PATH
from hand_load import PREFIX, VIEWS

LIST_NAME = TEAM_NAME_REVIEW_PATH.name
LEFT_OUT_PATH = loader.REVIEW_PATH
LEFT_OUT_NAME = LEFT_OUT_PATH.name
REPO_PATTERN = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
SHOWN_POSITIONS = 20
SAVE_MESSAGE = "Hand load: a list the load wrote"
REMOVE_MESSAGE = "Hand load: a list the load removed"


class Refusal(Exception):
    """A stop whose text is fixed words, counts and a view's label, never data."""


def run_gh(args: list, stdin: bytes | None = None) -> tuple[int, bytes, bytes]:
    """One `gh api` call: (exit code, stdout, stderr). The one seam the tests replace."""
    done = subprocess.run(["gh", "api", *args], input=stdin, capture_output=True, check=False)
    return done.returncode, done.stdout, done.stderr


def call(args: list, stdin: bytes | None = None, allow_missing: bool = False) -> bytes | None:
    """The reply of one call. Its text is never printed: a failure becomes a Refusal
    that says only the HTTP status (None for a 404 when `allow_missing`)."""
    code, out, err = run_gh(args, stdin)
    if code == 0:
        return out
    seen = re.search(rb"HTTP (\d{3})", err)
    status = seen.group(1).decode() if seen else None
    if allow_missing and status == "404":
        return None
    raise Refusal(f"a call to the private repository failed (HTTP {status or 'no status'}); "
                  f"is the App given access to it, and is the token set?")


def repository() -> str:
    repo = os.environ.get("HAND_LOAD_REPO", "")
    if not os.environ.get("GH_TOKEN") or not REPO_PATTERN.match(repo):
        raise Refusal("GH_TOKEN and HAND_LOAD_REPO (owner/name) must both be set")
    return repo


def listing(repo: str) -> list[str]:
    """The names of the files at the top of the repository."""
    reply = json.loads(call([f"repos/{repo}/contents"]))
    return [entry["name"] for entry in reply if entry.get("type") == "file"]


def raw(repo: str, name: str) -> bytes:
    return call(["-H", "Accept: application/vnd.github.raw+json",
                 f"repos/{repo}/contents/{quote(name, safe='')}"])


def committed_stamp(repo: str, name: str) -> str:
    """`YYYYMMDD_hhmm` of the last commit that touched `name`, read as Central."""
    reply = json.loads(call(["-X", "GET", f"repos/{repo}/commits", "-f", f"path={name}", "-f", "per_page=1"]))
    if not reply:
        raise Refusal("a file has no commit")
    at = datetime.datetime.fromisoformat(reply[0]["commit"]["committer"]["date"].replace("Z", "+00:00"))
    return at.astimezone(ZoneInfo(loader.DOWNLOAD_TZ)).strftime("%Y%m%d_%H%M")


def newest(repo: str, names: list[str], view: str) -> tuple[str, str, str, int]:
    """(file name, `YYYYMMDD_hhmm`, where the time came from, files of the view): the
    newest file of `view` by the same two name patterns `hand_load.py` reads. The
    time is the one typed in the name, else the last commit's."""
    label = loader.FILE_LABEL[view]
    found = [n for n in names if n.startswith(f"{PREFIX}{label}-") and n.lower().endswith(".csv")]
    if not found:
        raise Refusal(f"no {label} file in the private repository: drag the {label} download into it first")
    stamped = []
    for name in found:
        typed = loader.TYPED_TIME.search(name)
        if typed:
            stamped.append((f"{typed.group(1)}_{typed.group(2)}", name, "the file name"))
        else:
            stamped.append((committed_stamp(repo, name), name, "the time of its last commit, Central"))
    stamp = max(item[0] for item in stamped)
    newest_ones = [item for item in stamped if item[0] == stamp]
    if len(newest_ones) > 1:
        raise Refusal(f"{len(newest_ones)} {label} files share the newest time {stamp}, so the newer one "
                      f"cannot be told: leave only the right one in the private repository")
    _, name, origin = newest_ones[0]
    return name, stamp, origin, len(found)


def first_row_problem(data: bytes, view: str) -> str | None:
    """None when the file's first row is the loader's header for `view`, else a
    sentence with the column count and the positions that differ, never a cell.
    The file is read as `load_fantrax_history.read_view` reads it."""
    try:
        rows = list(csv.reader(io.StringIO(data.decode("utf-8-sig"), newline="")))
    except (UnicodeDecodeError, csv.Error):
        return "is not readable as UTF-8 text in CSV form"
    if not rows:
        return "has no first row"
    first, expected = rows[0], loader.HEADER[view]
    if first == expected:
        return None
    differ = [i + 1 for i in range(max(len(first), len(expected)))
              if i >= len(first) or i >= len(expected) or first[i] != expected[i]]
    shown = ", ".join(str(i) for i in differ[:SHOWN_POSITIONS]) + (", ..." if len(differ) > SHOWN_POSITIONS else "")
    return (f"has {len(first)} column(s) in its first row, expected {len(expected)}; "
            f"position(s) that differ: {shown}. Has the download changed shape?")


def fetch(folder: Path) -> None:
    repo = repository()
    names = listing(repo)
    chosen = {view: newest(repo, names, view) for view in VIEWS}
    data = {}
    for view, (name, stamp, origin, count) in chosen.items():
        label = loader.FILE_LABEL[view]
        data[view] = raw(repo, name)
        problem = first_row_problem(data[view], view)
        if problem:
            raise Refusal(f"the {label} file {problem}")
        print(f"[info] {label}: time {stamp} (from {origin}), {count} file(s) of this view in the repository")
    Path(folder).mkdir(parents=True, exist_ok=True)
    for view, (name, stamp, origin, count) in chosen.items():
        target = Path(folder) / f"{PREFIX}{loader.FILE_LABEL[view]}-{stamp}.csv"
        target.write_bytes(data[view])
    for listed, path in lists():
        fetch_list(repo, names, listed, path)


def lists() -> list[tuple[str, Path]]:
    """The two lists the loader writes: (fixed file name, where the loader reads and writes
    it). Read at call time, so a test can move the paths."""
    return [(LIST_NAME, TEAM_NAME_REVIEW_PATH), (LEFT_OUT_NAME, LEFT_OUT_PATH)]


def fetch_list(repo: str, names: list[str], listed: str, path: Path) -> None:
    """Bring one list to its path when the repository holds it."""
    if listed in names:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw(repo, listed))
        print(f"[info] {listed}: fetched from the private repository")
    else:
        print(f"[info] {listed}: none in the private repository")


def remote_list(repo: str, name: str) -> tuple[str, bytes] | None:
    """(sha, content) of the list in the repository, None when it is not there."""
    reply = call([f"repos/{repo}/contents/{quote(name, safe='')}"], allow_missing=True)
    if reply is None:
        return None
    entry = json.loads(reply)
    return entry["sha"], base64.b64decode(entry["content"])


def put(repo: str, name: str, body: dict) -> None:
    call(["-X", "PUT", f"repos/{repo}/contents/{quote(name, safe='')}", "--input", "-"],
         json.dumps(body).encode("utf-8"))


def save_list(repo: str, listed: str, path: Path) -> None:
    """Put one list back when it changed, remove it where the load removed it. The
    fetch brought the last one, so a file missing here was removed by the load."""
    held = remote_list(repo, listed)
    if path.exists():
        content = path.read_bytes()
        if held and held[1] == content:
            print(f"[info] {listed}: unchanged, left as it is")
            return
        body = {"message": SAVE_MESSAGE, "content": base64.b64encode(content).decode("ascii")}
        if held:
            body["sha"] = held[0]
        put(repo, listed, body)
        print(f"[ok] {listed}: saved in the private repository")
    elif held:
        call(["-X", "DELETE", f"repos/{repo}/contents/{quote(listed, safe='')}", "--input", "-"],
             json.dumps({"message": REMOVE_MESSAGE, "sha": held[0]}).encode("utf-8"))
        print(f"[ok] {listed}: removed from the private repository, the load has no rows left to list")
    else:
        print(f"[info] {listed}: none here and none in the private repository")


def save() -> int:
    """Put each list back. A failure on one is printed with its fixed file name and does
    not stop the other; the exit code is 1 when any failed."""
    repo = repository()
    failed = False
    for listed, path in lists():
        try:
            save_list(repo, listed, path)
        except Refusal as stop:
            print(f"[error] {listed}: {stop}")
            failed = True
        except Exception as exc:
            print(f"[error] {listed}: save failed ({type(exc).__name__})")
            failed = True
    return 1 if failed else 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="The hand load's two files, between the private repository and the runner.")
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("fetch", help="bring the newest file of each view and the two lists")
    one.add_argument("--to", dest="folder", type=Path, required=True, help="the folder for the two files")
    sub.add_parser("save", help="put the two lists back")
    args = parser.parse_args(argv)
    try:
        if args.command == "fetch":
            fetch(args.folder)
        else:
            return save()
    except Refusal as stop:
        print(f"[error] {stop}")
        return 1
    except Exception as exc:
        print(f"[error] {args.command} failed ({type(exc).__name__})")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
