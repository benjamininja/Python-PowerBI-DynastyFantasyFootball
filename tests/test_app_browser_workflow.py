"""The app-browser workflow (#803, ADR-0026 decision 7): pull requests only, by a
paths filter; a read-only token and no secret; Chromium's headless shell installed
by Playwright with its OS packages and never cached; exactly the `browser` tests,
where a missing Chromium fails; the traces kept on a failure. And tests.yml keeps the browser
tests out of its `tests` and `storage-pg` jobs."""
import re
from pathlib import Path

import yaml

WORKFLOWS = Path(__file__).resolve().parent.parent / ".github" / "workflows"
WORKFLOW = WORKFLOWS / "app-browser.yml"
PATHS = [
    "mouserat_trade-bud/**",
    "tests/test_*_browser.py",
    "tests/app_page_*.py",
    ".github/workflows/app-browser.yml",
]


def _load(path=WORKFLOW) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _triggers(wf: dict) -> dict:
    return wf.get("on", wf.get(True))


def _steps() -> list:
    return _load()["jobs"]["app-browser"]["steps"]


def _step(name: str) -> dict:
    return next(s for s in _steps() if s.get("name") == name)


def _glob(pattern: str) -> re.Pattern:
    out = ""
    for part in re.split(r"(\*\*|\*|\?)", pattern):
        out += {"**": ".*", "*": "[^/]*", "?": "[^/]"}.get(part, re.escape(part))
    return re.compile(out + r"\Z")


def _starts_the_job(changed: list) -> bool:
    filters = [_glob(p) for p in _triggers(_load())["pull_request"]["paths"]]
    return any(f.match(path) for path in changed for f in filters)


def test_pull_request_only_by_the_paths_filter():
    on = _triggers(_load())
    assert set(on) == {"pull_request"}
    assert on["pull_request"] == {"paths": PATHS}
    assert "pull_request_target" not in WORKFLOW.read_text(encoding="utf-8")


def test_a_pr_that_touches_no_listed_path_starts_no_job():
    for changed in (
        ["notebooks/etl_helpers.py"],
        ["scripts/run_pipeline.py", "README.md"],
        ["tests/test_app_page.py", "tests/conftest.py"],
        [".github/workflows/tests.yml", "requirements.txt"],
        ["docs/site/index.md", "pyproject.toml"],
    ):
        assert not _starts_the_job(changed), changed


def test_a_pr_that_touches_a_page_or_a_browser_test_starts_the_job():
    for changed in (
        ["mouserat_trade-bud/frontend/app.html"],
        ["mouserat_trade-bud/backend/routers/trades.py"],
        ["tests/test_app_page_browser.py"],
        ["tests/app_page_personas.py"],
        [".github/workflows/app-browser.yml"],
        ["README.md", "mouserat_trade-bud/frontend/app.js"],
    ):
        assert _starts_the_job(changed), changed


def test_read_only_token_and_no_secret():
    wf = _load()
    assert wf["permissions"] == {"contents": "read"}
    assert "permissions" not in wf["jobs"]["app-browser"]
    text = WORKFLOW.read_text(encoding="utf-8")
    assert "secrets." not in text
    assert "vars." not in text
    checkout = next(s for s in _steps() if s.get("uses", "").startswith("actions/checkout@"))
    assert checkout["with"]["persist-credentials"] is False


def test_installs_the_root_requirements_and_the_headless_shell_uncached():
    assert _step("Install Python packages")["run"] == "pip install -r requirements.lock"
    assert _step("Install Chromium's headless shell")["run"] == (
        "python -m playwright install --with-deps --only-shell chromium")
    assert not any(s.get("uses", "").startswith("actions/cache@") for s in _steps())
    assert "ms-playwright" not in WORKFLOW.read_text(encoding="utf-8")


def test_runs_exactly_the_browser_tests_and_no_chromium_fails():
    step = _step("Browser tests (no Chromium fails the job)")
    assert step["run"] == "python -m pytest tests/ -m browser -v -rs"
    assert step["env"]["REQUIRE_BROWSER"] == "1"
    assert step["env"]["BROWSER_TRACE_DIR"] == "${{ runner.temp }}/browser-traces"


def test_traces_are_kept_on_a_failure_only():
    step = _step("Keep the Playwright traces")
    assert step["if"] == "failure()"
    assert step["uses"].startswith("actions/upload-artifact@")
    assert step["with"]["path"] == "${{ runner.temp }}/browser-traces"


def test_tests_and_storage_pg_collect_no_browser_test():
    jobs = _load(WORKFLOWS / "tests.yml")["jobs"]
    runs = {name: [s["run"] for s in jobs[name]["steps"] if "pytest" in s.get("run", "")]
            for name in ("tests", "storage-pg")}
    assert runs["tests"] == ['python -m pytest tests/ -m "not browser"']
    assert len(runs["storage-pg"]) == 1 and " -m pg " in runs["storage-pg"][0]
