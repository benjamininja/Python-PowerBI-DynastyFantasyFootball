"""01b: the dim_contract seed holds the bylaws penalty table (#559, ADR-0024).

The test runs the seed notebook's own definition cell up to the write, so it
reads what the notebook builds, never a copy of it.
"""
import json
import sys
from pathlib import Path

import pandas as pd
import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "notebooks"))

from etl_helpers import CFG

CELL_ID = "ec828fe8"
WRITE = "dim_contract = build_dim_contract("

PENALTY_TABLE = {
    "Minor": (0.0, False),
    "1st": (0.5, True),
    "2nd": (0.4, True),
    "3rd": (0.0, False),
    "4th": (0.5, True),
    "5th": (0.4, True),
    "6th": (0.0, False),
    "Tag": (0.5, True),
    "X": (0.0, False),
    "FA": (0.0, False),
    "Pick": (0.0, False),
}


@pytest.fixture(scope="module")
def seed() -> pd.DataFrame:
    nb = json.loads((REPO / "notebooks" / "01b_dim_contract_seed.ipynb").read_text(encoding="utf-8"))
    cell = next(c for c in nb["cells"] if c["id"] == CELL_ID)
    src = cell["source"] if isinstance(cell["source"], str) else "".join(cell["source"])
    ns = {"pd": pd, "CFG": CFG}
    exec(src[: src.index(WRITE)], ns)
    return ns["build_dim_contract"](ns["_CONTRACT_DEFS"])


def test_the_seed_has_the_eleven_contracts(seed):
    assert seed["contract_id"].tolist() == list(PENALTY_TABLE)


def test_x_costs_nothing_and_is_not_guaranteed(seed):
    x = seed[seed["contract_id"] == "X"].iloc[0]
    assert x["cap_hit_pct"] == 0.0
    assert not x["guaranteed"]


def test_the_minor_note_gives_the_adr_0019_limit_of_20_games(seed):
    note = seed.loc[seed["contract_id"] == "Minor", "notes"].iloc[0]
    assert "GP > 20" in note and "GP > 19" not in note


def test_every_contract_keeps_its_percentage_and_guarantee(seed):
    got = {r.contract_id: (r.cap_hit_pct, bool(r.guaranteed)) for r in seed.itertuples()}
    assert got == PENALTY_TABLE
