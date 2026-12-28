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
_dumps = json.dumps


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
        return persona is not None and any(persona == known for known, _ in self.personas())

    def session(self, persona):
        contracts, review = self.fakes()[:2]
        if persona in ("commissioner", "app_admin"):
            made = review.session(persona)
        elif persona == "nobody":
            made = contracts.session("stranger")
        else:
            made = contracts.session("owner")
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
        if persona.startswith("team:"):
            first_person, mine, second_person = "owner", {persona.removeprefix("team:")}, "owner"
        else:
            first_person, mine, second_person = "stranger", set(), persona if persona != "nobody" else "stranger"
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
        return route.answer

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
                return self._send(200, text.encode(), {"Content-Type": kind})
            served = file.read_bytes()
            if preview.constants()[0].encode() in served:
                raise PreviewError(f"{file.name}: the backend's address is in a file that is not one of the "
                                   f"swapped pages {', '.join(SWAPPED)}; add it to SWAPPED in preview.py")
            self._send(200, served, {"Content-Type": kind})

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
