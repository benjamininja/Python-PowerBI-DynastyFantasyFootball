"""The made-up people, rows and fake backend of the Contracts page's browser tests (#868).

Everything here is invented: signed-in people (one team, two teams, none, and three with a role and no
team: a commissioner, a commissioner of another league and the app admin), four teams
with their players, moves and cap figures, and the choice rows. FakeBackend answers the Data
API reads the page makes, as the one backend would for each person: it holds each person's
teams, the window and the choice and sharing rows, and shows a choice row only as the policies
of ADR-0025 would (the person's own team, a team that shares, or any team once the deadline has
passed). A write is answered as the policies would answer it (a column outside the grants, a
window that is not open, a team that is not the person's, a duplicate key), and every write is
recorded in `writes`: a test of a page that only reads holds that the list stays empty. The
roster comes from a static file the test answers, as the exporter would write it. The policies
themselves are proved by test_migrations_apply.py on a throwaway database, not here.
"""
import base64
import json
import time
from urllib.parse import parse_qs, urlparse

SEASON = "2026-2027"
KIND = "fa_keep"

# "stranger" is the guest: signed in, no team and no role. A commissioner or the app admin owns no team here, and
# "elsewhere" is a commissioner of another league only (#1107).
PEOPLE = {"owner": ["T1"], "two": ["T1", "T2"], "stranger": [], "commissioner": [], "elsewhere": [], "admin": []}
ROLES = {
    "commissioner": [{"role": "commissioner", "league_key": "football"}],
    "elsewhere": [{"role": "commissioner", "league_key": "other"}],
    "admin": [{"role": "app_admin", "league_key": "*"}],
}
UIDS = {person: f"00000000-0000-0000-0000-0000000007{n:02d}" for n, person in enumerate(PEOPLE, start=1)}

NEXT = "2027-2028"
THIS = "2026-2027"


def _season(season_id, current, **figures):
    base = {"season_id": season_id, "is_current_season": current, "original_cap": 100000000.0,
            "reinvestment_cap": 0.0, "charged_salary": 60000000.0, "ir_salary": 0.0, "minors_salary": 0.0,
            "dead_money": 0.0, "cap_room": 40000000.0}
    return {**base, **figures}


def _charge(season_id, pct, money):
    return {"season_id": season_id, "cap_hit_pct": pct, "dead_money": money}


DEAD_MONEY_AS_OF = "2026-12-03"
DEAD_MONEY_LINE = "Dead Money as of 3 Dec 2026"
DEAD_MONEY_UNKNOWN = "Dead Money as of unknown"

TEAM_CAP = {"dead_money_as_of": DEAD_MONEY_AS_OF, "teams": [
    {"team_key": "T1", "team_name": "Test Team One", "roster_captured_at": "2026-11-22T15:30:00+00:00",
     "seasons": [
         _season(THIS, True, ir_salary=3000000.0, minors_salary=1250000.0, dead_money=7500000.0, cap_room=32500000.0),
         _season(NEXT, False, dead_money=6000000.0, cap_room=34000000.0, charged_salary=60000000.0),
     ],
     "drops": [
         {"scorer_id": "s-100", "name": "Pat Placeholder", "position": "WR", "drop_date": "2026-10-05",
          "contract_id": "1st", "contract_value": 10000000.0, "assumed": False,
          "charges": [_charge(THIS, 0.5, 5000000.0), _charge(NEXT, 0.4, 4000000.0)]},
         {"scorer_id": "s-101", "name": "Quinn Sample", "position": "DL", "drop_date": "2026-11-01",
          "contract_id": "2nd", "contract_value": 5000000.0, "assumed": False,
          "charges": [_charge(THIS, 0.5, 2500000.0)]},
         {"scorer_id": "s-102", "name": None, "position": None, "drop_date": "2026-11-10",
          "contract_id": "Tag", "contract_value": 4000000.0, "assumed": True,
          "charges": [_charge(NEXT, 0.5, 2000000.0)]},
     ]},
    {"team_key": "T2", "team_name": "Test Team Two", "roster_captured_at": None,
     "seasons": [
         _season(THIS, True, reinvestment_cap=2500000.0, cap_room=-5000000.0),
         _season(NEXT, False, cap_room=-1250000.0),
     ],
     "drops": []},
    {"team_key": "T3", "team_name": "Test Team Three", "roster_captured_at": "2026-11-22T15:30:00+00:00",
     "seasons": [_season(THIS, True, dead_money=1000000.0), _season(NEXT, False)],
     "drops": [{"scorer_id": "s-300", "name": "Uma Unnamed", "position": "TE", "drop_date": "2026-09-01",
                "contract_id": "1st", "contract_value": 2000000.0, "assumed": False,
                "charges": [_charge(THIS, 0.5, 1000000.0)]}]},
]}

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


SEASONS_OF = {"1st": 3, "2nd": 2, "Tag": 1, "FA": 1, "Minor": 3}


def player(scorer_id, name, position, nfl_team, age, contract_id, salary, due=False, price=None, moves=(),
           rollover=None, minor_games=None, slot="Bench", seasons=-1):
    """`seasons` is the router's own number of the copy (this season counted); -1 reads it off SEASONS_OF
    (a Minor holds the three seasons of 1st), None is a copy dim_contract gives no term. An FA copy also
    holds seasons_if_kept, the X season added."""
    fa = contract_id == "FA"
    seasons = SEASONS_OF.get(contract_id) if seasons == -1 else seasons
    return {"scorer_id": scorer_id, "name": name, "position": position, "nfl_team": nfl_team, "age": age,
            "contract_id": contract_id, "salary": salary, "roster_slot": slot,
            "price": price if fa else None, "choice_kind": KIND if fa else None,
            "moves": [dict(m) for m in moves], "due": fa or due or bool(moves), "rollover": rollover,
            "minor_games": minor_games, "seasons": seasons,
            "seasons_if_kept": seasons + 1 if fa and seasons is not None else None}


def games(played, limit=20):
    """The minor_games of a Minor in the file: the router works out left, never below zero."""
    return {"played": played, "limit": limit, "left": None if played is None else max(0, limit - played)}


def published(decision, label, salary, action=None):
    """One published row of fact_rollover_label as the router writes it into the file."""
    return {"decision": decision, "contract_next": label, "salary_next": salary, "action": action}


def move(list_name, move_to, reason, status):
    return {"list_name": list_name, "move_to": move_to, "reason": reason, "status": status}


MINOR_TO_FIRST = move("minor-to-1st", "1st", "Past 20 games", "Due now")
EXPIRING = move("expiring", "Expire", "Final year on a Tag: expires at season's end", "Due within 7 days")

T1_PLAYERS = [
    player("s-102", "Robin Example", "QB", "AAA", 27, "FA", 900000.0, price=1500000.0, slot="Starter"),
    player("s-103", "Rae Runner", "RB", "BBB", 22, "Minor", 500000.0, moves=[MINOR_TO_FIRST], minor_games=games(23),
           slot="Minors"),
    player("s-100", "Pat Placeholder", "WR", "CCC", 25, "1st", 5250000.0, slot="Starter"),
    player("s-104", "Terry Tagged", "WR", "DDD", 30, "Tag", 4000000.0, moves=[EXPIRING], slot="IR"),
    player("s-101", "Quinn Sample", "DL", "EEE", 24, "FA", 750000.0, price=None),
    player("s-105", "Dee Deep", "DB", None, None, "2nd", 2000000.0),
    player("s-106", "Pat Positionless", None, "FFF", 28, "1st", 1000000.0),
]
T2_PLAYERS = [
    player("s-201", "Taylor Test", "LB", "GGG", 26, "FA", 900000.0, price=900000.0, slot="Starter"),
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
        out.append({"team_key": key, "team_name": name, "fantrax_team_id": f"fx{key.lower()}",
                    "conference": conference, "division": None,
                    "roster_captured_at": cap["roster_captured_at"], "seasons": cap["seasons"],
                    "drops": cap["drops"], "players": players})
    return out


POSITIONS = [{"position": position, "side": side} for position, side in (
    ("QB", "offense"), ("RB", "offense"), ("WR", "offense"), ("TE", "offense"),
    ("DL", "defense"), ("LB", "defense"), ("DB", "defense"))]

CONTRACTS = {"season_id": SEASON, "price_season": 2027, "dead_money_as_of": "2026-12-03",
             "expiring_opens_on": "2026-12-31", "minor_games_as_of": "2026-12-28",
             "salary_range": SALARY_RANGE, "positions": POSITIONS, "teams": _teams()}


BACK_TO_MINOR = move("minor-to-1st", "Minor", "Under 20 games", "Due now")


def with_players(extra, **top):
    """A copy of the file with more players on some teams, e.g. {"T1": [player(...)]}; the base
    fixture stays as it is, so the tests of the older parts of the page keep their counts."""
    teams = [dict(t, players=list(t["players"]) + list(extra.get(t["team_key"], []))) for t in CONTRACTS["teams"]]
    return {**CONTRACTS, **top, "teams": teams}


ROLLOVER_AS_OF = "2026-12-27"


def with_rollover(rows, rooms=None, day=ROLLOVER_AS_OF, extra=None):
    """A copy of the file (with more players, as with_players does) holding published rows on some
    players, e.g. {("T1", "s-102"): published(...)}, each team's `next_cap_room_after_kept` as given
    ({team: {"value": ..., "unpriced": [...]}}, else null) and the day of the rows: the day of the
    roster read they are built from, never the day of the dead money ledger. The base fixture
    stays as it is: the file has no row until the Daily Run publishes."""
    rooms = rooms or {}
    base = with_players(extra or {})
    teams = [dict(t, next_cap_room_after_kept=rooms.get(t["team_key"]),
                  players=[dict(p, rollover=rows.get((t["team_key"], p["scorer_id"]), p.get("rollover")),
                                due=p["due"] or bool((rows.get((t["team_key"], p["scorer_id"])) or {}).get("decision")))
                           for p in t["players"]]) for t in base["teams"]]
    return {**base, "rollover_as_of": day, "teams": teams}


def windows(fa_keep="open", resign=None):
    rows = {KIND: fa_keep, "resign": resign}
    return {kind: {"season_id": SEASON, "choice_kind": kind, "state": state,
                   "deadline_at": "2027-02-21T04:59:59+00:00", "final_at": "2027-03-01T04:59:59+00:00"}
            for kind, state in rows.items() if state not in (None, "none")}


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


KEY = ("season_id", "team_key", "scorer_id", "choice_kind")
INSERT_COLUMNS = {
    "contract_choices": {*KEY, "choice", "origin", "changed_by"},
    "team_choice_sharing": {"season_id", "team_key", "shared", "changed_by"},
}
UPDATE_COLUMNS = {
    "contract_choices": {"choice", "origin", "changed_by"},
    "team_choice_sharing": {"shared", "changed_by"},
}
TABLE_KEY = {"contract_choices": KEY, "team_choice_sharing": ("season_id", "team_key")}


class FakeBackend:
    """`refuse` makes every write fail as a policy would. `unseen` rows are stored but not
    returned by a read, as when another tab wrote them after this page loaded; `unseen_sharing`
    does the same for share rows, as (team_key, shared) pairs. `refuse_tables`
    refuses the writes to those tables only. A write to a table in `hold` is not answered until
    the test calls `release(table)`: the page then waits for it, as for a slow network."""

    def __init__(self, person, window_rows, choices=(), sharing=(), fail=(), refuse=False, unseen=(),
                 refuse_tables=(), hold=(), unseen_sharing=()):
        self.person = person
        self.refuse_tables = set(refuse_tables)
        self.hold = set(hold)
        self.held = []
        self.mine = set(PEOPLE[person])
        self.windows = window_rows
        self.choices = [dict(r) for r in choices]
        self.unseen = [dict(r) for r in unseen]
        self.choices.extend(self.unseen)
        self.sharing = {team: shared for team, shared in sharing}
        self.unseen_sharing = {team for team, _ in unseen_sharing}
        self.sharing.update({team: shared for team, shared in unseen_sharing})
        self.fail = set(fail)
        self.refuse = refuse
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
        if not url.path.startswith("/rest/v1/") or profile != "app" or not auth.endswith(f".fake-{self.person}"):
            return route.fulfill(status=406, headers=cors, json={"message": "not in the fake"})
        query = {k: v[0] for k, v in parse_qs(url.query).items()}
        if request.method != "GET":
            call = (route, cors, request.method, table, query, request.post_data_json)
            if table in self.hold:
                self.held.append(call)
                return None
            return self._write(*call)
        if table in self.fail:
            return route.fulfill(status=500, headers=cors, json={"message": "the fake fails this read"})
        return route.fulfill(status=200, headers=cors, json=self._read(table, query))

    def release(self, table):
        """Answer, in the order they came, the writes held for this table; later ones go through."""
        self.hold.discard(table)
        waiting = [call for call in self.held if call[3] == table]
        self.held = [call for call in self.held if call[3] != table]
        for call in waiting:
            self._write(*call)

    def _read(self, table, query):
        if table == "my_teams":
            return [{"team_key": t} for t in sorted(self.mine)]
        if table == "my_roles":
            return [dict(r) for r in ROLES.get(self.person, [])]
        if table == "choice_windows":
            return list(self.windows.values())
        wanted = query.get("season_id", f"eq.{SEASON}").removeprefix("eq.")
        if table == "contract_choices":
            return [r for r in self.choices if r["season_id"] == wanted and self._visible(r)
                    and not any(r is u for u in self.unseen)]
        if table == "team_choice_sharing":
            return [{"season_id": SEASON, "team_key": t, "shared": s} for t, s in sorted(self.sharing.items())
                    if t not in self.unseen_sharing]
        return []

    def _can_write(self, table, body):
        if body.get("changed_by") != UIDS[self.person] or body["team_key"] not in self.mine:
            return False
        if table == "contract_choices":
            return body.get("origin") == "app" and self._state() == "open"
        return any(row["state"] == "open" for row in self.windows.values())

    def _write(self, route, cors, method, table, query, body):
        refused = {"code": "42501", "message": "new row violates row-level security policy"}
        self.writes.append((method, table, dict(body), {k: v.removeprefix("eq.") for k, v in query.items() if v.startswith("eq.")}))
        if table not in TABLE_KEY or set(body) - (INSERT_COLUMNS if method == "POST" else UPDATE_COLUMNS)[table]:
            return route.fulfill(status=403, headers=cors, json={"code": "42501", "message": "permission denied"})
        refuse = self.refuse or table in self.refuse_tables
        if method == "POST":
            if refuse or not self._can_write(table, body):
                return route.fulfill(status=403, headers=cors, json=refused)
            if self._find(table, {k: body[k] for k in TABLE_KEY[table]}) is not None:
                return route.fulfill(status=409, headers=cors, json={"code": "23505", "message": "duplicate key"})
            if table == "contract_choices":
                self.choices.append(dict(body))
            else:
                self.sharing[body["team_key"]] = body["shared"]
            return route.fulfill(status=201, headers=cors, json=[self._shown(table, body)])
        keys = {k: query[k].removeprefix("eq.") for k in TABLE_KEY[table] if k in query}
        found = self._find(table, keys)
        if found is None or refuse or not self._can_write(table, {**keys, **body}):
            return route.fulfill(status=200, headers=cors, json=[])
        if table == "contract_choices":
            found.update(body)
        else:
            self.sharing[keys["team_key"]] = body["shared"]
        return route.fulfill(status=200, headers=cors, json=[self._shown(table, {**keys, **body})])

    def _find(self, table, keys):
        if table == "team_choice_sharing":
            return {} if keys["team_key"] in self.sharing else None
        return next((r for r in self.choices if all(r[k] == keys[k] for k in KEY)), None)

    @staticmethod
    def _shown(table, body):
        return {"choice": body["choice"]} if table == "contract_choices" else {"shared": body["shared"]}
