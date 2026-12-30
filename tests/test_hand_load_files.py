"""scripts/hand_load_files.py (#1006): the two files between the owner's private
repository and the runner, on made-up files.

`gh` is replaced by a recorder that answers from a dict of made-up files: no
process starts and nothing reaches GitHub. Every name below is invented. The run
log of the workflow is public, so most tests end by asserting that no printed
line holds a made-up player, team or file name or a cell.
"""
import base64
import json
import sys
from pathlib import Path
from urllib.parse import quote, unquote

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "notebooks"))

import hand_load as hl
import hand_load_files as hlf
import load_fantrax_history as loader

PREFIX = "Fantrax-Transaction-History-"
CLAIMS = PREFIX + "Claims+Drops-"
TRADES = PREFIX + "Trade-"
LEAGUE = "Madeup League"
SECRET_PLAYER = "Zed Madeupname"
SECRET_TEAM = "Madeup Mudhens"
LIST = hlf.LIST_NAME
LEFT_OUT = loader.REVIEW_PATH.name
LEFT_ROWS = f"view,line,player,team,reason\nTRADE,2,{SECRET_PLAYER},{SECRET_TEAM},team_not_found\n"


def csv_of(view, *rows):
    header = ",".join(loader.HEADER[view])
    return ("\n".join([header, *rows]) + "\n").encode("utf-8")


CLAIM_BODY = csv_of("CLAIM_DROP", f"{SECRET_PLAYER},XYZ,LB,Claim,{SECRET_TEAM},0,\"Sun Nov 22, 2026, 09:30AM\",12")
TRADE_BODY = csv_of("TRADE", f"{SECRET_PLAYER},XYZ,LB,{SECRET_TEAM},Other Madeup,\"Sun Nov 22, 2026, 09:31AM\",12")


class Gh:
    """A recorder in place of `gh api`: answers from `files` ({name: [bytes, commit date]})."""

    def __init__(self):
        self.files = {}
        self.calls = []
        self.fail = {}
        self.shas = {}

    def __call__(self, args, stdin=None):
        self.calls.append((list(args), stdin))
        for needle, (code, err) in self.fail.items():
            if any(needle in a for a in args):
                return code, b"", err
        method = args[args.index("-X") + 1] if "-X" in args else "GET"
        path = next(a for a in args if a.startswith("repos/"))
        if path.endswith("/contents") and method == "GET":
            return 0, json.dumps([{"name": n, "type": "file"} for n in self.files]).encode(), b""
        if path.endswith("/commits"):
            name = next(a for a in args if a.startswith("path="))[5:]
            return 0, json.dumps([{"commit": {"committer": {"date": self.files[name][1]}}}]).encode(), b""
        name = path.split("/contents/", 1)[1]
        name = unquote(name)
        if method == "GET" and "Accept: application/vnd.github.raw+json" in args:
            return 0, self.files[name][0], b""
        if method == "GET":
            if name not in self.files:
                return 1, b"", b"gh: Not Found (HTTP 404)"
            body = base64.b64encode(self.files[name][0]).decode()
            return 0, json.dumps({"sha": self.shas.setdefault(name, "sha-1"), "content": body}).encode(), b""
        sent = json.loads(stdin)
        if method == "PUT":
            self.files[name] = [base64.b64decode(sent["content"]), "2026-11-22T20:00:00Z"]
        else:
            del self.files[name]
        return 0, b"{}", b""

    def add(self, name, body, at="2026-11-22T20:00:00Z"):
        self.files[name] = [body, at]


@pytest.fixture
def gh(tmp_path, monkeypatch):
    fake = Gh()
    monkeypatch.setattr(hlf, "run_gh", fake)
    monkeypatch.setattr(hlf, "TEAM_NAME_REVIEW_PATH", tmp_path / "review" / LIST)
    monkeypatch.setattr(hlf, "LEFT_OUT_PATH", tmp_path / "review" / LEFT_OUT)
    monkeypatch.setenv("GH_TOKEN", "made-up-token")
    monkeypatch.setenv("HAND_LOAD_REPO", "madeup-owner/DeadMoney_FantasyFootball_Private")
    fake.out = tmp_path / "out"
    fake.names = tmp_path / "review" / LIST
    fake.left = tmp_path / "review" / LEFT_OUT
    return fake


def both(gh, claims=CLAIMS + "20261122_0930.csv", trades=TRADES + "20261122_0931.csv"):
    gh.add(claims, CLAIM_BODY)
    gh.add(trades, TRADE_BODY)


def fetch(gh):
    return hlf.main(["fetch", "--to", str(gh.out)])


def assert_no_data(out):
    for word in (SECRET_PLAYER, "Madeupname", SECRET_TEAM, "Mudhens", "Other Madeup", LEAGUE, "Madeup League",
                 "made-up-token", "Nov 22"):
        assert word not in out, word


class TestFetchFiles:
    def test_a_name_with_a_time_keeps_it_and_the_files_are_written_under_the_loaders_names(self, gh, capsys):
        both(gh)
        assert fetch(gh) == 0
        assert sorted(p.name for p in gh.out.iterdir()) == [CLAIMS + "20261122_0930.csv", TRADES + "20261122_0931.csv"]
        assert (gh.out / (CLAIMS + "20261122_0930.csv")).read_bytes() == CLAIM_BODY
        out = capsys.readouterr().out
        assert "Claims+Drops: time 20261122_0930 (from the file name)" in out
        assert "Trade: time 20261122_0931 (from the file name)" in out

    def test_a_name_without_a_time_gets_the_last_commit_time_read_as_central(self, gh, capsys):
        gh.add(CLAIMS + "20261122.csv", CLAIM_BODY, at="2026-11-22T20:05:00Z")
        gh.add(TRADES + "20261122.csv", TRADE_BODY, at="2026-07-04T20:05:00Z")
        assert fetch(gh) == 0
        assert (gh.out / (CLAIMS + "20261122_1405.csv")).exists()
        assert (gh.out / (TRADES + "20260704_1505.csv")).exists()
        out = capsys.readouterr().out
        assert "time 20261122_1405 (from the time of its last commit, Central)" in out

    def test_a_typed_name_asks_for_no_commit_time(self, gh):
        both(gh)
        fetch(gh)
        assert not [c for c, _ in gh.calls if any(a.startswith("path=") for a in c)]

    def test_the_newest_of_two_files_of_a_view_is_taken(self, gh, capsys):
        gh.add(CLAIMS + "20261001_0800.csv", csv_of("CLAIM_DROP", "old"))
        gh.add(CLAIMS + "20261122_0930.csv", CLAIM_BODY)
        gh.add(TRADES + "20261122_0931.csv", TRADE_BODY)
        fetch(gh)
        assert [p.name for p in gh.out.iterdir() if "Claims" in p.name] == [CLAIMS + "20261122_0930.csv"]
        assert "2 file(s) of this view" in capsys.readouterr().out

    def test_a_later_commit_of_a_date_only_name_beats_an_earlier_typed_time(self, gh):
        gh.add(CLAIMS + "20261122_0900.csv", csv_of("CLAIM_DROP", "old"))
        gh.add(CLAIMS + "20261122 (1).csv", CLAIM_BODY, at="2026-11-22T21:00:00Z")
        gh.add(TRADES + "20261122_0931.csv", TRADE_BODY)
        fetch(gh)
        assert (gh.out / (CLAIMS + "20261122_1500.csv")).read_bytes() == CLAIM_BODY
        assert not (gh.out / (CLAIMS + "20261122_0900.csv")).exists()

    def test_two_files_of_a_view_with_the_same_time_are_refused_and_not_chosen_by_name(self, gh, capsys):
        both(gh)
        gh.add(CLAIMS + "20261122.csv", csv_of("CLAIM_DROP", "old"), at="2026-11-22T20:05:00Z")
        gh.add(CLAIMS + "20261122 (1).csv", CLAIM_BODY, at="2026-11-22T20:05:00Z")
        assert fetch(gh) == 1
        out = capsys.readouterr().out
        assert "2 Claims+Drops files share the newest time 20261122_1405" in out
        assert "leave only the right one" in out
        assert not gh.out.exists() and not gh.names.exists()
        assert not [c for c, _ in gh.calls if any("raw+json" in a for a in c)]
        assert_no_data(out)

    def test_two_typed_files_of_a_view_with_the_same_time_are_refused_too(self, gh, capsys):
        gh.add(TRADES + "20261122_0931.csv", TRADE_BODY)
        gh.add(TRADES + f"{LEAGUE}-20261122_0931.csv", TRADE_BODY)
        gh.add(CLAIMS + "20261122_0930.csv", CLAIM_BODY)
        assert fetch(gh) == 1
        out = capsys.readouterr().out
        assert "2 Trade files share the newest time 20261122_0931" in out
        assert_no_data(out)

    def test_an_older_tie_does_not_stop_the_newest_file(self, gh):
        gh.add(CLAIMS + "20261001.csv", csv_of("CLAIM_DROP", "a"), at="2026-10-01T20:00:00Z")
        gh.add(CLAIMS + "20261001 (1).csv", csv_of("CLAIM_DROP", "b"), at="2026-10-01T20:00:00Z")
        gh.add(CLAIMS + "20261122_0930.csv", CLAIM_BODY)
        gh.add(TRADES + "20261122_0931.csv", TRADE_BODY)
        assert fetch(gh) == 0
        assert (gh.out / (CLAIMS + "20261122_0930.csv")).read_bytes() == CLAIM_BODY

    def test_the_names_go_into_the_url_percent_encoded(self, gh):
        both(gh)
        fetch(gh)
        paths = [a for c, _ in gh.calls for a in c if "/contents/" in a]
        assert paths and all(quote(CLAIMS, safe="") in p or quote(TRADES, safe="") in p for p in paths)
        assert not any("+" in p for p in paths)

    def test_what_hand_load_reads_is_what_fetch_wrote(self, gh):
        both(gh)
        fetch(gh)
        claims = hl.newest_download(gh.out, "CLAIM_DROP")
        assert claims.name == CLAIMS + "20261122_0930.csv"
        assert hl.download_time(claims) == ("20261122_0930", "the file name")
        assert hl.newest_download(gh.out, "TRADE").name == TRADES + "20261122_0931.csv"

    def test_other_files_in_the_repository_are_left_alone(self, gh):
        both(gh)
        gh.add("README.md", b"# made up\n")
        gh.add(PREFIX + "Lineups-20261122_0930.csv", b"x\n")
        fetch(gh)
        assert sorted(p.name for p in gh.out.iterdir()) == [CLAIMS + "20261122_0930.csv", TRADES + "20261122_0931.csv"]

    def test_the_list_of_team_names_is_put_where_the_loader_reads_it(self, gh, capsys):
        both(gh)
        gh.add(LIST, f"name,reason,fantrax_team_id\n{SECRET_TEAM},not_found,t1\n".encode())
        fetch(gh)
        assert gh.names.read_text(encoding="utf-8").startswith("name,reason")
        out = capsys.readouterr().out
        assert f"{LIST}: fetched" in out
        assert_no_data(out)

    def test_with_no_list_in_the_repository_none_is_made(self, gh, capsys):
        both(gh)
        fetch(gh)
        assert not gh.names.exists()
        assert f"{LIST}: none in the private repository" in capsys.readouterr().out


class TestFetchStops:
    def test_a_missing_view_stops_before_any_file_is_written(self, gh, capsys):
        gh.add(CLAIMS + "20261122_0930.csv", CLAIM_BODY)
        assert fetch(gh) == 1
        assert not gh.out.exists() and not gh.names.exists()
        out = capsys.readouterr().out
        assert "no Trade file" in out
        assert_no_data(out)

    def test_a_missing_view_makes_no_call_to_read_a_file(self, gh):
        gh.add(CLAIMS + "20261122_0930.csv", CLAIM_BODY)
        fetch(gh)
        assert not [c for c, _ in gh.calls if any("raw+json" in a for a in c)]

    def test_a_wrong_first_row_stops_with_the_positions_and_no_cell(self, gh, capsys):
        both(gh)
        wrong = CLAIM_BODY.replace(b"Position", f"{SECRET_PLAYER}".encode(), 1)
        gh.add(CLAIMS + "20261122_0930.csv", wrong)
        assert fetch(gh) == 1
        assert not gh.out.exists()
        out = capsys.readouterr().out
        assert "has 8 column(s) in its first row, expected 8; position(s) that differ: 3" in out
        assert_no_data(out)

    def test_a_first_row_with_fewer_columns_names_the_count(self, gh, capsys):
        both(gh)
        gh.add(TRADES + "20261122_0931.csv", f"{SECRET_PLAYER},{SECRET_TEAM}\nrow\n".encode())
        assert fetch(gh) == 1
        out = capsys.readouterr().out
        assert "the Trade file has 2 column(s) in its first row, expected 7; position(s) that differ: 1, 2, 3, 4, 5, 6, 7" in out
        assert_no_data(out)

    def test_a_data_row_in_place_of_the_header_prints_no_cell(self, gh, capsys):
        both(gh)
        gh.add(CLAIMS + "20261122_0930.csv", CLAIM_BODY.split(b"\n", 1)[1])
        assert fetch(gh) == 1
        assert_no_data(capsys.readouterr().out)

    def test_a_file_that_is_not_text_stops_in_one_sentence(self, gh, capsys):
        both(gh)
        gh.add(CLAIMS + "20261122_0930.csv", b"\xff\xfe\x00\x01" + SECRET_PLAYER.encode())
        assert fetch(gh) == 1
        out = capsys.readouterr().out
        assert "not readable as UTF-8 text" in out
        assert_no_data(out)

    def test_an_empty_file_has_no_first_row(self, gh, capsys):
        both(gh)
        gh.add(TRADES + "20261122_0931.csv", b"")
        assert fetch(gh) == 1
        assert "has no first row" in capsys.readouterr().out

    def test_a_header_after_a_byte_order_mark_passes_as_the_loader_reads_it(self, gh):
        both(gh)
        gh.add(CLAIMS + "20261122_0930.csv", b"\xef\xbb\xbf" + CLAIM_BODY)
        assert fetch(gh) == 0

    def test_a_failed_call_prints_the_status_and_nothing_the_call_said(self, gh, capsys):
        both(gh)
        gh.fail["contents"] = (1, f"gh: {LEAGUE} {SECRET_PLAYER} Not Found (HTTP 404)".encode())
        assert fetch(gh) == 1
        out = capsys.readouterr().out
        assert "(HTTP 404)" in out and "is the App given access" in out
        assert_no_data(out)

    def test_a_failure_with_no_status_says_so(self, gh, capsys):
        gh.fail["contents"] = (1, b"connection reset")
        assert fetch(gh) == 1
        assert "(HTTP no status)" in capsys.readouterr().out

    def test_an_unexpected_error_prints_its_class_and_no_traceback(self, gh, capsys, monkeypatch):
        def boom(args, stdin=None):
            raise RuntimeError(f"{SECRET_PLAYER} {SECRET_TEAM} {LEAGUE}")
        monkeypatch.setattr(hlf, "run_gh", boom)
        assert fetch(gh) == 1
        captured = capsys.readouterr()
        assert captured.out.strip() == "[error] fetch failed (RuntimeError)"
        assert captured.err == ""

    def test_an_unreadable_reply_prints_its_class_only(self, gh, capsys, monkeypatch):
        monkeypatch.setattr(hlf, "run_gh", lambda args, stdin=None: (0, SECRET_PLAYER.encode(), b""))
        assert fetch(gh) == 1
        out = capsys.readouterr().out
        assert out.strip() == "[error] fetch failed (JSONDecodeError)"

    def test_no_token_or_no_repository_stops_first(self, gh, monkeypatch, capsys):
        both(gh)
        monkeypatch.delenv("GH_TOKEN")
        assert fetch(gh) == 1
        assert "GH_TOKEN and HAND_LOAD_REPO" in capsys.readouterr().out
        assert gh.calls == []

    def test_a_repository_that_is_not_owner_slash_name_is_refused(self, gh, monkeypatch, capsys):
        monkeypatch.setenv("HAND_LOAD_REPO", "owner/name/../../x")
        assert fetch(gh) == 1
        assert gh.calls == []


def local_list(gh, text):
    gh.names.parent.mkdir(parents=True, exist_ok=True)
    gh.names.write_bytes(text.encode("utf-8"))


class TestSave:
    def test_a_new_list_goes_into_the_repository(self, gh, capsys):
        local_list(gh, f"name,reason,fantrax_team_id\n{SECRET_TEAM},not_found,\n")
        assert hlf.main(["save"]) == 0
        assert gh.files[LIST][0].decode().startswith("name,reason")
        put = [(c, s) for c, s in gh.calls if "PUT" in c]
        assert len(put) == 1
        body = json.loads(put[0][1])
        assert "sha" not in body and body["message"] == hlf.SAVE_MESSAGE
        out = capsys.readouterr().out
        assert "saved in the private repository" in out
        assert_no_data(out)

    def test_a_changed_list_is_put_back_over_the_one_there_with_its_sha(self, gh):
        gh.add(LIST, b"name,reason,fantrax_team_id\nold,not_found,\n")
        local_list(gh, "name,reason,fantrax_team_id\nnew,not_found,\n")
        assert hlf.main(["save"]) == 0
        body = json.loads([s for c, s in gh.calls if "PUT" in c][0])
        assert body["sha"] == "sha-1"
        assert gh.files[LIST][0] == b"name,reason,fantrax_team_id\nnew,not_found,\n"

    def test_an_unchanged_list_makes_no_commit(self, gh, capsys):
        text = "name,reason,fantrax_team_id\nsame,not_found,\n"
        gh.add(LIST, text.encode())
        local_list(gh, text)
        assert hlf.main(["save"]) == 0
        assert not [c for c, _ in gh.calls if "PUT" in c or "DELETE" in c]
        assert "unchanged" in capsys.readouterr().out

    def test_a_list_the_load_removed_is_removed_from_the_repository(self, gh, capsys):
        gh.add(LIST, b"name,reason,fantrax_team_id\nold,not_found,\n")
        assert not gh.names.exists()
        assert hlf.main(["save"]) == 0
        assert LIST not in gh.files
        deleted = [(c, s) for c, s in gh.calls if "DELETE" in c]
        assert json.loads(deleted[0][1]) == {"message": hlf.REMOVE_MESSAGE, "sha": "sha-1"}
        assert "removed from the private repository" in capsys.readouterr().out

    def test_no_list_here_and_none_there_does_nothing(self, gh, capsys):
        assert hlf.main(["save"]) == 0
        assert not [c for c, _ in gh.calls if "PUT" in c or "DELETE" in c]
        assert "none here and none" in capsys.readouterr().out

    def test_a_failed_save_prints_the_status_only(self, gh, capsys):
        local_list(gh, f"name\n{SECRET_TEAM}\n")
        gh.fail["PUT"] = (1, f"gh: {SECRET_TEAM} (HTTP 409)".encode())
        assert hlf.main(["save"]) == 1
        out = capsys.readouterr().out
        assert "(HTTP 409)" in out
        assert_no_data(out)

    def test_the_commit_messages_hold_no_name(self):
        assert hlf.SAVE_MESSAGE.isascii() and hlf.REMOVE_MESSAGE.isascii()
        for text in (hlf.SAVE_MESSAGE, hlf.REMOVE_MESSAGE):
            assert "Madeup" not in text


class TestRoundTrip:
    def test_the_list_the_load_leaves_goes_back_and_comes_again_the_next_time(self, gh):
        both(gh)
        fetch(gh)
        local_list(gh, f"name,reason,fantrax_team_id\n{SECRET_TEAM},not_found,\n")
        hlf.main(["save"])
        gh.names.unlink()
        gh.names.parent.rmdir()
        fetch(gh)
        assert SECRET_TEAM in gh.names.read_text(encoding="utf-8")


def local_left(gh, text):
    gh.left.parent.mkdir(parents=True, exist_ok=True)
    gh.left.write_bytes(text.encode("utf-8"))


class TestLeftOutList:
    def test_the_path_is_the_loaders_own(self):
        assert hlf.LEFT_OUT_PATH.name == "review_txn_history.csv"
        text = (REPO / "scripts" / "hand_load_files.py").read_text(encoding="utf-8")
        assert '"review_txn_history' not in text

    def test_fetch_brings_the_list_where_the_loader_writes_it(self, gh, capsys):
        both(gh)
        gh.add(LEFT_OUT, LEFT_ROWS.encode())
        assert fetch(gh) == 0
        assert gh.left.read_text(encoding="utf-8") == LEFT_ROWS
        assert not gh.names.exists()
        out = capsys.readouterr().out
        assert f"{LEFT_OUT}: fetched" in out
        assert f"{LIST}: none in the private repository" in out
        assert_no_data(out)

    def test_fetch_with_no_such_list_makes_none(self, gh, capsys):
        both(gh)
        fetch(gh)
        assert not gh.left.exists()
        assert f"{LEFT_OUT}: none in the private repository" in capsys.readouterr().out

    def test_a_new_list_is_saved(self, gh, capsys):
        local_left(gh, LEFT_ROWS)
        assert hlf.main(["save"]) == 0
        assert gh.files[LEFT_OUT][0] == LEFT_ROWS.encode()
        out = capsys.readouterr().out
        assert f"{LEFT_OUT}: saved in the private repository" in out
        assert_no_data(out)

    def test_an_unchanged_list_makes_no_commit(self, gh, capsys):
        gh.add(LEFT_OUT, LEFT_ROWS.encode())
        local_left(gh, LEFT_ROWS)
        assert hlf.main(["save"]) == 0
        assert not [c for c, _ in gh.calls if "PUT" in c or "DELETE" in c]
        assert f"{LEFT_OUT}: unchanged" in capsys.readouterr().out

    def test_a_changed_list_is_put_back_with_its_sha(self, gh):
        gh.add(LEFT_OUT, b"view,line,player,team,reason\n")
        local_left(gh, LEFT_ROWS)
        assert hlf.main(["save"]) == 0
        assert json.loads([s for c, s in gh.calls if "PUT" in c][0])["sha"] == "sha-1"
        assert gh.files[LEFT_OUT][0] == LEFT_ROWS.encode()

    def test_a_list_the_load_removed_is_removed(self, gh, capsys):
        gh.add(LEFT_OUT, LEFT_ROWS.encode())
        assert hlf.main(["save"]) == 0
        assert LEFT_OUT not in gh.files
        out = capsys.readouterr().out
        assert f"{LEFT_OUT}: removed from the private repository" in out
        assert_no_data(out)

    def test_a_load_that_failed_before_it_wrote_the_list_leaves_the_last_one(self, gh):
        both(gh)
        gh.add(LEFT_OUT, LEFT_ROWS.encode())
        fetch(gh)
        assert hlf.main(["save"]) == 0
        assert gh.files[LEFT_OUT][0] == LEFT_ROWS.encode()
        assert not [c for c, _ in gh.calls if "PUT" in c or "DELETE" in c]

    def test_one_files_state_never_touches_the_others(self, gh):
        gh.add(LIST, b"name,reason,fantrax_team_id\nold,not_found,\n")
        local_left(gh, LEFT_ROWS)
        assert hlf.main(["save"]) == 0
        assert LIST not in gh.files
        assert gh.files[LEFT_OUT][0] == LEFT_ROWS.encode()

    def test_a_failure_on_one_file_is_loud_and_the_other_is_still_saved(self, gh, capsys):
        local_left(gh, LEFT_ROWS)
        local_list(gh, f"name\n{SECRET_TEAM}\n")
        gh.fail[LEFT_OUT] = (1, f"gh: {SECRET_PLAYER} (HTTP 409)".encode())
        assert hlf.main(["save"]) == 1
        assert gh.files[LIST][0].startswith(b"name")
        assert LEFT_OUT not in gh.files
        out = capsys.readouterr().out
        assert f"[error] {LEFT_OUT}: " in out and "(HTTP 409)" in out
        assert f"{LIST}: saved" in out
        assert_no_data(out)

    def test_a_failure_on_the_first_file_does_not_stop_the_second(self, gh, capsys):
        local_left(gh, LEFT_ROWS)
        local_list(gh, f"name\n{SECRET_TEAM}\n")
        gh.fail[LIST] = (1, b"gh: (HTTP 500)")
        assert hlf.main(["save"]) == 1
        assert gh.files[LEFT_OUT][0] == LEFT_ROWS.encode()
        assert LIST not in gh.files
        assert f"{LIST}: " in capsys.readouterr().out


class TestOutput:
    def test_a_whole_run_prints_no_name_and_no_cell(self, gh, capsys):
        gh.add(CLAIMS + f"{LEAGUE}-20261122_0930.csv", CLAIM_BODY)
        gh.add(TRADES + f"{LEAGUE}-20261122_0931.csv", TRADE_BODY)
        gh.add(LIST, f"name,reason,fantrax_team_id\n{SECRET_TEAM},not_found,\n".encode())
        assert fetch(gh) == 0
        local_list(gh, f"name,reason,fantrax_team_id\n{SECRET_TEAM},not_found,t9\n")
        assert hlf.main(["save"]) == 0
        captured = capsys.readouterr()
        assert_no_data(captured.out + captured.err)
        assert captured.out.count("\n") <= 6

    def test_the_script_names_no_summary_file_and_prints_no_file_name_variable(self):
        text = (REPO / "scripts" / "hand_load_files.py").read_text(encoding="utf-8")
        assert "GITHUB_STEP_SUMMARY" not in text
        for line in text.splitlines():
            if line.lstrip().startswith("print("):
                assert "{name" not in line and "{target" not in line and "{path" not in line, line
