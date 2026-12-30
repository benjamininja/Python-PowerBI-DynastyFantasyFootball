"""The local preview of GM Desk's pages (#1059): mouserat_trade-bud/preview.py.

The server runs on a free port with a copy of frontend/ and a made-up data folder (the contracts
and review files of the browser tests' fixtures), so no test reaches the live site or the real
backend. The pages' own behaviour is held by the browser tests; here the server's answers are.
"""
import http.client
import inspect
import json
import re
import shutil
import sys
import threading
from pathlib import Path

import pytest

import app_page_contracts as contracts
import app_page_review as review

APP = Path(__file__).resolve().parent.parent / "mouserat_trade-bud"
sys.path.insert(0, str(APP))
import preview  # noqa: E402

REAL_FRONTEND = APP / "frontend"
BACKEND = re.search(r'const BACKEND_URL = "([^"]+)"', (REAL_FRONTEND / "desk.js").read_text(encoding="utf-8")).group(1)
PAGES = ("app", "contracts", "review")
SWAPPED = ("app.html", "contracts.html", "review.html", "desk.js")
REDIRECTS = ("choices.html", "team.html")
TEAM_KEYS = [t["team_key"] for t in contracts.CONTRACTS["teams"]]
BAR_TAG = '<script src="/preview/bar.js" defer></script>'
ROLES = (None, "commissioner", "app_admin")
STORAGE_KEY = re.search(r'const STORAGE_KEY = "([^"]+)"', (REAL_FRONTEND / "desk.js").read_text(encoding="utf-8")).group(1)


class Site:
    def __init__(self, frontend, data, server):
        self.frontend, self.data, self.server = frontend, data, server
        self.port = server.server_address[1]
        self.origin = f"http://127.0.0.1:{self.port}"

    def call(self, method, path, body=None, headers=None):
        send = {"Host": f"127.0.0.1:{self.port}", **(headers or {})}
        if body is not None:
            send.setdefault("Content-Type", "application/json")
            body = body if isinstance(body, bytes) else json.dumps(body).encode()
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        try:
            conn.request(method, path, body=body, headers=send)
            response = conn.getresponse()
            return response.status, {k.lower(): v for k, v in response.getheaders()}, response.read()
        finally:
            conn.close()

    def get(self, path, **kw):
        status, headers, body = self.call("GET", path, **kw)
        return status, body.decode("utf-8", "replace")

    def sign_in(self, label):
        """The session the preview gives for the sign-in link with this label."""
        _, page = self.get("/auth/v1/authorize")
        code = re.search(rf'href="/app\.html\?code=([^"]+)">{re.escape(label)}<', page).group(1)
        status, _, body = self.call("POST", "/auth/v1/token?grant_type=pkce", {"auth_code": code, "code_verifier": "x"})
        assert status == 200, body
        return json.loads(body)

    def person(self, team, role):
        """(status, session or answer) of the preview's call for this team and role."""
        status, _, body = self.call("POST", "/preview/session", {"team": team, "role": role})
        return status, json.loads(body)

    def rest(self, session, method, table, query="", body=None):
        schema = "accept-profile" if method == "GET" else "content-profile"
        headers = {"Authorization": f"Bearer {session['access_token']}", schema: "app"}
        status, _, payload = self.call(method, f"/rest/v1/{table}{query}", body, headers)
        return status, (json.loads(payload) if payload else None)


@pytest.fixture()
def site(tmp_path):
    frontend = tmp_path / "frontend"
    shutil.copytree(REAL_FRONTEND, frontend)
    data = tmp_path / "data"
    data.mkdir()
    (data / "contracts.json").write_text(json.dumps(contracts.CONTRACTS), encoding="utf-8")
    (data / "review.json").write_text(json.dumps(review.LOOKUP), encoding="utf-8")
    server = preview.make_server(0, frontend, data)
    threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
    yield Site(frontend, data, server)
    server.shutdown()
    server.server_close()


def test_it_listens_on_127_0_0_1_only(site):
    assert site.server.server_address[0] == "127.0.0.1"
    assert list(inspect.signature(preview.make_server).parameters) == ["port", "frontend", "data_dir"]
    assert preview.HOST == "127.0.0.1"


def test_every_page_is_served_with_no_address_of_the_real_backend_left(site):
    served = 0
    for file in sorted(site.frontend.iterdir()):
        status, text = site.get(f"/{file.name}")
        assert status == 200, file.name
        assert BACKEND not in text, file.name
        served += 1
        if file.name in SWAPPED:
            assert site.origin in text, file.name
    assert served == len(list(REAL_FRONTEND.iterdir()))


def test_the_page_address_of_desk_js_becomes_the_local_app_page(site):
    _, text = site.get("/desk.js")
    assert f'const PAGE_URL = "{site.origin}/app.html"' in text
    assert "benjamininja.github.io" not in text
    assert 'const PORTAL_URL = "https://spunkyllama.github.io/hod-decision-engine/";' in text
    for name in ("app.js", "contracts.js", "review.js"):
        assert "PAGE_URL" not in site.get(f"/{name}")[1] and BACKEND not in site.get(f"/{name}")[1], name


def test_the_banner_files_are_served_as_the_exporter_copies_them_with_their_own_types(site):
    for name, kind in (("desk.js", "text/javascript"), ("desk.css", "text/css"), ("logo.webp", "image/webp")):
        status, headers, body = site.call("GET", f"/{name}")
        assert status == 200 and headers["content-type"].startswith(kind), name
        if name == "logo.webp":
            assert body == (REAL_FRONTEND / name).read_bytes()
    assert preview.TYPES[".webp"] == "image/webp"


def test_each_policy_is_as_strict_as_before_but_for_that_one_address(site):
    for name in PAGES:
        original = (REAL_FRONTEND / f"{name}.html").read_bytes().decode("utf-8")
        served = site.call("GET", f"/{name}.html")[2].decode("utf-8")
        assert served.count(BAR_TAG) == 1, name
        assert served.replace(BAR_TAG, "") == original.replace(BACKEND, site.origin), name
        policy = re.search(r'Content-Security-Policy" content="([^"]+)"', served).group(1)
        assert BACKEND not in policy
        assert "connect-src" in policy and site.origin in policy
        assert re.sub(r"connect-src [^;]*;", "", policy) == re.sub(
            r"connect-src [^;]*;", "", re.search(r'Content-Security-Policy" content="([^"]+)"', original).group(1))


def test_the_real_pinned_library_stays_and_trade_and_index_and_the_two_redirect_pages_go_as_they_are(site):
    _, served = site.get("/app.html")
    assert "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.49.4/dist/umd/supabase.js" in served
    for name in ("trade.html", "index.html", *REDIRECTS):
        assert site.call("GET", f"/{name}")[2] == (REAL_FRONTEND / name).read_bytes(), name


def test_pages_are_sent_with_no_store(site):
    _, headers, _ = site.call("GET", "/app.html")
    assert headers["cache-control"] == "no-store"
    _, headers, _ = site.call("GET", "/data/contracts.json")
    assert headers["cache-control"] == "no-store"


def test_a_changed_page_file_shows_at_the_next_request(site):
    before = site.get("/contracts.js")[1]
    file = site.frontend / "contracts.js"
    file.write_bytes(file.read_bytes() + b"\n// a change\n")
    after = site.get("/contracts.js")[1]
    assert "// a change" not in before and after.endswith("// a change\n")
    (site.frontend / "trade.html").write_text("<p>new trade page</p>", encoding="utf-8")
    assert site.get("/trade.html") == (200, "<p>new trade page</p>")


@pytest.mark.parametrize("name", ["app.html", "contracts.html", "review.html"])
def test_a_page_without_the_text_to_replace_answers_500_and_names_it(site, name):
    file = site.frontend / name
    file.write_text(file.read_text(encoding="utf-8").replace(BACKEND, "https://elsewhere.example"), encoding="utf-8")
    status, text = site.get(f"/{name}")
    assert status == 500
    assert name in text and BACKEND in text and "0 times" in text


def test_a_page_with_the_text_twice_answers_500_too(site):
    file = site.frontend / "desk.js"
    file.write_text(file.read_text(encoding="utf-8") + f'\nconst AGAIN = "{BACKEND}";\n', encoding="utf-8")
    status, text = site.get("/desk.js")
    assert status == 500 and "desk.js" in text and "2 times" in text


def test_a_missing_page_address_constant_answers_500(site):
    file = site.frontend / "desk.js"
    file.write_text(file.read_text(encoding="utf-8").replace("const PAGE_URL", "const OTHER_URL"), encoding="utf-8")
    status, text = site.get("/contracts.html")
    assert status == 500 and "PAGE_URL" in text


@pytest.mark.parametrize("path", [
    "/../README.md", "/%2e%2e/README.md", "/..%2fREADME.md", "/data/../frontend/app.js", "/data/%2e%2e/x",
    "/data/.hidden", "/data/missing.json", "/data/", "/data//contracts.json", "/preview.py", "/backend/main.py",
    "/frontend/app.html", "/_site/index.html", "/.git/config", "/missing.html", "/app.html/", "/%00",
])
def test_a_path_outside_frontend_and_data_is_404(site, path):
    assert site.call("GET", path)[0] == 404


def test_a_data_path_outside_the_folder_is_404_also_through_a_link(site, tmp_path, monkeypatch):
    secret = tmp_path / "secret.json"
    secret.write_text('{"secret": true}', encoding="utf-8")
    assert site.call("GET", "/data/../secret.json")[0] == 404
    assert site.call("GET", "/data/%2e%2e/secret.json")[0] == 404
    link = site.data / "link.json"
    try:
        link.symlink_to(secret)
    except (OSError, NotImplementedError):
        real = Path.resolve
        monkeypatch.setattr(Path, "resolve", lambda self, *a, **k: real(secret) if self == link else real(self, *a, **k))
        link.write_text("{}", encoding="utf-8")
    assert link.is_file()
    status, _, body = site.call("GET", "/data/link.json")
    assert status == 404 and b"secret" not in body


def test_a_second_start_on_a_port_in_use_fails(site, monkeypatch, capsys):
    with pytest.raises(OSError):
        preview.make_server(site.port, site.frontend, site.data)
    monkeypatch.setattr(sys, "argv", ["preview.py", "--port", str(site.port), "--data", str(site.data)])
    with pytest.raises(SystemExit) as stop:
        preview.main()
    assert stop.value.code == 1
    err = capsys.readouterr().err
    assert f"could not start on 127.0.0.1:{site.port}" in err and "--port" in err


def test_a_served_file_that_still_holds_the_backend_address_answers_500(site):
    file = site.frontend / "trade.html"
    file.write_bytes(file.read_bytes() + f"\n<!-- {BACKEND} -->\n".encode())
    status, text = site.get("/trade.html")
    assert status == 500 and "trade.html" in text and "SWAPPED" in text
    for name in REDIRECTS:
        file = site.frontend / name
        file.write_bytes(file.read_bytes() + f"\n<!-- {BACKEND} -->\n".encode())
        status, text = site.get(f"/{name}")
        assert status == 500 and name in text and "SWAPPED" in text, name
    (site.frontend / "notes.txt").write_text(f"see {BACKEND}", encoding="utf-8")
    assert site.get("/notes.txt")[0] == 500


def test_the_data_folder_is_served_as_json(site):
    status, headers, body = site.call("GET", "/data/contracts.json")
    assert status == 200 and headers["content-type"] == "application/json"
    assert json.loads(body) == contracts.CONTRACTS
    assert json.loads(site.get("/data/review.json")[1]) == review.LOOKUP


def test_the_root_goes_to_the_index_page(site):
    assert site.get("/") == site.get("/index.html")


def test_only_its_own_address_is_answered(site):
    status, _, _ = site.call("GET", "/app.html", headers={"Host": "evil.example"})
    assert status == 403
    status, _, _ = site.call("GET", "/app.html", headers={"Host": f"localhost:{site.port}"})
    assert status == 200
    status, _, _ = site.call("POST", "/auth/v1/logout", headers={"Origin": "https://evil.example"})
    assert status == 403
    status, _, _ = site.call("POST", "/auth/v1/logout", headers={"Origin": site.origin})
    assert status == 204
    status, headers, _ = site.call("OPTIONS", "/rest/v1/my_teams", headers={"Origin": "https://evil.example"})
    assert status == 403
    assert not any(k.startswith("access-control-") for k in headers)


def test_the_exporter_does_not_name_the_preview():
    export = (APP / "export_static.py").read_text(encoding="utf-8")
    assert "preview" not in export
    listed = re.search(r'for page in \(([^)]*)\)', export).group(1)
    assert "preview.py" not in listed


def test_the_server_writes_no_file(site, tmp_path):
    before = sorted(str(p) for p in tmp_path.rglob("*"))
    session = site.sign_in("Signed in, no team and no role")
    site.get("/app.html")
    site.get("/data/contracts.json")
    site.rest(session, "GET", "my_teams")
    assert sorted(str(p) for p in tmp_path.rglob("*")) == before


def test_the_sign_in_page_has_one_link_per_choice(site):
    status, headers, body = site.call("GET", "/auth/v1/authorize?provider=discord&redirect_to=https://evil.example/")
    page = body.decode()
    assert status == 200 and headers["content-type"].startswith("text/html")
    assert "Local preview" in page and "evil.example" not in page
    labels = re.findall(r'<a href="/app\.html\?code=[^"]+">([^<]+)</a>', page)
    assert labels == [f"Owner of {t['team_name']}" for t in contracts.CONTRACTS["teams"]] + [
        "Commissioner of football", "App admin", "Signed in, no team and no role"]
    assert "default-src 'none'" in headers["content-security-policy"]


def test_a_team_name_is_escaped_on_the_sign_in_page(site):
    odd = json.loads(json.dumps(contracts.CONTRACTS))
    odd["teams"][0]["team_name"] = '<script>alert("x")</script> & Co'
    (site.data / "contracts.json").write_text(json.dumps(odd), encoding="utf-8")
    page = site.get("/auth/v1/authorize")[1]
    assert "<script>" not in page and "&lt;script&gt;" in page and "&amp; Co" in page


def test_the_token_call_gives_a_session_for_a_code_and_a_refresh_token(site):
    team = site.sign_in("Owner of Test Team One")
    assert team["token_type"] == "bearer" and team["user"]["id"] == contracts.UIDS["owner"]
    assert team["expires_at"] > 0 and team["access_token"].count(".") == 2
    again = site.call("POST", "/auth/v1/token?grant_type=refresh_token", {"refresh_token": team["refresh_token"]})
    assert again[0] == 200 and json.loads(again[2])["user"]["id"] == team["user"]["id"]
    assert site.sign_in("Commissioner of football")["user"]["id"] == review.UIDS["commissioner"]
    assert site.sign_in("App admin")["user"]["id"] == review.UIDS["app_admin"]


@pytest.mark.parametrize("grant,body,status", [
    ("pkce", {"auth_code": "nonsense", "code_verifier": "x"}, 401),
    ("pkce", {"auth_code": "c-" + "!!", "code_verifier": "x"}, 401),
    ("pkce", {}, 401),
    ("refresh_token", {"refresh_token": "nonsense"}, 401),
    ("password", {"email": "a", "password": "b"}, 400),
])
def test_an_unknown_code_or_grant_is_refused(site, grant, body, status):
    assert site.call("POST", f"/auth/v1/token?grant_type={grant}", body)[0] == status


def test_a_code_for_a_team_not_in_the_file_is_refused(site):
    import base64
    code = "c-" + base64.urlsafe_b64encode(b"team:NOT-A-TEAM").decode().rstrip("=")
    assert site.call("POST", "/auth/v1/token?grant_type=pkce", {"auth_code": code})[0] == 401


def test_logout_and_unknown_auth_paths(site):
    assert site.call("POST", "/auth/v1/logout?scope=local")[0] == 204
    assert site.call("GET", "/auth/v1/admin/users")[0] == 404
    assert site.call("POST", "/auth/v1/authorize")[0] == 404


def test_the_backend_refuses_a_call_without_a_preview_token(site):
    assert site.call("GET", "/rest/v1/my_teams", headers={"accept-profile": "app"})[0] == 401
    forged = {"Authorization": "Bearer a.b.fake-owner", "accept-profile": "app"}
    assert site.call("GET", "/rest/v1/my_teams", headers=forged)[0] == 401


def test_each_choice_sees_what_the_made_up_person_of_the_fakes_sees(site):
    team = site.sign_in("Owner of Test Team Two")
    assert site.rest(team, "GET", "my_teams") == (200, [{"team_key": "T2"}])
    assert site.rest(team, "GET", "my_roles") == (200, [])
    nobody = site.sign_in("Signed in, no team and no role")
    assert site.rest(nobody, "GET", "my_teams") == (200, [])
    boss = site.sign_in("Commissioner of football")
    assert site.rest(boss, "GET", "my_teams") == (200, [])
    assert site.rest(boss, "GET", "my_roles") == (200, [{"role": "commissioner", "league_key": "football"}])
    admin = site.sign_in("App admin")
    assert site.rest(admin, "GET", "my_roles") == (200, [{"role": "app_admin", "league_key": "*"}])


def test_the_keep_window_is_open_with_the_files_season(site):
    odd = json.loads(json.dumps(contracts.CONTRACTS))
    odd["season_id"] = "2031-2032"
    (site.data / "contracts.json").write_text(json.dumps(odd), encoding="utf-8")
    team = site.sign_in("Owner of Test Team One")
    status, windows = site.rest(team, "GET", "choice_windows")
    assert status == 200
    assert [(w["season_id"], w["choice_kind"], w["state"]) for w in windows] == [("2031-2032", "fa_keep", "open")]


def test_a_keep_choice_is_saved_and_stays_until_the_server_stops(site):
    team = site.sign_in("Owner of Test Team One")
    row = {"season_id": contracts.SEASON, "team_key": "T1", "scorer_id": "s-102", "choice_kind": "fa_keep",
           "choice": "keep", "origin": "app", "changed_by": team["user"]["id"]}
    assert site.rest(team, "POST", "contract_choices", body=row)[0] == 201
    assert site.rest(team, "POST", "contract_choices", body=row)[0] == 409
    query = f"?season_id=eq.{contracts.SEASON}"
    status, rows = site.rest(team, "GET", "contract_choices", query)
    assert [(r["team_key"], r["scorer_id"], r["choice"]) for r in rows] == [("T1", "s-102", "keep")]
    other = site.sign_in("Owner of Test Team Two")
    assert site.rest(other, "GET", "contract_choices", query) == (200, [])
    again = site.sign_in("Owner of Test Team One")
    assert site.rest(again, "GET", "contract_choices", query)[1] == rows
    mine_only = dict(row, team_key="T2")
    assert site.rest(team, "POST", "contract_choices", body=mine_only)[0] == 403


def test_the_review_rows_are_for_a_commissioner_of_football_or_an_app_admin_only(site):
    for who in ("Commissioner of football", "App admin"):
        status, rows = site.rest(site.sign_in(who), "GET", "review_open_fuzzy_matches")
        assert status == 200 and [r["new_name"] for r in rows] == ["Alex Newname", "Blake Unknown"]
    for who in ("Owner of Test Team One", "Signed in, no team and no role"):
        assert site.rest(site.sign_in(who), "GET", "review_open_fuzzy_matches") == (200, [])


def test_a_review_decision_is_saved_and_the_decider_can_withdraw_it(site):
    boss = site.sign_in("Commissioner of football")
    body = {"review_table": "review_fuzzy_matches", "row_key": {"new_name": "Alex Newname", "source": "TestSrc"},
            "row_created_at": review.F1_AT, "decision": "not_a_match", "chosen_gsis_id": None, "chosen_player_key": None}
    status, made = site.rest(boss, "POST", "review_decision", body=body)
    assert status == 201 and made[0]["decided_by"] == boss["user"]["id"] == review.UIDS["commissioner"]
    assert site.rest(boss, "GET", "review_decision", "?withdrawn=eq.false")[1] == made
    assert site.rest(site.sign_in("Signed in, no team and no role"), "POST", "review_decision", body=body)[0] == 403
    withdrawn = site.rest(boss, "PATCH", "review_decision", f"?decision_id=eq.{made[0]['decision_id']}", {"withdrawn": True})
    assert withdrawn[0] == 200 and withdrawn[1] == [{"decision_id": made[0]["decision_id"]}]
    assert site.rest(boss, "GET", "review_decision", "?withdrawn=eq.false")[1] == []


def test_a_table_the_fakes_do_not_know_is_answered_as_the_fakes_answer_it(site):
    team = site.sign_in("Owner of Test Team One")
    assert site.rest(team, "GET", "no_such_table") == (200, [])


def test_the_live_figures_are_read_once_from_the_folder_of_the_page_address(site, monkeypatch):
    asked = []

    class Answer:
        def __init__(self, body):
            self.body = body

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def read(self):
            return self.body

    def fake_urlopen(request, timeout):
        asked.append(request.full_url)
        if request.full_url.endswith("missing.json"):
            raise preview.HTTPError(request.full_url, 404, "no", {}, None)
        return Answer(b'{"live": true}')

    monkeypatch.setattr(preview, "urlopen", fake_urlopen)
    live = preview.make_server(0, site.frontend, None)
    threading.Thread(target=live.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
    try:
        live_site = Site(site.frontend, None, live)
        base = re.search(r'const PAGE_URL = "([^"]+)"', (REAL_FRONTEND / "desk.js").read_text(encoding="utf-8")).group(1)
        base = base.rsplit("/", 1)[0] + "/data/"
        assert live_site.get("/data/meta.json") == (200, '{"live": true}')
        assert live_site.get("/data/meta.json") == (200, '{"live": true}')
        assert live_site.get("/data/assets/T1.json")[0] == 200
        assert live_site.call("GET", "/data/missing.json")[0] == 404
        assert asked == [base + "meta.json", base + "assets/T1.json", base + "missing.json"]
    finally:
        live.shutdown()
        live.server_close()


def test_a_page_address_that_is_not_https_is_never_fetched(site, monkeypatch):
    file = site.frontend / "desk.js"
    file.write_text(re.sub(r'const PAGE_URL = "https://', 'const PAGE_URL = "file://', file.read_text(encoding="utf-8")),
                    encoding="utf-8")
    monkeypatch.setattr(preview, "urlopen", lambda *a, **k: pytest.fail("fetched"))
    live = preview.make_server(0, site.frontend, None)
    threading.Thread(target=live.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
    try:
        status, text = Site(site.frontend, None, live).get("/data/meta.json")
        assert status == 500 and "https" in text
    finally:
        live.shutdown()
        live.server_close()


PAIRS = [(team, role) for team in (None, *TEAM_KEYS) for role in ROLES]


@pytest.mark.parametrize("team, role", PAIRS)
def test_every_pair_signs_in_as_that_pair(site, team, role):
    status, session = site.person(team, role)
    assert status == 200 and session["token_type"] == "bearer" and session["access_token"].count(".") == 2
    assert session["expires_at"] > 0 and session["refresh_token"]
    assert site.rest(session, "GET", "my_teams") == (200, [] if team is None else [{"team_key": team}])
    wanted = [] if role is None else [{"role": role, "league_key": "football" if role == "commissioner" else "*"}]
    assert site.rest(session, "GET", "my_roles") == (200, wanted)
    status, rows = site.rest(session, "GET", "review_open_fuzzy_matches")
    assert status == 200 and bool(rows) == (role is not None)


def test_the_people_of_the_preview_are_the_teams_of_the_file_and_the_three_roles(site):
    status, headers, body = site.call("GET", "/preview/people")
    people = json.loads(body)
    assert status == 200 and headers["content-type"] == "application/json"
    assert people["storage_key"] == STORAGE_KEY
    assert people["teams"] == [{"key": t["team_key"], "name": t["team_name"]} for t in contracts.CONTRACTS["teams"]]
    assert people["roles"] == [{"key": "commissioner", "name": "Commissioner of football"},
                               {"key": "app_admin", "name": "App admin"}]
    assert BACKEND not in body.decode()


def test_a_team_s_owner_who_is_a_commissioner_sees_his_team_and_the_review_rows(site):
    both = site.person("T1", "commissioner")[1]
    assert both["user"]["id"] == contracts.UIDS["owner"]
    assert site.rest(both, "GET", "my_teams") == (200, [{"team_key": "T1"}])
    status, rows = site.rest(both, "GET", "review_open_fuzzy_matches")
    assert status == 200 and [r["new_name"] for r in rows] == ["Alex Newname", "Blake Unknown"]
    row = {"season_id": contracts.SEASON, "team_key": "T1", "scorer_id": "s-102", "choice_kind": "fa_keep",
           "choice": "keep", "origin": "app", "changed_by": both["user"]["id"]}
    assert site.rest(both, "POST", "contract_choices", body=row)[0] == 201
    assert site.rest(both, "POST", "contract_choices", body=dict(row, team_key="T2"))[0] == 403
    query = f"?season_id=eq.{contracts.SEASON}"
    assert [r["team_key"] for r in site.rest(both, "GET", "contract_choices", query)[1]] == ["T1"]


def test_a_decision_of_a_commissioner_who_owns_a_team_is_his_own_to_withdraw(site):
    both = site.person("T1", "commissioner")[1]
    body = {"review_table": "review_fuzzy_matches", "row_key": {"new_name": "Alex Newname", "source": "TestSrc"},
            "row_created_at": review.F1_AT, "decision": "not_a_match", "chosen_gsis_id": None, "chosen_player_key": None}
    status, made = site.rest(both, "POST", "review_decision", body=body)
    assert status == 201 and made[0]["decided_by"] == both["user"]["id"]
    listed = site.rest(both, "GET", "review_decision", "?withdrawn=eq.false")[1]
    assert [d["decided_by"] for d in listed] == [both["user"]["id"]]
    withdrawn = site.rest(both, "PATCH", "review_decision", f"?decision_id=eq.{made[0]['decision_id']}", {"withdrawn": True})
    assert withdrawn == (200, [{"decision_id": made[0]["decision_id"]}])
    boss = site.person(None, "commissioner")[1]
    assert site.rest(boss, "POST", "review_decision", body=body)[0] == 201
    mine = site.rest(boss, "GET", "review_decision", "?withdrawn=eq.false")[1]
    assert [d["decided_by"] for d in mine] == [review.UIDS["commissioner"]]


def test_a_team_owner_without_a_role_and_a_role_without_a_team_are_what_they_were(site):
    assert site.person("T2", None)[1]["user"]["id"] == contracts.UIDS["owner"]
    assert site.person(None, "commissioner")[1]["user"]["id"] == review.UIDS["commissioner"]
    assert site.person(None, "app_admin")[1]["user"]["id"] == review.UIDS["app_admin"]
    assert site.person(None, None)[1]["user"]["id"] == contracts.UIDS["stranger"]
    assert site.rest(site.person("T2", None)[1], "GET", "review_open_fuzzy_matches") == (200, [])


@pytest.mark.parametrize("sent", [
    {"team": "NOT-A-TEAM", "role": None}, {"team": "T1", "role": "owner"}, {"team": None, "role": "app admin"},
    {"team": 1, "role": None}, {"team": "T1"}, {"role": None}, {}, [], "T1", None,
    {"team": "T1|commissioner", "role": None}, {"team": ["T1"], "role": None}, {"team": "", "role": None},
])
def test_an_unknown_pair_is_refused(site, sent):
    status, _, body = site.call("POST", "/preview/session", sent)
    assert status == 400 and b"access_token" not in body


def test_a_body_that_is_not_json_is_refused(site):
    assert site.call("POST", "/preview/session", b"not json", {"Content-Type": "application/json"})[0] == 400
    assert site.call("POST", "/preview/session")[0] == 400


def test_the_preview_calls_are_for_the_right_method_and_address(site):
    assert site.call("GET", "/preview/session")[0] == 405
    assert site.call("POST", "/preview/people", {})[0] == 405
    assert site.call("POST", "/preview/bar.js", {})[0] == 405
    assert site.call("GET", "/preview/nothing")[0] == 404
    assert site.call("POST", "/preview/nothing", {})[0] == 404
    send = {"team": None, "role": None}
    assert site.call("POST", "/preview/session", send, {"Origin": "https://evil.example"})[0] == 403
    assert site.call("POST", "/preview/session", send, {"Host": "evil.example"})[0] == 403
    assert site.call("POST", "/preview/who", {"token": "x"}, {"Origin": "https://evil.example"})[0] == 403
    assert site.call("POST", "/preview/session", send, {"Origin": site.origin})[0] == 200


@pytest.mark.parametrize("team, role", [("T3", "commissioner"), ("T4", "app_admin"), (None, "commissioner"), ("T1", None),
                                         (None, None)])
def test_the_token_of_a_session_tells_who_it_is_and_its_refresh_token_gives_the_same_person(site, team, role):
    session = site.person(team, role)[1]
    status, _, body = site.call("POST", "/preview/who", {"token": session["access_token"]})
    assert status == 200 and json.loads(body) == {"team": team, "role": role}
    status, _, body = site.call("POST", "/auth/v1/token?grant_type=refresh_token", {"refresh_token": session["refresh_token"]})
    again = json.loads(body)
    assert status == 200 and again["user"]["id"] == session["user"]["id"]
    assert json.loads(site.call("POST", "/preview/who", {"token": again["access_token"]})[2]) == {"team": team, "role": role}


def test_the_choices_of_the_sign_in_page_tell_who_they_are_too(site):
    expected = {"Owner of Test Team One": ("T1", None), "Commissioner of football": (None, "commissioner"),
                "App admin": (None, "app_admin"), "Signed in, no team and no role": (None, None)}
    for label, (team, role) in expected.items():
        token = site.sign_in(label)["access_token"]
        assert json.loads(site.call("POST", "/preview/who", {"token": token})[2]) == {"team": team, "role": role}


@pytest.mark.parametrize("token", ["", "nonsense", "a.b.c", "a.b.p-!!", "a.b.fake-owner", 5, None])
def test_a_token_that_is_not_of_the_preview_is_no_one(site, token):
    status, _, body = site.call("POST", "/preview/who", {"token": token})
    assert status == 200 and json.loads(body) is None


def test_the_bar_s_tag_is_in_the_three_pages_once_and_in_no_other_served_file(site):
    for file in sorted(site.frontend.iterdir()):
        status, _, body = site.call("GET", f"/{file.name}")
        assert status == 200
        assert body.decode("utf-8", "replace").count(BAR_TAG) == (1 if file.name in ("app.html", "contracts.html", "review.html") else 0), file.name
    served = site.get("/app.html")[1]
    assert served.index(BAR_TAG) > served.index('src="app.js"') and BAR_TAG + "</body>" in served


def test_the_bar_is_in_no_file_of_frontend():
    for file in REAL_FRONTEND.iterdir():
        if file.suffix in (".html", ".js", ".css"):
            text = file.read_text(encoding="utf-8")
            assert "preview/bar" not in text and "Local preview" not in text, file.name


@pytest.mark.parametrize("name", ["app.html", "contracts.html", "review.html"])
def test_a_page_with_no_place_for_the_tag_answers_500_and_names_it(site, name):
    file = site.frontend / name
    file.write_text(file.read_text(encoding="utf-8").replace("</body>", ""), encoding="utf-8")
    status, text = site.get(f"/{name}")
    assert status == 500 and name in text and "</body>" in text and "0 times" in text


def test_a_page_with_two_places_for_the_tag_answers_500_too(site):
    file = site.frontend / "review.html"
    file.write_text(file.read_text(encoding="utf-8") + "\n</body>\n", encoding="utf-8")
    status, text = site.get("/review.html")
    assert status == 500 and "review.html" in text and "2 times" in text


def test_the_bars_script_is_served_from_the_preview_with_no_address_of_the_real_backend(site):
    status, headers, body = site.call("GET", "/preview/bar.js")
    text = body.decode()
    assert status == 200 and headers["content-type"].startswith("text/javascript") and headers["cache-control"] == "no-store"
    assert BACKEND not in text and "innerHTML" not in text and "Local preview" in text
    assert "/preview/people" in text and "/preview/session" in text and "/preview/who" in text


def test_the_server_still_writes_no_file_when_a_person_is_chosen(site, tmp_path):
    before = sorted(str(p) for p in tmp_path.rglob("*"))
    site.person("T1", "commissioner")
    site.get("/preview/bar.js")
    site.get("/preview/people")
    assert sorted(str(p) for p in tmp_path.rglob("*")) == before
