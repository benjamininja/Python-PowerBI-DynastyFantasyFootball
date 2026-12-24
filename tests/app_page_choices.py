"""The made-up people, rows and fake backend of the choices page's browser tests (#682).

Everything here is invented: two signed-in people, three teams, their candidates
and prices. FakeBackend answers the Data API calls the page makes, as the one
backend would for each person: it holds each person's teams, the windows and the
choice and sharing rows, shows a row only as the policies of ADR-0025 would, and
refuses a write the policies refuse (a column outside the grants, a window that
is not open, a team that is not the person's). The policies themselves are proved
by test_migrations_apply.py on a throwaway database, not here.
"""
import base64
import json
import time
from urllib.parse import parse_qs, urlparse

SEASON = "2026-2027"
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

PEOPLE = {"owner": ["T1"], "stranger": []}
UIDS = {person: f"00000000-0000-0000-0000-0000000008{n:02d}" for n, person in enumerate(PEOPLE, start=1)}

CANDIDATES = {
    "season_id": SEASON,
    "price_season": 2027,
    "teams": [
        {"team_key": "T1", "team_name": "Test Team One", "candidates": [
            {"scorer_id": "s-100", "name": "Pat Placeholder", "position": "WR", "choice_kind": "resign", "price": 5250000.0},
            {"scorer_id": "s-101", "name": "Quinn Sample", "position": "DL", "choice_kind": "resign", "price": None},
            {"scorer_id": "s-102", "name": "Robin Example", "position": "QB", "choice_kind": "fa_keep", "price": 1500000.0},
        ]},
        {"team_key": "T2", "team_name": "Test Team Two", "candidates": [
            {"scorer_id": "s-200", "name": "Sam Sample", "position": "RB", "choice_kind": "resign", "price": 3000000.0},
            {"scorer_id": "s-201", "name": "Taylor Test", "position": "LB", "choice_kind": "fa_keep", "price": 900000.0},
        ]},
        {"team_key": "T3", "team_name": "Test Team Three", "candidates": [
            {"scorer_id": "s-300", "name": "Uma Unnamed", "position": "TE", "choice_kind": "resign", "price": 2000000.0},
        ]},
    ],
}


def windows(resign="open", fa_keep="open"):
    rows = {"resign": resign, "fa_keep": fa_keep}
    return {kind: {"season_id": SEASON, "choice_kind": kind, "state": state,
                   "deadline_at": "2027-02-21T04:59:59+00:00", "final_at": "2027-03-01T04:59:59+00:00"}
            for kind, state in rows.items() if state != "none"}


def choice_row(team_key, scorer_id, kind, choice):
    return {"season_id": SEASON, "team_key": team_key, "scorer_id": scorer_id, "choice_kind": kind, "choice": choice}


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
    def __init__(self, person, window_rows, choices=(), sharing=(), refuse=False):
        self.person = person
        self.mine = set(PEOPLE[person])
        self.windows = window_rows
        self.choices = [dict(r) for r in choices]
        self.sharing = {team: shared for team, shared in sharing}
        self.refuse = refuse
        self.calls = []
        self.writes = []

    def _state(self, kind):
        return self.windows.get(kind, {}).get("state", "none")

    def _visible(self, row):
        return (row["team_key"] in self.mine or self.sharing.get(row["team_key"]) is True
                or self._state(row["choice_kind"]) in ("passed", "final"))

    def _can_write(self, table, body):
        if body.get("changed_by") != UIDS[self.person] or body["team_key"] not in self.mine:
            return False
        if table == "contract_choices":
            return body.get("origin") == "app" and self._state(body["choice_kind"]) == "open"
        return any(self._state(kind) == "open" for kind in ("resign", "fa_keep"))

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
            return route.fulfill(status=200, headers=cors, json=self._read(table, query))
        return self._write(route, cors, request.method, table, query, request.post_data_json)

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

    def _write(self, route, cors, method, table, query, body):
        refused = {"code": "42501", "message": "new row violates row-level security policy"}
        self.writes.append((method, table, dict(body), {k: v.removeprefix("eq.") for k, v in query.items() if v.startswith("eq.")}))
        allowed = (INSERT_COLUMNS if method == "POST" else UPDATE_COLUMNS)[table]
        if table not in TABLE_KEY or set(body) - allowed:
            return route.fulfill(status=403, headers=cors, json={"code": "42501", "message": "permission denied"})
        if method == "POST":
            if self.refuse or not self._can_write(table, body):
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
        if found is None or self.refuse or not self._can_write(table, {**keys, **body}):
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
