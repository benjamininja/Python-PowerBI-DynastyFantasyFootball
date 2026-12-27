"""The public texts still match the repository (#1031).

README.md and CONTRIBUTING.md state facts about the repository that a machine
can compare with the file that holds the truth: the folder map, the settings
table, each relative link (file and heading), the plain repo paths in code
spans, the required checks against the jobs of the workflow files and
`run_pipeline.REQUIRED_CHECKS`, the bot commands and the pre-commit hooks they
name. No network: the GitHub ruleset is not read. Prose about plans and state
is not compared.

Each check takes the path of a text and the repo root and returns a list of
problems. The red cases write a changed copy of the real text into a temporary
folder and run the same check on it, so the real files are never edited.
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

import etl_helpers as etl  # noqa: E402
import run_pipeline as rp  # noqa: E402

TEXTS = ["README.md", "CONTRIBUTING.md"]
NOT_TRACKED = {
    "data/.pw_profile",
    "data/raw",
    "data/review",
    "data/outputs",
    "mouserat_trade-bud/_site",
    ".venv",
    "api_key.txt",
}
GIT_REFS = {"origin/main"}
FILE_SUFFIXES = (
    ".py", ".md", ".yml", ".yaml", ".txt", ".lock", ".ps1", ".json", ".toml",
    ".ipynb", ".html", ".js", ".example", ".pbix",
)
NUMBER_WORDS = {
    "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}
FENCE = re.compile(r"^\s*(```|~~~)")
CODE_SPAN = re.compile(r"`([^`]+)`")
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
PLAIN_PATH = re.compile(r"^[\w.\-]+(/[\w.\-]+)*/?$")


def _mask(text: str) -> str:
    out, fenced = [], False
    for line in text.split("\n"):
        if FENCE.match(line):
            fenced = not fenced
            out.append("")
        else:
            out.append("" if fenced else line)
    return "\n".join(out)


def _line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def _flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def _slug(heading: str) -> str:
    heading = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    heading = heading.replace("`", "").strip().lower()
    heading = re.sub(r"[^\w\- ]", "", heading)
    return heading.replace(" ", "-")


def _anchors(text: str) -> set[str]:
    seen: dict[str, int] = {}
    found: set[str] = set()
    for line in _mask(text).split("\n"):
        m = re.match(r"^#{1,6}\s+(.*?)\s*#*\s*$", line)
        if not m:
            continue
        slug = _slug(m.group(1))
        n = seen.get(slug, 0)
        seen[slug] = n + 1
        found.add(slug if n == 0 else f"{slug}-{n}")
    return found


def _section(text: str, heading: str) -> str:
    m = re.search(rf"^##\s+{re.escape(heading)}\s*$", text, re.M)
    assert m, f"no '## {heading}' heading"
    rest = text[m.end():]
    end = re.search(r"^(##\s|---\s*$)", rest, re.M)
    return rest[: end.start()] if end else rest


def _rows(section: str) -> list[list[str]]:
    rows = []
    for line in section.split("\n"):
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
            continue
        rows.append(cells)
    return rows[1:]


def _tracked_names() -> set[str]:
    out = subprocess.run(
        ["git", "ls-files", "-z"], cwd=REPO, capture_output=True, check=True
    ).stdout.decode("utf-8")
    return {p.rsplit("/", 1)[-1] for p in out.split("\0") if p}


def _check_names(workflow: Path) -> set[str]:
    wf = yaml.safe_load(workflow.read_text(encoding="utf-8"))
    return {job.get("name", jid) for jid, job in wf["jobs"].items()}


def _job_runs(root: Path, job_id: str) -> str | None:
    found = None
    for workflow in sorted((root / ".github" / "workflows").glob("*.yml")):
        wf = yaml.safe_load(workflow.read_text(encoding="utf-8"))
        job = wf.get("jobs", {}).get(job_id)
        if job is None:
            continue
        steps = job.get("steps", [])
        runs = "\n".join(s.get("run", "") for s in steps if isinstance(s, dict))
        found = (found or "") + runs
    return found


def check_folders(path: Path, root: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    problems = []
    for cells in _rows(_section(text, "What is in the repo")):
        span = CODE_SPAN.fullmatch(cells[0])
        if not span or not span.group(1).endswith("/"):
            continue
        if not (root / span.group(1)).is_dir():
            problems.append(f"{path.name}: folder {span.group(1)} is not in the repository")
    return problems


def check_links(path: Path, root: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    masked = CODE_SPAN.sub("", _mask(text))
    problems = []
    for m in LINK.finditer(masked):
        target = m.group(1)
        line = _line_of(masked, m.start())
        if re.match(r"^(https?:|mailto:)", target) or "<" in target:
            continue
        file_part, _, anchor = target.partition("#")
        if file_part:
            dest = root / file_part
            if not dest.exists():
                problems.append(f"{path.name}:{line}: link {target} opens no file")
                continue
            body_path = dest
        else:
            body_path = path
        if anchor and body_path.is_file() and body_path.suffix == ".md":
            if anchor not in _anchors(body_path.read_text(encoding="utf-8")):
                problems.append(
                    f"{path.name}:{line}: link {target} names no heading in {body_path.name}"
                )
    return problems


def check_paths(path: Path, root: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    masked = _mask(text)
    names = _tracked_names()
    problems = []
    for m in CODE_SPAN.finditer(masked):
        span = m.group(1)
        if not PLAIN_PATH.match(span):
            continue
        if "/" not in span and (span in FILE_SUFFIXES or not span.endswith(FILE_SUFFIXES)):
            continue
        if span.rstrip("/") in NOT_TRACKED or span in GIT_REFS:
            continue
        line = _line_of(masked, m.start())
        if "/" in span:
            if not (root / span).exists():
                problems.append(f"{path.name}:{line}: path {span} is not in the repository")
        elif not (root / span).exists() and span not in names:
            problems.append(f"{path.name}:{line}: file {span} is not in the repository")
    return problems


def check_settings(path: Path, root: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    cfg = etl.CFG
    table = {c[0]: c[1] for c in _rows(_section(text, "League overview"))}
    problems = []

    def money(cell: str) -> int:
        return int(re.search(r"\$([\d,]+)", cell).group(1).replace(",", ""))

    teams = re.match(r"(\d+) \((\d+) per conference\)", table["Teams"])
    if int(teams.group(1)) != cfg.num_teams:
        problems.append(f"{path.name}: Teams {teams.group(1)}, LeagueConfig.num_teams {cfg.num_teams}")
    if int(teams.group(2)) * cfg.num_conferences != cfg.num_teams:
        problems.append(
            f"{path.name}: {teams.group(2)} per conference, LeagueConfig has "
            f"{cfg.num_teams} teams in {cfg.num_conferences} conferences"
        )
    if money(table["Salary cap"]) != cfg.total_cap:
        problems.append(f"{path.name}: Salary cap {table['Salary cap']}, LeagueConfig.total_cap {cfg.total_cap}")
    if money(table["FA minimum"]) != cfg.fa_minimum_salary:
        problems.append(
            f"{path.name}: FA minimum {table['FA minimum']}, "
            f"LeagueConfig.fa_minimum_salary {cfg.fa_minimum_salary}"
        )
    if int(table["Draft year (active)"]) != cfg.draft_year:
        problems.append(
            f"{path.name}: Draft year {table['Draft year (active)']}, "
            f"LeagueConfig.draft_year {cfg.draft_year}"
        )
    return problems


def check_bot_commands(path: Path, root: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    real: set[str] = set()
    for src in (root / "discord_bot").glob("*.py"):
        real |= set(
            re.findall(r"hybrid_command\(\s*name=\"([^\"]+)\"", src.read_text(encoding="utf-8"))
        )
    problems = []
    for cells in _rows(_section(text, "What is in the repo")):
        if CODE_SPAN.fullmatch(cells[0]) and cells[0] == "`discord_bot/`":
            for cmd in CODE_SPAN.findall(cells[1]):
                if cmd not in real:
                    problems.append(f"{path.name}: bot command {cmd} is not defined in discord_bot/")
    return problems


def check_required_checks(path: Path, root: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    flat = _flat(text)
    problems = []
    rows = _rows(_section(text, "Required checks"))
    named: set[str] = set()
    for cells in rows:
        check = CODE_SPAN.fullmatch(cells[0])
        wf_span = CODE_SPAN.fullmatch(cells[1])
        if not check or not wf_span:
            problems.append(f"{path.name}: a Required checks row is not `check` | `workflow`: {cells[:2]}")
            continue
        name, wf_rel = check.group(1), wf_span.group(1)
        named.add(name)
        wf_path = root / wf_rel
        if not wf_path.is_file():
            problems.append(f"{path.name}: check {name}: workflow {wf_rel} does not exist")
        elif name not in _check_names(wf_path):
            problems.append(f"{path.name}: check {name} is no job of {wf_rel}")
    if named != set(rp.REQUIRED_CHECKS):
        problems.append(
            f"{path.name}: checks named {sorted(named)}, "
            f"run_pipeline.REQUIRED_CHECKS {sorted(rp.REQUIRED_CHECKS)}"
        )
    for polled in re.findall(r"polls the PR for (.+?) for up to", flat):
        listed = set(CODE_SPAN.findall(polled))
        if listed != named:
            problems.append(f"{path.name}: the polled checks {sorted(listed)} differ from the table {sorted(named)}")
    for job, wf_rel in re.findall(r"`([\w-]+)` job in `(\.github/workflows/[\w.\-]+)`", flat):
        wf_path = root / wf_rel
        if wf_path.is_file() and job not in _check_names(wf_path):
            problems.append(f"{path.name}: job {job} is not in {wf_rel}")
    for job, cmd in re.findall(r"[Tt]he `([\w-]+)` job runs `([^`]+)`", flat):
        runs = _job_runs(root, job)
        if runs is None:
            problems.append(f"{path.name}: no workflow defines the {job} job")
        elif cmd not in runs:
            problems.append(f"{path.name}: the {job} job does not run {cmd}")
    return problems


def check_check_counts(path: Path, root: Path) -> list[str]:
    table = (root / "CONTRIBUTING.md").read_text(encoding="utf-8")
    rows = len(_rows(_section(table, "Required checks")))
    problems = []
    for word in re.findall(
        r"\b(two|three|four|five|six|seven|eight|nine|ten)\b(?= (?:required )?checks?\b| pass\b)",
        _flat(path.read_text(encoding="utf-8")),
        re.I,
    ):
        if NUMBER_WORDS[word.lower()] != rows:
            problems.append(f"{path.name}: says {word} checks, the Required checks table has {rows}")
    return problems


def check_hooks(path: Path, root: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    m = re.search(r"The hooks:(.*?)\n\n", text, re.S)
    assert m, f"{path.name}: no 'The hooks:' sentence"
    cfg = yaml.safe_load((root / ".pre-commit-config.yaml").read_text(encoding="utf-8"))
    real = {h["id"] for repo in cfg["repos"] for h in repo["hooks"]}
    problems = []
    for span in CODE_SPAN.findall(m.group(1)):
        if re.fullmatch(r"[a-z][a-z\-]*", span) and span not in real:
            problems.append(f"{path.name}: hook {span} is not in .pre-commit-config.yaml")
    return problems


@pytest.mark.parametrize("name", TEXTS)
def test_links_open_a_file_and_a_heading(name):
    assert check_links(REPO / name, REPO) == []


@pytest.mark.parametrize("name", TEXTS)
def test_repo_paths_in_code_spans_exist(name):
    assert check_paths(REPO / name, REPO) == []


def test_readme_folder_map_names_real_folders():
    assert check_folders(REPO / "README.md", REPO) == []


def test_readme_settings_match_league_config():
    assert check_settings(REPO / "README.md", REPO) == []


def test_readme_bot_commands_are_defined():
    assert check_bot_commands(REPO / "README.md", REPO) == []


def test_required_checks_match_the_workflows():
    assert check_required_checks(REPO / "CONTRIBUTING.md", REPO) == []


@pytest.mark.parametrize("name", TEXTS)
def test_a_stated_count_of_checks_matches_the_table(name):
    assert check_check_counts(REPO / name, REPO) == []


def test_contributing_hooks_are_configured():
    assert check_hooks(REPO / "CONTRIBUTING.md", REPO) == []


def _append(line: str):
    return lambda text: text.rstrip("\n") + f"\n\n{line}\n"


def _add_row(heading: str, row: str):
    def change(text: str) -> str:
        section = _section(text, heading)
        start = text.index(section)
        lines = section.split("\n")
        last = max(i for i, ln in enumerate(lines) if ln.strip().startswith("|"))
        lines.insert(last + 1, row)
        return text[:start] + "\n".join(lines) + text[start + len(section):]
    return change


def _setting(label: str, value):
    def change(text: str) -> str:
        new, n = re.subn(rf"(\|\s*{re.escape(label)}\s*\|\s*)[^|]*?(\s*(?:\(|per|\|))", rf"\g<1>{value}\g<2>", text, count=1)
        assert n, f"no '{label}' row in the settings table"
        return new
    return change


def _hook_added(text: str) -> str:
    assert "The hooks:" in text
    return text.replace("The hooks:", "The hooks: `no-such-hook`,", 1)


def _stale_count(text: str) -> str:
    rows = len(_rows(_section((REPO / "CONTRIBUTING.md").read_text(encoding="utf-8"), "Required checks")))
    word = {v: k for k, v in NUMBER_WORDS.items()}[rows + 1]
    return _append(f"{word.capitalize()} checks must pass before anything merges.")(text)


CHECKS_ROW = "| `no-such-check` | `.github/workflows/tests.yml` | x |"
FILE_ROW = "| `tests` | `.github/workflows/no-such.yml` | x |"

RED = [
    ("a folder", check_folders, "README.md", _add_row("What is in the repo", "| `no_such_folder/` | x | x |"), "no_such_folder/"),
    ("a file link", check_links, "README.md", _append("[x](no_such_file.md)"), "no_such_file.md"),
    ("a heading link", check_links, "README.md", _append("[x](CONTRIBUTING.md#no-such-heading)"), "no-such-heading"),
    ("a file link in CONTRIBUTING", check_links, "CONTRIBUTING.md", _append("[x](no_such_file.md)"), "no_such_file.md"),
    ("a path in a code span", check_paths, "CONTRIBUTING.md", _append("See `scripts/no_such_script.py`."), "no_such_script.py"),
    ("a bare file name", check_paths, "README.md", _append("See `no_such_helper.py`."), "no_such_helper.py"),
    ("the team count", check_settings, "README.md", _setting("Teams", etl.CFG.num_teams + 1), "Teams"),
    ("the salary cap", check_settings, "README.md", _setting("Salary cap", f"${etl.CFG.total_cap + 1:,}"), "Salary cap"),
    ("the draft year", check_settings, "README.md", _setting("Draft year (active)",etl.CFG.draft_year + 1), "Draft year"),
    ("a bot command", check_bot_commands, "README.md", _add_row("What is in the repo", "| `discord_bot/` | Bot: `no_such_command` | x |"), "no_such_command"),
    ("a check name", check_required_checks, "CONTRIBUTING.md", _add_row("Required checks", CHECKS_ROW), "no-such-check"),
    ("a check's workflow", check_required_checks, "CONTRIBUTING.md", _add_row("Required checks", FILE_ROW), "no-such.yml"),
    ("the count of checks", check_check_counts, "CONTRIBUTING.md", _stale_count, "checks"),
    ("a stale count in README", check_check_counts, "README.md", _stale_count, "checks"),
    ("the polled checks", check_required_checks, "CONTRIBUTING.md", _append("It polls the PR for `no-such-check` for up to 5 minutes."), "polled"),
    ("a job named in prose", check_required_checks, "CONTRIBUTING.md", _append("The `no-such-job` job in `.github/workflows/migrate.yml` runs."), "no-such-job"),
    ("the test command", check_required_checks, "CONTRIBUTING.md", _append("The `tests` job runs `python -m no_such_module`."), "no_such_module"),
    ("a hook name", check_hooks, "CONTRIBUTING.md", _hook_added, "no-such-hook"),
]


@pytest.mark.parametrize("label,check,name,change,expect", RED, ids=[r[0] for r in RED])
def test_a_changed_copy_goes_red(tmp_path, label, check, name, change, expect):
    assert check(REPO / name, REPO) == []
    copy = tmp_path / name
    copy.write_text(change((REPO / name).read_text(encoding="utf-8")), encoding="utf-8")
    problems = check(copy, REPO)
    assert problems, f"{label}: the check did not notice the change"
    assert any(expect in p for p in problems), problems
