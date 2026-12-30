"""The owner's monthly hand load of the transaction history, in one command (#1006).

The owner saves the two files of the league's Transactions history page
(view CLAIM_DROP and view TRADE) into one folder. This command takes the
newest file of each view there, copies each to the raw folder under the name
`scripts/load_fantrax_history.py` reads, and runs the commands that already
exist, in order, as child processes on this interpreter:

1. `scripts/load_team_names.py --apply`, only when the owner's list of team
   names (data/review/review_team_names.csv) existed when this command began:
   the owner has then seen it.
2. `notebooks/04r_fantrax_roster_state.py`, a fresh getTeamRosters reply, so
   the loader's two checks on the reply's age pass.
3. `scripts/load_fantrax_history.py`, with `--write` only when this command
   got `--write`.

It copies none of their logic, never moves or changes the original files,
and prints counts and plain sentences only: no player, team or owner name.

Run from the repo root, against the store (-Store gives the two settings):
    .\\run.ps1 -Store scripts\\hand_load.py --from FOLDER           (counts only)
    .\\run.ps1 -Store scripts\\hand_load.py --from FOLDER --write   (stores them)
"""
import argparse
import csv
import datetime
import os
import shutil
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import load_fantrax_history as loader
from etl_helpers import DATA, TEAM_NAME_REVIEW_PATH

RAW = DATA / "raw"
TEAM_NAMES = TEAM_NAME_REVIEW_PATH
VIEWS = ("CLAIM_DROP", "TRADE")
PARTIAL_ENDINGS = (".crdownload", ".part", ".partial", ".download", ".tmp")
PREFIX = "Fantrax-Transaction-History-"
STEP_TEAM_NAMES = REPO / "scripts" / "load_team_names.py"
STEP_ROSTER = REPO / "notebooks" / "04r_fantrax_roster_state.py"
STEP_LOAD = REPO / "scripts" / "load_fantrax_history.py"


def check_store() -> None:
    """Stop, before any step, when the store's two settings are not there."""
    missing = [name for name in ("ETL_STORAGE", "SUPABASE_DB_URL") if not os.environ.get(name)]
    if missing or os.environ["ETL_STORAGE"] != "postgres":
        raise SystemExit("[error] the store's settings are not there; start this command with "
                         "run.ps1 -Store, as in: .\\run.ps1 -Store scripts\\hand_load.py --from FOLDER")


def newest_download(folder, view: str) -> Path:
    """The newest file of `view` in `folder`. Stops, in one plain sentence, when there
    is none or when the newest is a download the browser has not finished."""
    label = loader.FILE_LABEL[view]
    found = [p for p in Path(folder).glob(f"{PREFIX}{label}-*") if p.is_file()]
    done = [p for p in found if p.suffix.lower() == ".csv"]
    partial = [p for p in found if p.name.lower().endswith(PARTIAL_ENDINGS)]
    if not done and not partial:
        raise SystemExit(f"[error] no {label} file in {folder}: save the {label} download there first")
    newest = max(done, key=lambda p: (download_time(p)[0], p.stat().st_mtime)) if done else None
    if partial and (newest is None or max(p.stat().st_mtime for p in partial) >= newest.stat().st_mtime):
        raise SystemExit(f"[error] the {label} download in {folder} is not finished (the browser's "
                         f"unfinished-download ending): wait for it to end, then run again")
    return newest


def download_time(path) -> tuple[str, str]:
    """(`YYYYMMDD_hhmm`, where it came from): the time typed in the name, else the
    file's last-modified time in Central."""
    m = loader.TYPED_TIME.search(Path(path).name)
    if m:
        return f"{m.group(1)}_{m.group(2)}", "the file name"
    at = datetime.datetime.fromtimestamp(Path(path).stat().st_mtime, ZoneInfo(loader.DOWNLOAD_TZ))
    return at.strftime("%Y%m%d_%H%M"), "the file's last-modified time, Central"


def copy_in(source: Path, view: str, raw_dir: Path) -> Path:
    """Copy `source` into `raw_dir` under the loader's name with its time. The
    original is left as it is."""
    stamp, origin = download_time(source)
    target = Path(raw_dir) / f"{PREFIX}{loader.FILE_LABEL[view]}-{stamp}.csv"
    Path(raw_dir).mkdir(parents=True, exist_ok=True)
    if not (target.exists() and target.samefile(source)):
        shutil.copy2(source, target)
    print(f"[info] {loader.FILE_LABEL[view]}: time {stamp} (from {origin})")
    return target


def run_command(command: list) -> int:
    """One child process, this PC's environment, this interpreter's python."""
    return subprocess.run(command, cwd=REPO).returncode


def step(name: str, script: Path, *args: str) -> None:
    code = run_command([sys.executable, str(script), *args])
    if code != 0:
        print(f"[error] step '{name}' failed with exit code {code}; the steps after it did not run")
        raise SystemExit(code)
    print(f"[ok] step '{name}' done")


def names_needing_an_id(path: Path) -> int:
    """How many names on the owner's list still need his team id (a taken guess
    is only for him to look over)."""
    if not path.exists():
        return 0
    with open(path, newline="", encoding="utf-8") as f:
        return sum(1 for row in csv.DictReader(f)
                   if row.get("reason") != "guess_90" and not (row.get("fantrax_team_id") or "").strip())


def say_next(write: bool, folder) -> None:
    if write:
        print("[ok] written to the store. The next Daily Run publishes it.")
        return
    need = names_needing_an_id(TEAM_NAMES)
    if os.environ.get("GITHUB_ACTIONS") == "true":
        if need:
            print(f"[next] {need} team name(s) need a team id. Fill them in {TEAM_NAMES.name} in the "
                  f"private repository, on GitHub, then start Owner steps with count-hand-load again.")
        else:
            print("[next] If nothing above says the load refused or a Gate failed, start Owner steps "
                  "with store-hand-load to store them.")
        return
    command = f".\\run.ps1 -Store scripts\\hand_load.py --from \"{folder}\""
    if need:
        path = Path(TEAM_NAMES).resolve()
        print(f"[next] {need} team name(s) need a team id. Fill them in the list at {path}")
        print(f'[next] Open it in VS Code with: code "{path}"')
        print(f"[next] Then run the same command again: {command}")
    else:
        print(f"[next] If nothing above says the load refused or a Gate failed, the same command with --write stores them:{command} --write")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Hand-load the transaction history from two saved files.")
    parser.add_argument("--from", dest="source", type=Path, default=RAW,
                        help="the folder holding the two downloaded files (default data/raw)")
    parser.add_argument("--write", action="store_true", help="store the load; without it, only count")
    args = parser.parse_args(argv)

    check_store()
    files = {view: newest_download(args.source, view) for view in VIEWS}
    names_seen = Path(TEAM_NAMES).exists()
    for view in VIEWS:
        copy_in(files[view], view, RAW)
    if names_seen:
        step("team names", STEP_TEAM_NAMES, "--apply")
    else:
        print("[info] no list of team names yet: the team names step is skipped")
    step("roster", STEP_ROSTER)
    step("load", STEP_LOAD, *(["--write"] if args.write else []))
    say_next(args.write, args.source)
    return 0


if __name__ == "__main__":
    sys.exit(main())
