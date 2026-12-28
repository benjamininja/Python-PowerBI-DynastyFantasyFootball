import importlib.util
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

_spec = importlib.util.spec_from_file_location("check_pii", REPO / "scripts" / "check_pii.py")
check_pii = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_pii)


def _contact_address() -> str:
    text = (REPO / "docs" / "DATA-USE.md").read_text(encoding="utf-8")
    found = check_pii.EMAIL_RE.findall(text)
    assert len(found) == 1
    return found[0]


def test_published_contact_address_is_allowed():
    addr = _contact_address()
    assert check_pii._allowed(addr)
    assert check_pii._scan_text("docs/DATA-USE.md", f"Write to {addr}.".encode()) == []


def test_other_address_on_same_domain_is_flagged():
    addr = _contact_address()
    other = "someone.else@" + addr.split("@", 1)[1]
    assert other != addr
    assert not check_pii._allowed(other)
    assert check_pii._scan_text("x.md", other.encode())


def _outside(tmp_path, name, body):
    p = tmp_path / name
    p.write_bytes(body)
    return p


def _run(monkeypatch, capsys, *files):
    monkeypatch.setattr("sys.argv", ["check_pii.py", *map(str, files)])
    code = check_pii.main()
    return code, capsys.readouterr().out


def test_outside_file_with_address_is_reported(tmp_path, monkeypatch, capsys):
    addr = "someone" + "@" + "private-host" + ".io"
    p = _outside(tmp_path, "draft.md", f"mail {addr}\n".encode())
    code, out = _run(monkeypatch, capsys, p)
    assert code == 1
    assert "draft.md:1" in out
    assert addr not in out
    assert str(tmp_path) not in out


def test_clean_outside_file_exits_zero(tmp_path, monkeypatch, capsys):
    p = _outside(tmp_path, "draft.md", b"nothing here\n")
    code, out = _run(monkeypatch, capsys, p)
    assert code == 0
    assert str(tmp_path) not in out


def test_missing_outside_file_exits_one(tmp_path, monkeypatch, capsys):
    code, out = _run(monkeypatch, capsys, tmp_path / "gone.md")
    assert code == 1
    assert "gone.md" in out
    assert str(tmp_path) not in out


def test_unreadable_outside_path_exits_one(tmp_path, monkeypatch, capsys):
    code, out = _run(monkeypatch, capsys, tmp_path)
    assert code == 1
    assert str(tmp_path) not in out


def test_outside_utf16_file_is_not_clean(tmp_path, monkeypatch, capsys):
    addr = "someone" + "@" + "private-host" + ".io"
    p = _outside(tmp_path, "draft.txt", f"mail {addr}\n".encode("utf-16"))
    code, out = _run(monkeypatch, capsys, p)
    assert code == 1
    assert "not scanned" in out
    assert "clean" not in out
    assert addr not in out
    assert str(tmp_path) not in out


def test_outside_file_with_nul_byte_is_not_clean(tmp_path, monkeypatch, capsys):
    p = _outside(tmp_path, "doc.pdf", b"%PDF-1.4\0\0binary")
    code, out = _run(monkeypatch, capsys, p)
    assert code == 1
    assert "doc.pdf" in out
    assert "not scanned" in out
    assert str(tmp_path) not in out


def test_binary_file_inside_repo_still_passes():
    assert check_pii._scan_text("img.png", b"\x89PNG\r\n\x1a\n\0\0\0") == []


def test_corrupt_outside_parquet_cannot_be_read(tmp_path, monkeypatch, capsys):
    p = _outside(tmp_path, "t.parquet", b"not a parquet file")
    code, out = _run(monkeypatch, capsys, p)
    assert code == 1
    assert "t.parquet: file cannot be read" in out
    assert str(tmp_path) not in out


def test_missing_file_inside_repo_still_counts_as_deleted(monkeypatch, capsys):
    code, _ = _run(monkeypatch, capsys, REPO / "docs" / "no-such-file-b977.md")
    assert code == 0
