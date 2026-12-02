"""Writing a change's files as one set: on Windows, a file another program holds a moment is written all the same."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from adk_spec.workspace import files


def test_on_windows_a_file_held_a_moment_by_another_program_is_written_all_the_same(tmp_path, monkeypatch) -> None:
    """Found by an outside audit: on Windows an antivirus or an indexer holds a file a moment, and replacing it fails
    with PermissionError where it would succeed a moment later."""
    real, failed = os.replace, []

    def held_twice(source, target):
        if len(failed) < 2:
            failed.append(target)
            raise PermissionError("held by another program")
        real(source, target)

    monkeypatch.setattr(files, "WINDOWS", True)
    monkeypatch.setattr(files.os, "replace", held_twice)
    files.write_all({tmp_path / "a.md": "text\n"})
    assert (tmp_path / "a.md").read_text(encoding="utf-8") == "text\n" and len(failed) == 2


def test_on_windows_a_held_file_is_waited_for_about_five_seconds(tmp_path, monkeypatch) -> None:
    """Phase 36, from OpenSpec b30672c: an antivirus scans a file just closed, past the third of a second waited."""
    from conftest import held_open_from

    waited: list[float] = []
    held_open_from(monkeypatch, nth=1)
    monkeypatch.setattr(files, "WINDOWS", True)
    monkeypatch.setattr(files.time, "sleep", waited.append)
    with pytest.raises(PermissionError):
        files.write_all({tmp_path / "a.md": "text\n"})
    assert 4.5 < sum(waited) < 6


def test_on_windows_a_file_put_back_is_waited_for_too(tmp_path, monkeypatch) -> None:
    """Found by the code review of phase 36: the move was tried again, but putting a replaced file back was tried
    once, though the file just replaced is the one an antivirus scans, and the set was left half written."""
    from conftest import held_open_from

    (tmp_path / "a.md").write_text("old\n", encoding="utf-8")
    held_open_from(monkeypatch, nth=2)
    real, refused = Path.write_bytes, []

    def scanned(path, data):
        if not refused:
            refused.append(path)
            raise PermissionError("held by an antivirus")
        return real(path, data)

    monkeypatch.setattr(Path, "write_bytes", scanned)
    monkeypatch.setattr(files, "WINDOWS", True)
    monkeypatch.setattr(files.time, "sleep", lambda _seconds: None)
    with pytest.raises(PermissionError):
        files.write_all({tmp_path / "a.md": "new\n", tmp_path / "b.md": "new\n"})
    assert refused and (tmp_path / "a.md").read_text(encoding="utf-8") == "old\n"


def test_a_temporary_that_will_not_go_leaves_the_files_put_back(tmp_path, monkeypatch) -> None:
    """The code review of the deep cleanup since phase 36's: a temporary file that would not go, one an antivirus
    still holds, stopped the rollback before any file was put back, and the set was left half written."""
    from conftest import held_open_from

    (tmp_path / "a.md").write_text("old\n", encoding="utf-8")
    held_open_from(monkeypatch, nth=2)
    real = Path.unlink

    def scanned(path, missing_ok=False):
        if path.suffix == ".tmp":
            raise PermissionError("held by an antivirus")
        return real(path, missing_ok=missing_ok)

    monkeypatch.setattr(Path, "unlink", scanned)
    with pytest.raises(PermissionError, match="another process holds the file"):
        files.write_all({tmp_path / "a.md": "new\n", tmp_path / "b.md": "new\n"})
    assert (tmp_path / "a.md").read_text(encoding="utf-8") == "old\n" and not (tmp_path / "b.md").exists()


def test_elsewhere_a_permission_error_is_not_retried(tmp_path, monkeypatch) -> None:
    """Outside Windows a PermissionError is a real refusal: it is said at once."""
    calls = []

    def refused(_source, target):
        calls.append(target)
        raise PermissionError("not allowed")

    monkeypatch.setattr(files, "WINDOWS", False)
    monkeypatch.setattr(files.os, "replace", refused)
    with pytest.raises(PermissionError):
        files.write_all({tmp_path / "a.md": "text\n"})
    assert len(calls) == 1


def test_a_file_is_on_disk_before_it_replaces_the_old_one(tmp_path, monkeypatch) -> None:
    """Found by the third audit: a file was renamed over the old one before its text was flushed, so a crash could
    leave neither the old text nor the new."""
    flushed: list[int] = []
    monkeypatch.setattr(files.os, "fsync", flushed.append)
    files.write_text(tmp_path / "a.md", "new\n")
    assert len(flushed) == 1 and (tmp_path / "a.md").read_text(encoding="utf-8") == "new\n"
