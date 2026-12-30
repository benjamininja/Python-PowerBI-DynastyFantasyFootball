"""A local preview of GM Desk's pages (#1059): the pages from this checkout, the live site's figures, a pretend sign-in and a pretend backend.

Run `.venv/Scripts/python.exe mouserat_trade-bud/preview.py` and open http://127.0.0.1:8510/app.html.
The server listens on 127.0.0.1 only and writes no file. Nothing here reaches the site: the exporter
copies a named list of pages, and this file is not on it.

- Pages come from `frontend/` at each request, with the backend's address (and `PAGE_URL` of desk.js)
  swapped for the server's own while serving, so no page file changes. The real, pinned supabase-js
  build stays.
- `data/...` comes from the live site (the folder of `PAGE_URL` in desk.js), once, and is kept in memory;
  `--data <folder>` takes the `data` folder of a local export instead.
- The sign-in is a page with one link per choice. `/rest/v1/` is answered by the two FakeBackend
  classes of the browser tests (tests/app_page_contracts.py and tests/app_page_review.py), through a
  small request and route object. What a page saves lives until the server stops.
- A person is a team and a role (#1164). While serving, `app.html`, `contracts.html` and `review.html` get one
  script tag for `/preview/bar.js`, a bar at the foot of the page with the lists Team and Role. A pick asks
  `/preview/session` for that person's pretend session, writes it where desk.js keeps its session
  (`STORAGE_KEY`) and loads the page again at the same address. No page file holds the bar.
"""
import argparse
import base64
import html
import json
import re
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, quote, urlparse
from urllib.request import Request, urlopen

APP_DIR = Path(__file__).resolve().parent
FRONTEND = APP_DIR / "frontend"
TESTS = APP_DIR.parent / "tests"
HOST = "127.0.0.1"
DEFAULT_PORT = 8510
SWAPPED = ("app.html", "contracts.html", "review.html", "desk.js")
MAX_BODY = 1_000_000
NAME = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]*\Z")
DATA_PART = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]*\Z")
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
         ".json": "application/json", ".css": "text/css; charset=utf-8", ".webp": "image/webp"}
FIXED_PERSONAS = {"commissioner": "Commissioner of football", "app_admin": "App admin",
                  "nobody": "Signed in, no team and no role"}
ROLES = {"commissioner": "Commissioner of football", "app_admin": "App admin"}
BAR_PAGES = ("app.html", "contracts.html", "review.html")
BAR_PLACE = "</body>"
BAR_TAG = '<script src="/preview/bar.js" defer></script>'
_dumps = json.dumps

BAR_JS = r"""(function () {
  "use strict";
  const OUT = "__not_signed_in__";
  const FIELD = 44;
  const post = (path, body) => fetch(path, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
  });

  function make(tag, text) {
    const made = document.createElement(tag);
    if (text !== undefined) {
      made.textContent = text;
    }
    return made;
  }

  function list(label, id, options) {
    const wrap = make("label");
    wrap.style.cssText = "display:flex;flex:1 1 150px;min-width:0;flex-direction:column;gap:2px;font-size:12px";
    wrap.appendChild(make("span", label));
    const select = make("select");
    select.id = id;
    select.style.cssText = "height:" + FIELD + "px;min-height:" + FIELD + "px;width:100%;min-width:0;box-sizing:border-box;font-size:16px";
    for (const [value, name] of options) {
      const option = make("option", name);
      option.value = value;
      select.appendChild(option);
    }
    wrap.appendChild(select);
    return { wrap, select };
  }

  async function start() {
    const people = await (await fetch("/preview/people")).json();
    const key = people.storage_key;
    async function whoNow() {
      try {
        const stored = window.sessionStorage.getItem(key);
        if (stored) {
          const answer = await post("/preview/who", { token: JSON.parse(stored).access_token });
          return await answer.json();
        }
      } catch (failure) {
        return null;
      }
      return null;
    }

    const bar = make("div");
    bar.id = "preview-bar";
    bar.setAttribute("role", "region");
    bar.setAttribute("aria-label", "Local preview");
    bar.style.cssText = "position:fixed;left:0;right:0;bottom:0;z-index:2147483000;box-sizing:border-box;display:flex;"
      + "flex-wrap:wrap;align-items:flex-end;gap:6px 10px;padding:6px 10px;background:#222;color:#fff;"
      + "font:14px system-ui,sans-serif;border-top:2px solid #888";
    const title = make("strong", "Local preview");
    title.style.cssText = "flex:0 0 auto;align-self:center";
    const team = list("Team", "preview-team", [[OUT, "Not signed in"], ["", "No team"]]
      .concat(people.teams.map((t) => [t.key, t.name])));
    const role = list("Role", "preview-role", [["", "No role"]].concat(people.roles.map((r) => [r.key, r.name])));
    const now = make("span");
    now.id = "preview-now";
    now.setAttribute("role", "status");
    now.style.cssText = "flex:1 1 100%;font-size:12px";
    bar.append(title, team.wrap, role.wrap, now);

    const name = (list_, value) => (list_.find((item) => item.key === value) || {}).name;
    function show(who) {
      if (who === null) {
        team.select.value = OUT;
        role.select.value = "";
        role.select.disabled = true;
        now.textContent = "Showing: not signed in";
      } else {
        team.select.value = who.team === null ? "" : who.team;
        role.select.value = who.role === null ? "" : who.role;
        role.select.disabled = false;
        now.textContent = "Showing: " + (who.team === null ? "no team" : name(people.teams, who.team)) + ", "
          + (who.role === null ? "no role" : name(people.roles, who.role));
      }
    }
    let seen = window.sessionStorage.getItem(key);
    show(await whoNow());

    async function choose() {
      team.select.disabled = true;
      role.select.disabled = true;
      if (team.select.value === OUT) {
        window.sessionStorage.removeItem(key);
        window.location.reload();
        return;
      }
      try {
        const answer = await post("/preview/session", { team: team.select.value || null, role: role.select.value || null });
        if (!answer.ok) {
          throw new Error("refused");
        }
        window.sessionStorage.setItem(key, JSON.stringify(await answer.json()));
        window.location.reload();
      } catch (failure) {
        now.textContent = "The preview could not change the person. Reload the page.";
        team.select.disabled = false;
        role.select.disabled = false;
      }
    }
    team.select.addEventListener("change", choose);
    role.select.addEventListener("change", choose);

    window.setInterval(async () => {
      const stored = window.sessionStorage.getItem(key);
      if (stored !== seen && !team.select.disabled) {
        seen = stored;
        show(await whoNow());
      }
    }, 250);

    document.body.appendChild(bar);
    const own = window.getComputedStyle(document.body).paddingBottom;
    const room = () => { document.body.style.paddingBottom = "calc(" + own + " + " + bar.offsetHeight + "px)"; };
    room();
    window.addEventListener("resize", room);
  }

  start().catch(() => {});
})();
"""


class PreviewError(Exception):
    """A page that cannot be served as it should: answered 500, with this text."""


def _const(source, name):
    found = re.findall(rf'const {name} = "([^"]+)"', source)
    if len(found) != 1:
        raise PreviewError(f"desk.js: `const {name} = \"...\"` is not there exactly once")
    return found[0]


def swap(name, text, backend, page_url, origin):
    """The page text with the backend's address (and, in desk.js, PAGE_URL) replaced by the server's own."""
    wanted = [(backend, origin)]
    if name == "desk.js":
        wanted.append((page_url, f"{origin}/app.html"))
    for old, new in wanted:
        count = text.count(old)
        if count != 1:
            raise PreviewError(f"{name}: the text {old} is there {count} times, not exactly once")
        text = text.replace(old, new)
    return text


def add_bar(name, text):
    """The page text with the bar's script tag before its one `</body>`."""
    count = text.count(BAR_PLACE)
    if count != 1:
        raise PreviewError(f"{name}: the text {BAR_PLACE} is there {count} times, not exactly once")
    return text.replace(BAR_PLACE, BAR_TAG + BAR_PLACE)


def persona_of(team, role):
    """The persona text of a team (or None) and a role (or None): today's four forms, and `team:<key>|<role>`."""
    if team is None:
        return role if role is not None else "nobody"
    return f"team:{team}" if role is None else f"team:{team}|{role}"


def split(persona):
    """(team, role) of a persona text, each None where there is none; None where the text is no persona's."""
    if not isinstance(persona, str):
        return None
    if persona == "nobody":
        return None, None
    if persona in ROLES:
        return None, persona
    if not persona.startswith("team:"):
        return None
    head, bar, tail = persona[len("team:"):].rpartition("|")
    if bar and tail in ROLES:
        return head, tail
    return persona[len("team:"):], None


def _tag(kind, persona):
    return kind + base64.urlsafe_b64encode(persona.encode()).rstrip(b"=").decode()


def _untag(kind, value):
    if not value.startswith(kind):
        return None
    raw = value[len(kind):]
    try:
        return base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4)).decode()
    except ValueError:
        return None


class _Request:
    """What the two fakes ask of a Playwright request."""

    def __init__(self, method, url, headers, body):
        self.method, self.url, self.headers, self._body = method, url, headers, body

    @property
    def post_data_json(self):
        return json.loads(self._body) if self._body else None


class _Route:
    """What the two fakes ask of a Playwright route: `fulfill`, whose one answer is kept."""

    def __init__(self):
        self.answer = None

    def fulfill(self, status=200, headers=None, json=None):
        body = b"" if json is None else _dumps(json).encode()
        kept = {k: v for k, v in (headers or {}).items() if not k.lower().startswith("access-control-")}
        if json is not None:
            kept["Content-Type"] = "application/json"
        self.answer = (status, kept, body)


class Preview:
    def __init__(self, frontend=FRONTEND, data_dir=None):
        self.frontend = Path(frontend)
        self.data_dir = None if data_dir is None else Path(data_dir).resolve()
        self.lock = threading.Lock()
        self.started = threading.Lock()
        self.cache = {}
        self._fakes = None

    def page_source(self, name):
        return (self.frontend / name).read_text(encoding="utf-8")

    def constants(self):
        source = self.page_source("desk.js")
        return _const(source, "BACKEND_URL"), _const(source, "PAGE_URL")

    def data(self, rel):
        """(status, bytes) of `data/<rel>`: a local export's file, or the live site's, kept in memory."""
        parts = rel.split("/")
        if not rel or not all(DATA_PART.match(p) for p in parts) or any(p.startswith(".") for p in parts):
            return 404, b""
        if self.data_dir is not None:
            path = (self.data_dir / rel).resolve()
            if self.data_dir not in path.parents or not path.is_file():
                return 404, b""
            return 200, path.read_bytes()
        with self.lock:
            if rel in self.cache:
                return 200, self.cache[rel]
        base = self.constants()[1].rsplit("/", 1)[0] + "/"
        if not base.startswith("https://"):
            raise PreviewError("desk.js: PAGE_URL is not an https address")
        try:
            with urlopen(Request(base + "data/" + rel, headers={"User-Agent": "gm-desk-preview"}), timeout=30) as response:
                body = response.read()
        except HTTPError as exc:
            return exc.code, b""
        except (URLError, TimeoutError) as exc:
            raise PreviewError(f"the live site's data/{rel} could not be read: {exc}") from exc
        with self.lock:
            self.cache[rel] = body
        return 200, body

    def contracts_file(self):
        status, body = self.data("contracts.json")
        if status != 200:
            raise PreviewError(f"data/contracts.json answered {status}")
        return json.loads(body)

    def fakes(self):
        with self.started:
            if self._fakes is None:
                if str(TESTS) not in sys.path:
                    sys.path.insert(0, str(TESTS))
                import app_page_contracts as contracts
                import app_page_review as review
                season = self.contracts_file()["season_id"]
                windows = contracts.windows("open")
                for row in windows.values():
                    row["season_id"] = season
                self._fakes = (contracts, review, contracts.FakeBackend("stranger", windows),
                               review.FakeBackend("stranger"))
            return self._fakes

    def personas(self):
        """Every choice on the sign-in page: id and label."""
        teams = [(f"team:{t['team_key']}", f"Owner of {t['team_name']}") for t in self.contracts_file()["teams"]]
        return teams + list(FIXED_PERSONAS.items())

    def known(self, persona):
        """Whether the text is a persona of this preview: a team of the file (or none) and a role (or none)."""
        pair = split(persona)
        return pair is not None and (pair[0] is None or pair[0] in [t["team_key"] for t in self.contracts_file()["teams"]])

    def people(self):
        """What the bar offers: the teams of the file, the roles, and the key desk.js keeps its session under."""
        teams = [{"key": t["team_key"], "name": t["team_name"]} for t in self.contracts_file()["teams"]]
        return {"storage_key": _const(self.page_source("desk.js"), "STORAGE_KEY"), "teams": teams,
                "roles": [{"key": key, "name": name} for key, name in ROLES.items()]}

    def person_session(self, sent):
        """The session of `{"team": <key or null>, "role": <key or null>}`, or None where that is no person here."""
        if not isinstance(sent, dict) or set(sent) != {"team", "role"}:
            return None
        team, role = sent["team"], sent["role"]
        if role is not None and (not isinstance(role, str) or role not in ROLES):
            return None
        if team is not None and (not isinstance(team, str) or not self.known(f"team:{team}") or split(f"team:{team}")[0] != team):
            return None
        return self.session(persona_of(team, role))

    def who(self, token):
        """{"team", "role"} of a token this preview gave, or None for any other."""
        persona = _untag("p-", token.rsplit(".", 1)[-1]) if isinstance(token, str) else None
        if not self.known(persona):
            return None
        team, role = split(persona)
        return {"team": team, "role": role}

    def session(self, persona):
        contracts, review = self.fakes()[:2]
        team, role = split(persona)
        if team is not None:
            made = contracts.session("owner")
        elif role is not None:
            made = review.session(role)
        else:
            made = contracts.session("stranger")
        made["access_token"] = made["access_token"].rsplit(".", 1)[0] + "." + _tag("p-", persona)
        made["refresh_token"] = _tag("r-", persona)
        return made

    def rest(self, method, target, headers, body, origin):
        """(status, headers, bytes) from the fake that owns the table, set to the person the token names."""
        persona = _untag("p-", headers.get("authorization", "").rsplit(".", 1)[-1])
        if not self.known(persona):
            return 401, {}, _dumps({"message": "not signed in to the preview"}).encode()
        contracts, review, first, second = self.fakes()
        table = urlparse(target).path.rsplit("/", 1)[-1]
        team, role = split(persona)
        if team is not None:
            first_person, mine, second_person = "owner", {team}, role or "owner"
        else:
            first_person, mine, second_person = "stranger", set(), role or "stranger"
        second_side = table == "my_roles" or table in review.VIEWS or table in ("review_open_checks", "review_decision")
        fake = second if second_side else first
        with self.lock:
            first.person, first.mine = first_person, mine
            second.person, second.roles = second_person, review.PEOPLE[second_person]
            seen = dict(headers)
            seen["authorization"] = f"Bearer preview.fake-{fake.person}"
            route = _Route()
            fake.handle(route, _Request(method, origin + target, seen, body))
        if route.answer is None:
            raise PreviewError(f"the fake gave no answer to {method} {table}")
        if team is not None and role is not None and table == "review_decision":
            return self._own_decisions(route.answer, review.UIDS[role], contracts.UIDS["owner"])
        return route.answer

    @staticmethod
    def _own_decisions(answer, review_id, session_id):
        """The answer with `decided_by` of the review fake's id for the role read as the session's id, which a person
        who owns a team keeps from the contracts fake: the page compares it with the session's id to say "by you"."""
        status, headers, body = answer
        if not body:
            return answer
        rows = json.loads(body)
        for row in (rows if isinstance(rows, list) else [rows]):
            if isinstance(row, dict) and row.get("decided_by") == review_id:
                row["decided_by"] = session_id
        return status, headers, _dumps(rows).encode()

    def sign_in_page(self):
        links = []
        for persona, label in self.personas():
            links.append(f'<li><a href="/app.html?code={quote(_tag("c-", persona))}">{html.escape(label)}</a></li>')
        return ("<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\"><title>Local preview</title></head><body>"
                "<h1>Local preview</h1><p>No real sign-in. Choose who to be; what a page saves is kept until the "
                "preview stops.</p><ul>" + "".join(links) + "</ul></body></html>")

    def token(self, query, body):
        grant = query.get("grant_type", [""])[0]
        try:
            asked = json.loads(body) if body else {}
        except ValueError:
            asked = {}
        if grant == "pkce":
            persona = _untag("c-", str(asked.get("auth_code", "")))
        elif grant == "refresh_token":
            persona = _untag("r-", str(asked.get("refresh_token", "")))
        else:
            return 400, {"error": "unsupported_grant_type"}
        if not self.known(persona):
            return 401, {"error": "invalid_grant", "message": "not a code or token of this preview"}
        return 200, self.session(persona)


def _handler(preview):
    class Handler(BaseHTTPRequestHandler):
        server_version = "GMDeskPreview"

        def log_message(self, *args):
            pass

        def _send(self, status, body=b"", headers=None):
            self.send_response(status)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            for key, value in (headers or {}).items():
                if key.lower() not in ("content-length", "cache-control"):
                    self.send_header(key, value)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def _json(self, status, payload):
            self._send(status, _dumps(payload).encode(), {"Content-Type": "application/json"})

        def _origin(self):
            port = self.server.server_address[1]
            host = self.headers.get("Host", "")
            return f"http://{host}" if host in (f"{HOST}:{port}", f"localhost:{port}") else None

        def _run(self):
            origin = self._origin()
            if origin is None:
                return self._send(403, b"This preview answers on its own address only.", {"Content-Type": "text/plain"})
            sent_from = self.headers.get("Origin")
            if self.command != "GET" and sent_from not in (None, origin):
                return self._send(403, b"A request from another origin.", {"Content-Type": "text/plain"})
            if self.command == "OPTIONS":
                return self._send(204)
            length = int(self.headers.get("Content-Length") or 0)
            if length > MAX_BODY:
                return self._send(413, b"Too large.", {"Content-Type": "text/plain"})
            body = self.rfile.read(length) if length else b""
            try:
                self._route(origin, body)
            except ConnectionError:
                pass
            except PreviewError as exc:
                self._send(500, str(exc).encode(), {"Content-Type": "text/plain; charset=utf-8"})
            except Exception as exc:
                sys.stderr.write(f"preview: {self.command} {self.path}: {exc!r}\n")
                self._send(500, b"The preview failed on this request.", {"Content-Type": "text/plain"})

        def _route(self, origin, body):
            url = urlparse(self.path)
            path = url.path
            if path.startswith("/auth/v1/"):
                return self._auth(path, parse_qs(url.query), body)
            if path.startswith("/rest/v1/"):
                headers = {k.lower(): v for k, v in self.headers.items()}
                status, kept, payload = preview.rest(self.command, self.path, headers, body, origin)
                return self._send(status, payload, kept)
            if path.startswith("/preview/"):
                return self._bar(path, body)
            if self.command != "GET":
                return self._send(405, b"", {"Allow": "GET"})
            if path == "/":
                path = "/index.html"
            if path.startswith("/data/"):
                status, payload = preview.data(path[len("/data/"):])
                if status != 200:
                    return self._send(status, b"Not found." if status == 404 else b"", {"Content-Type": "text/plain"})
                return self._send(200, payload, {
                    "Content-Type": "application/json" if path.endswith(".json") else "text/plain; charset=utf-8",
                    "X-Content-Type-Options": "nosniff"})
            name = path.lstrip("/")
            file = preview.frontend / name
            if not NAME.match(name) or not file.is_file():
                return self._send(404, b"Not found.", {"Content-Type": "text/plain"})
            kind = TYPES.get(file.suffix, "application/octet-stream")
            if file.name in SWAPPED:
                backend, page_url = preview.constants()
                text = swap(file.name, file.read_bytes().decode("utf-8"), backend, page_url, origin)
                if file.name in BAR_PAGES:
                    text = add_bar(file.name, text)
                return self._send(200, text.encode(), {"Content-Type": kind})
            served = file.read_bytes()
            if preview.constants()[0].encode() in served:
                raise PreviewError(f"{file.name}: the backend's address is in a file that is not one of the "
                                   f"swapped pages {', '.join(SWAPPED)}; add it to SWAPPED in preview.py")
            self._send(200, served, {"Content-Type": kind})

        def _bar(self, path, body):
            wanted = {"/preview/people": "GET", "/preview/bar.js": "GET", "/preview/session": "POST", "/preview/who": "POST"}
            if path not in wanted:
                return self._json(404, {"message": "not in the preview"})
            if self.command != wanted[path]:
                return self._send(405, b"", {"Allow": wanted[path]})
            if path == "/preview/bar.js":
                return self._send(200, BAR_JS.encode(), {"Content-Type": TYPES[".js"]})
            if path == "/preview/people":
                return self._json(200, preview.people())
            try:
                sent = json.loads(body) if body else None
            except ValueError:
                sent = None
            if path == "/preview/who":
                return self._json(200, preview.who(sent.get("token")) if isinstance(sent, dict) else None)
            made = preview.person_session(sent)
            if made is None:
                return self._json(400, {"message": "not a person of this preview"})
            return self._json(200, made)

        def _auth(self, path, query, body):
            if path == "/auth/v1/authorize" and self.command == "GET":
                return self._send(200, preview.sign_in_page().encode(), {
                    "Content-Type": "text/html; charset=utf-8",
                    "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"})
            if path == "/auth/v1/token" and self.command == "POST":
                status, payload = preview.token(query, body)
                return self._json(status, payload)
            if path == "/auth/v1/logout" and self.command == "POST":
                return self._send(204)
            self._json(404, {"message": "not in the preview"})

        do_GET = do_POST = do_PATCH = do_OPTIONS = _run

        def do_HEAD(self):
            self._send(405, b"", {"Allow": "GET"})

    return Handler


class _Server(ThreadingHTTPServer):
    allow_reuse_address = False


def make_server(port=DEFAULT_PORT, frontend=FRONTEND, data_dir=None):
    """The preview's server, bound to 127.0.0.1 and not yet serving. A port in use is an OSError:
    where the address may be reused, as on Windows, a second start would be accepted beside the first."""
    return _Server((HOST, port), _handler(Preview(frontend, data_dir)))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"port on {HOST} (default {DEFAULT_PORT})")
    parser.add_argument("--data", type=Path, help="the data folder of a local export, instead of the live site's")
    args = parser.parse_args()
    if args.data is not None and not args.data.is_dir():
        parser.error(f"--data {args.data} is not a folder")
    try:
        server = make_server(args.port, FRONTEND, args.data)
    except OSError as exc:
        parser.exit(1, f"The preview could not start on {HOST}:{args.port}: {exc.strerror or exc}. "
                       "Another preview may be running there; stop it or pass --port.\n")
    print(f"Local preview on http://{HOST}:{server.server_address[1]}/app.html  (Ctrl+C stops it)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
