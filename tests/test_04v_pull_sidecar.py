"""04v pull sidecar (#370): the server totals and rows parsed of each filter
pull, saved beside the raw file. The pull itself is gone (#857); these two
helpers take a meta dict and touch no Fantrax, no network."""
import importlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "notebooks"))

mv = importlib.import_module("04v_minor_contracts")


def _entry(pages, rows, total_pages, total_rows):
    return {"pages_fetched": pages, "rows_parsed": rows,
            "totalNumPages": total_pages, "totalNumResults": total_rows}


WHOLE = {"MINOR_FANTASY_AVAILABLE": _entry(2, 3, 2, 3),
         "MINOR_FANTASY_TAKEN": _entry(1, 1, 1, 1)}


class TestSidecar:
    def test_writes_the_totals_per_filter(self, tmp_path, capsys):
        path = tmp_path / "wk_pull.json"
        mv.write_pull_sidecar(WHOLE, path)
        side = json.loads(path.read_text(encoding="utf-8"))
        assert side == WHOLE
        out = capsys.readouterr().out
        assert "MINOR_FANTASY_AVAILABLE: totalNumResults=3 totalNumPages=2" in out
        assert "MINOR_FANTASY_TAKEN: totalNumResults=1" in out

    def test_write_to_missing_directory_does_not_raise(self, tmp_path, capsys):
        mv.write_pull_sidecar({"F": {"pages_fetched": 1, "rows_parsed": 1}},
                              tmp_path / "nope" / "x_pull.json")
        assert "[warn] pull sidecar not written" in capsys.readouterr().out

    def test_malformed_meta_does_not_raise(self, tmp_path, capsys):
        mv.write_pull_sidecar({"F": {}}, tmp_path / "x_pull.json")
        assert "[warn] pull sidecar not written" in capsys.readouterr().out


class TestShortFilters:
    def test_whole_pull_reports_nothing(self):
        assert mv.short_filters(WHOLE) == []

    def test_fewer_pages_than_the_server_count(self):
        out = mv.short_filters({"F": _entry(1, 3, 2, 3)})
        assert len(out) == 1
        assert "F:" in out[0] and "pages_fetched=1" in out[0] and "totalNumPages=2" in out[0]

    def test_fewer_rows_than_the_server_total(self):
        out = mv.short_filters({"F": _entry(2, 2, 2, 3)})
        assert len(out) == 1
        assert "rows_parsed=2" in out[0] and "totalNumResults=3" in out[0]

    def test_no_totals_is_not_whole(self):
        meta = {"F": {"pages_fetched": 1, "rows_parsed": 1,
                      "totalNumPages": None, "totalNumResults": None},
                "G": {"pages_fetched": 1, "rows_parsed": 1}}
        assert len(mv.short_filters(meta)) == 2

    def test_one_line_per_short_filter_only(self):
        meta = {"A": _entry(1, 1, 1, 1), "B": _entry(1, 1, 2, 5)}
        out = mv.short_filters(meta)
        assert len(out) == 1 and out[0].startswith("B:")
