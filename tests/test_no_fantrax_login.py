"""No scheduled run, PC task or poll trigger signs in to Fantrax (the owner's
ruling of 2026-11-28, #760, #429 round 8).

The Actions run (scripts/run_daily.sh) and the PC task (run_weekly.ps1) both
start scripts/run_pipeline.py, which runs each step as a subprocess. So a
sign-in is reachable only through a step whose command names a signed-in
script. These tests run the real step table through run_steps with the
subprocess call replaced, under every phase, profile and step filter, and
check that no such command is started, that the public fxea steps still run
and that the run is not red because the retired steps are gone.
"""
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "notebooks"))

import etl_checks as ec  # noqa: E402
import etl_helpers as etl  # noqa: E402
import run_pipeline as rp  # noqa: E402

PHASES = ("INSEASON", "PRESEASON", "OFFSEASON")
PROFILES = (None, "dynasty")
SIGNED_IN = {"04s_scoring", "04a_scrape", "04t_txn_history", "04a_backfill_gp",
             "04v_minor_contracts"}
NEEDS_SIGNED_IN = {"04z_crosswalk", "02d_ledger", "02f_dead_money"}
PUBLIC_FXEA = {"04p_league_info", "04r_roster_state"}
PUBLIC_ROSTER = {"02e_derive", "02h_team_cap", "02k_contract_moves"}


def _run(monkeypatch, steps, phase, only=None, groups=None):
    started = []

    def fake(cmd, **kwargs):
        started.append([str(c) for c in cmd])
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(rp.subprocess, "run", fake)
    results = rp.run_steps(steps, phase, only, dry_run=False, groups=groups)
    return results, started


def _names_a_login_script(cmd):
    return any(Path(c).name in rp.LOGIN_SCRIPTS for c in cmd)


def test_the_retired_steps_are_the_signed_in_steps_and_what_needs_them():
    for profile in PROFILES:
        assert rp.retired_steps(rp.build_steps(profile)) == SIGNED_IN | NEEDS_SIGNED_IN


def test_every_step_that_names_a_signed_in_script_is_retired():
    for profile in PROFILES:
        for s in rp.build_steps(profile):
            if rp.signs_in(s):
                assert s["retired"], s["name"]


@pytest.mark.parametrize("profile", PROFILES)
@pytest.mark.parametrize("phase", PHASES)
def test_a_scheduled_run_starts_no_signed_in_script(monkeypatch, phase, profile):
    _, started = _run(monkeypatch, rp.build_steps(profile), phase)
    assert started
    assert [c for c in started if _names_a_login_script(c)] == []


@pytest.mark.parametrize("phase", PHASES)
def test_naming_a_retired_step_or_its_group_does_not_run_it(monkeypatch, phase):
    steps = rp.build_steps("dynasty")
    every = {s["name"] for s in steps}
    for only, groups in ((every, None), (SIGNED_IN | NEEDS_SIGNED_IN, None),
                         (None, {"regular_season"})):
        results, started = _run(monkeypatch, steps, phase, only, groups)
        assert [c for c in started if _names_a_login_script(c)] == []
        assert not {r["name"] for r in results} & (SIGNED_IN | NEEDS_SIGNED_IN)


def test_a_new_step_that_names_a_signed_in_script_is_retired_with_its_dependents():
    steps = [
        {"name": "a", "cmd": ["py", "notebooks/04t_fantrax_transaction_history.py"], "needs": []},
        {"name": "b", "cmd": ["py", "notebooks/x.py"], "needs": ["a"]},
        {"name": "c", "cmd": ["py", "notebooks/y.py"], "needs": ["b"]},
        {"name": "d", "cmd": ["py", "notebooks/z.py"], "needs": []},
    ]
    assert rp.retired_steps(steps) == {"a", "b", "c"}


@pytest.mark.parametrize("phase", PHASES)
def test_the_public_fxea_steps_still_run(monkeypatch, phase):
    results, _ = _run(monkeypatch, rp.build_steps(None), phase)
    assert {r["name"] for r in results if r["status"] == "ok"} >= PUBLIC_FXEA


@pytest.mark.parametrize("phase", PHASES)
@pytest.mark.parametrize("profile", PROFILES)
def test_the_roster_and_cap_run_after_04r_with_no_sign_in(monkeypatch, phase, profile):
    """#926: 02e builds from the reply 04r saved, 02h from 02e; #961: 02k from
    02e. All three run daily."""
    steps = rp.build_steps(profile)
    by_name = {s["name"]: s for s in steps}
    assert by_name["02e_derive"]["needs"] == ["04r_roster_state"]
    assert by_name["02h_team_cap"]["needs"] == ["02e_derive"]
    assert by_name["02k_contract_moves"]["needs"] == ["02e_derive"]
    for name in PUBLIC_ROSTER:
        assert not by_name[name]["retired"] and not rp.signs_in(by_name[name])
    results, started = _run(monkeypatch, steps, phase)
    ran = [r["name"] for r in results if r["status"] == "ok"]
    assert PUBLIC_ROSTER <= set(ran)
    assert ran.index("04r_roster_state") < ran.index("02e_derive") < ran.index("02h_team_cap")
    assert ran.index("02e_derive") < ran.index("02k_contract_moves")
    assert [c for c in started if _names_a_login_script(c)] == []


@pytest.mark.parametrize("phase", PHASES)
def test_the_dry_run_plans_the_roster_and_cap_after_04r(phase):
    results = rp.run_steps(rp.build_steps(None), phase, None, dry_run=True)
    planned = [r["name"] for r in results if r["status"] == "dry-run"]
    assert planned.index("04r_roster_state") < planned.index("02e_derive") < planned.index("02h_team_cap")
    assert not any(n in planned for n in SIGNED_IN | NEEDS_SIGNED_IN)


@pytest.mark.parametrize("phase", PHASES)
def test_the_run_is_not_red_because_the_retired_steps_are_gone(monkeypatch, phase):
    steps = rp.build_steps(None)
    results, _ = _run(monkeypatch, steps, phase)
    assert all(r["status"] == "ok" for r in results)
    chains = ec.chain_tables(ec.load_registry())
    plan = rp.plan_publish(steps, results, [], chains)
    assert plan["failed"] == {}
    assert "fantrax_core" in plan["passed"]


def test_the_run_log_says_so_in_one_line():
    line = rp.retired_line(rp.build_steps(None), "INSEASON", None, None)
    assert "\n" not in line
    assert line.startswith("Fantrax logged-in pulls retired by the owner's ruling of 2026-11-28 (#760)")
    for name in SIGNED_IN | NEEDS_SIGNED_IN:
        assert name in line
    summary = rp.summarize("INSEASON", "12", [], {}, "no data changes — commit skipped",
                           retired=line)
    assert sum(1 for ln in summary.splitlines() if "(#760)" in ln) == 1


def test_no_line_when_no_retired_step_was_selected():
    assert rp.retired_line(rp.build_steps(None), "INSEASON", None, {"rookie"}) is None


def test_both_runners_start_only_the_orchestrator():
    for path in (REPO / "scripts" / "run_daily.sh", REPO / "run_weekly.ps1"):
        text = path.read_text(encoding="utf-8")
        assert "run_pipeline.py" in text
        assert not any(name in text for name in rp.LOGIN_SCRIPTS), path.name


SIGN_IN_MARKERS = re.compile(
    r"launch_persistent_context|fantrax\.com/login|formcontrolname|WARNING_NOT_LOGGED_IN"
    r"|FANTRAX_(?:EMAIL|PASSWORD|TOTP_SECRET)|\bpyotp\b|pw_profile|two-factor-key"
    r"|FantraxScraper|\b_login\(", re.IGNORECASE)
SIGN_IN_DIRS = ("notebooks", "scripts", ".github/workflows")
SIGN_IN_SUFFIXES = {".py", ".ipynb", ".yml", ".yaml", ".sh", ".ps1", ".md", ".json", ".txt"}


def _files_that_can_sign_in():
    found = []
    for folder in SIGN_IN_DIRS:
        for path in sorted((REPO / folder).rglob("*")):
            if (not path.is_file() or path.suffix not in SIGN_IN_SUFFIXES
                    or "__pycache__" in path.parts):
                continue
            hits = sorted({m.group(0) for m in
                           SIGN_IN_MARKERS.finditer(path.read_text(encoding="utf-8", errors="ignore"))})
            if hits:
                found.append((path.relative_to(REPO).as_posix(), hits))
    return found


def test_no_file_in_notebooks_scripts_or_workflows_can_sign_in_to_fantrax():
    """#857: the sign-in and the browser capture are removed from the code. A
    marker of one (the browser profile call, the login address and form, the
    login secrets' names, the second-factor key, the scraper class) in any file
    of these folders fails here. The words may stay in a test or a document."""
    assert _files_that_can_sign_in() == []


def test_the_sign_in_markers_catch_each_kind_of_sign_in():
    for text in ("p.chromium.launch_persistent_context(d)", "goto('https://www.fantrax.com/login')",
                 "input[formcontrolname='password']", "WARNING_NOT_LOGGED_IN", "os.getenv('FANTRAX_PASSWORD')",
                 "os.getenv('FANTRAX_TOTP_SECRET')", "import pyotp", "data/.pw_profile",
                 "FantraxScraper(CFG)", "self._login(page)"):
        assert SIGN_IN_MARKERS.search(text), text
    assert not SIGN_IN_MARKERS.search("secrets.FANTRAX_API_KEY_FOOTBALL")


def test_the_spike_workflow_and_script_are_gone():
    assert not (REPO / ".github" / "workflows" / "fantrax-runner-spike.yml").exists()
    assert not (REPO / "scripts" / "runner_spike.py").exists()


FANTRAX_NAME = re.compile(r"FANTRAX_\w*", re.IGNORECASE)


def _fantrax_names_not_a_key(text):
    allowed = etl.fantrax_api_key_names()
    return [n for n in FANTRAX_NAME.findall(text) if n not in allowed]


def test_no_scheduled_workflow_reads_a_fantrax_login_secret():
    """The Change Poll of #93 brief 5, or any other scheduled workflow, may not
    read a Fantrax login secret. A scheduled workflow may name FANTRAX_ only as an
    API key name the code's own league list produces (#849); a workflow that
    names any other FANTRAX_ name, in any letter case, starts only by hand."""
    for path in sorted((REPO / ".github" / "workflows").glob("*.yml")):
        text = path.read_text(encoding="utf-8")
        wf = yaml.safe_load(text)
        on = wf.get("on", wf.get(True)) or {}
        if _fantrax_names_not_a_key(text):
            assert set(on) == {"workflow_dispatch"}, path.name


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
