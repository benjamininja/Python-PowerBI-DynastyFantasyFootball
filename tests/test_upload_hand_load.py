"""scripts/upload_hand_load.py (#1182): the owner's double-click upload of the two
hand-load files, on throwaway repositories and made-up files.

Every repository here is made in the test's own temporary folder: the clone's
`origin` is a bare repository beside it, so every push goes there and nowhere
else. Git's global and system settings are switched off. The terminal, the
y/n prompt, the browser and the published trade log are replaced by seams of the
script, so no browser opens and no table is read. Every name below is invented.
"""
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "notebooks"))

import upload_hand_load as uh
import load_fantrax_history as loader

PREFIX = "Fantrax-Transaction-History-"
CLAIMS = PREFIX + "Claims+Drops-20261122_0930.csv"
TRADES = PREFIX + "Trade-20261122_0931.csv"
LIST = "review_team_names.csv"
UPLOAD_DIR = "upload"
SECRET_PLAYER = "Zed Madeupname"
SECRET_TEAM = "Madeup Mudhens"
DAY = "Sun Nov 22, 2026, 09:31AM"


def csv_of(view, *rows):
    header = ",".join(loader.HEADER[view])
    return ("\n".join([header, *rows]) + "\n").encode("utf-8")


def claims_body(extra=""):
    return csv_of("CLAIM_DROP",
                  f'{SECRET_PLAYER},XYZ,LB,Claim,{SECRET_TEAM},0,"Sun Nov 22, 2026, 09:30AM",12',
                  f'{SECRET_PLAYER}{extra},XYZ,LB,Drop,{SECRET_TEAM},,"Sat Nov 21, 2026, 08:00AM",12')


def trade_body(extra=""):
    return csv_of("TRADE", f'{SECRET_PLAYER}{extra},XYZ,LB,{SECRET_TEAM},Other Madeup,"{DAY}",12')


def offers_body():
    """Five different minutes, all earlier than the stored log's newest trade."""
    rows = [f'{SECRET_PLAYER},XYZ,LB,{SECRET_TEAM},Other Madeup,"Sun Nov 15, 2026, 09:0{i}AM",11'
            for i in range(5)]
    return csv_of("TRADE", *rows)


def git(cwd, *args, check=True):
    done = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)
    if check and done.returncode != 0:
        raise AssertionError(f"git {args} failed: {done.stderr}")
    return done.stdout.strip()


class World:
    def __init__(self, root: Path):
        self.root = root
        self.bare = root / f"{uh.PRIVATE_REPO}.git"
        self.clone = root / "private"
        subprocess.run(["git", "init", "--bare", "--initial-branch=main", str(self.bare)],
                       check=True, capture_output=True)
        self.clone = self.make_clone("private")
        self.upload = self.clone / "upload"
        self.upload.mkdir()
        self.log = None

    def make_clone(self, name):
        path = self.root / name
        subprocess.run(["git", "clone", str(self.bare), str(path)], check=True, capture_output=True)
        git(path, "symbolic-ref", "HEAD", "refs/heads/main")
        git(path, "config", "user.name", "Madeup Owner")
        git(path, "config", "user.email", "madeup-owner")
        return path

    def seed(self):
        """One commit in the repository, pushed: a readme."""
        (self.clone / "README.md").write_text("made up\n")
        git(self.clone, "add", "README.md")
        git(self.clone, "commit", "-m", "seed")
        git(self.clone, "push", "-u", "origin", "HEAD")

    def drop_files(self, claims=None, trade=None):
        (self.upload / CLAIMS).write_bytes(claims if claims is not None else claims_body())
        (self.upload / TRADES).write_bytes(trade if trade is not None else trade_body())

    def remote_names(self):
        done = subprocess.run(["git", "-C", str(self.bare), "ls-tree", "-r", "--name-only", "main"],
                              capture_output=True, text=True)
        return sorted(done.stdout.splitlines()) if done.returncode == 0 else []

    def remote_count(self):
        done = subprocess.run(["git", "-C", str(self.bare), "rev-list", "--count", "main"],
                              capture_output=True, text=True)
        return int(done.stdout) if done.returncode == 0 else 0

    def remote_file(self, name):
        done = subprocess.run(["git", "-C", str(self.bare), "show", f"main:{name}"], capture_output=True)
        assert done.returncode == 0
        return done.stdout.replace(b"\r\n", b"\n")

    def head(self):
        done = subprocess.run(["git", "-C", str(self.clone), "rev-parse", "--verify", "HEAD"],
                              capture_output=True, text=True)
        return done.stdout.strip() if done.returncode == 0 else None

    def last_commit_names(self):
        return sorted(git(self.clone, "show", "--name-only", "--format=", "HEAD").split("\n"))


@pytest.fixture
def world(tmp_path, monkeypatch):
    config = tmp_path / "gitconfig"
    config.write_text("")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_TERMINAL_PROMPT", "0")
    root = tmp_path / "w"
    root.mkdir()
    return World(root)


class Seams:
    def __init__(self):
        self.answers = []
        self.asked = []
        self.pages = []
        self.trade_log = None
        self.terminal = True


@pytest.fixture
def seams(monkeypatch):
    s = Seams()

    def ask(prompt):
        s.asked.append(prompt)
        return s.answers.pop(0)

    monkeypatch.setattr(uh, "have_terminal", lambda: s.terminal)
    monkeypatch.setattr(uh, "ask", ask)
    monkeypatch.setattr(uh, "open_page", lambda url: s.pages.append(url))
    monkeypatch.setattr(uh, "read_trade_log", lambda: s.trade_log)
    return s


def run(world):
    return uh.main(["--folder", str(world.clone)])


# ---- The upload itself ---------------------------------------------------------
def test_first_upload_into_an_empty_repository(world, seams, capsys):
    world.drop_files()
    seams.answers = ["y"]
    assert run(world) == 0
    assert world.remote_names() == sorted([CLAIMS, TRADES])
    assert world.remote_file(CLAIMS) == claims_body()
    assert not (world.upload / CLAIMS).exists() and not (world.upload / TRADES).exists()
    assert (world.clone / CLAIMS).read_bytes() == claims_body()
    assert seams.asked == [uh.PROMPT]
    assert seams.pages == [uh.PAGE_URL] and uh.PAGE_URL.endswith("/actions/workflows/owner-steps.yml")
    out = capsys.readouterr().out
    assert CLAIMS in out and TRADES in out
    assert "2 row(s)" in out and "1 row(s)" in out and "2026-11-22" in out
    assert "count-hand-load" in out
    assert SECRET_PLAYER not in out and SECRET_TEAM not in out and "Other Madeup" not in out


def test_second_month_with_the_same_names_replaces_them(world, seams):
    world.drop_files()
    seams.answers = ["y"]
    assert run(world) == 0
    world.drop_files(claims_body(" Two"), trade_body(" Two"))
    seams.answers = ["y"]
    assert run(world) == 0
    assert world.remote_count() == 2
    assert world.remote_names() == sorted([CLAIMS, TRADES])
    assert world.remote_file(CLAIMS) == claims_body(" Two")
    assert world.remote_file(TRADES) == trade_body(" Two")
    assert len(seams.pages) == 2


def test_a_list_the_run_wrote_in_between_is_taken_in_and_not_committed_again(world, seams):
    world.drop_files()
    seams.answers = ["y"]
    assert run(world) == 0
    other = world.make_clone("other")
    (other / LIST).write_text("name,fantrax_team_id\nMadeup Mudhens,\n")
    git(other, "add", LIST)
    git(other, "commit", "-m", "the run wrote a list")
    git(other, "push", "origin", "HEAD")
    world.drop_files(claims_body(" Two"), trade_body(" Two"))
    seams.answers = ["y"]
    assert run(world) == 0
    assert (world.clone / LIST).exists()
    assert world.last_commit_names() == sorted([CLAIMS, TRADES])
    assert LIST in world.remote_names()
    assert world.remote_file(CLAIMS) == claims_body(" Two")


def test_a_filled_in_list_goes_with_the_files(world, seams):
    world.seed()
    (world.clone / LIST).write_text("name,fantrax_team_id\nMadeup Mudhens,\n")
    git(world.clone, "add", LIST)
    git(world.clone, "commit", "-m", "list")
    git(world.clone, "push", "origin", "HEAD")
    (world.clone / LIST).write_text("name,fantrax_team_id\nMadeup Mudhens,123\n")
    world.drop_files()
    seams.answers = ["y"]
    assert run(world) == 0
    assert world.last_commit_names() == sorted([CLAIMS, TRADES, LIST])
    assert b"123" in world.remote_file(LIST)


def test_the_list_alone(world, seams):
    world.seed()
    (world.clone / LIST).write_text("name,fantrax_team_id\nMadeup Mudhens,\n")
    git(world.clone, "add", LIST)
    git(world.clone, "commit", "-m", "list")
    git(world.clone, "push", "origin", "HEAD")
    (world.clone / LIST).write_text("name,fantrax_team_id\nMadeup Mudhens,123\n")
    before = world.remote_count()
    seams.answers = ["y"]
    assert run(world) == 0
    assert world.last_commit_names() == [LIST]
    assert world.remote_count() == before + 1
    assert b"123" in world.remote_file(LIST)
    assert seams.pages == [uh.PAGE_URL]


def test_nothing_to_upload_asks_nothing_and_changes_nothing(world, seams, capsys):
    world.seed()
    before_head, before_remote = world.head(), world.remote_count()
    assert run(world) == 1
    assert "nothing to upload" in capsys.readouterr().out.lower()
    assert seams.asked == [] and seams.pages == []
    assert world.head() == before_head and world.remote_count() == before_remote


def test_an_empty_clone_takes_in_what_the_remote_got_since(world, seams):
    other = world.make_clone("other")
    (other / LIST).write_text("name,fantrax_team_id\nMadeup Mudhens,\n")
    git(other, "add", LIST)
    git(other, "commit", "-m", "the run wrote a list")
    git(other, "push", "-u", "origin", "HEAD")
    world.drop_files()
    seams.answers = ["y"]
    assert run(world) == 0
    assert sorted(world.remote_names()) == sorted([CLAIMS, TRADES, LIST])


# ---- Nothing is added but the two files and the list --------------------------
def test_offers_and_stray_files_are_never_added(world, seams):
    world.seed()
    (world.clone / "offers").mkdir()
    (world.clone / "offers" / "all-offers.csv").write_text("made up\n")
    (world.clone / "stray.txt").write_text("stray\n")
    (world.clone / "staged.txt").write_text("staged\n")
    git(world.clone, "add", "staged.txt")
    (world.upload / "notes.txt").write_text("a note in upload\n")
    world.drop_files()
    seams.answers = ["y"]
    assert run(world) == 0
    assert world.remote_names() == sorted(["README.md", CLAIMS, TRADES])
    assert world.last_commit_names() == sorted([CLAIMS, TRADES])
    assert git(world.clone, "diff", "--cached", "--name-only") == "staged.txt"
    assert (world.upload / "notes.txt").exists()


# ---- A stop changes nothing ---------------------------------------------------
def only_one_view(world):
    world.drop_files()
    (world.upload / TRADES).unlink()


def only_the_trade(world):
    world.drop_files()
    (world.upload / CLAIMS).unlink()


def two_trades(world):
    world.drop_files()
    (world.upload / (PREFIX + "Trade-20261123_1000.csv")).write_bytes(trade_body(" Two"))


def unfinished(world):
    world.drop_files()
    (world.upload / TRADES).unlink()
    (world.upload / (TRADES + ".crdownload")).write_bytes(b"part")


def wrong_header(world):
    world.drop_files(trade=b"Player,Team\nA,B\n")


def all_offers(world):
    world.drop_files(trade=offers_body())
    # the stored log's newest trade is later than every offer of the file
    world.log = pd.DataFrame({"event_date": [pd.Timestamp("2026-11-20 10:00")]})


@pytest.mark.parametrize("setup, needle", [
    (only_one_view, "Trade"),
    (only_the_trade, "Claims+Drops"),
    (two_trades, "2 Trade files"),
    (unfinished, "not finished"),
    (wrong_header, "column"),
    (all_offers, "offers"),
], ids=["missing_trade", "missing_claims", "two_of_one_view", "unfinished_download",
        "wrong_first_row", "list_of_all_offers"])
def test_a_stop_moves_nothing_and_commits_nothing(world, seams, capsys, setup, needle):
    world.seed()
    setup(world)
    seams.trade_log = world.log
    present = sorted(p.name for p in world.upload.iterdir())
    before_head, before_remote = world.head(), world.remote_count()
    assert run(world) != 0
    assert needle in capsys.readouterr().out
    assert sorted(p.name for p in world.upload.iterdir()) == present
    assert world.head() == before_head and world.remote_count() == before_remote
    assert seams.asked == [] and seams.pages == []
    assert git(world.clone, "status", "--porcelain", "--", ".", ":!upload").strip() == ""


def test_a_completed_trade_file_with_few_older_trades_goes_through(world, seams):
    world.seed()
    world.drop_files(trade=csv_of("TRADE", *[
        f'{SECRET_PLAYER},XYZ,LB,{SECRET_TEAM},Other Madeup,"Sun Nov 15, 2026, 09:0{i}AM",11' for i in range(3)]))
    seams.trade_log = pd.DataFrame({"event_date": [pd.Timestamp("2026-11-20 10:00")]})
    seams.answers = ["y"]
    assert run(world) == 0


@pytest.mark.parametrize("answer", ["n", "", "yes", "N", "maybe"])
def test_anything_but_y_changes_nothing(world, seams, answer):
    world.seed()
    world.drop_files()
    before_head, before_remote = world.head(), world.remote_count()
    seams.answers = [answer]
    assert run(world) != 0
    assert (world.upload / CLAIMS).exists() and (world.upload / TRADES).exists()
    assert world.head() == before_head and world.remote_count() == before_remote
    assert seams.pages == []


def test_no_terminal_stops_before_anything(world, seams, capsys):
    world.seed()
    world.drop_files()
    seams.terminal = False
    before_head = world.head()
    assert run(world) != 0
    assert "terminal" in capsys.readouterr().out
    assert seams.asked == [] and seams.pages == []
    assert (world.upload / CLAIMS).exists() and world.head() == before_head


def test_a_folder_that_is_no_clone_stops(world, seams, tmp_path, capsys):
    assert uh.main(["--folder", str(tmp_path / "missing")]) != 0
    assert "clone" in capsys.readouterr().out
    assert seams.asked == []


def test_a_pull_that_cannot_fast_forward_stops_and_changes_nothing(world, seams, capsys):
    world.seed()
    (world.clone / "local.txt").write_text("local\n")
    git(world.clone, "add", "local.txt")
    git(world.clone, "commit", "-m", "local, not pushed")
    other = world.make_clone("other")
    (other / "remote.txt").write_text("remote\n")
    git(other, "add", "remote.txt")
    git(other, "commit", "-m", "remote")
    git(other, "push", "origin", "HEAD")
    world.drop_files()
    before_head, before_remote = world.head(), world.remote_count()
    assert run(world) != 0
    assert "fast-forward" in capsys.readouterr().out
    assert (world.upload / CLAIMS).exists()
    assert world.head() == before_head and world.remote_count() == before_remote
    assert seams.asked == []


# ---- A push that fails, then goes through -------------------------------------
@pytest.mark.parametrize("seeded", [True, False], ids=["seeded", "first_upload"])
def test_a_failed_push_keeps_the_commit_and_the_next_run_pushes_it(world, seams, capsys, seeded, tmp_path):
    if seeded:
        world.seed()
    git(world.clone, "config", "remote.origin.pushurl", str(tmp_path / "gone" / f"{uh.PRIVATE_REPO}.git"))
    world.drop_files()
    seams.answers = ["y"]
    assert run(world) != 0
    out = capsys.readouterr().out.lower()
    assert "push" in out and "written to the repository since" in out
    assert world.last_commit_names() == sorted([CLAIMS, TRADES])
    assert not (world.upload / CLAIMS).exists()
    assert seams.pages == []
    assert world.remote_names() == (["README.md"] if seeded else [])
    git(world.clone, "config", "--unset", "remote.origin.pushurl")
    seams.answers = ["y"]
    assert run(world) == 0
    assert CLAIMS in world.remote_names() and TRADES in world.remote_names()
    assert seams.pages == [uh.PAGE_URL]
    assert world.remote_count() == (2 if seeded else 1)


# ---- Review of #1196: F1, F2 (blocking), F3 to F7, F9, F10 ---------------------
def test_f1_a_clone_of_another_repository_is_refused(world, seams, tmp_path, capsys):
    other_bare = tmp_path / "w" / "SomeOtherRepository.git"
    subprocess.run(["git", "init", "--bare", "--initial-branch=main", str(other_bare)],
                   check=True, capture_output=True)
    path = tmp_path / "w" / "elsewhere"
    subprocess.run(["git", "clone", str(other_bare), str(path)], check=True, capture_output=True)
    git(path, "config", "user.name", "Madeup Owner")
    git(path, "config", "user.email", "madeup-owner")
    (path / UPLOAD_DIR).mkdir()
    (path / UPLOAD_DIR / CLAIMS).write_bytes(claims_body())
    (path / UPLOAD_DIR / TRADES).write_bytes(trade_body())
    seams.answers = ["y"]
    assert uh.main(["--folder", str(path)]) != 0
    assert "not a clone of" in capsys.readouterr().out
    assert seams.asked == [] and seams.pages == []
    assert (path / UPLOAD_DIR / CLAIMS).exists()
    done = subprocess.run(["git", "-C", str(other_bare), "rev-list", "--all", "--count"],
                          capture_output=True, text=True)
    assert done.stdout.strip() == "0"


def test_f1_a_push_address_of_another_repository_is_refused_too(world, seams, tmp_path, capsys):
    world.seed()
    world.drop_files()
    git(world.clone, "config", "remote.origin.pushurl", str(tmp_path / "w" / "SomeOtherRepository.git"))
    before = world.head()
    assert run(world) != 0
    assert "not a clone of" in capsys.readouterr().out
    assert (world.upload / CLAIMS).exists() and world.head() == before


def test_f2_a_clone_on_another_branch_is_refused_and_pushes_no_side_branch(world, seams, capsys):
    world.seed()
    git(world.clone, "switch", "-c", "side")
    world.drop_files()
    seams.answers = ["y"]
    assert run(world) != 0
    assert "default branch" in capsys.readouterr().out
    assert seams.asked == [] and seams.pages == []
    assert (world.upload / CLAIMS).exists()
    assert "side" not in git(world.bare, "branch", "--list")


@pytest.mark.parametrize("seeded", [True, False], ids=["seeded", "first_upload"])
def test_f3_a_failed_commit_puts_the_clone_back_and_leaves_the_files(world, seams, capsys, seeded):
    if seeded:
        world.seed()
    hook = world.clone / ".git" / "hooks" / "pre-commit"
    hook.write_text("#!/bin/sh\nexit 1\n")
    hook.chmod(0o755)
    world.drop_files()
    seams.answers = ["y"]
    before = world.head()
    assert run(world) != 0
    assert "nothing was changed" in capsys.readouterr().out
    assert (world.upload / CLAIMS).exists() and (world.upload / TRADES).exists()
    assert world.head() == before
    assert git(world.clone, "status", "--porcelain", "--", ".", ":!upload").strip() == ""
    assert git(world.clone, "diff", "--cached", "--name-only") == ""
    hook.unlink()
    seams.answers = ["y"]
    assert run(world) == 0
    assert CLAIMS in world.remote_names() and TRADES in world.remote_names()


def test_f3_a_file_open_in_excel_stops_before_anything_changes(world, seams, monkeypatch, capsys):
    world.seed()
    world.drop_files()
    real = uh.read_file

    def locked(path):
        if path.name == TRADES:
            raise PermissionError
        return real(path)
    monkeypatch.setattr(uh, "read_file", locked)
    before = world.head()
    assert run(world) != 0
    assert "open in Excel" in capsys.readouterr().out
    assert seams.asked == []
    assert (world.upload / CLAIMS).exists() and (world.upload / TRADES).exists()
    assert world.head() == before


def test_f3_a_failed_write_puts_the_first_file_back(world, seams, monkeypatch, capsys):
    world.drop_files()
    seams.answers = ["y"]
    assert run(world) == 0
    first_month = (world.clone / CLAIMS).read_bytes()
    world.drop_files(claims_body(" Two"), trade_body(" Two"))
    real, calls = uh.write_top, []

    def second_fails(path, data):
        calls.append(path.name)
        if len(calls) == 2:
            raise PermissionError
        return real(path, data)
    monkeypatch.setattr(uh, "write_top", second_fails)
    seams.answers = ["y"]
    head = world.head()
    assert run(world) != 0
    assert (world.clone / CLAIMS).read_bytes() == first_month
    assert git(world.clone, "status", "--porcelain", "--", ".", ":!upload").strip() == ""
    assert (world.upload / CLAIMS).exists() and (world.upload / TRADES).exists()
    assert world.head() == head


def test_f4_a_list_the_run_wrote_is_named_when_it_comes_in(world, seams, capsys):
    world.seed()
    other = world.make_clone("other")
    (other / LIST).write_text("name,fantrax_team_id\nMadeup Mudhens,\n")
    git(other, "add", LIST)
    git(other, "commit", "-m", "the run wrote a list")
    git(other, "push", "origin", "HEAD")
    assert run(world) != 0
    out = capsys.readouterr().out
    assert "came in from the repository" in out and LIST in out
    assert (world.clone / LIST).exists()


def test_f4_the_last_line_says_to_come_back_with_nothing_in_upload(world, seams, capsys):
    world.drop_files()
    seams.answers = ["y"]
    assert run(world) == 0
    assert "with nothing in upload" in capsys.readouterr().out


def test_f6_a_deleted_list_is_not_removed_from_the_repository(world, seams):
    world.seed()
    (world.clone / LIST).write_text("name,fantrax_team_id\nMadeup Mudhens,\n")
    git(world.clone, "add", LIST)
    git(world.clone, "commit", "-m", "list")
    git(world.clone, "push", "origin", "HEAD")
    (world.clone / LIST).unlink()
    world.drop_files()
    seams.answers = ["y"]
    assert run(world) == 0
    assert world.last_commit_names() == sorted([CLAIMS, TRADES])
    assert LIST in world.remote_names()


def test_f7_a_commit_made_by_hand_is_named_before_the_question(world, seams, capsys):
    world.seed()
    (world.clone / "by-hand.txt").write_text("by hand\n")
    git(world.clone, "add", "by-hand.txt")
    git(world.clone, "commit", "-m", "by hand")
    world.drop_files()
    seams.answers = ["y"]
    assert run(world) == 0
    assert "not yet in the repository" in capsys.readouterr().out
    assert "by-hand.txt" in world.remote_names()


def test_f9_no_terminal_is_read_from_both_streams(monkeypatch):
    class Stream:
        def __init__(self, tty):
            self.tty = tty

        def isatty(self):
            return self.tty
    for stdin, stdout, expected in ((True, True, True), (False, True, False), (True, False, False)):
        monkeypatch.setattr(sys, "stdin", Stream(stdin))
        monkeypatch.setattr(sys, "stdout", Stream(stdout))
        assert uh.have_terminal() is expected


def test_f9_the_trade_log_is_read_from_the_snapshot_and_the_setting_comes_back(monkeypatch):
    monkeypatch.setenv("ETL_STORAGE", "postgres")
    seen = []
    log = pd.DataFrame({"event_date": [pd.Timestamp("2026-11-20 10:00")]})
    monkeypatch.setattr(uh.etl, "table_exists", lambda name: seen.append(os.environ.get("ETL_STORAGE")) or True)
    monkeypatch.setattr(uh.etl, "read_table", lambda name: seen.append(os.environ.get("ETL_STORAGE")) or log)
    assert uh.read_trade_log() is log
    assert seen == [None, None] and os.environ["ETL_STORAGE"] == "postgres"
    monkeypatch.setattr(uh.etl, "table_exists", lambda name: False)
    assert uh.read_trade_log() is None
    assert os.environ["ETL_STORAGE"] == "postgres"


# ---- Second review of #1196: F12, F13, F14 -------------------------------------
def commit_list(world, text="name,fantrax_team_id\nMadeup Mudhens,\n"):
    (world.clone / LIST).write_text(text)
    git(world.clone, "add", LIST)
    git(world.clone, "commit", "-m", "list")
    git(world.clone, "push", "origin", "HEAD")


@pytest.mark.parametrize("known_to_git", [True, False], ids=["list_git_knows", "list_git_does_not_know"])
def test_f12_a_list_with_the_owners_changes_stops_the_pull_with_a_way_on(world, seams, capsys, known_to_git):
    world.seed()
    if known_to_git:
        commit_list(world)
    mine = "name,fantrax_team_id\nMadeup Mudhens,222\n"
    (world.clone / LIST).write_text(mine)
    other = world.make_clone("other")
    if not known_to_git:
        git(other, "pull", "origin", "main")
    (other / LIST).write_text("name,fantrax_team_id\nMadeup Mudhens,\nOther Madeup,\n")
    git(other, "add", LIST)
    git(other, "commit", "-m", "the run wrote a newer list")
    git(other, "push", "origin", "HEAD")
    world.drop_files()
    head = world.head()
    status = git(world.clone, "status", "--porcelain")
    top = sorted(p.name for p in world.clone.iterdir() if p.is_file())
    assert run(world) != 0
    out = capsys.readouterr().out
    assert "rename yours to my_team_names.csv" in out and str((world.clone / LIST).resolve()) in out
    assert (world.clone / LIST).read_bytes().replace(b"\r\n", b"\n") == mine.encode()
    assert not (world.clone / "my_team_names.csv").exists()
    assert sorted(p.name for p in world.clone.iterdir() if p.is_file()) == top
    assert git(world.clone, "status", "--porcelain") == status and world.head() == head
    assert (world.upload / CLAIMS).exists() and seams.asked == []
    # the owner renames his list; the same run now takes the new one in
    (world.clone / LIST).rename(world.clone / "my_team_names.csv")
    (world.upload / CLAIMS).unlink()
    (world.upload / TRADES).unlink()
    assert run(world) != 0
    assert "came in from the repository" in capsys.readouterr().out
    assert b"Other Madeup" in (world.clone / LIST).read_bytes()
    assert (world.clone / "my_team_names.csv").read_bytes().replace(b"\r\n", b"\n") == mine.encode()


def test_f13_a_list_the_load_removed_does_not_come_in_as_one_to_fill(world, seams, capsys):
    world.seed()
    commit_list(world)
    other = world.make_clone("other")
    git(other, "pull", "origin", "main")
    git(other, "rm", "-q", LIST)
    git(other, "commit", "-m", "the load removed the list")
    git(other, "push", "origin", "HEAD")
    assert run(world) != 0
    out = capsys.readouterr().out
    assert "came in" not in out and "nothing to upload" in out
    assert not (world.clone / LIST).exists()


def test_f14_a_file_saved_again_while_the_window_waits_stays_in_upload(world, seams, monkeypatch, capsys):
    world.seed()
    world.drop_files()

    def answer(prompt):
        (world.upload / CLAIMS).write_bytes(claims_body(" Again"))
        return "y"
    monkeypatch.setattr(uh, "ask", answer)
    assert run(world) == 0
    assert (world.upload / CLAIMS).read_bytes() == claims_body(" Again")
    assert not (world.upload / TRADES).exists()
    assert world.remote_file(CLAIMS) == claims_body()
    assert "saved again" in capsys.readouterr().out


# ---- The icon ------------------------------------------------------------------
def test_f10_the_cmd_says_where_the_venv_commands_are():
    text = (REPO / "scripts" / "upload_hand_load.cmd").read_text()
    assert "run.ps1" not in text and "notebooks\\README.md" in text


def test_the_cmd_starts_this_checkouts_venv_and_keeps_the_window_open():
    text = (REPO / "scripts" / "upload_hand_load.cmd").read_text()
    assert r"%~dp0..\.venv\Scripts\python.exe" in text
    assert r"%~dp0upload_hand_load.py" in text
    assert text.rstrip().lower().endswith("pause")
