"""The owner's double-click upload of the monthly hand load's two files (#1182).

Once a month the owner saves the two files of the league's Transactions history page
(view CLAIM_DROP and view TRADE) into the `upload` folder of the clone of his private
repository, and double-clicks `scripts/upload_hand_load.cmd`. This script checks them,
says what it found, and on his `y` puts them in the private repository, then opens
the page of the workflow Owner steps. In order:

1. It stops unless its input is a terminal: the upload is the owner's.
2. It stops unless the folder is a clone of the private repository (its fetch and push
   addresses both end in `DeadMoney_FantasyFootball_Private`) and is on that repository's
   default branch, the one the run reads. Then it takes in what the last run wrote there,
   with a fast-forward pull. A repository with no branch yet has nothing to take in.
3. It looks in `upload` for one file of each view, by the prefix and labels
   `scripts/hand_load.py` and `scripts/load_fantrax_history.py` hold, and reads both. A file
   open in another program stops it here, before anything changes.
4. It checks each file's first row (`hand_load_files.first_row_problem`).
5. It checks that the trades are the completed ones (`load_fantrax_history.older_trades`
   against the published `fact_trade_log`).
6. It shows both file names, their rows and the day of each one's newest move, and asks
   `y or n`. Anything but `y` ends it with nothing changed.
7. It writes the two files at the top of the clone, over the ones of the same name, adds
   those two by name (and the list of team names when the owner has filled it in there),
   and commits just those. A write, add or commit that fails puts the clone back as it was
   and leaves the files in `upload`. Only after the commit does it remove the two files
   from `upload`, then it pushes. It never adds anything else. With nothing in `upload`, a
   changed list alone goes up; with nothing at all but a commit an earlier push left behind,
   that commit goes up.
8. A push that fails leaves the commit; the next double-click pushes it, unless the run has
   written to the repository since: the pull then cannot fast-forward and the window says so.
9. It opens the Owner steps page. It never starts a workflow.

The window is the owner's own screen, so a file's name may stand in it; no row, player
or team is printed, and git's own messages (which can hold a URL) are not.

    .venv\\Scripts\\python.exe scripts\\upload_hand_load.py [--folder CLONE]
"""
import argparse
import csv
import io
import os
import shutil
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

PRIVATE_REPO = "DeadMoney_FantasyFootball_Private"
DEFAULT_FOLDER = REPO.parent / PRIVATE_REPO
UPLOAD = "upload"
ASIDE_ENDING = ".mine"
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


def read_file(path: Path) -> bytes:
    return path.read_bytes()


def write_top(path: Path, data: bytes) -> None:
    path.write_bytes(data)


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


def repo_name(url: str) -> str:
    """The repository's name at the end of a remote address, `.git` left off."""
    name = url.strip().replace("\\", "/").rstrip("/").split("/")[-1].split(":")[-1]
    return name[:-4] if name.lower().endswith(".git") else name


def check_clone(folder: Path) -> None:
    """Stop unless the folder is a clone whose fetch and push addresses both name the
    private repository, so a clone of any other repository, this public one included,
    is never pushed to."""
    if not (folder / ".git").exists():
        raise Stop(f"{folder} is not a clone of {PRIVATE_REPO} (no git folder there); "
                   f"name the clone with --folder")
    for flag in ((), ("--push",)):
        code, url = git(folder, "remote", "get-url", *flag, REMOTE)
        if code != 0 or repo_name(url).lower() != PRIVATE_REPO.lower():
            raise Stop(f"{folder} is not a clone of {PRIVATE_REPO} (its '{REMOTE}' remote is another "
                       f"repository): nothing was changed")


def default_branch(folder: Path) -> str | None:
    """The branch the repository's HEAD points at (the one the run reads), None while
    the repository has none."""
    code, out = git(folder, "ls-remote", "--symref", REMOTE, "HEAD")
    if code != 0:
        raise Stop("the private repository could not be reached (is the network on?): nothing was changed")
    lines = out.splitlines()
    named = next((line for line in lines if line.startswith("ref:")), None)
    if named is None or not any(not line.startswith("ref:") for line in lines):
        return None
    return named.split()[1].removeprefix("refs/heads/")


def put_list_aside(folder: Path) -> tuple[Path | None, bool]:
    """(the copy, whether the list held a change of the owner's). A change in the way of a
    pull: his list is saved beside it as `<list>.mine` (no copy when he deleted it) and the
    list put back as the repository has it."""
    path = folder / LIST_NAME
    if not git(folder, "status", "--porcelain", "--", LIST_NAME)[1]:
        return None, False
    aside = None
    if path.exists():
        aside = folder / (LIST_NAME + ASIDE_ENDING)
        shutil.copy2(path, aside)
    if git(folder, "ls-files", "--error-unmatch", "--", LIST_NAME)[0] == 0:
        git(folder, "checkout", "--", LIST_NAME)
    else:
        path.unlink(missing_ok=True)
    return aside, True


def brought_in(folder: Path, before: str | None) -> list[str]:
    """The files the pull changed."""
    code, after = git(folder, "rev-parse", "--verify", "HEAD")
    if code != 0 or after == before:
        return []
    if before is None:
        return git(folder, "ls-tree", "-r", "--name-only", "HEAD")[1].splitlines()
    return git(folder, "diff", "--name-only", before, after)[1].splitlines()


def take_in(folder: Path) -> tuple[str, bool]:
    """Fast-forward the clone to the repository's default branch. Returns the branch and
    whether the list of team names came in."""
    code, branch = git(folder, "symbolic-ref", "--short", "HEAD")
    if code != 0 or not branch:
        raise Stop("the clone is on no branch: nothing was changed")
    default = default_branch(folder)
    if default is None:
        return branch, False
    if branch != default:
        raise Stop(f"the clone is on branch {branch}, but the repository's default branch is {default}, "
                   f"the one the run reads: switch the clone to {default} first; nothing was changed")
    before = git(folder, "rev-parse", "--verify", "HEAD")[1] or None
    if git(folder, "pull", "--ff-only", REMOTE, branch)[0] != 0:
        aside, changed = put_list_aside(folder)
        if not changed or git(folder, "pull", "--ff-only", REMOTE, branch)[0] != 0:
            if aside is not None:
                shutil.copy2(aside, folder / LIST_NAME)
                aside.unlink(missing_ok=True)
            raise Stop("the clone could not take in the repository's latest files with a fast-forward pull "
                       "(it holds a commit the repository lacks, or a file is in the way): nothing was changed")
        if aside is not None:
            print(f"[warn] the list of team names in the clone had your changes and the repository's list is "
                  f"newer: yours is saved beside it as {aside.name}, the new list is in place; copy your "
                  f"team ids over")
    return branch, LIST_NAME in brought_in(folder, before)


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


def read_files(files: dict) -> dict:
    """{view: bytes}. A file another program holds stops the run before anything changes."""
    data = {}
    for view, path in files.items():
        try:
            data[view] = read_file(path)
        except OSError:
            raise Stop(f"the {loader.FILE_LABEL[view]} file {path.name} cannot be read (is it open in Excel?): "
                       f"close it and double-click again; nothing was changed") from None
    return data


def moves_of(data: bytes, view: str) -> tuple[int, list]:
    """(data rows, the minute of each row that has a readable date)."""
    rows = [r for r in list(csv.reader(io.StringIO(data.decode("utf-8-sig"), newline="")))[1:] if r]
    column = loader.HEADER[view].index("Date (CST)")
    minutes = [loader.minute(r[column]) for r in rows if len(r) > column]
    return len(rows), [m for m in minutes if not pd.isna(m)]


def check_files(data: dict) -> dict:
    """The stops of steps 4 and 5, then {view: (rows, minutes)} for the summary."""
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


# ---- Putting them in the clone --------------------------------------------------
def commit_message(files: dict, with_list: bool) -> str:
    if files and with_list:
        return "Hand load: the two Fantrax files and the list of team names"
    return "Hand load: the two Fantrax files" if files else "Hand load: the list of team names"


def put_back(folder: Path, old: dict, names: list) -> None:
    """The clone as it was before a failed write, add or commit: each file at the top as it
    was (or gone), nothing staged of the names."""
    for name, content in old.items():
        try:
            if content is None:
                (folder / name).unlink(missing_ok=True)
            else:
                (folder / name).write_bytes(content)
        except OSError:
            pass
    git(folder, "reset", "-q", "--", *names)


def commit_in_clone(folder: Path, files: dict, data: dict, with_list: bool) -> None:
    """Write the two files at the top of the clone, add the names, commit just those. On any
    failure the clone is put back and a Stop says the files are still in `upload`."""
    names = [p.name for p in files.values()] + ([LIST_NAME] if with_list else [])
    old = {}
    try:
        for view, path in files.items():
            target = folder / path.name
            old[path.name] = target.read_bytes() if target.exists() else None
            write_top(target, data[view])
    except OSError:
        put_back(folder, old, names)
        raise Stop("a file at the top of the clone could not be written (is it open in another program?): "
                   "nothing was changed, the files are still in upload") from None
    if git(folder, "add", "--", *names)[0] != 0:
        put_back(folder, old, names)
        raise Stop("git could not add the files: nothing was changed, the files are still in upload")
    if git(folder, "diff", "--cached", "--quiet", "--", *names)[0] != 0:
        if git(folder, "commit", "-m", commit_message(files, with_list), "--", *names)[0] != 0:
            put_back(folder, old, names)
            raise Stop("git could not commit the files (is your name and email set in git?): nothing was "
                       "changed, the files are still in upload")
    else:
        print("[info] the clone already holds these files as they are")


def remove_from_upload(files: dict) -> None:
    for path in files.values():
        try:
            path.unlink()
        except OSError:
            print(f"[warn] {path.name} is uploaded but could not be removed from {UPLOAD} (is it open?): "
                  f"remove it by hand, or the next double-click offers it again")


# ---- The run ------------------------------------------------------------------
def run(folder: Path) -> None:
    if not have_terminal():
        raise Stop("this needs a terminal and the owner's own answer: double-click "
                   "scripts\\upload_hand_load.cmd on the PC; a script or a session cannot upload")
    check_clone(folder)
    branch, list_came_in = take_in(folder)
    files = find_files(folder / UPLOAD)
    data = read_files(files)
    seen = check_files(data) if files else {}
    with_list = (folder / LIST_NAME).exists() and bool(git(folder, "status", "--porcelain", "--", LIST_NAME)[1])
    pending = unpushed(folder, branch)
    if not files and not with_list and not pending:
        if list_came_in:
            path = (folder / LIST_NAME).resolve()
            print(f"[next] The list of team names came in from the repository. Open it with: code \"{path}\" "
                  f"Fill in the team ids it asks for, then double-click again.")
        raise Stop(f"nothing to upload: save the two Fantrax files in {UPLOAD}, then double-click again")

    if files:
        show(files, seen)
    if with_list:
        print(f"[info] the list of team names ({LIST_NAME}) is filled in or changed in the clone: it goes up too")
    if pending:
        print(f"[info] {pending} commit(s) of the clone are not yet in the repository: they go up with this "
              f"(an earlier upload that failed to push, or a commit made by hand)")
    if ask(PROMPT).strip().lower() != "y":
        raise Stop("not uploaded, nothing was changed")

    if files or with_list:
        commit_in_clone(folder, files, data, with_list)
        remove_from_upload(files)
    if git(folder, "push", "-u", REMOTE, "HEAD")[0] != 0:
        raise Stop("the push failed: the commit stays in the clone, and the next double-click pushes it, "
                   "unless the run has written to the repository since: then the pull cannot fast-forward "
                   "and the window says so; ask for help")
    print("[ok] uploaded to the private repository")
    open_page(PAGE_URL)
    print(f"[next] On the page that opened: Run workflow, pick the step {STEPS[0]}, Run workflow. If its "
          f"run says nothing refused, start it again with {STEPS[1]}. If it says team names need an id: "
          f"the run puts the list in the repository, not in your clone, so double-click again with nothing "
          f"in {UPLOAD}: it brings the list in and says where to open it.")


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
