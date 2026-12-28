"""The Daily Run workflow (#93, brief 1, ADR-0015): the schedule, the main-only
and ETL_DAILY_ENABLED gate, the etl environment, one concurrency group, and
every action pinned to a commit SHA."""
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "notebooks"))

import etl_helpers as etl  # noqa: E402

WORKFLOW = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "etl-daily.yml"
SHA = re.compile(r"^[^@\s]+@[0-9a-f]{40}$")


def _load() -> dict:
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


def _triggers(wf: dict) -> dict:
    return wf.get("on", wf.get(True))


def _job(wf: dict) -> dict:
    return wf["jobs"]["daily"]


def test_cron_and_manual_trigger():
    on = _triggers(_load())
    assert on["schedule"] == [
        {"cron": "47 5 * * 0,1,2,5,6"},
        {"cron": "47 8 * * 3,4"},
    ]
    assert "workflow_dispatch" in on


def test_schedule_names_each_day_once():
    days = []
    for entry in _triggers(_load())["schedule"]:
        days += [int(d) for d in entry["cron"].split()[4].split(",")]
    assert sorted(days) == list(range(7))


def test_no_pull_request_target_or_other_triggers():
    on = _triggers(_load())
    assert set(on) == {"schedule", "workflow_dispatch"}
    assert "pull_request_target" not in WORKFLOW.read_text(encoding="utf-8")


def test_environment_concurrency_timeout_permissions():
    wf = _load()
    job = _job(wf)
    assert job["environment"] == "etl"
    assert job["concurrency"] == {"group": "etl", "cancel-in-progress": False}
    assert job["timeout-minutes"] == 180
    assert wf["permissions"] == {"contents": "read"}


def test_main_only_and_schedule_gate():
    cond = _job(_load())["if"]
    assert "github.ref == 'refs/heads/main'" in cond
    assert "github.event_name == 'workflow_dispatch'" in cond
    assert "vars.ETL_DAILY_ENABLED == 'true'" in cond


def test_every_action_is_pinned_to_a_sha():
    uses = [s["uses"] for s in _job(_load())["steps"] if "uses" in s]
    assert uses
    for u in uses:
        assert SHA.match(u), u


def test_app_token_step_uses_client_id_and_private_key():
    step = next(s for s in _job(_load())["steps"] if s.get("id") == "app-token")
    assert step["uses"].startswith("actions/create-github-app-token@")
    assert step["with"]["client-id"] == "${{ vars.ETL_APP_CLIENT_ID }}"
    assert step["with"]["private-key"] == "${{ secrets.ETL_APP_PRIVATE_KEY }}"
    assert "app-id" not in step["with"]
    assert "ETL_APP_ID" not in WORKFLOW.read_text(encoding="utf-8")


def test_checkout_keeps_history_and_no_credentials():
    checkout = next(s for s in _job(_load())["steps"] if s.get("uses", "").startswith("actions/checkout@"))
    assert checkout["with"]["fetch-depth"] == 0
    assert checkout["with"]["persist-credentials"] is False


def test_run_step_env_and_command():
    run = next(s for s in _job(_load())["steps"] if s.get("run") == "bash scripts/run_daily.sh")
    env = run["env"]
    assert env["ETL_STORAGE"] == "${{ vars.ETL_STORAGE }}"
    for name in ("SUPABASE_DB_URL", "DISCORD_WEBHOOK_URL", "DISCORD_WEBHOOK_URL_ADMIN"):
        assert env[name] == "${{ secrets." + name + " }}"
    assert env["GH_TOKEN"] == "${{ steps.app-token.outputs.token }}"


def _keepalive() -> dict:
    return _load()["jobs"]["keepalive"]


def _keepalive_step() -> dict:
    steps = _keepalive()["steps"]
    assert len(steps) == 1
    return steps[0]


def _keepalive_files() -> list[str]:
    return _keepalive_step()["env"]["WORKFLOW_FILES"].split()


def test_keepalive_job_exists_beside_daily():
    jobs = _load()["jobs"]
    assert set(jobs) == {"daily", "keepalive"}
    kj = jobs["keepalive"]
    assert "needs" not in kj
    assert "environment" not in kj
    assert 0 < kj["timeout-minutes"] <= 10


def test_keepalive_holds_only_actions_write():
    assert _keepalive()["permissions"] == {"actions": "write"}


def test_keepalive_reads_no_secret_but_github_token():
    text = yaml.safe_dump(_keepalive())
    assert set(re.findall(r"secrets\.(\w+)", text)) == {"GITHUB_TOKEN"}
    assert "vars.ETL_APP" not in text
    assert "uses" not in _keepalive_step()


def test_keepalive_if_equals_daily_if():
    wf = _load()
    assert wf["jobs"]["keepalive"]["if"] == wf["jobs"]["daily"]["if"]


def test_keepalive_calls_the_enable_endpoint_for_each_listed_file():
    run = _keepalive_step()["run"]
    assert "for file in ${WORKFLOW_FILES}" in run
    assert 'gh api -X PUT "repos/${GITHUB_REPOSITORY}/actions/workflows/${file}/enable"' in run
    assert _keepalive_files()
    assert all(f.endswith(".yml") and (WORKFLOW.parent / f).exists() for f in _keepalive_files())


def test_keepalive_list_names_every_scheduled_workflow():
    scheduled = set()
    for path in WORKFLOW.parent.glob("*.y*ml"):
        on = _triggers(yaml.safe_load(path.read_text(encoding="utf-8")))
        if isinstance(on, dict) and "schedule" in on:
            scheduled.add(path.name)
    assert "etl-daily.yml" in scheduled
    assert set(_keepalive_files()) == scheduled


def _step(name_start: str) -> dict:
    return next(s for s in _job(_load())["steps"] if s.get("name", "").startswith(name_start))


def _index(name_start: str) -> int:
    steps = _job(_load())["steps"]
    return next(i for i, s in enumerate(steps) if s.get("name", "").startswith(name_start))


def test_accept_shrink_input_is_an_optional_empty_string():
    spec = _triggers(_load())["workflow_dispatch"]["inputs"]["accept_shrink"]
    assert spec["required"] is False
    assert spec["type"] == "string"
    assert spec["default"] == ""
    assert spec["description"].strip()


def test_no_run_line_holds_an_inputs_expression():
    for step in _job(_load())["steps"]:
        run = step.get("run", "")
        assert "inputs." not in run, step


def test_scheduled_run_step_gives_run_daily_no_option():
    step = _step("Run the Daily Run")
    assert step["name"] == "Run the Daily Run"
    assert step["run"] == "bash scripts/run_daily.sh"
    assert step["if"] == "inputs.accept_shrink == ''"
    assert "ACCEPT_SHRINK" not in step["env"]


def test_accepting_step_passes_the_value_through_env_only():
    step = _step("Run the Daily Run, accepting")
    assert step["if"] == "inputs.accept_shrink != ''"
    assert step["env"]["ACCEPT_SHRINK"] == "${{ inputs.accept_shrink }}"
    assert step["run"] == 'bash scripts/run_daily.sh --accept-shrink "${ACCEPT_SHRINK}"'


def test_the_two_run_steps_hold_the_same_env_but_the_value():
    plain = dict(_step("Run the Daily Run")["env"])
    accepting = dict(_step("Run the Daily Run, accepting")["env"])
    accepting.pop("ACCEPT_SHRINK")
    assert plain == accepting


def test_the_name_check_stands_before_the_run_and_only_with_a_value():
    check = _step("Check the accepted shrink")
    assert check["if"] == "inputs.accept_shrink != ''"
    assert check["env"] == {"ACCEPT_SHRINK": "${{ inputs.accept_shrink }}"}
    assert "load_registry()" in check["run"]
    assert "sys.exit" in check["run"]
    assert _index("Check the accepted shrink") < _index("Run the Daily Run")
    assert _index("Check the accepted shrink") < _index("Run the Daily Run, accepting")


FANTRAX_NAME = re.compile(r"FANTRAX_\w*", re.IGNORECASE)


def _fantrax_names_not_a_key(text: str) -> list[str]:
    allowed = etl.fantrax_api_key_names()
    return [n for n in FANTRAX_NAME.findall(text) if n not in allowed]


def test_no_fantrax_login_secret_and_no_browser():
    """#760: the run signs in to Fantrax nowhere, so it reads no Fantrax login
    secret and installs no browser to sign in with. The only Fantrax names it
    may hold are the API key names the code's own league list produces (#849);
    any other FANTRAX_ name fails, in any letter case."""
    text = WORKFLOW.read_text(encoding="utf-8")
    assert _fantrax_names_not_a_key(text) == []
    assert "playwright" not in text.lower()


def test_the_run_step_reads_the_football_key():
    run = next(s for s in _job(_load())["steps"] if s.get("run") == "bash scripts/run_daily.sh")
    assert run["env"]["FANTRAX_API_KEY_FOOTBALL"] == "${{ secrets.FANTRAX_API_KEY_FOOTBALL }}"


def test_the_allowlist_fails_a_login_style_name():
    for name in ("FANTRAX_EMAIL", "FANTRAX_PASSWORD", "FANTRAX_TOTP_SECRET", "FANTRAX_API_KEY",
                 "FANTRAX_API_KEY_", "FANTRAX_API_KEY_football", "FANTRAX_API_KEY_FOOTBALL_2",
                 "FANTRAX_API_KEY_PASSWORD", "FANTRAX_API_KEY_TOTP", "fantrax_password", "FANTRAX_"):
        assert _fantrax_names_not_a_key(f"secrets.{name}") == [name], name
    assert _fantrax_names_not_a_key("secrets.FANTRAX_API_KEY_FOOTBALL") == []


def test_the_allowlist_follows_the_league_list(monkeypatch):
    monkeypatch.setitem(etl.FANTRAX_LEAGUE_KEYS, "SECOND", "idp_south")
    assert _fantrax_names_not_a_key("secrets.FANTRAX_API_KEY_IDP_SOUTH") == []
    assert _fantrax_names_not_a_key("secrets.FANTRAX_API_KEY_IDP_NORTH") == ["FANTRAX_API_KEY_IDP_NORTH"]
