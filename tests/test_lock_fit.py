from pathlib import Path

import pytest
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name
from packaging.version import Version

ROOT = Path(__file__).resolve().parent.parent

LOCKS = [
    ("requirements.lock", ["requirements.txt"]),
    ("discord_bot/requirements.lock", ["discord_bot/requirements.txt"]),
    (
        "docs/site/requirements.lock",
        ["mouserat_trade-bud/backend/requirements.txt", "docs/site/requirements.txt"],
    ),
]


def parse_loose(text):
    reqs = []
    for raw in text.splitlines():
        line = raw.split(" #")[0].strip()
        if line.startswith("#"):
            line = ""
        if not line or line.startswith("-"):
            continue
        reqs.append(Requirement(line))
    return reqs


def parse_lock(text):
    pins = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(("#", "-")) or "==" not in line:
            continue
        name, _, rest = line.partition("==")
        version = rest.split(";")[0].split()[0].strip()
        pins.setdefault(canonicalize_name(name.split("[")[0]), []).append(Version(version))
    return pins


def lock_misfits(loose_texts, lock_text):
    pins = parse_lock(lock_text)
    problems = []
    for text in loose_texts:
        for req in parse_loose(text):
            name = canonicalize_name(req.name)
            if name not in pins:
                problems.append(f"{req.name}: not in the lock")
            elif not any(req.specifier.contains(v, prereleases=True) for v in pins[name]):
                shown = ", ".join(str(v) for v in pins[name])
                problems.append(f"{req.name}: locked {shown}, outside '{req.specifier}'")
    return problems


@pytest.mark.parametrize("lock,lists", LOCKS)
def test_lock_fits_its_lists(lock, lists):
    texts = [(ROOT / p).read_text(encoding="utf-8") for p in lists]
    problems = lock_misfits(texts, (ROOT / lock).read_text(encoding="utf-8"))
    assert not problems, f"{lock} no longer fits {lists}: " + "; ".join(problems)


LOOSE = "Psycopg[binary]>=3  # a comment\nrequests>=2.31\n# whole-line comment\n"
LOCK = "psycopg==3.2.0\n    # via -r x\nrequests==2.32.0\n"


def test_made_up_text_fits():
    assert lock_misfits([LOOSE], LOCK) == []


def test_missing_package_fails():
    problems = lock_misfits([LOOSE + "protego>=0.3\n"], LOCK)
    assert problems == ["protego: not in the lock"]


def test_version_outside_bound_fails():
    problems = lock_misfits([LOOSE.replace("requests>=2.31", "requests>=2.40")], LOCK)
    assert len(problems) == 1 and problems[0].startswith("requests: locked 2.32.0")
