"""scripts/reproof.py and scripts/look_only_checks.py on fixtures only (#518, #620)."""
import importlib.util
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd
import pytest

REPO = Path(__file__).resolve().parent.parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, REPO / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


rp = load("reproof")
lo = load("look_only_checks")


@pytest.fixture(autouse=True)
def lock_in_tmp(tmp_path, monkeypatch):
    monkeypatch.setattr(rp, "LOCK_PATH", tmp_path / "lock" / "reproof.lock")


class TestSha:
    def test_accepts_40_lowercase_hex(self):
        assert rp.valid_sha("a" * 40)

    def test_refuses_the_rest(self):
        for bad in ("", "a" * 39, "a" * 41, "A" * 40, "g" * 40, "a" * 40 + "\n", "main"):
            assert not rp.valid_sha(bad)

    def test_main_refuses_a_bad_sha_before_doing_anything(self, capsys):
        assert rp.main(["reproof.py", "1", "nothex"]) == 2
        assert "40 lowercase hex" in capsys.readouterr().err


class TestSteps:
    def test_step_order(self):
        steps = rp.build_steps(rp.Ctx("1", "a" * 40, Path("t"), Path("e")))
        assert [n for n, _ in steps] == [
            "pytest", "pii", "data_model", "data_model --check",
            "sources --check", "check-only", "review findings"]

    def test_all_pass_is_green_and_exit_zero(self):
        lines, ran = [], []
        steps = [(n, (lambda n=n: (ran.append(n) or (True, "")))) for n in "abc"]
        assert rp.run_steps(steps, out=lines.append) == 0
        assert ran == ["a", "b", "c"]
        assert lines == ["PASS a", "PASS b", "PASS c", "RESULT: GREEN"]

    def test_a_failed_step_is_nonzero_and_later_steps_still_run(self):
        lines, ran = [], []

        def step(name, ok):
            return name, (lambda: (ran.append(name) or (ok, f"detail {name}")))

        code = rp.run_steps([step("a", True), step("b", False), step("c", True)],
                            out=lines.append)
        assert code == 1
        assert ran == ["a", "b", "c"]
        assert "FAIL b" in lines and lines[-1] == "RESULT: NOT GREEN"

    def test_a_raising_step_fails(self):
        def boom():
            raise ValueError("x")

        lines = []
        assert rp.run_steps([("boom", boom)], out=lines.append) == 1
        assert lines[0] == "FAIL boom"


class TestLookOnly:
    def test_runs_against_a_fixture_snapshot(self, tmp_path):
        registry = {"t": {"name": "t", "grain": "k", "chain": "c", "required_keys": ["k"],
                          "columns": [{"name": "k", "dtype": "float64"}]}}
        pd.DataFrame({"k": [1, 1, None]}).to_parquet(tmp_path / "t.parquet", index=False)
        lines = []
        total = lo.run(tmp_path, registry=registry, out=lambda *a: lines.append(" ".join(map(str, a))))
        assert total == 1
        assert any("grain_null_key" in ln and "findings=1" in ln for ln in lines)
        assert lines[-1] == "TOTAL findings 1"

    def test_main_needs_a_folder(self, capsys):
        assert lo.main(["x"]) == 2
        assert lo.main(["x", "no-such-folder"]) == 2


DRIVER = '''
import importlib.util, sys, time
from pathlib import Path

src, lock, mode, flags = sys.argv[1:5]
spec = importlib.util.spec_from_file_location("reproof", src)
rp = importlib.util.module_from_spec(spec)
sys.modules["reproof"] = rp
spec.loader.exec_module(rp)
rp.LOCK_PATH = Path(lock)
ready, release = Path(flags) / "ready", Path(flags) / "release"


def export(sha, tmp):
    if mode == "hold":
        ready.write_text("x")
        deadline = time.time() + 120
        while not release.exists() and time.time() < deadline:
            time.sleep(0.05)
    raise RuntimeError("stopped by the test")


rp.export_merged_tree = export
sys.exit(rp.main(["reproof.py", "7", "a" * 40]))
'''


class TestMachineLock:
    @pytest.fixture
    def driver(self, tmp_path):
        script = tmp_path / "driver.py"
        script.write_text(DRIVER, encoding="utf-8")
        flags = tmp_path / "flags"
        flags.mkdir()
        procs = []

        def start(mode):
            p = subprocess.Popen(
                [sys.executable, "-I", str(script), str(REPO / "scripts" / "reproof.py"),
                 str(rp.LOCK_PATH), mode, str(flags)],
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            procs.append(p)
            return p

        yield start, flags
        (flags / "release").write_text("x")
        for p in procs:
            try:
                p.wait(timeout=20)
            except subprocess.TimeoutExpired:
                p.kill()
            p.stdout.close()

    @staticmethod
    def wait_ready(flags, holder):
        deadline = time.time() + 60
        while not (flags / "ready").exists():
            assert holder.poll() is None, holder.stdout.read()
            assert time.time() < deadline, "the holder never took the lock"
            time.sleep(0.05)

    @staticmethod
    def results():
        return sorted(p.name for p in rp.LOCK_PATH.parent.glob("result-*.txt"))

    def test_a_second_run_while_held_exits_75_and_writes_no_result(self, driver):
        start, flags = driver
        holder = start("hold")
        self.wait_ready(flags, holder)
        raw = rp.LOCK_PATH.read_bytes()
        assert len(raw) == 512 and raw.endswith(b"\n")
        record = json.loads(raw)
        assert list(record) == ["v", "project", "pid", "pr", "head", "started"]
        assert (record["v"], record["project"], record["pr"], record["head"]) == (
            1, "dynasty", "7", "a" * 40)
        second = start("quick")
        out, _ = second.communicate(timeout=60)
        assert second.returncode == 75
        assert "reproof lock held by dynasty" in out and "PR 7 head aaaaaaaaaaaa" in out
        assert self.results() == []
        (flags / "release").write_text("x")
        holder.communicate(timeout=60)
        assert holder.returncode == 1
        assert self.results() == ["result-7-" + "a" * 12 + ".txt"]
        text = (rp.LOCK_PATH.parent / self.results()[0]).read_text(encoding="utf-8")
        assert "taken by dynasty" in text and "RESULT: NOT GREEN" in text
        assert rp.LOCK_PATH.read_bytes() == rp.BLANK

    def test_a_killed_holder_frees_the_lock_for_the_next_run(self, driver):
        start, flags = driver
        holder = start("hold")
        self.wait_ready(flags, holder)
        pid = json.loads(rp.LOCK_PATH.read_bytes())["pid"]
        os.kill(pid, getattr(signal, "SIGKILL", signal.SIGTERM))
        holder.communicate(timeout=60)
        assert self.results() == []
        deadline = time.time() + 20
        while True:
            nxt = start("quick")
            out, _ = nxt.communicate(timeout=60)
            if nxt.returncode != 75 or time.time() > deadline:
                break
            time.sleep(0.2)
        assert nxt.returncode == 1, out
        assert "taken by dynasty" in out
        assert self.results() == ["result-7-" + "a" * 12 + ".txt"]
        assert rp.LOCK_PATH.read_bytes() == rp.BLANK

    def test_a_lock_folder_inside_onedrive_is_refused(self, tmp_path, monkeypatch, capsys):
        lock = tmp_path / "OneDrive" / "reproof.lock"
        monkeypatch.setattr(rp, "LOCK_PATH", lock)
        assert rp.main(["reproof.py", "7", "a" * 40]) == 1
        assert "inside OneDrive" in capsys.readouterr().out
        assert not lock.parent.exists()
