import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import check_migration_order as cmo  # noqa: E402

BASE_FILES = ["20261101000000_a.sql", "20261105000000_b.sql"]


def git(repo, *args):
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        cwd=repo, check=True, capture_output=True,
    )


def make_repo(tmp_path):
    repo = tmp_path / "repo"
    folder = repo / "supabase" / "migrations"
    folder.mkdir(parents=True)
    for name in BASE_FILES:
        (folder / name).write_text("select 1;\n")
    git(repo, "init", "-q", "-b", "main")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "base")
    git(repo, "branch", "base_ref")
    return repo, folder


def run(repo, capsys):
    code = cmo.main(["--base", "base_ref", "--repo", str(repo)])
    return code, capsys.readouterr().out


def test_new_file_after_newest_passes(tmp_path, capsys):
    repo, folder = make_repo(tmp_path)
    (folder / "20261110000000_c.sql").write_text("select 1;\n")
    assert run(repo, capsys)[0] == 0


def test_new_file_before_newest_fails_and_is_named(tmp_path, capsys):
    repo, folder = make_repo(tmp_path)
    (folder / "20261101000000_early.sql").write_text("select 1;\n")
    code, out = run(repo, capsys)
    assert code == 1
    assert "20261101000000_early.sql" in out


def test_new_file_between_two_base_files_fails(tmp_path, capsys):
    repo, folder = make_repo(tmp_path)
    (folder / "20261103000000_mid.sql").write_text("select 1;\n")
    code, out = run(repo, capsys)
    assert code == 1
    assert "20261103000000_mid.sql" in out


def test_no_new_file_passes(tmp_path, capsys):
    repo, _ = make_repo(tmp_path)
    assert run(repo, capsys)[0] == 0


def test_base_file_removed_on_branch_is_not_new(tmp_path, capsys):
    repo, folder = make_repo(tmp_path)
    (folder / BASE_FILES[1]).unlink()
    assert run(repo, capsys)[0] == 0


def sha_of(repo, ref):
    return subprocess.run(
        ["git", "rev-parse", ref], cwd=repo, check=True, capture_output=True, text=True,
    ).stdout.strip()


def commit_on(repo, folder, branch, names, create=False):
    git(repo, "switch", *(["-c"] if create else []), branch)
    for name in names:
        (folder / name).write_text("select 1;\n")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", f"add {names}")
    return sha_of(repo, "HEAD")


def stale(repo, tmp_path, capsys, prs):
    listing = tmp_path / "prs.txt"
    listing.write_text("".join(f"{n} {s}\n" for n, s in prs))
    code = cmo.main(["--base", "main", "--repo", str(repo), "--stale-prs", str(listing)])
    out, err = capsys.readouterr()
    return code, [line.split("\t") for line in out.splitlines()], err


def test_pr_checked_before_a_later_merge_is_stale_when_its_file_is_earlier(tmp_path, capsys):
    repo, folder = make_repo(tmp_path)
    pr = commit_on(repo, folder, "pr", ["20261106000000_mine.sql"], create=True)
    commit_on(repo, folder, "main", ["20261107000000_merged.sql"])
    code, rows, _ = stale(repo, tmp_path, capsys, [("822", pr)])
    assert code == 0
    assert rows == [["822", pr, "20261106000000_mine.sql"]]


def test_pr_file_equal_to_the_merged_one_is_stale(tmp_path, capsys):
    repo, folder = make_repo(tmp_path)
    pr = commit_on(repo, folder, "pr", ["20261107000000_a.sql"], create=True)
    commit_on(repo, folder, "main", ["20261107000000_merged.sql"])
    rows = stale(repo, tmp_path, capsys, [("822", pr)])[1]
    assert [r[2] for r in rows] == ["20261107000000_a.sql"]


def test_pr_file_with_the_same_stamp_and_a_later_name_is_stale(tmp_path, capsys):
    repo, folder = make_repo(tmp_path)
    pr = commit_on(repo, folder, "pr", ["20261107000000_z.sql"], create=True)
    commit_on(repo, folder, "main", ["20261107000000_merged.sql"])
    rows = stale(repo, tmp_path, capsys, [("822", pr)])[1]
    assert [r[2] for r in rows] == ["20261107000000_z.sql"]


def test_new_file_with_the_same_stamp_and_a_later_name_fails(tmp_path, capsys):
    repo, folder = make_repo(tmp_path)
    (folder / "20261105000000_z.sql").write_text("select 1;\n")
    code, out = run(repo, capsys)
    assert code == 1
    assert "20261105000000_z.sql" in out


def test_pr_file_after_the_merged_one_is_left_alone(tmp_path, capsys):
    repo, folder = make_repo(tmp_path)
    pr = commit_on(repo, folder, "pr", ["20261108000000_mine.sql"], create=True)
    commit_on(repo, folder, "main", ["20261107000000_merged.sql"])
    assert stale(repo, tmp_path, capsys, [("822", pr)])[1] == []


def test_pr_without_a_migration_is_left_alone(tmp_path, capsys):
    repo, folder = make_repo(tmp_path)
    git(repo, "switch", "-c", "pr")
    (repo / "README.md").write_text("x\n")
    git(repo, "add", ".")
    git(repo, "commit", "-q", "-m", "docs")
    pr = sha_of(repo, "HEAD")
    commit_on(repo, folder, "main", ["20261107000000_merged.sql"])
    assert stale(repo, tmp_path, capsys, [("830", pr)])[1] == []


def test_a_file_taken_in_by_merging_main_is_not_the_prs_own(tmp_path, capsys):
    repo, folder = make_repo(tmp_path)
    pr = commit_on(repo, folder, "pr", ["20261108000000_mine.sql"], create=True)
    commit_on(repo, folder, "main", ["20261107000000_merged.sql"])
    git(repo, "switch", "pr")
    git(repo, "merge", "-q", "--no-edit", "main")
    merged_head = sha_of(repo, "HEAD")
    assert (folder / "20261107000000_merged.sql").exists()
    assert stale(repo, tmp_path, capsys, [("822", merged_head)])[1] == []
    assert pr != merged_head


def test_only_the_stale_pr_of_two_is_reported(tmp_path, capsys):
    repo, folder = make_repo(tmp_path)
    early = commit_on(repo, folder, "early", ["20261106000000_early.sql"], create=True)
    git(repo, "switch", "main")
    late = commit_on(repo, folder, "late", ["20261109000000_late.sql"], create=True)
    commit_on(repo, folder, "main", ["20261107000000_merged.sql"])
    rows = stale(repo, tmp_path, capsys, [("1", early), ("2", late)])[1]
    assert rows == [["1", early, "20261106000000_early.sql"]]


def test_a_renamed_migration_counts_as_the_prs_own(tmp_path, capsys):
    repo, folder = make_repo(tmp_path)
    git(repo, "switch", "-c", "pr")
    git(repo, "mv", str(folder / BASE_FILES[0]), str(folder / "20261102000000_renamed.sql"))
    git(repo, "commit", "-q", "-m", "rename")
    pr = sha_of(repo, "HEAD")
    commit_on(repo, folder, "main", ["20261107000000_merged.sql"])
    rows = stale(repo, tmp_path, capsys, [("822", pr)])[1]
    assert [r[2] for r in rows] == ["20261102000000_renamed.sql"]


def test_an_unreadable_head_is_skipped_and_named(tmp_path, capsys):
    repo, folder = make_repo(tmp_path)
    commit_on(repo, folder, "main", ["20261107000000_merged.sql"])
    code, rows, err = stale(repo, tmp_path, capsys, [("9", "0" * 40)])
    assert code == 0
    assert rows == []
    assert "skipped PR 9" in err


def test_the_stale_job_has_status_write_and_no_other_write_right():
    import yaml

    path = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "migrate.yml"
    job = yaml.safe_load(path.read_text(encoding="utf-8"))["jobs"]["stale-prs"]
    assert job["permissions"] == {"contents": "read", "pull-requests": "read", "statuses": "write"}
    assert job["if"] == "github.event_name == 'push' && github.ref == 'refs/heads/main'"
    assert "environment" not in job
    text = "\n".join(s.get("run", "") for s in job["steps"])
    assert "scripts/check_migration_order.py" in text and "--stale-prs" in text
    assert "context=validate" in text and "state=failure" in text
