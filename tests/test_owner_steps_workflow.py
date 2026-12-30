"""The Owner steps workflow (#1005, #1006): started by hand only, from main, by the
owner only, in the etl environment, its own concurrency group apart from the
Daily Run's, every action pinned to the SHA etl-daily.yml uses, no input or
expression inside a run line, one guarded step set per option, the data-PR App
token minted only for the publish, and the token of the hand-load repository
minted for the two hand-load options alone and for that one repository. The
owner of every future pick (#394) is no option: its step is in the Daily Run,
in a Chain of its own."""
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "notebooks"))

import etl_checks  # noqa: E402
import run_pipeline as rp  # noqa: E402

WORKFLOW = REPO / ".github" / "workflows" / "owner-steps.yml"
DAILY = WORKFLOW.parent / "etl-daily.yml"
SHA = re.compile(r"^[^@\s]+@[0-9a-f]{40}$")

COUNT = "count-removed-sources"
DELETE = "delete-removed-sources"
PUBLISH = "publish-contract-table"
COUNT_LOAD = "count-hand-load"
STORE_LOAD = "store-hand-load"
OPTIONS = [COUNT, DELETE, PUBLISH, COUNT_LOAD, STORE_LOAD]
TOKEN_IF = f"inputs.step == '{PUBLISH}'"
EITHER_LOAD = f"inputs.step == '{COUNT_LOAD}' || inputs.step == '{STORE_LOAD}'"
SAVE_IF = f"({EITHER_LOAD}) && !cancelled() && steps.hand-load-fetch.outcome == 'success'"
HAND_REPO = "${{ github.repository_owner }}/DeadMoney_FantasyFootball_Private"
LOAD_TOKEN = "${{ steps.hand-load-token.outputs.token }}"


def _load() -> dict:
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))


def _on(wf: dict) -> dict:
    return wf.get("on", wf.get(True))


def _job(wf: dict) -> dict:
    assert set(wf["jobs"]) == {"owner-step"}
    return wf["jobs"]["owner-step"]


def _steps() -> list[dict]:
    return _job(_load())["steps"]


def _guarded(option: str) -> list[dict]:
    return [s for s in _steps() if s.get("if") == f"inputs.step == '{option}'"]


def _guard_of(step: dict) -> list[str]:
    return re.findall(r"inputs\.step == '([a-z-]+)'", step.get("if", ""))


def _unguarded() -> list[dict]:
    return [s for s in _steps() if "if" not in s]


def _run_of(step: dict) -> str:
    return step.get("run", "")


def _daily_uses() -> dict[str, str]:
    daily = yaml.safe_load(DAILY.read_text(encoding="utf-8"))
    uses = [s["uses"] for j in daily["jobs"].values() for s in j["steps"] if "uses" in s]
    return {u.split("@")[0]: u for u in uses}


def test_it_starts_by_hand_and_nothing_else():
    on = _on(_load())
    assert set(on) == {"workflow_dispatch"}
    assert "pull_request_target" not in WORKFLOW.read_text(encoding="utf-8")


def test_the_one_input_is_a_choice_of_the_five_steps_in_order():
    inputs = _on(_load())["workflow_dispatch"]["inputs"]
    assert set(inputs) == {"step"}
    step = inputs["step"]
    assert step["type"] == "choice" and step["required"] is True
    assert step["options"] == OPTIONS
    assert step["default"] == COUNT


def test_it_runs_on_main_and_for_the_owner_only():
    cond = _job(_load())["if"]
    assert cond == "github.ref == 'refs/heads/main' && github.triggering_actor == github.repository_owner"


def test_environment_concurrency_and_permissions():
    wf = _load()
    job = _job(wf)
    assert job["environment"] == "etl"
    assert job["concurrency"] == {"group": "owner-steps", "cancel-in-progress": False}
    assert wf["permissions"] == {"contents": "read", "actions": "read"}
    assert "permissions" not in job


def _daily_groups() -> set[str]:
    daily = yaml.safe_load(DAILY.read_text(encoding="utf-8"))
    groups = {daily.get("concurrency", {}).get("group")}
    groups |= {j.get("concurrency", {}).get("group") for j in daily["jobs"].values()}
    return groups - {None}


def test_it_has_its_own_group_apart_from_the_daily_run():
    group = _job(_load())["concurrency"]["group"]
    assert _daily_groups(), "etl-daily.yml names no concurrency group"
    assert group not in _daily_groups()


def test_every_action_is_pinned_to_the_sha_the_daily_run_uses():
    uses = [s["uses"] for s in _steps() if "uses" in s]
    assert {u.split("@")[0] for u in uses} == {
        "actions/checkout", "actions/setup-python", "actions/create-github-app-token"}
    daily = _daily_uses()
    for u in uses:
        assert SHA.match(u), u
        assert u == daily[u.split("@")[0]], u


def test_checkout_keeps_the_history_and_no_credentials():
    checkout = next(s for s in _steps() if s.get("uses", "").startswith("actions/checkout@"))
    assert checkout["with"]["fetch-depth"] == 0
    assert checkout["with"]["persist-credentials"] is False
    assert "if" not in checkout


def test_no_input_or_expression_is_inside_a_run_line():
    for step in _steps():
        assert "${{" not in _run_of(step), _run_of(step)
        assert "inputs." not in _run_of(step), _run_of(step)


def test_a_daily_run_in_progress_stops_the_run_before_any_step_of_an_option():
    steps = _steps()
    names = [s.get("name") for s in steps]
    guard = next(s for s in steps if s.get("name") == "Stop when a Daily Run is not finished")
    assert "if" not in guard
    assert steps.index(guard) == 1 and steps[0]["uses"].startswith("actions/checkout@")
    assert "gh run list --workflow etl-daily.yml" in guard["run"]
    assert "exit 1" in guard["run"]
    assert guard["env"]["GH_TOKEN"] == "${{ github.token }}"
    first_option = min(i for i, s in enumerate(steps) if s.get("if"))
    assert steps.index(guard) < first_option, names


def test_each_option_has_a_guarded_step_and_every_other_step_is_shared_setup():
    for option in OPTIONS:
        assert _guarded(option), option
    guarded = [s for s in _steps() if "if" in s]
    one = r"inputs\.step == '(%s)'" % "|".join(OPTIONS)
    for step in guarded:
        assert re.fullmatch(one, step["if"]) or step["if"] in (EITHER_LOAD, SAVE_IF), step["if"]
    shared = {s.get("name") or s.get("run") or s["uses"].split("@")[0] for s in _unguarded()}
    assert shared == {
        "actions/checkout", "Stop when a Daily Run is not finished",
        "actions/setup-python", "pip install -r requirements.lock"}


def test_the_count_and_the_delete_run_the_one_script_and_only_the_delete_applies():
    count = _guarded(COUNT)
    delete = _guarded(DELETE)
    assert [_run_of(s) for s in count] == ["python scripts/delete_rejected_sources.py"]
    assert [_run_of(s) for s in delete] == ["python scripts/delete_rejected_sources.py --apply"]
    assert WORKFLOW.read_text(encoding="utf-8").count("--apply") == 1
    for step in _steps():
        if "--apply" in _run_of(step):
            assert step.get("if") == f"inputs.step == '{DELETE}'", step


def test_the_publish_runs_the_seed_notebook_then_publishes_dim_contract_alone():
    runs = [_run_of(s) for s in _guarded(PUBLISH) if "run" in s]
    seed = next(r for r in runs if "nbconvert" in r)
    publish = next(r for r in runs if "run_pipeline.py" in r)
    assert runs.index(seed) < runs.index(publish)
    assert "--execute" in seed
    assert "--output-dir" in seed and "${RUNNER_TEMP}" in seed
    assert "--inplace" not in seed
    assert "notebooks/01b_dim_contract_seed.ipynb" in seed
    assert "exit 1" in seed
    assert publish == "python scripts/run_pipeline.py --publish-manual dim_contract"


def test_a_failed_seed_prints_the_error_class_and_not_the_output():
    seed = next(_run_of(s) for s in _guarded(PUBLISH) if "nbconvert" in _run_of(s))
    assert '> "${log}" 2>&1' in seed
    assert "grep -oE" in seed
    assert "cat " not in seed and "tail -n" in seed
    assert not any("upload-artifact" in s.get("uses", "") for s in _steps())


def test_storage_is_postgres_for_both_publish_commands():
    for step in _guarded(PUBLISH):
        if "nbconvert" in _run_of(step) or "run_pipeline.py" in _run_of(step):
            assert step["env"]["ETL_STORAGE"] == "postgres"


def test_the_publish_has_the_daily_runs_token_identity_and_push_url():
    daily = yaml.safe_load(DAILY.read_text(encoding="utf-8"))["jobs"]["daily"]["steps"]
    daily_mint = next(s for s in daily if s.get("id") == "app-token")
    daily_ident = next(s for s in daily if s.get("name") == "Set the git identity and the push URL")
    mint = next(s for s in _steps() if s.get("id") == "app-token")
    ident = next(s for s in _steps() if s.get("name") == "Set the git identity and the push URL")
    assert mint["uses"] == daily_mint["uses"]
    assert mint["with"] == daily_mint["with"]
    assert ident["run"] == daily_ident["run"]
    assert ident["env"] == daily_ident["env"]
    publish = next(s for s in _guarded(PUBLISH) if "run_pipeline.py" in _run_of(s))
    assert publish["env"]["GH_TOKEN"] == "${{ steps.app-token.outputs.token }}"


def test_the_token_is_minted_only_for_the_publish():
    text = WORKFLOW.read_text(encoding="utf-8")
    for step in _steps():
        blob = yaml.safe_dump(step)
        if "hand-load-token" in blob:
            continue
        if "app-token" in blob or "ETL_APP" in blob or "x-access-token" in blob:
            assert _guard_of(step) == [PUBLISH], step
            assert step["if"] == TOKEN_IF, step
    mint = next(s for s in _steps() if s.get("id") == "app-token")
    ident = next(s for s in _steps() if s.get("name") == "Set the git identity and the push URL")
    assert mint["if"] == TOKEN_IF and ident["if"] == TOKEN_IF
    assert text.count("create-github-app-token@") == 2
    assert not [s for s in _guarded(COUNT) + _guarded(DELETE) if "GH_TOKEN" in s.get("env", {})]


def test_the_database_login_goes_only_to_the_steps_that_open_the_database():
    opens = {"delete_rejected_sources.py", "nbconvert", "run_pipeline.py", "hand_load.py"}
    for step in _steps():
        has_login = "SUPABASE_DB_URL" in step.get("env", {})
        if has_login:
            assert step["env"]["SUPABASE_DB_URL"] == "${{ secrets.SUPABASE_DB_URL }}"
            assert step.get("if"), step
            assert any(word in _run_of(step) for word in opens), step
        elif any(word in _run_of(step) for word in opens):
            raise AssertionError(f"a database step without the login: {step}")


def test_it_names_no_secret_but_the_database_url_the_app_key_and_the_fantrax_key():
    text = WORKFLOW.read_text(encoding="utf-8")
    assert set(re.findall(r"secrets\.(\w+)", text)) == {
        "SUPABASE_DB_URL", "ETL_APP_PRIVATE_KEY", "FANTRAX_API_KEY_FOOTBALL"}
    assert set(re.findall(r"vars\.(\w+)", text)) == {"ETL_APP_CLIENT_ID"}


def test_it_has_no_schedule_no_browser_and_the_fantrax_key_only_in_the_two_hand_load_steps():
    text = WORKFLOW.read_text(encoding="utf-8")
    assert "schedule" not in _on(_load())
    assert "playwright" not in text.lower()
    holders = [s for s in _steps() if "FANTRAX" in yaml.safe_dump(s)]
    assert sorted(s["if"] for s in holders) == sorted(
        [f"inputs.step == '{COUNT_LOAD}'", f"inputs.step == '{STORE_LOAD}'"])
    for step in holders:
        assert step["env"]["FANTRAX_API_KEY_FOOTBALL"] == "${{ secrets.FANTRAX_API_KEY_FOOTBALL }}"
        assert "hand_load.py" in _run_of(step)
    assert "04u" not in "".join(_run_of(s) for s in _steps())
    for word in ("EMAIL", "PASSWORD", "TOTP"):
        assert word not in text


def test_the_pick_owners_are_no_option_and_the_step_is_in_the_daily_run():
    assert "publish-pick-owners" not in WORKFLOW.read_text(encoding="utf-8")
    assert "fact_draft_pick_future" not in WORKFLOW.read_text(encoding="utf-8")
    names = {s["name"]: s for s in rp.build_steps(None)}
    assert names["04u_future_picks"]["chain"] == "future_picks"


def test_the_head_comment_says_what_it_is_for_and_when_an_option_goes():
    head = WORKFLOW.read_text(encoding="utf-8").split("\nname:", 1)[0]
    assert "#1005" in head and "#1006" in head
    assert COUNT_LOAD in head and STORE_LOAD in head
    assert "workflow_dispatch only" in head
    assert "the owner" in head
    assert "#953" in head and "#954" in head and "#559" in head and "#394" in head


def test_dim_contract_may_go_by_publish_manual_and_its_snapshot_is_tracked():
    tracked = rp.tracked_at_head(["dim_contract"], REPO)
    assert tracked == {"data/dim_contract.parquet"}
    assert rp.manual_refusals(["dim_contract"], etl_checks.load_registry(), tracked) == []


def test_a_table_in_a_chain_can_not_be_published_by_hand():
    tracked = rp.tracked_at_head(["fact_draft_pick_future"], REPO)
    assert tracked == {"data/fact_draft_pick_future.parquet"}
    assert rp.manual_refusals(["fact_draft_pick_future"], etl_checks.load_registry(), tracked) != []


def test_the_publish_names_the_one_table_the_allowlist_passes():
    publish = next(_run_of(s) for s in _guarded(PUBLISH) if "run_pipeline.py" in _run_of(s))
    names = publish.split("--publish-manual", 1)[1].split()
    assert names == ["dim_contract"]


def _step_named(prefix: str) -> dict:
    return next(s for s in _steps() if s.get("name", "").startswith(prefix))


def test_the_hand_load_steps_come_in_order_after_the_publish():
    names = [s.get("name") for s in _steps()]
    order = ["Publish dim_contract", "Mint the token for the hand-load repository",
             "Bring the two files from the hand-load repository", "Count the hand load",
             "Store the hand load", "Put the list of team names back"]
    at = [next(i for i, n in enumerate(names) if n and n.startswith(prefix)) for prefix in order]
    assert at == sorted(at) and len(set(at)) == len(at)


def test_the_hand_load_token_is_for_the_one_private_repository_with_contents_write_alone():
    mint = next(s for s in _steps() if s.get("id") == "hand-load-token")
    assert mint["if"] == EITHER_LOAD
    assert mint["uses"] == _daily_uses()["actions/create-github-app-token"]
    assert mint["with"] == {"client-id": "${{ vars.ETL_APP_CLIENT_ID }}",
                            "private-key": "${{ secrets.ETL_APP_PRIVATE_KEY }}",
                            "repositories": "DeadMoney_FantasyFootball_Private", "permission-contents": "write"}
    publish_mint = next(s for s in _steps() if s.get("id") == "app-token")
    assert publish_mint["with"]["repositories"] == "${{ github.event.repository.name }}"


def test_the_fetch_and_the_save_hold_the_hand_load_token_and_nothing_else_does():
    fetch = next(s for s in _steps() if s.get("id") == "hand-load-fetch")
    save = _step_named("Put the list of team names back")
    assert fetch["if"] == EITHER_LOAD and save["if"] == SAVE_IF
    for step in (fetch, save):
        assert step["env"] == {"GH_TOKEN": LOAD_TOKEN, "HAND_LOAD_REPO": HAND_REPO}
    assert _run_of(fetch) == 'python scripts/hand_load_files.py fetch --to "${RUNNER_TEMP}/hand-load"'
    assert _run_of(save) == "python scripts/hand_load_files.py save"
    for step in _steps():
        if step not in (fetch, save):
            assert "hand-load-token" not in yaml.safe_dump(step).replace("id: hand-load-token", ""), step
            assert "GH_TOKEN" not in step.get("env", {}) or step.get("name") in (
                "Stop when a Daily Run is not finished", "Set the git identity and the push URL",
                "Publish dim_contract"), step


def test_the_save_runs_after_a_failed_load_and_not_after_a_failed_fetch():
    save = _step_named("Put the list of team names back")
    assert "!cancelled()" in save["if"]
    assert "steps.hand-load-fetch.outcome == 'success'" in save["if"]
    assert not save["if"].startswith("!")


def test_the_two_hand_load_options_differ_by_write_alone():
    count = _step_named("Count the hand load")
    store = _step_named("Store the hand load")
    assert count["if"] == f"inputs.step == '{COUNT_LOAD}'" and store["if"] == f"inputs.step == '{STORE_LOAD}'"
    assert count["env"] == store["env"] == {
        "ETL_STORAGE": "postgres", "SUPABASE_DB_URL": "${{ secrets.SUPABASE_DB_URL }}",
        "FANTRAX_API_KEY_FOOTBALL": "${{ secrets.FANTRAX_API_KEY_FOOTBALL }}"}
    assert "--write" not in _run_of(count)
    assert 'hand_load.py --from "${RUNNER_TEMP}/hand-load" --write 2>' in _run_of(store)
    assert _run_of(count).replace("nothing was stored in the ledger", "X") == _run_of(store).replace(
        " --write", "").replace("the ledger is as it was", "X")
    assert sum(_run_of(s).count("--write") for s in _steps()) == 1


def test_a_failed_hand_load_prints_its_error_lines_and_the_error_class_and_nothing_else():
    for step in (_step_named("Count the hand load"), _step_named("Store the hand load")):
        run = _run_of(step)
        assert '2> "${log}"' in run and 'log="${RUNNER_TEMP}/hand-load.err"' in run
        assert "grep -E '^\\[error\\]'" in run
        assert "grep -oE" in run and "tail -n 1" in run
        assert "cat " not in run and "tee" not in run and "2>&1" not in run
        assert "exit 1" in run


def test_nothing_writes_a_job_summary_or_an_artifact_or_prints_a_workflow_command():
    for path in (WORKFLOW, REPO / "scripts" / "hand_load_files.py", REPO / "scripts" / "hand_load.py"):
        text = path.read_text(encoding="utf-8")
        assert "GITHUB_STEP_SUMMARY" not in text, path
        assert "GITHUB_OUTPUT" not in text, path
        assert 'print("::' not in text and "echo \"::" not in text and "echo '::" not in text, path
    assert not any("upload-artifact" in s.get("uses", "") for s in _steps())
