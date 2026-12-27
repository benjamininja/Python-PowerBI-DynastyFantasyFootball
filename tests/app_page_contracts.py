"""The made-up people, rows and fake backend of the Contracts page's browser tests (#868).

Everything here is invented: three signed-in people (one team, two teams, none), four teams
with their players, moves and cap figures, and the choice rows. FakeBackend answers the Data
API reads the page makes, as the one backend would for each person: it holds each person's
teams, the window and the choice and sharing rows, and shows a choice row only as the policies
of ADR-0025 would (the person's own team, a team that shares, or any team once the deadline has
passed). The page of this PR writes nothing, so the fake refuses and records any write: a test
holds that the list stays empty. The roster comes from a static file the test answers, as the
exporter would write it. The policies themselves are proved by test_migrations_apply.py on a
throwaway database, not here.
"""
import base64
import json
import time
from urllib.parse import parse_qs, urlparse

from app_page_team import TEAM_CAP

SEASON = "2026-2027"
KIND = "fa_keep"

PEOPLE = {"owner": ["T1"], "two": ["T1", "T2"], "stranger": []}
UIDS = {person: f"00000000-0000-0000-0000-0000000007{n:02d}" for n, person in enumerate(PEOPLE, start=1)}

DEAD_MONEY_LINE = "Dead Money as of 3 Dec 2026"

RANGE = {"low": 500000.0, "median": 2000000.0, "high": 8000000.0}
SALARY_RANGE = {
    "QB": {"low": 500000.0, "median": 2000000.0, "high": 8000000.0},
    "RB": {"low": 500000.0, "median": 1000000.0, "high": 3000000.0},
    "WR": RANGE,
    "TE": RANGE,
    "DL": {"low": 750000.0, "median": 750000.0, "high": 750000.0},
    "LB": RANGE,
    "DB": RANGE,
    "OL": {"low": None, "median": None, "high": None},
    "ST": {"low": None, "median": None, "high": None},
    "Pick": {"low": None, "median": None, "high": None},
}


def player(scorer_id, name, position, nfl_team, age, contract_id, salary, due=False, price=None, moves=()):
    fa = contract_id == "FA"
    return {"scorer_id": scorer_id, "name": name, "position": position, "nfl_team": nfl_team, "age": age,
            "contract_id": contract_id, "salary": salary, "roster_slot": "Active",
            "price": price if fa else None, "choice_kind": KIND if fa else None,
            "moves": [dict(m) for m in moves], "due": fa or due or bool(moves)}


def move(list_name, move_to, reason, status):
    return {"list_name": list_name, "move_to": move_to, "reason": reason, "status": status}


MINOR_TO_FIRST = move("minor-to-1st", "1st", "Past 20 games", "Due now")
EXPIRING = move("expiring", "Expire", "Final year on a Tag: expires at season's end", "Due within 7 days")

T1_PLAYERS = [
    player("s-102", "Robin Example", "QB", "AAA", 27, "FA", 900000.0, price=1500000.0),
    player("s-103", "Rae Runner", "RB", "BBB", 22, "Minor", 500000.0, moves=[MINOR_TO_FIRST]),
    player("s-100", "Pat Placeholder", "WR", "CCC", 25, "1st", 5250000.0),
    player("s-104", "Terry Tagged", "WR", "DDD", 30, "Tag", 4000000.0, moves=[EXPIRING]),
    player("s-101", "Quinn Sample", "DL", "EEE", 24, "FA", 750000.0, price=None),
    player("s-105", "Dee Deep", "DB", None, None, "2nd", 2000000.0),
    player("s-106", "Pat Positionless", None, "FFF", 28, "1st", 1000000.0),
]
T2_PLAYERS = [
    player("s-201", "Taylor Test", "LB", "GGG", 26, "FA", 900000.0, price=900000.0),
    player("s-200", "Sam Sample", "RB", "HHH", 23, "1st", 3000000.0),
]
T3_PLAYERS = [player("s-300", "Uma Unnamed", "TE", "III", 29, "1st", 2000000.0)]

TEAM_META = {
    "T1": ("Test Team One", "Alpha", T1_PLAYERS),
    "T2": ("Test Team Two", "Beta", T2_PLAYERS),
    "T3": ("Test Team Three", "Alpha", T3_PLAYERS),
    "T4": ("Test Team Four", None, []),
}


def _teams():
    figures = {t["team_key"]: t for t in TEAM_CAP["teams"]}
    out = []
    for key, (name, conference, players) in TEAM_META.items():
        cap = figures.get(key, {"roster_captured_at": None, "seasons": [], "drops": []})
        out.append({"team_key": key, "team_name": name, "conference": conference, "division": None,
                    "roster_captured_at": cap["roster_captured_at"], "seasons": cap["seasons"],
                    "drops": cap["drops"], "players": players})
    return out


CONTRACTS = {"season_id": SEASON, "price_season": 2027, "dead_money_as_of": "2026-12-03",
             "expiring_opens_on": "2026-12-31", "salary_range": SALARY_RANGE, "teams": _teams()}


BACK_TO_MINOR = move("minor-to-1st", "Minor", "Under 20 games", "Due now")


def with_players(extra, **top):
    """A copy of the file with more players on some teams, e.g. {"T1": [player(...)]}; the base
    fixture stays as it is, so the tests of the older parts of the page keep their counts."""
    teams = [dict(t, players=list(t["players"]) + list(extra.get(t["team_key"], []))) for t in CONTRACTS["teams"]]
    return {**CONTRACTS, **top, "teams": teams}


def windows(fa_keep="open"):
    if fa_keep == "none":
        return {}
    return {KIND: {"season_id": SEASON, "choice_kind": KIND, "state": fa_keep,
                   "deadline_at": "2027-02-21T04:59:59+00:00", "final_at": "2027-03-01T04:59:59+00:00"}}


def choice_row(team_key, scorer_id, choice):
    return {"season_id": SEASON, "team_key": team_key, "scorer_id": scorer_id, "choice_kind": KIND, "choice": choice}


def _b64(data):
    return base64.urlsafe_b64encode(json.dumps(data).encode()).rstrip(b"=").decode()


def session(person):
    exp = int(time.time()) + 3600
    claims = {"sub": UIDS[person], "role": "authenticated", "aud": "authenticated", "exp": exp}
    token = f"{_b64({'alg': 'HS256', 'typ': 'JWT'})}.{_b64(claims)}.fake-{person}"
    user = {"id": UIDS[person], "aud": "authenticated", "role": "authenticated",
            "app_metadata": {"provider": "discord", "providers": ["discord"]}, "user_metadata": {},
            "created_at": "2026-12-23T00:00:00Z"}
    return {"access_token": token, "token_type": "bearer", "expires_in": 3600, "expires_at": exp,
            "refresh_token": f"refresh-{person}", "user": user}


class FakeBackend:
    def __init__(self, person, window_rows, choices=(), sharing=(), fail=()):
        self.person = person
        self.mine = set(PEOPLE[person])
        self.windows = window_rows
        self.choices = [dict(r) for r in choices]
        self.sharing = {team: shared for team, shared in sharing}
        self.fail = set(fail)
        self.calls = []
        self.writes = []

    def _state(self):
        return self.windows.get(KIND, {}).get("state", "none")

    def _visible(self, row):
        return (row["team_key"] in self.mine or self.sharing.get(row["team_key"]) is True
                or self._state() in ("passed", "final"))

    def handle(self, route, request):
        url, headers = urlparse(request.url), request.headers
        cors = {"access-control-allow-origin": "*", "access-control-allow-methods": "GET, POST, PATCH, OPTIONS",
                "access-control-allow-headers": headers.get("access-control-request-headers", "*"),
                "access-control-expose-headers": "*"}
        if request.method == "OPTIONS":
            return route.fulfill(status=204, headers=cors)
        self.calls.append((request.method, url.path))
        if url.path == "/auth/v1/logout":
            return route.fulfill(status=204, headers=cors)
        table = url.path.rsplit("/", 1)[-1]
        profile = headers.get("accept-profile") or headers.get("content-profile")
        auth = headers.get("authorization", "")
        if request.method != "GET":
            self.writes.append((request.method, table))
            return route.fulfill(status=403, headers=cors, json={"code": "42501", "message": "permission denied"})
        if not url.path.startswith("/rest/v1/") or profile != "app" or not auth.endswith(f".fake-{self.person}"):
            return route.fulfill(status=406, headers=cors, json={"message": "not in the fake"})
        if table in self.fail:
            return route.fulfill(status=500, headers=cors, json={"message": "the fake fails this read"})
        query = {k: v[0] for k, v in parse_qs(url.query).items()}
        return route.fulfill(status=200, headers=cors, json=self._read(table, query))

    def _read(self, table, query):
        if table == "my_teams":
            return [{"team_key": t} for t in sorted(self.mine)]
        if table == "choice_windows":
            return list(self.windows.values())
        wanted = query.get("season_id", f"eq.{SEASON}").removeprefix("eq.")
        if table == "contract_choices":
            return [r for r in self.choices if r["season_id"] == wanted and self._visible(r)]
        if table == "team_choice_sharing":
            return [{"season_id": SEASON, "team_key": t, "shared": s} for t, s in sorted(self.sharing.items())]
        return []
