"""The made-up people, rows and fake backend of the review queue page's browser tests (#788).

Everything here is invented: five signed-in people, the open rows of the three match queues
and the findings list, the lookup file and a decision made by someone else. FakeBackend
answers the Data API calls the page makes as the one backend would for each person: the
role view, the four open views and app.review_decision are shown only to a commissioner of
football or an app admin (the policies of ADR-0026), an insert takes only the six columns
authenticated holds and only on an open row with no live decision, and an update takes
`withdrawn` only, from the decider or an app admin. The policies themselves are proved by
test_migrations_apply.py on a throwaway database, not here.
"""
import base64
import itertools
import json
import time
from urllib.parse import parse_qs, urlparse

PEOPLE = {
    "stranger": [],
    "owner": [],
    "other_commissioner": [{"role": "commissioner", "league_key": "other"}],
    "commissioner": [{"role": "commissioner", "league_key": "football"}],
    "app_admin": [{"role": "app_admin", "league_key": "*"}],
}
UIDS = {person: f"00000000-0000-0000-0000-0000000009{n:02d}" for n, person in enumerate(PEOPLE, start=1)}
ANOTHER = "00000000-0000-0000-0000-000000000999"

INSERT_COLUMNS = {"review_table", "row_key", "row_created_at", "decision", "chosen_gsis_id", "chosen_player_key"}
UPDATE_COLUMNS = {"withdrawn"}
KEYS = {
    "review_fuzzy_matches": ("new_name", "source"),
    "review_fantrax_crosswalk": ("scorer_id",),
    "review_dynasty_crosswalk": ("source_uid",),
}
VIEWS = {
    "review_open_fuzzy_matches": "review_fuzzy_matches",
    "review_open_fantrax_crosswalk": "review_fantrax_crosswalk",
    "review_open_dynasty_crosswalk": "review_dynasty_crosswalk",
}

F1_AT = "2026-12-20T15:04:05.123456+00:00"
F2_AT = "2026-12-20T15:04:06.120000+00:00"
OPEN = {
    "review_fuzzy_matches": [
        {"new_name": "Alex Newname", "new_position": "WR", "new_school": "Test State", "best_match_name": "Alex Newnam",
         "best_match_key": "k-1", "fuzzy_score": 88, "source": "TestSrc", "created_at": F1_AT},
        {"new_name": "Blake Unknown", "new_position": "TE", "new_school": None, "best_match_name": "Blake Unknowne",
         "best_match_key": "k-missing", "fuzzy_score": 75, "source": "TestSrc", "created_at": F2_AT},
    ],
    "review_fantrax_crosswalk": [
        {"scorer_id": "sx-1", "player_name": "Casey Crosswalk", "position_raw": "LB", "nfl_team": "AAA",
         "gsis_id": None, "player_key": None, "match_score": 71, "created_at": "2026-12-20T15:04:07.000001+00:00"},
        {"scorer_id": "sx-2", "player_name": "Drew Guess", "position_raw": "DL", "nfl_team": "BBB",
         "gsis_id": "g-1", "player_key": None, "match_score": 80, "created_at": "2026-12-20T15:04:08.5+00:00"},
        {"scorer_id": "sx-3", "player_name": "Eli Prospect", "position_raw": "WR", "nfl_team": "AAA",
         "gsis_id": None, "player_key": "k-1", "match_score": 90, "created_at": "2026-12-20T15:04:10.25+00:00"},
    ],
    "review_dynasty_crosswalk": [
        {"source": "TestSrc", "source_uid": "TestSrc|d-1", "source_player_name": "Emery Dynasty", "source_position": "QB",
         "source_team": "CCC", "gsis_id": "g-old", "player_key": None, "match_score": 72,
         "created_at": "2026-12-20T15:04:09+00:00"},
    ],
}
CHECKS = [{"check_name": "duplicate_key", "table_name": "fact_example", "created_at": "2026-12-01T12:00:00+00:00",
           "last_seen_at": "2026-12-22T12:00:00+00:00"}]
LOOKUP = {
    "last_season_cut": 2025,
    "players": [
        {"gsis_id": "g-1", "name": "Drew Guesser", "position": "DL", "team": "BBB", "school": "Sample Tech", "draft_year": 2024},
        {"gsis_id": "g-2", "name": "Pat Searchable", "position": "WR", "team": "AAA", "school": "Test State", "draft_year": 2023},
    ],
    "prospects": [
        {"player_key": "k-1", "name": "Alex Newnam", "position": "WR", "school": "Test State", "draft_year": 2027},
        {"player_key": "k-2", "name": "Alexa Nameless", "position": "RB", "school": None, "draft_year": 2027},
    ],
}


def decision_row(table, key, created_at, decision, by, decision_id="d-seed-1", chosen_gsis_id=None, chosen_player_key=None):
    return {"decision_id": decision_id, "review_table": table, "row_key": key, "row_created_at": created_at,
            "decision": decision, "chosen_gsis_id": chosen_gsis_id, "chosen_player_key": chosen_player_key,
            "decided_by": by, "decided_at": "2026-12-21T16:30:00.250000+00:00", "withdrawn": False}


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
    def __init__(self, person, decisions=(), refuse=False, fail=(), empty=False):
        self.person = person
        self.roles = PEOPLE[person]
        self.fail = set(fail)
        self.empty = empty
        self.decisions = [dict(d) for d in decisions]
        self.refuse = refuse
        self.calls = []
        self.writes = []
        self._ids = itertools.count(1)

    @property
    def resolver(self):
        return any(r["role"] == "app_admin" or (r["role"] == "commissioner" and r["league_key"] == "football")
                   for r in self.roles)

    @property
    def admin(self):
        return any(r["role"] == "app_admin" for r in self.roles)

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
        if request.method == "GET":
            if table in self.fail:
                return route.fulfill(status=500, headers=cors, json={"message": "the fake fails this read"})
            return route.fulfill(status=200, headers=cors, json=self._read(table, query))
        return self._write(route, cors, request.method, table, query, request.post_data_json)

    def _read(self, table, query):
        if table == "my_roles":
            return list(self.roles)
        if not self.resolver or (self.empty and table != "review_decision"):
            return []
        if table in VIEWS:
            return [dict(r) for r in OPEN[VIEWS[table]]]
        if table == "review_open_checks":
            return [dict(r) for r in CHECKS]
        if table == "review_decision":
            keep_withdrawn = query.get("withdrawn") != "eq.false"
            return [dict(d) for d in self.decisions if keep_withdrawn or not d["withdrawn"]]
        return []

    def _open(self, body):
        table, key = body["review_table"], body["row_key"]
        if table not in KEYS or set(key) != set(KEYS[table]):
            return False
        return any(all(r[k] == key[k] for k in KEYS[table]) and r["created_at"] == body["row_created_at"]
                   for r in OPEN[table])

    def _live(self, body):
        return next((d for d in self.decisions if not d["withdrawn"] and d["review_table"] == body["review_table"]
                     and d["row_key"] == body["row_key"] and d["row_created_at"] == body["row_created_at"]), None)

    def _write(self, route, cors, method, table, query, body):
        self.writes.append((method, table, dict(body), {k: v.removeprefix("eq.") for k, v in query.items() if v.startswith("eq.")}))
        denied = {"code": "42501", "message": "permission denied"}
        allowed = INSERT_COLUMNS if method == "POST" else UPDATE_COLUMNS
        if table != "review_decision" or set(body) - allowed:
            return route.fulfill(status=403, headers=cors, json=denied)
        if method == "POST":
            if self.refuse or not self.resolver or not self._open(body):
                return route.fulfill(status=403, headers=cors, json={"code": "42501", "message": "new row violates row-level security policy"})
            if self._live(body) is not None:
                return route.fulfill(status=409, headers=cors, json={"code": "23505", "message": "duplicate key"})
            made = {**body, "decision_id": f"d-new-{next(self._ids)}", "decided_by": UIDS[self.person],
                    "decided_at": "2026-12-23T17:45:10.500000+00:00", "withdrawn": False}
            self.decisions.append(made)
            return route.fulfill(status=201, headers=cors, json=[dict(made)])
        found = next((d for d in self.decisions if d["decision_id"] == query.get("decision_id", "").removeprefix("eq.")), None)
        mine = found is not None and found["decided_by"] == UIDS[self.person]
        if found is None or found["withdrawn"] or self.refuse or not self.resolver or not (mine or self.admin):
            return route.fulfill(status=200, headers=cors, json=[])
        found["withdrawn"] = True
        return route.fulfill(status=200, headers=cors, json=[{"decision_id": found["decision_id"]}])
