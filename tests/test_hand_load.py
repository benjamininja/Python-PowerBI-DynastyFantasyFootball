"""scripts/hand_load.py (#1006): the order of the commands, what is handed on, the
two files and their time, and the stops, on made-up files.

A recorder stands in for every child command and every folder is a tmp_path:
nothing here starts a process, reaches the store or writes under data/. Every
name below is invented.
"""
import datetime
import os
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "notebooks"))

import hand_load as hl

CLAIMS = "Fantrax-Transaction-History-Claims+Drops-"
TRADES = "Fantrax-Transaction-History-Trade-"
SECRET_NAME = "Zed Madeupname"


@pytest.fixture
def world(tmp_path, monkeypatch):
    raw = tmp_path / "raw"
    inbox = tmp_path / "inbox"
    inbox.mkdir()
    names = tmp_path / "review" / "review_team_names.csv"
    monkeypatch.setattr(hl, "RAW", raw)
    monkeypatch.setattr(hl, "TEAM_NAMES", names)
    monkeypatch.setenv("ETL_STORAGE", "postgres")
    monkeypatch.setenv("SUPABASE_DB_URL", "postgres://made-up")
    monkeypatch.delenv("GITHUB_ACTIONS", raising=False)
    calls = []
    fail = {}

    def recorder(command):
        calls.append(command)
        return fail.get(Path(command[1]).name, 0)

    monkeypatch.setattr(hl, "run_command", recorder)
    return type("World", (), {"raw": raw, "inbox": inbox, "names": names, "calls": calls, "fail": fail})


def put(folder, name, text="Player,Team\n", mtime=None):
    path = Path(folder) / name
    path.write_text(text, encoding="utf-8")
    if mtime is not None:
        os.utime(path, (mtime, mtime))
    return path


def both(world, claims=CLAIMS + "20261122_0930.csv", trades=TRADES + "20261122_0931.csv"):
    put(world.inbox, claims)
    put(world.inbox, trades)


def scripts_run(world):
    return [Path(c[1]).name for c in world.calls]


class TestOrder:
    def test_without_a_list_the_names_step_is_skipped(self, world):
        both(world)
        assert hl.main(["--from", str(world.inbox)]) == 0
        assert scripts_run(world) == ["04r_fantrax_roster_state.py", "load_fantrax_history.py"]

    def test_a_list_at_the_start_runs_apply_first(self, world):
        both(world)
        world.names.parent.mkdir()
        world.names.write_text("name,reason,fantrax_team_id\n", encoding="utf-8")
        hl.main(["--from", str(world.inbox)])
        assert scripts_run(world) == ["load_team_names.py", "04r_fantrax_roster_state.py",
                                      "load_fantrax_history.py"]
        assert world.calls[0][2:] == ["--apply"]

    def test_the_commands_run_on_this_interpreter(self, world):
        both(world)
        hl.main(["--from", str(world.inbox)])
        assert all(c[0] == sys.executable for c in world.calls)

    def test_the_copies_exist_before_the_first_command(self, world, monkeypatch):
        both(world)
        seen = []
        monkeypatch.setattr(hl, "run_command", lambda c: seen.append(sorted(p.name for p in world.raw.iterdir())) or 0)
        hl.main(["--from", str(world.inbox)])
        assert seen[0] == [CLAIMS + "20261122_0930.csv", TRADES + "20261122_0931.csv"]


class TestWrite:
    def test_write_is_handed_on_only_when_given(self, world, capsys):
        both(world)
        hl.main(["--from", str(world.inbox)])
        assert "--write" not in world.calls[-1]
        assert "--write stores them" in capsys.readouterr().out
        world.calls.clear()
        hl.main(["--from", str(world.inbox), "--write"])
        assert world.calls[-1][2:] == ["--write"]
        assert all("--write" not in c for c in world.calls[:-1])
        assert "next Daily Run publishes it" in capsys.readouterr().out


class TestFiles:
    def test_a_name_with_a_time_keeps_it(self, world):
        both(world)
        hl.main(["--from", str(world.inbox)])
        assert (world.raw / (CLAIMS + "20261122_0930.csv")).exists()

    def test_a_name_without_a_time_gets_the_modified_time_in_central(self, world, capsys):
        at = datetime.datetime(2026, 11, 22, 14, 5, tzinfo=ZoneInfo("America/Chicago"))
        put(world.inbox, CLAIMS + "20261122.csv", mtime=at.timestamp())
        put(world.inbox, TRADES + "20261122.csv", mtime=at.timestamp())
        hl.main(["--from", str(world.inbox)])
        assert (world.raw / (CLAIMS + "20261122_1405.csv")).exists()
        assert (world.raw / (TRADES + "20261122_1405.csv")).exists()
        out = capsys.readouterr().out
        assert "20261122_1405" in out and "last-modified" in out

    def test_the_newest_of_two_files_is_taken(self, world):
        put(world.inbox, CLAIMS + "20261001_0800.csv", text="old\n")
        put(world.inbox, CLAIMS + "20261122_0930.csv", text="new\n")
        put(world.inbox, TRADES + "20261122_0931.csv")
        hl.main(["--from", str(world.inbox)])
        assert (world.raw / (CLAIMS + "20261122_0930.csv")).read_text(encoding="utf-8") == "new\n"
        assert not (world.raw / (CLAIMS + "20261001_0800.csv")).exists()

    @staticmethod
    def central(hour, minute):
        return datetime.datetime(2026, 11, 22, hour, minute, tzinfo=ZoneInfo("America/Chicago")).timestamp()

    def test_a_later_date_only_file_beats_an_earlier_typed_time(self, world):
        put(world.inbox, CLAIMS + "20261122_0900.csv", text="old\n", mtime=self.central(9, 0))
        put(world.inbox, CLAIMS + "20261122.csv", text="new\n", mtime=self.central(15, 0))
        put(world.inbox, TRADES + "20261122_0931.csv")
        hl.main(["--from", str(world.inbox)])
        assert (world.raw / (CLAIMS + "20261122_1500.csv")).read_text(encoding="utf-8") == "new\n"
        assert not (world.raw / (CLAIMS + "20261122_0900.csv")).exists()

    def test_the_browsers_second_download_beats_the_date_only_first(self, world):
        put(world.inbox, CLAIMS + "20261122.csv", text="old\n", mtime=self.central(9, 0))
        put(world.inbox, CLAIMS + "20261122 (1).csv", text="new\n", mtime=self.central(15, 0))
        put(world.inbox, TRADES + "20261122_0931.csv")
        hl.main(["--from", str(world.inbox)])
        assert (world.raw / (CLAIMS + "20261122_1500.csv")).read_text(encoding="utf-8") == "new\n"

    def test_a_later_download_beats_the_copy_of_the_first_run_in_the_same_folder(self, world):
        world.raw.mkdir()
        put(world.raw, CLAIMS + "20261122_0900.csv", text="old\n", mtime=self.central(9, 0))
        put(world.raw, CLAIMS + "20261122.csv", text="new\n", mtime=self.central(15, 0))
        put(world.raw, TRADES + "20261122_0931.csv")
        hl.main(["--from", str(world.raw)])
        assert (world.raw / (CLAIMS + "20261122_1500.csv")).read_text(encoding="utf-8") == "new\n"

    def test_the_original_is_unchanged(self, world):
        both(world)
        source = world.inbox / (CLAIMS + "20261122_0930.csv")
        before = (source.read_bytes(), source.stat().st_mtime)
        hl.main(["--from", str(world.inbox)])
        assert (source.read_bytes(), source.stat().st_mtime) == before
        assert sorted(p.name for p in world.inbox.iterdir()) == [CLAIMS + "20261122_0930.csv",
                                                                 TRADES + "20261122_0931.csv"]

    def test_the_raw_folder_is_made_when_it_is_not_there(self, world):
        both(world)
        assert not world.raw.exists()
        hl.main(["--from", str(world.inbox)])
        assert world.raw.is_dir()


class TestStops:
    def test_a_missing_view_stops_before_any_command(self, world):
        put(world.inbox, CLAIMS + "20261122_0930.csv")
        with pytest.raises(SystemExit) as stop:
            hl.main(["--from", str(world.inbox)])
        assert "Trade" in str(stop.value)
        assert world.calls == [] and not world.raw.exists()

    def test_an_unfinished_download_stops_before_any_command(self, world):
        both(world)
        put(world.inbox, TRADES + "20261123_0800.csv.crdownload", mtime=4_000_000_000)
        with pytest.raises(SystemExit) as stop:
            hl.main(["--from", str(world.inbox)])
        assert "not finished" in str(stop.value) and "Trade" in str(stop.value)
        assert world.calls == [] and not world.raw.exists()

    def test_an_unfinished_download_alone_is_not_a_file(self, world):
        put(world.inbox, CLAIMS + "20261122_0930.csv.part")
        put(world.inbox, TRADES + "20261122_0931.csv")
        with pytest.raises(SystemExit) as stop:
            hl.main(["--from", str(world.inbox)])
        assert "not finished" in str(stop.value) and world.calls == []

    def test_no_store_settings_stops_first_and_names_run_ps1(self, world, monkeypatch):
        both(world)
        monkeypatch.delenv("SUPABASE_DB_URL")
        with pytest.raises(SystemExit) as stop:
            hl.main(["--from", str(world.inbox)])
        assert "run.ps1 -Store" in str(stop.value)
        assert world.calls == [] and not world.raw.exists()

    def test_a_failing_step_stops_the_ones_after_it(self, world, capsys):
        both(world)
        world.fail["04r_fantrax_roster_state.py"] = 7
        with pytest.raises(SystemExit) as stop:
            hl.main(["--from", str(world.inbox)])
        assert stop.value.code == 7
        assert scripts_run(world) == ["04r_fantrax_roster_state.py"]
        assert "step 'roster' failed with exit code 7" in capsys.readouterr().out


class TestEnd:
    def test_names_needing_an_id_are_counted_with_the_path_and_the_vscode_command(self, world, capsys):
        both(world)
        world.names.parent.mkdir()
        world.names.write_text(
            "name,reason,fantrax_team_id\n"
            f"{SECRET_NAME},not_found,\n"
            "Other Madeup,guess_90,\n"
            "Third Madeup,not_found,f3\n", encoding="utf-8")
        hl.main(["--from", str(world.inbox)])
        out = capsys.readouterr().out
        assert "1 team name(s) need a team id" in out
        assert str(world.names.resolve()) in out and f'code "{world.names.resolve()}"' in out
        assert "stores them" not in out

    def test_on_the_runner_the_end_names_the_list_in_the_private_repository_and_the_option(self, world, capsys,
                                                                                         monkeypatch):
        both(world)
        world.names.parent.mkdir()
        world.names.write_text(
            "name,reason,fantrax_team_id\n"
            f"{SECRET_NAME},not_found,\n"
            "Other Madeup,guess_90,\n", encoding="utf-8")
        monkeypatch.setenv("GITHUB_ACTIONS", "true")
        hl.main(["--from", str(world.inbox)])
        out = capsys.readouterr().out
        assert "1 team name(s) need a team id" in out
        assert "review_team_names.csv in the private repository" in out
        assert "count-hand-load again" in out
        assert "run.ps1" not in out and "code " not in out and str(world.names.resolve()) not in out
        assert SECRET_NAME not in out

    def test_on_the_runner_with_no_name_waiting_the_end_names_the_store_option(self, world, capsys, monkeypatch):
        both(world)
        monkeypatch.setenv("GITHUB_ACTIONS", "true")
        hl.main(["--from", str(world.inbox)])
        out = capsys.readouterr().out
        assert "start Owner steps with store-hand-load" in out
        assert "run.ps1" not in out and "--write" not in out

    def test_on_the_runner_a_written_load_ends_as_on_the_pc(self, world, capsys, monkeypatch):
        both(world)
        monkeypatch.setenv("GITHUB_ACTIONS", "true")
        hl.main(["--from", str(world.inbox), "--write"])
        assert "next Daily Run publishes it" in capsys.readouterr().out

    def test_a_value_other_than_true_leaves_the_pcs_end(self, world, capsys, monkeypatch):
        both(world)
        monkeypatch.setenv("GITHUB_ACTIONS", "false")
        hl.main(["--from", str(world.inbox)])
        assert "run.ps1 -Store" in capsys.readouterr().out

    def test_no_printed_line_holds_a_name(self, world, capsys):
        both(world)
        world.names.parent.mkdir()
        world.names.write_text(f"name,reason,fantrax_team_id\n{SECRET_NAME},not_found,\n", encoding="utf-8")
        put(world.inbox, CLAIMS + "20261201_0900.csv", text=f"{SECRET_NAME}\n")
        hl.main(["--from", str(world.inbox)])
        out = capsys.readouterr().out
        assert SECRET_NAME not in out and "Madeupname" not in out
