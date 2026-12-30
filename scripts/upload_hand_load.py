"""The owner's double-click upload of the monthly hand load's two files (#1182).

Once a month the owner saves the two files of the league's Transactions history page
(view CLAIM_DROP and view TRADE) into the `upload` folder of the clone of his private
repository, and double-clicks `scripts/upload_hand_load.cmd`. This script checks them,
says what it found, and on his `y` puts them in the private repository, then opens
the page of the workflow Owner steps. In order:

1. It stops unless its input is a terminal: the upload is the owner's.
2. It takes in what the last run wrote there, with a fast-forward pull. A repository
   with no branch yet has nothing to take in.
3. It looks in `upload` for one file of each view, by the prefix and labels
   `scripts/hand_load.py` and `scripts/load_fantrax_history.py` hold.
4. It checks each file's first row (`hand_load_files.first_row_problem`).
5. It checks that the trades are the completed ones (`load_fantrax_history.older_trades`
   against the published `fact_trade_log`).
6. It shows both file names, their rows and the day of each one's newest move, and asks
   `y or n`. Anything but `y` ends it with nothing changed.
7. It moves the two files to the top of the clone, adds those two by name (and the list
   of team names when the owner has filled it in there), commits just those, and pushes.
   It never adds anything else. With nothing in `upload`, a changed list alone goes up;
   with nothing at all but a commit an earlier push left behind, that commit goes up.
8. A push that fails leaves the commit: the next double-click pushes it.
9. It opens the Owner steps page. It never starts a workflow.

The window is the owner's own screen, so a file's name may stand in it; no row, player
or team is printed, and git's own messages (which can hold a URL) are not.

    .venv\\Scripts\\python.exe scripts\\upload_hand_load.py [--folder CLONE]
"""
import argparse
import csv
import io
import os
import subprocess
import sys
import webbrowser
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "notebooks"))
import etl_helpers as etl
import load_fantrax_history as loader
from hand_load import PARTIAL_ENDINGS
from hand_load_files import LIST_NAME, PREFIX, VIEWS, first_row_problem

DEFAULT_FOLDER = REPO.parent / "DeadMoney_FantasyFootball_Private"
UPLOAD = "upload"
PROMPT = "Upload these files? y or n"
PAGE_URL = "https://github.com/benjamininja/Python-PowerBI-DynastyFantasyFootball/actions/workflows/owner-steps.yml"
STEPS = ("count-hand-load", "store-hand-load")
REMOTE = "origin"


class Stop(Exception):
    """A stop whose text is one plain sentence: no row, player or team."""


# ---- The seams the tests replace ----------------------------------------------
def have_terminal() -> bool:
    return sys.stdin.isatty() and sys.stdout.isatty()


def ask(prompt: str) -> str:
    try:
        return input(f"{prompt} ")
    except EOFError:
        return ""


def open_page(url: str) -> None:
    webbrowser.open(url)


def read_trade_log():
    """The published `fact_trade_log` (the snapshot, never the database: ETL_STORAGE is
    set aside for the read), None when the snapshot holds none."""
    saved = os.environ.pop("ETL_STORAGE", None)
    try:
        return etl.read_table("fact_trade_log") if etl.table_exists("fact_trade_log") else None
    finally:
        if saved is not None:
            os.environ["ETL_STORAGE"] = saved


# ---- git ----------------------------------------------------------------------
def git(folder: Path, *args: str) -> tuple[int, str]:
    """(exit code, stdout). Its messages are never printed."""
    done = subprocess.run(["git", "--literal-pathspecs", "-C", str(folder), *args],
                          capture_output=True, text=True)
    return done.returncode, done.stdout.strip()


def take_in(folder: Path) -> str:
    """Fast-forward the clone to the repository's branch. Returns the branch name."""
    code, branch = git(folder, "symbolic-ref", "--short", "HEAD")
    if code != 0 or not branch:
        raise Stop("the clone is on no branch: nothing was changed")
    code, heads = git(folder, "ls-remote", "--heads", REMOTE, branch)
    if code != 0:
        raise Stop("the private repository could not be reached (is the network on?): nothing was changed")
    if heads and git(folder, "pull", "--ff-only", REMOTE, branch)[0] != 0:
        raise Stop("the clone could not take in the repository's latest files with a fast-forward pull "
                   "(it holds a commit the repository lacks, or a file is in the way): nothing was changed")
    return branch


def unpushed(folder: Path, branch: str) -> int:
    """Commits of the clone that the repository does not hold."""
    if git(folder, "rev-parse", "--verify", "HEAD")[0] != 0:
        return 0
    ref = f"refs/remotes/{REMOTE}/{branch}"
    span = "HEAD" if git(folder, "rev-parse", "--verify", ref)[0] != 0 else f"{ref}..HEAD"
    return int(git(folder, "rev-list", "--count", span)[1])


# ---- The files ----------------------------------------------------------------
def find_files(upload: Path) -> dict:
    """{view: the one finished file of the view in `upload`}. Empty when `upload` holds
    none of either; a stop, saying which, for an unfinished download, two of one view, or
    one view missing."""
    found = {}
    for view in VIEWS:
        label = loader.FILE_LABEL[view]
        every = [p for p in upload.glob(f"{PREFIX}{label}-*") if p.is_file()] if upload.is_dir() else []
        if any(p.name.lower().endswith(PARTIAL_ENDINGS) for p in every):
            raise Stop(f"the {label} download in {UPLOAD} is not finished (the browser's unfinished-download "
                       f"ending): wait for it to end, then double-click again")
        done = [p for p in every if p.suffix.lower() == ".csv"]
        if len(done) > 1:
            raise Stop(f"{len(done)} {label} files in {UPLOAD}: leave only the right one there")
        if done:
            found[view] = done[0]
    if found and len(found) < len(VIEWS):
        missing = next(loader.FILE_LABEL[v] for v in VIEWS if v not in found)
        raise Stop(f"no {missing} file in {UPLOAD}: save the {missing} download there first")
    return found


def moves_of(data: bytes, view: str) -> tuple[int, list]:
    """(data rows, the minute of each row that has a readable date)."""
    rows = [r for r in list(csv.reader(io.StringIO(data.decode("utf-8-sig"), newline="")))[1:] if r]
    column = loader.HEADER[view].index("Date (CST)")
    minutes = [loader.minute(r[column]) for r in rows if len(r) > column]
    return len(rows), [m for m in minutes if not pd.isna(m)]


def check_files(files: dict) -> dict:
    """The stops of steps 4 and 5, then {view: (rows, minutes)} for the summary."""
    data = {view: path.read_bytes() for view, path in files.items()}
    for view in VIEWS:
        problem = first_row_problem(data[view], view)
        if problem:
            raise Stop(f"the {loader.FILE_LABEL[view]} file {problem}")
    seen = {view: moves_of(data[view], view) for view in VIEWS}
    older = loader.older_trades(seen["TRADE"][1], read_trade_log())
    if older > loader.OLDER_TRADES_MAX:
        raise Stop(f"the Trade file holds {older} trade(s) older than the newest stored one that are not "
                   f"stored (the limit is {loader.OLDER_TRADES_MAX}): this looks like the list of all offers; "
                   f"save the completed trades and double-click again")
    return seen


def show(files: dict, seen: dict) -> None:
    for view in VIEWS:
        rows, minutes = seen[view]
        day = max(minutes).strftime("%Y-%m-%d") if minutes else "none readable"
        print(f"[info] {loader.FILE_LABEL[view]}: {files[view].name}")
        print(f"       {rows} row(s), newest move {day}")


# ---- The run ------------------------------------------------------------------
def commit_message(files: dict, with_list: bool) -> str:
    if files and with_list:
        return "Hand load: the two Fantrax files and the list of team names"
    return "Hand load: the two Fantrax files" if files else "Hand load: the list of team names"


def run(folder: Path) -> None:
    if not have_terminal():
        raise Stop("this needs a terminal and the owner's own answer: double-click "
                   "scripts\\upload_hand_load.cmd on the PC; a script or a session cannot upload")
    if not (folder / ".git").exists():
        raise Stop(f"{folder} is not a clone of the private repository (no git folder there); "
                   f"name the clone with --folder")
    branch = take_in(folder)
    files = find_files(folder / UPLOAD)
    seen = check_files(files) if files else {}
    with_list = bool(git(folder, "status", "--porcelain", "--", LIST_NAME)[1])
    pending = unpushed(folder, branch)
    if not files and not with_list and not pending:
        raise Stop(f"nothing to upload: save the two Fantrax files in {UPLOAD}, then double-click again")

    if files:
        show(files, seen)
    if with_list:
        print(f"[info] the list of team names ({LIST_NAME}) is filled in or changed in the clone: it goes up too")
    if pending and not files and not with_list:
        print("[info] a commit of an earlier upload was not sent: it goes up now")
    if ask(PROMPT).strip().lower() != "y":
        raise Stop("not uploaded, nothing was changed")

    names = [p.name for p in files.values()] + ([LIST_NAME] if with_list else [])
    for path in files.values():
        os.replace(path, folder / path.name)
    if names:
        if git(folder, "add", "--", *names)[0] != 0:
            raise Stop("git could not add the files: they are at the top of the clone, nothing was committed")
        if git(folder, "diff", "--cached", "--quiet", "--", *names)[0] != 0:
            if git(folder, "commit", "-m", commit_message(files, with_list), "--", *names)[0] != 0:
                raise Stop("git could not commit the files (is your name and email set in git?): they are at "
                           "the top of the clone and added; double-click again after fixing it")
        else:
            print("[info] the clone already holds these files as they are")
    if git(folder, "push", "-u", REMOTE, "HEAD")[0] != 0:
        raise Stop("the push failed: the commit stays in the clone, and the next double-click pushes it")
    print("[ok] uploaded to the private repository")
    open_page(PAGE_URL)
    print(f"[next] On the page that opened: Run workflow, pick the step {STEPS[0]}, Run workflow. If its "
          f"run says nothing refused, start it again with {STEPS[1]}. If it says team names need an id, "
          f"fill in {LIST_NAME} in the clone and double-click again.")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Upload the monthly hand load's two files from the clone's upload folder.")
    parser.add_argument("--folder", type=Path, default=DEFAULT_FOLDER,
                        help="the clone of the private repository (default: beside this checkout)")
    args = parser.parse_args(argv)
    try:
        run(args.folder)
    except Stop as stop:
        print(f"[error] {stop}")
        return 1
    except OSError as exc:
        print(f"[error] a file or git could not be used ({type(exc).__name__}): nothing further was done")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
