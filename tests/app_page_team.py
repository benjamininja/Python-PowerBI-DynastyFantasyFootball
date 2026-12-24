"""The made-up people, rows and fake backend of the team page's browser tests (#867).

Everything here is invented: three signed-in people (one team, two teams, none), three teams
and their figures. FakeBackend answers the one Data API call the page makes, `my_teams`, as the
one backend would for each person, and refuses and records anything else, so a test can hold
that the page reads no other table and writes nothing. The figures come from a static file the
test answers, as the exporter would write it.
"""
import base64
import json
import time
from urllib.parse import urlparse

PEOPLE = {"owner": ["T1"], "two": ["T1", "T2"], "stranger": []}
UIDS = {person: f"00000000-0000-0000-0000-0000000009{n:02d}" for n, person in enumerate(PEOPLE, start=1)}

NEXT = "2027-2028"
THIS = "2026-2027"


def _season(season_id, current, **figures):
    base = {"season_id": season_id, "is_current_season": current, "original_cap": 100000000.0,
            "reinvestment_cap": 0.0, "charged_salary": 60000000.0, "ir_salary": 0.0, "minors_salary": 0.0,
            "dead_money": 0.0, "cap_room": 40000000.0}
    return {**base, **figures}


def _charge(season_id, pct, money):
    return {"season_id": season_id, "cap_hit_pct": pct, "dead_money": money}


TEAM_CAP = {"teams": [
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


def _b64(data):
    return base64.urlsafe_b64encode(json.dumps(data).encode()).rstrip(b"=").decode()


def session(person, expired=False):
    exp = int(time.time()) + (-3600 if expired else 3600)
    claims = {"sub": UIDS[person], "role": "authenticated", "aud": "authenticated", "exp": exp}
    token = f"{_b64({'alg': 'HS256', 'typ': 'JWT'})}.{_b64(claims)}.fake-{person}"
    user = {"id": UIDS[person], "aud": "authenticated", "role": "authenticated",
            "app_metadata": {"provider": "discord", "providers": ["discord"]}, "user_metadata": {},
            "created_at": "2026-12-23T00:00:00Z"}
    return {"access_token": token, "token_type": "bearer", "expires_in": 3600, "expires_at": exp,
            "refresh_token": f"refresh-{person}", "user": user}


class FakeBackend:
    def __init__(self, person, fail_teams=False, fail_session=False):
        self.person = person
        self.mine = sorted(PEOPLE[person])
        self.fail_teams = fail_teams
        self.fail_session = fail_session
        self.calls = []
        self.writes = []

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
        if url.path == "/auth/v1/token" and self.fail_session:
            return route.fulfill(status=400, headers=cors, json={
                "error": "invalid_grant", "error_description": "the fake refuses the refresh token"})
        table = url.path.rsplit("/", 1)[-1]
        profile = headers.get("accept-profile") or headers.get("content-profile")
        auth = headers.get("authorization", "")
        if request.method != "GET":
            self.writes.append((request.method, table))
            return route.fulfill(status=403, headers=cors, json={"code": "42501", "message": "permission denied"})
        if not url.path.startswith("/rest/v1/") or profile != "app" or not auth.endswith(f".fake-{self.person}"):
            return route.fulfill(status=406, headers=cors, json={"message": "not in the fake"})
        if table != "my_teams":
            return route.fulfill(status=404, headers=cors, json={"message": "no such table in the fake"})
        if self.fail_teams:
            return route.fulfill(status=500, headers=cors, json={"message": "the fake fails this read"})
        return route.fulfill(status=200, headers=cors, json=[{"team_key": t} for t in self.mine])
