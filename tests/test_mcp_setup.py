"""The MCP server's entry `init` writes into the repository's `.mcp.json`, which GitHub Copilot in VS Code and Claude
Code read: the owner's choice of 27 November 2026, so that no one writes its JSON by hand, on Windows least of all."""

from __future__ import annotations

import json
import os
import re
import sys
import tomllib

import pytest
from conftest import ROOT, run

from adk_spec.interfaces import cli

ENTRY = {"type": "stdio", "command": "adk-spec-mcp"}


def _initialised(root, capsys) -> str:
    root.mkdir(exist_ok=True)  # `init` makes no folder that is not there (phase 36)
    capsys.readouterr()
    assert run(root, "init", "--no-explore") == 0
    return capsys.readouterr().out


def _held(root) -> dict:
    return json.loads((root / ".mcp.json").read_text(encoding="utf-8"))


def test_init_adds_adk_spec_to_the_repositorys_mcp_json(tmp_path, capsys) -> None:
    out = _initialised(tmp_path, capsys)
    assert _held(tmp_path) == {"mcpServers": {"adk-spec": ENTRY}}
    assert "wrote     .mcp.json" in out
    capsys.readouterr()
    assert run(tmp_path, "init", "--refresh", "--no-explore") == 0
    assert ".mcp.json" not in capsys.readouterr().out, "an entry that holds already is not said again"


def test_the_servers_an_mcp_json_holds_are_kept_beside_adk_spec(tmp_path, capsys) -> None:
    other = {"command": "npx", "args": ["-y", "some-server"]}
    (tmp_path / ".mcp.json").write_text(json.dumps({"mcpServers": {"other": other}, "note": 1}), encoding="utf-8")
    out = _initialised(tmp_path, capsys)
    assert _held(tmp_path) == {"mcpServers": {"other": other, "adk-spec": ENTRY}, "note": 1}
    assert "added     .mcp.json" in out


def test_an_adk_spec_entry_a_person_wrote_is_theirs(tmp_path, capsys) -> None:
    theirs = {"mcpServers": {"adk-spec": {"command": "uv", "args": ["run", "adk-spec-mcp"]}}}
    (tmp_path / ".mcp.json").write_text(json.dumps(theirs), encoding="utf-8")
    out = _initialised(tmp_path, capsys)
    assert _held(tmp_path) == theirs
    assert "kept      .mcp.json" in out


def test_an_mcp_json_that_does_not_read_is_left_as_it_is(tmp_path, capsys) -> None:
    (tmp_path / ".mcp.json").write_text("{ // a comment\n}", encoding="utf-8")
    out = _initialised(tmp_path, capsys)
    assert (tmp_path / ".mcp.json").read_text(encoding="utf-8") == "{ // a comment\n}"
    assert "skipped   .mcp.json: " in out and "by hand" in out


def test_a_vscode_setup_that_starts_adk_spec_already_is_not_doubled(tmp_path, capsys) -> None:
    """The README's earlier way: VS Code would start the server twice, from both files."""
    (tmp_path / ".vscode").mkdir()
    (tmp_path / ".vscode/mcp.json").write_text('{"servers": {"a": {"command": "adk-spec-mcp"}}}', encoding="utf-8")
    out = _initialised(tmp_path, capsys)
    assert not (tmp_path / ".mcp.json").exists()
    assert "kept      .vscode/mcp.json: it starts adk-spec already" in out


def test_init_names_the_install_where_adk_spec_mcp_is_not_on_path(tmp_path, capsys, monkeypatch) -> None:
    monkeypatch.setattr(cli, "on_path", lambda *_: None)
    out = _initialised(tmp_path / "missing", capsys)
    assert "adk-spec-mcp is not on PATH" in out and " --editable " in out
    monkeypatch.setattr(cli, "on_path", lambda name, *_: f"/bin/{name}")
    assert "not on PATH" not in _initialised(tmp_path / "found", capsys)


def test_each_install_command_given_waits_the_locks_cooldown(tmp_path, capsys, monkeypatch) -> None:
    """`uv tool install` reads neither the lock nor `[tool.uv]`: measured, the README's command took releases the lock
    still refused. Each command a person copies names the span itself, and moves with it."""
    span = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["uv"]["exclude-newer"]
    monkeypatch.setattr(cli, "on_path", lambda *_: None)
    given = (ROOT / "README.md").read_text(encoding="utf-8") + _initialised(tmp_path, capsys)
    commands = re.findall(r"uv tool install\b.{0,40}", given)
    assert commands and all(command.startswith(f"uv tool install --exclude-newer {span}") for command in commands)


@pytest.mark.skipif(os.name == "nt", reason="a link needs a privilege on Windows that a test run does not hold")
def test_an_mcp_json_that_is_a_link_is_not_written_through(tmp_path, capsys) -> None:
    elsewhere = tmp_path / "elsewhere.json"
    elsewhere.write_text("{}", encoding="utf-8")
    (tmp_path / "repo").mkdir()
    (tmp_path / "repo/.mcp.json").symlink_to(elsewhere)
    out = _initialised(tmp_path / "repo", capsys)
    assert elsewhere.read_text(encoding="utf-8") == "{}" and "skipped   .mcp.json: " in out and "real file" in out


def test_the_runs_own_environment_is_not_an_editors_path_and_an_install_after_it_is(tmp_path, monkeypatch) -> None:
    """Found by the code review of phase 28: under `uv run`, the checkout's own `.venv` is on PATH, which an editor's
    PATH does not hold, and the hint was never said. An outside audit of 1805963: it stands first there, and the
    installed tool after it was never looked for, so every `init` named an install already made."""
    own, tool = tmp_path / "venv" / "bin", tmp_path / "tool-bin"
    for folder in (own, tool):
        folder.mkdir(parents=True)
        program = folder / ("adk-spec-mcp.exe" if os.name == "nt" else "adk-spec-mcp")
        program.write_bytes(b"")
        program.chmod(0o755)
    monkeypatch.setattr(sys, "prefix", str(tmp_path / "venv"))
    monkeypatch.setattr(sys, "base_prefix", str(tmp_path / "base"))
    monkeypatch.setenv("PATH", str(own))
    assert not cli._editor_finds("adk-spec-mcp")
    monkeypatch.setenv("PATH", os.pathsep.join([str(own), str(tool)]))
    assert cli._editor_finds("adk-spec-mcp")


def test_the_install_named_is_editable_only_from_a_checkout(tmp_path, capsys, monkeypatch) -> None:
    """Found by the code review of phase 28: installed from a wheel, `--editable` named a site-packages folder."""
    monkeypatch.setattr(cli, "on_path", lambda *_: None)
    monkeypatch.setattr(cli, "CHECKOUT", tmp_path / "site-packages")
    out = _initialised(tmp_path / "repo", capsys)
    assert "--editable" not in out and "uv tool install" in out


def test_an_older_vscode_file_that_does_not_read_is_passed_over(tmp_path, capsys) -> None:
    """Found by the code review of phase 28: PowerShell 5.1's UTF-16 file was blamed on `.mcp.json`."""
    (tmp_path / ".vscode").mkdir()
    (tmp_path / ".vscode/mcp.json").write_bytes('{"servers": {}}'.encode("utf-16"))
    out = _initialised(tmp_path, capsys)
    assert _held(tmp_path) == {"mcpServers": {"adk-spec": ENTRY}} and "wrote     .mcp.json" in out


def test_an_empty_mcp_json_is_written_and_other_servers_keep_their_letters(tmp_path, capsys) -> None:
    """Found by the code review of phase 28: an empty file was refused, `{}` was said to hold servers, and the rewrite
    turned a person's letters into escapes."""
    empty, other = tmp_path / "empty", tmp_path / "other"
    empty.mkdir()
    (empty / ".mcp.json").write_text("  \n", encoding="utf-8")
    assert "wrote     .mcp.json\n" in _initialised(empty, capsys)
    other.mkdir()
    (other / ".mcp.json").write_text('{"mcpServers": {"x": {"env": {"NAME": "Müller"}}}}', encoding="utf-8")
    _initialised(other, capsys)
    assert "Müller" in (other / ".mcp.json").read_text(encoding="utf-8")
