"""The day the Dead Money inside cap room is from (#927): the backend reads it from the table,
the exporter carries it in meta.json, and the trade page shows it beside cap room.

Made-up ledger dates in the backend tests. The last two run the real export on the published
snapshot and hold the exported field equal to the newest ledger_captured_at of the table, as a
day on the league's Eastern clock, or null where the published column holds no date."""
import json
import re
import sys
import types
from pathlib import Path

import pandas as pd
import pytest

REPO = Path(__file__).resolve().parent.parent
_APP = REPO / "mouserat_trade-bud"
_BACKEND = _APP / "backend"
sys.path.insert(0, str(_BACKEND))
sys.path.insert(0, str(_APP))

try:
    import fastapi  # noqa: F401
except ImportError:
    class _Router:
        def __init__(self, *a, **k):
            pass

        def get(self, *a, **k):
            return lambda fn: fn

    _stub = types.ModuleType("fastapi")
    _stub.APIRouter = _Router
    sys.modules["fastapi"] = _stub

for _name, _value in (("HTTPException", Exception), ("Query", lambda *a, **k: None)):
    if not hasattr(sys.modules["fastapi"], _name):
        setattr(sys.modules["fastapi"], _name, _value)

import data_access as da  # noqa: E402
from routers import teams  # noqa: E402


def _roster(*captured):
    return pd.DataFrame({"team_key": [f"T{i}" for i in range(len(captured))],
                         "ledger_captured_at": pd.Series(captured, dtype="datetime64[us, UTC]")})


def _serve(monkeypatch, roster):
    monkeypatch.setattr(da, "read_parquet", lambda name: {"fact_fantasy_teams": roster}[name])


def test_the_date_is_the_newest_ledger_capture_as_an_iso_day(monkeypatch):
    _serve(monkeypatch, _roster(pd.Timestamp("2026-11-22T15:30:00", tz="UTC"),
                                pd.Timestamp("2026-12-03T15:00:00", tz="UTC"),
                                pd.Timestamp("2026-11-02T23:59:59", tz="UTC")))
    assert da.dead_money_as_of() == "2026-12-03"


def test_the_day_is_the_leagues_eastern_day_so_an_evening_capture_stays_that_day(monkeypatch):
    _serve(monkeypatch, _roster(pd.Timestamp("2026-11-23T04:30:00", tz="UTC")))
    assert da.dead_money_as_of() == "2026-11-22", "23:30 Eastern on 22 Nov"
    _serve(monkeypatch, _roster(pd.Timestamp("2026-11-23T05:00:00", tz="UTC")))
    assert da.dead_money_as_of() == "2026-11-23", "00:00 Eastern on 23 Nov"


def test_the_eastern_day_follows_daylight_saving_time(monkeypatch):
    _serve(monkeypatch, _roster(pd.Timestamp("2026-07-01T03:30:00", tz="UTC")))
    assert da.dead_money_as_of() == "2026-06-30", "23:30 EDT on 30 Jun"
    _serve(monkeypatch, _roster(pd.Timestamp("2026-07-01T04:00:00", tz="UTC")))
    assert da.dead_money_as_of() == "2026-07-01", "00:00 EDT on 1 Jul"


def test_the_day_does_not_depend_on_the_zone_the_instant_was_written_in(monkeypatch):
    late = pd.Timestamp("2026-11-22T23:30:00-05:00")
    _serve(monkeypatch, pd.DataFrame({"ledger_captured_at": [late]}))
    assert da.dead_money_as_of() == "2026-11-22"


def test_the_backends_league_clock_is_the_etls():
    text = (REPO / "notebooks" / "etl_cap.py").read_text(encoding="utf-8")
    assert re.search(r'^LEAGUE_TZ = "([^"]+)"', text, flags=re.M).group(1) == da.LEAGUE_TZ


def test_a_load_by_hand_moves_the_date_by_itself(monkeypatch):
    _serve(monkeypatch, _roster(pd.Timestamp("2026-11-22T15:30:00", tz="UTC")))
    assert teams.dead_money_as_of() == "2026-11-22"
    _serve(monkeypatch, _roster(pd.Timestamp("2026-11-22T15:30:00", tz="UTC"),
                                pd.Timestamp("2026-12-24T15:00:00", tz="UTC")))
    assert teams.dead_money_as_of() == "2026-12-24"


def test_a_blank_date_is_none_never_a_guess(monkeypatch):
    _serve(monkeypatch, _roster(pd.NaT, pd.NaT))
    assert da.dead_money_as_of() is None
    assert teams.dead_money_as_of() is None


def test_a_blank_among_dates_is_skipped_and_an_empty_table_is_none(monkeypatch):
    _serve(monkeypatch, _roster(pd.NaT, pd.Timestamp("2026-11-22T15:30:00", tz="UTC")))
    assert da.dead_money_as_of() == "2026-11-22"
    _serve(monkeypatch, _roster().iloc[0:0])
    assert da.dead_money_as_of() is None


def test_an_unreadable_value_is_blank_not_a_date(monkeypatch):
    _serve(monkeypatch, pd.DataFrame({"ledger_captured_at": ["not a date", None]}))
    assert da.dead_money_as_of() is None


def test_the_read_does_not_change_the_table_it_was_given(monkeypatch):
    roster = _roster(pd.Timestamp("2026-11-22T15:30:00", tz="UTC"))
    before = roster.copy()
    _serve(monkeypatch, roster)
    da.dead_money_as_of()
    pd.testing.assert_frame_equal(roster, before)


def test_the_exporter_writes_the_routers_answer_into_meta_json():
    src = (_APP / "export_static.py").read_text(encoding="utf-8")
    assert "teams_router.dead_money_as_of()" in src
    assert '"dead_money_as_of": dead_money_as_of' in src


def test_the_date_is_not_typed_anywhere_in_the_backend_or_the_page():
    for path in (_BACKEND / "data_access.py", _BACKEND / "routers" / "teams.py", _BACKEND / "routers" / "contracts.py",
                 _APP / "export_static.py", _APP / "frontend" / "trade.html", _APP / "frontend" / "contracts.js"):
        text = path.read_text(encoding="utf-8")
        assert "2026-11-22" not in text and "22 Nov" not in text, path.name


@pytest.fixture(scope="module")
def exported_dir(tmp_path_factory):
    """The real export on the published snapshot, with the per-team valuation files stubbed out:
    only meta.json, contracts.json and the date's own path are under test, and the valuations take
    40 seconds."""
    import export_static

    out = tmp_path_factory.mktemp("site")
    with pytest.MonkeyPatch.context() as patch:
        for name in ("read_parquet", "player_values", "draft_pick_inventory"):
            patch.setattr(da, name, getattr(da, name))
        patch.setattr(export_static.assets_router, "team_assets", lambda key: {"players": [], "picks": []})
        patch.setattr(export_static.positional_router, "league_positional_strength", lambda stance, players="all": [])
        patch.setattr(export_static.teams_router, "team_profile", lambda key, mode: {})
        export_static.export(out)
    return out / "data"


@pytest.fixture(scope="module")
def exported(exported_dir):
    return json.loads((exported_dir / "meta.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def exported_contracts(exported_dir):
    return json.loads((exported_dir / "contracts.json").read_text(encoding="utf-8"))


def test_contracts_json_holds_the_same_day_as_meta_json_and_the_table(exported, exported_contracts):
    assert "dead_money_as_of" in exported_contracts
    assert exported_contracts["dead_money_as_of"] == exported["dead_money_as_of"]
    captured = pd.to_datetime(da.read_parquet("fact_fantasy_teams")["ledger_captured_at"], utc=True, errors="coerce")
    newest = captured.max()
    expected = None if pd.isna(newest) else str(newest.tz_convert("America/New_York").date())
    assert exported_contracts["dead_money_as_of"] == expected


def test_contracts_json_field_is_null_or_a_plain_day_the_page_can_read(exported_contracts):
    value = exported_contracts["dead_money_as_of"]
    if value is None:
        return
    assert isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value)
    assert pd.Timestamp(value).date().isoformat() == value


def test_the_contracts_page_types_no_day_and_never_passes_it_through_a_date():
    contracts_js = (_APP / "frontend" / "contracts.js").read_text(encoding="utf-8")
    assert "Dead Money as of " in contracts_js and '"unknown"' in contracts_js
    assert "2026-11-22" not in contracts_js and "22 Nov" not in contracts_js
    assert "new Date" not in contracts_js.split("function deadMoneyLine")[1].split("function dropRow")[0]


def test_meta_json_holds_the_newest_ledger_capture_of_the_table_as_an_eastern_day(exported):
    captured = pd.to_datetime(da.read_parquet("fact_fantasy_teams")["ledger_captured_at"], utc=True, errors="coerce")
    newest = captured.max()
    expected = None if pd.isna(newest) else str(newest.tz_convert("America/New_York").date())
    assert exported["dead_money_as_of"] == expected


def test_the_field_is_null_or_a_plain_day_the_page_can_read(exported):
    value = exported["dead_money_as_of"]
    if value is None:
        return
    assert isinstance(value, str) and len(value) == 10
    assert pd.Timestamp(value).date().isoformat() == value
