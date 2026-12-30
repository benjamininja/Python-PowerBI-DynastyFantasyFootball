"""The made-up overview file of the front page's tests (#999, PR 2).

OVERVIEW is what data/overview.json holds in these tests: six made-up teams in two made-up
conferences, seven positions, two sets of ranks. No published table is read. NOW is the clock
each browser test sets: Tuesday 2026-12-29 at 10:00 Eastern.
"""
import copy

NOW = "2026-12-29T15:00:00Z"
NOW_EPOCH = 1798556400

POSITIONS = [("QB", "offense"), ("RB", "offense"), ("WR", "offense"), ("TE", "offense"),
             ("DL", "defense"), ("LB", "defense"), ("DB", "defense")]
CONTRACT_RANKS = {
    "T1": [2, 2, 4, 5, 6, 6, 3],
    "T2": [1, 3, 2, 1, 5, 4, 6],
    "T3": [3, 1, 1, 2, 4, 5, 5],
    "T4": [4, 5, 3, 3, 1, 2, 1],
    "T5": [5, 4, 6, 6, 2, 1, 2],
    "T6": [6, 6, 5, 4, 3, 3, 4],
}
NAMES = {"T1": "Alpha", "T2": "Bravo", "T3": "Charlie", "T4": "Delta", "T5": "Echo", "T6": "Foxtrot"}
CONFERENCE_NAMES = {"T1": "North", "T2": "North", "T3": "North", "T4": "South", "T5": "South", "T6": "South"}
CAP = {"T1": 30_000_000, "T2": 25_500_000, "T3": 20_000_000, "T4": 15_250_000, "T5": None, "T6": -1_200_000}
ACTIVITY = {"T1": ("active", 0.9), "T2": ("active", 0.8), "T3": ("occasional", 0.5),
            "T4": ("occasional", 0.4), "T5": ("inactive", 0.0), "T6": ("occasional", 0.45)}
PIECES = {"T1": (4, 1), "T2": (0, 0), "T3": (2, 5), "T4": (1, 1), "T5": (0, 0), "T6": (3, 0)}
TOP_THIRD = 2
MISSING = ("T6", "TE")


def _cells(key, ranks, flip):
    cells = {}
    for (position, _), rank in zip(POSITIONS, ranks):
        shown = 7 - rank if flip else rank
        has = (key, position) != MISSING
        cells[position] = {"rank": shown if has else None, "value": 50.0 if has else None,
                           "from_middle": 1.0 if has else None, "count": 3, "valued_count": 3,
                           "top_third": has and shown <= TOP_THIRD, "has_values": has}
    return cells


def _team(index, key):
    out, inn = PIECES[key]
    level, score = ACTIVITY[key]
    return {
        "team_key": key, "team_name": NAMES[key], "conference": "East" if index < 3 else "West",
        "conference_name": CONFERENCE_NAMES[key], "division": f"Div {index}",
        "cap_room": CAP[key], "cap_room_next": 1_000_000, "activity": level, "activity_score": score,
        "pieces_out": out, "pieces_in": inn, "waiver_moves": 1, "free_agent_moves": 2,
        "sets": {
            "contract": {"age": 24.0 + index * 1.1, "players": 20, "positions": _cells(key, CONTRACT_RANKS[key], False)},
            "all": {"age": 26.0 + index * 1.1, "players": 24, "positions": _cells(key, CONTRACT_RANKS[key], True)},
        },
    }


def fact(kind, at, week=None, last=None, playoff=None):
    return {"kind": kind, "at": at, "week": week, "last": last, "playoff": playoff}


COMING_UP = [
    fact("lineup", "2026-12-25T01:15:00+00:00", 15, False, False),
    fact("lineup", "2026-12-31T01:15:00+00:00", 16, False, True),
    fact("lineup", "2027-01-07T01:15:00+00:00", 17, True, True),
    fact("choices_due", "2026-12-31T04:59:00+00:00"),
    fact("choices_final", "2027-01-03T04:59:00+00:00"),
    fact("results", "2027-01-12T05:00:00+00:00"),
    fact("season_start", "2027-03-01"),
]
MOVES_DUE = [
    {"list_name": "expiring", "move_to": "6th", "count": 2},
    {"list_name": "minor-to-1st", "move_to": "1st", "count": 3},
    {"list_name": "minor-to-1st", "move_to": "Minor", "count": 1},
]

OVERVIEW = {
    "season_id": "S26", "next_season_id": "S27",
    "roster_captured_at": "2026-12-20T15:00:00+00:00", "dead_money_as_of": "2026-11-22",
    "values_week": "2026-12-31", "n_teams": 6,
    "positions": [{"position": p, "side": s} for p, s in POSITIONS],
    "coming_up": COMING_UP, "moves_due": MOVES_DUE,
    "teams": [_team(i, k) for i, k in enumerate(sorted(NAMES))],
}


def variant(**changes):
    made = copy.deepcopy(OVERVIEW)
    made.update(copy.deepcopy(changes))
    return made
