"""`[verify] test`: the person's own test command, found on PATH or by its absolute path, run with a timeout, and
the end of its output kept, scrubbed of secret shapes."""

from __future__ import annotations

import ctypes
import os
import signal
import subprocess
import sys
import textwrap
import time

import pytest

from adk_spec.workspace import process, tests
from adk_spec.workspace.tests import CUT_MARK, TAIL_MAX_CHARS, run_tests


def program(tmp_path, body: str) -> list[str]:
    """A small Python program, run by this interpreter's absolute path."""
    script = tmp_path / "check.py"
    script.write_text(body, encoding="utf-8")
    return [sys.executable, str(script)]


def test_a_passing_run(tmp_path) -> None:
    run = run_tests(tmp_path, program(tmp_path, "print('all green')"), timeout=60)
    assert run.outcome == "passed" and "all green" in run.tail and CUT_MARK not in run.tail


def test_a_failing_run_says_its_exit_code(tmp_path) -> None:
    run = run_tests(tmp_path, program(tmp_path, "import sys\nprint('boom')\nsys.exit(3)"), timeout=60)
    assert run.outcome == "failed (exit 3)" and "boom" in run.tail


def test_a_run_past_its_time_is_stopped_and_fails(tmp_path) -> None:
    run = run_tests(tmp_path, program(tmp_path, "import time\nprint('started', flush=True)\ntime.sleep(60)"), timeout=1)
    assert (
        run.outcome == "timed out after 1 s" and run.seconds is not None and run.seconds < 20 and "started" in run.tail
    )


def test_a_program_not_found_or_named_by_a_relative_path_is_not_run(tmp_path) -> None:
    """A program is found on PATH's absolute entries, or named by its absolute path: never in a folder relative to
    where the run happens, which a repository's own files could fill."""
    missing = run_tests(tmp_path, ["no-such-test-runner-anywhere"], timeout=5)
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin/tool").write_text("#!/bin/sh\necho ran\n", encoding="utf-8")
    (tmp_path / "bin/tool").chmod(0o755)
    relative = run_tests(tmp_path, ["bin/tool"], timeout=5)
    assert missing.outcome.startswith("not run: ") and missing.seconds is None
    assert relative.outcome.startswith("not run: ") and "ran" not in relative.tail


def test_only_the_end_of_a_long_output_is_kept(tmp_path) -> None:
    run = run_tests(tmp_path, program(tmp_path, "print('x' * 200_000)\nprint('THE END')"), timeout=60)
    assert len(run.tail) <= TAIL_MAX_CHARS and run.tail.rstrip().endswith("THE END")
    assert run.tail.startswith(CUT_MARK), "phase 18: verify was given the end with no mark of the cut"


def test_a_secret_the_tests_print_is_scrubbed(tmp_path) -> None:
    key = "AKIA" + "IOSFODNN7EXAMPLE"
    run = run_tests(tmp_path, program(tmp_path, f"print('aws_key = {key}')"), timeout=60)
    assert key not in run.tail and "[REDACTED" in run.tail


def test_a_run_past_its_time_is_not_held_by_a_process_that_left_its_session(tmp_path, monkeypatch) -> None:
    """A test that starts a server in a session of its own leaves it holding the output: waited for with no limit,
    it kept verify waiting as long as the server lived."""
    monkeypatch.setattr(process, "DRAIN_S", 0.5)  # the wait is bounded all the same (the audit of 25 November, A8)
    code = (
        "import subprocess, sys, time\n"
        "subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'], start_new_session=True)\n"
        "print('started', flush=True)\n"
        "time.sleep(60)"
    )
    run = run_tests(tmp_path, program(tmp_path, code), timeout=1)
    assert run.outcome == "timed out after 1 s" and run.seconds is not None and run.seconds < 15
    assert "started" in run.tail, "what it wrote before it was stopped is kept"


POSIX = pytest.mark.skipif(os.name == "nt", reason="a process tree is stopped by taskkill on Windows")


def gone(pid_file, *, within: float = 5.0) -> bool:
    """Whether the process whose ID `pid_file` holds has ended, waiting a little for it."""
    pid = int(pid_file.read_text(encoding="utf-8"))
    end = time.monotonic() + within
    while time.monotonic() < end:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        time.sleep(0.1)
    return False


LEFT_RUNNING = (
    "import subprocess, sys\n"
    "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'],"
    " stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)\n"
    "open('child.pid', 'w').write(str(child.pid))\n"
)


@POSIX
def test_a_run_that_passed_leaves_nothing_running(tmp_path) -> None:
    run = run_tests(tmp_path, program(tmp_path, LEFT_RUNNING + "print('done')"), timeout=30)
    assert run.outcome == "passed" and gone(tmp_path / "child.pid")


def test_a_run_is_judged_by_its_own_exit_while_a_child_holds_its_output(tmp_path) -> None:
    code = (
        "import subprocess, sys\n"
        "subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(6)'])\n"
        "print('done', flush=True)\n"
    )
    run = run_tests(tmp_path, program(tmp_path, code), timeout=3)
    assert run.outcome == "passed" and "done" in run.tail


@POSIX
def test_an_interrupt_stops_the_run_and_what_it_started(tmp_path) -> None:
    def interrupted(*_args) -> None:
        raise KeyboardInterrupt

    previous = signal.signal(signal.SIGALRM, interrupted)
    signal.setitimer(signal.ITIMER_REAL, 1.5)
    try:
        with pytest.raises(KeyboardInterrupt):
            run_tests(tmp_path, program(tmp_path, LEFT_RUNNING + "import time\ntime.sleep(37)"), timeout=60)
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)
    assert gone(tmp_path / "child.pid")


def test_only_a_window_of_a_never_ending_output_is_held(tmp_path) -> None:
    code = "import sys\nfor n in range(200):\n    sys.stdout.write('x' * 10_000 + '\\n')\nprint('THE END')"
    kept = process.run_kept(program(tmp_path, code), env=os.environ, timeout=60, keep=4_000)
    assert len(kept.output) <= 4_000 and kept.output.rstrip().endswith(b"THE END") and kept.cut


def test_a_batch_file_is_never_run(tmp_path, monkeypatch) -> None:
    """Windows runs a .cmd or .bat through cmd.exe, which reads its words again: `&` and `%VAR%` would act."""
    batch = tmp_path / "npm.cmd"
    batch.write_text("@echo ran\n", encoding="utf-8")
    monkeypatch.setattr(tests, "on_path", lambda _name, _path=None: str(batch))
    run = run_tests(tmp_path, ["npm", "test"], timeout=5)
    assert run.outcome.startswith("not run: npm") and "cmd.exe" in run.outcome and run.seconds is None


def test_output_that_holds_a_private_key_is_withheld_whole(tmp_path) -> None:
    """pytest writes `E   ` before each line of a failure: the key's shape is no longer one the scrub knows."""
    head, foot = "-----BEGIN " + "PRIVATE KEY-----", "-----END " + "PRIVATE KEY-----"
    lines = [head, "MIIEvQIBADANBgkqhkiG9w0BAQEFAASC", "AgEAAoIBAQC7VJTUt9Us8cKjMzEfYyji", foot]
    code = "\n".join(f"print('E       {line}')" for line in lines)
    run = run_tests(tmp_path, program(tmp_path, code), timeout=60)
    assert "MIIEvQ" not in run.tail and "private key" in run.tail


def test_a_value_cut_off_by_the_stop_is_scrubbed(tmp_path) -> None:
    code = 'import sys, time\nsys.stdout.write("password = \'abc123secret")\nsys.stdout.flush()\ntime.sleep(30)'
    run = run_tests(tmp_path, program(tmp_path, code), timeout=1)
    assert run.outcome == "timed out after 1 s" and "abc123secret" not in run.tail


def test_a_cut_window_starts_at_a_whole_line() -> None:
    assert tests._from_a_line("half-token\nwhole\n", cut=True) == "whole\n"
    assert tests._from_a_line("whole\n", cut=False) == "whole\n"


def test_output_in_the_code_page_is_read_line_by_line(monkeypatch) -> None:
    """Phase 36, from Spec Kit 17b4a98: a Windows test runner writes in the code page, and its names reached the
    `verify` model and `verify.md` as replacement marks. A line cut through a character is dropped as bytes."""
    monkeypatch.setattr("locale.getencoding", lambda: "cp1254")
    paged = "test_m\u00fc\u015fteri_ad\u0131 failed\n".encode("cp1254")
    utf8 = "ok \u2713 \u00c7a\u011fr\u0131\n".encode()
    both = "test_m\u00fc\u015fteri_ad\u0131 failed\nok \u2713 \u00c7a\u011fr\u0131"
    assert tests._tail(paged + utf8, cut=False) == both
    cut = tests._tail(utf8[4:] + utf8, cut=True)
    assert cut.endswith("\nok \u2713 \u00c7a\u011fr\u0131") and "\ufffd" not in cut
    # Found by the code review of phase 36: a carriage return ends a line too, and a window with no line end at all
    # kept its half character, so that whole line was read in the code page.
    line = utf8.rstrip(b"\n")
    returned = tests._tail(b"step1\r" + line + b"\rstep2\nlast\n", cut=True)
    assert returned.endswith("\nok \u2713 \u00c7a\u011fr\u0131\nstep2\nlast") and "step1" not in returned
    assert tests._tail(line[11:] + line, cut=True).endswith("\nr\u0131ok \u2713 \u00c7a\u011fr\u0131")
    # The code review of the deep cleanup since phase 36's: a full window whose last lines are blank is one line once
    # they are dropped, and it was shown whole, its half character read in the code page.
    blank = tests._tail(b"\x93 done\n" + b"\n" * (tests.WINDOW_BYTES - 7), cut=True)
    assert blank.endswith("\n done") and "\u201c" not in blank and "\ufffd" not in blank
    # Found by the code review of phase 36: a cut drops what is left of a UTF-8 character alone, never a code page's
    # own, and one stray byte on a UTF-8 line leaves the rest of it UTF-8.
    monkeypatch.setattr("locale.getencoding", lambda: "cp1250")
    assert tests._tail("\u0142\u00f3d\u017a test".encode("cp1250"), cut=True).endswith("\n\u0142\u00f3d\u017a test")
    assert tests._tail("FAILED test_x \u2713 ".encode() + b"\xff", cut=False) == "FAILED test_x \u2713 \ufffd"
    monkeypatch.setattr("locale.getencoding", lambda: "cp1254")
    # A line a carriage return ends is read on its own too, as the cut reads it (the cleanup review of phase 36).
    assert tests._tail("\u015f 1/2\r".encode("cp1254") + "\u00fc 2/2\n".encode(), cut=False) == "\u015f 1/2\n\u00fc 2/2"


def test_a_run_is_given_the_persons_environment_not_adk_specs_own(tmp_path, monkeypatch) -> None:
    """Measured live: run from its checkout by `uv run`, adk-spec's own virtual environment stood first on PATH and in
    VIRTUAL_ENV, and a plain `pytest` would have been adk-spec's, not the project's."""
    own, project = tmp_path / "adk-spec/.venv", tmp_path / "project"  # adk-spec's own, outside the project
    (own / "bin").mkdir(parents=True)
    project.mkdir()
    monkeypatch.setattr(sys, "prefix", str(own))
    monkeypatch.setattr(sys, "base_prefix", "/usr")
    monkeypatch.setenv("VIRTUAL_ENV", str(own))
    monkeypatch.setenv("PATH", os.pathsep.join([str(own / "bin"), os.environ["PATH"]]))
    code = "import os\nprint('venv', os.environ.get('VIRTUAL_ENV'))\nprint('path', os.environ['PATH'])"
    run = run_tests(project, program(tmp_path, code), timeout=60)
    assert "venv None" in run.tail and str(own / "bin") not in run.tail


def test_a_virtual_environment_beside_the_project_in_a_monorepo_is_kept(tmp_path, monkeypatch) -> None:
    """Found by the review: a `.venv` at the top of a monorepo, `.spec/` in one service below it, was stripped."""
    own, project = tmp_path / "mono/.venv", tmp_path / "mono/services/api"
    (own / "bin").mkdir(parents=True)
    project.mkdir(parents=True)
    monkeypatch.setattr(sys, "prefix", str(own))
    monkeypatch.setattr(sys, "base_prefix", "/usr")
    monkeypatch.setenv("VIRTUAL_ENV", str(own))
    monkeypatch.setenv("PATH", os.pathsep.join([str(own / "bin"), os.environ["PATH"]]))
    code = "import os\nprint('venv', os.environ.get('VIRTUAL_ENV'))"
    assert f"venv {own}" in run_tests(project, program(tmp_path, code), timeout=60).tail


def test_a_virtual_environment_inside_the_project_is_the_projects_own_and_is_kept(tmp_path, monkeypatch) -> None:
    """Found by the cleanup review: adk-spec installed in the project's own `.venv` took the project's pytest away."""
    own = tmp_path / ".venv"
    (own / "bin").mkdir(parents=True)
    monkeypatch.setattr(sys, "prefix", str(own))
    monkeypatch.setattr(sys, "base_prefix", "/usr")
    monkeypatch.setenv("VIRTUAL_ENV", str(own))
    monkeypatch.setenv("PATH", os.pathsep.join([str(own / "bin"), os.environ["PATH"]]))
    code = "import os\nprint('venv', os.environ.get('VIRTUAL_ENV'))\nprint('path', os.environ['PATH'])"
    run = run_tests(tmp_path, program(tmp_path, code), timeout=60)
    assert f"venv {own}" in run.tail and str(own / "bin") in run.tail


def test_on_windows_a_run_that_ended_is_not_stopped_again(tmp_path, monkeypatch) -> None:
    """Found by an outside review: taskkill finds a tree by its root, so after a normal exit it stopped nothing."""
    stopped = []
    monkeypatch.setattr(process, "WINDOWS", True)
    monkeypatch.setattr(process, "_stopped", lambda _proc, windows: stopped.append(windows))
    monkeypatch.setattr(process, "DRAIN_S", 0.2)  # its stop is a stand-in: the run is not waited out (A8)
    run_tests(tmp_path, program(tmp_path, "print('ok')"), timeout=60)
    assert stopped == []
    run_tests(tmp_path, program(tmp_path, "import time\ntime.sleep(2)"), timeout=0.5)
    assert stopped == [True], "a run past its time is stopped, on Windows too"


def test_a_path_entry_that_cannot_be_resolved_is_kept_as_it_was(tmp_path) -> None:
    """Found by an outside review: an entry `resolve` cannot read, as an unmounted drive on Windows, stopped verify."""
    assert process._not_own("/a\0b", tmp_path / ".venv")


def test_a_program_that_ended_and_was_waited_for_is_not_stopped(monkeypatch) -> None:
    """Found by review: its number may already be another process's, which a stop would end."""
    stopped = []
    monkeypatch.setattr(process, "_stopped", lambda _proc, windows: stopped.append(windows))
    started = process.started([sys.executable, "-c", "pass"], env=os.environ)
    process.waited(started, 60)
    process.stop(started)
    assert stopped == []


def test_the_tests_are_not_given_the_keys_adk_spec_read_from_its_own_env_file(tmp_path, monkeypatch) -> None:
    """Found by the third audit: `verify` loaded the checkout's `.env` into its own environment, and handed it whole
    to the project's test command, code an agent may just have written: the provider's key with it. A variable the
    person's shell set stays, since `.env` never overrides one."""
    monkeypatch.setenv("FROM_THE_SHELL", "kept")
    code = "import os\nprint('file', os.environ.get('FROM_THE_FILE'))\nprint('shell', os.environ.get('FROM_THE_SHELL'))"
    monkeypatch.setenv("FROM_THE_FILE", "a key")
    run = run_tests(tmp_path, program(tmp_path, code), timeout=60, without=frozenset({"FROM_THE_FILE"}))
    assert "file None" in run.tail and "shell kept" in run.tail


def test_the_cli_says_which_variables_its_env_file_added(tmp_path, monkeypatch) -> None:
    """What `verify` keeps from the tests: the names `.env` added, never one the shell had set."""
    from adk_spec.interfaces import cli

    env = tmp_path / ".env"
    env.write_text("FROM_THE_FILE=a key\nFROM_THE_SHELL=from the file\n", encoding="utf-8")
    monkeypatch.setenv("FROM_THE_SHELL", "kept")
    monkeypatch.delenv("FROM_THE_FILE", raising=False)
    try:
        assert cli._loaded(env) == {"FROM_THE_FILE"} and os.environ["FROM_THE_SHELL"] == "kept"
    finally:
        os.environ.pop("FROM_THE_FILE", None)


@pytest.mark.skipif(os.name == "nt", reason="on Windows the tie is made")
def test_off_windows_tying_a_process_children_to_it_is_left_to_the_session() -> None:
    """Elsewhere a run is started in a session of its own and stopped whole: the job object is Windows' alone."""
    assert process.tie_children() is False


#: A child that ties itself, says whether it could, starts a grandchild that writes its number and sleeps, and waits
#: for that number; then it exits, or sleeps until it is killed.
_TIED_CHILD = """
import subprocess, sys, time
from adk_spec.workspace import process
print("tied" if process.tie_children() else "not tied", flush=True)
code = "import os, time; open(%r, 'w').write(str(os.getpid())); time.sleep(60)" % (sys.argv[1],)
subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
while True:
    try:
        if open(sys.argv[1]).read():
            break
    except OSError:
        pass
    time.sleep(0.05)
if sys.argv[2] == "killed":
    time.sleep(60)
"""


def _ended(pid: int) -> bool:
    from adk_spec.workspace.lock import _alive

    for _ in range(100):
        if not _alive(pid):
            return True
        time.sleep(0.05)
    return False


@pytest.mark.skipif(os.name != "nt", reason="a job object is Windows' own")
@pytest.mark.parametrize("how", ["exits", "killed"])
def test_on_windows_what_a_process_left_running_ends_with_it(tmp_path, how) -> None:
    """The roadmap's Windows job object, waiting for a Windows machine until CI ran there: a process that ended,
    normally or killed, as an editor kills the MCP server, left what it started running, spending and holding the
    lock."""
    marker = tmp_path / "pid"
    child = subprocess.Popen(
        [sys.executable, "-c", _TIED_CHILD, str(marker), how],
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    ended = False
    try:
        assert child.stdout is not None and child.stdout.readline().strip() == "tied"
        for _ in range(200):
            if marker.exists() and marker.read_text():
                break
            time.sleep(0.05)
        if how == "killed":
            child.kill()  # TerminateProcess: no handler runs, as an editor ends a server
        child.wait(timeout=60)
        ended = _ended(int(marker.read_text()))
        assert ended, "the grandchild still runs after the process that started it ended"
    finally:
        child.kill()
        # Only one seen running: an ended one's number may already be another process's (phase 32's code review).
        if marker.exists() and marker.read_text() and not ended:
            subprocess.run(["taskkill", "/F", "/PID", marker.read_text()], capture_output=True, check=False)


@pytest.mark.skipif(os.name != "nt", reason="a job object is Windows' own")
def test_on_windows_a_program_that_asks_to_leave_the_job_still_may() -> None:
    """Found by review: with no breakaway allowed, a project's test that starts a helper outside its job was refused
    under adk-spec, and passed when run by hand. Only leaving by default is ruled out."""
    probe = textwrap.dedent("""
        import subprocess, sys
        from adk_spec.workspace import process
        def leaves():
            try:
                subprocess.run([sys.executable, "-c", "pass"], creationflags=0x01000000, check=True)
                return "left"
            except OSError:
                return "refused"
        before = leaves()  # the job the test itself runs in may refuse it, as CI's may
        print(before, "tied" if process.tie_children() else "not tied", leaves(), flush=True)
    """)
    said = subprocess.run([sys.executable, "-c", probe], capture_output=True, text=True, timeout=60, check=False)
    words = said.stdout.split()
    assert len(words) == 3, said.stderr
    before, tied, after = words
    if before == "refused":
        pytest.skip("the job this test runs in allows no program to leave it")
    assert (tied, after) == ("tied", "left"), said.stderr


@pytest.mark.parametrize(
    "error", [ctypes.ArgumentError("a handle ctypes cannot convert"), ImportError("_ctypes is blocked")]
)
def test_a_tie_that_fails_any_way_stops_no_command(monkeypatch, error) -> None:
    """Found by review: only OSError was caught, and a ctypes error raised by the tie would have stopped every
    command on Windows, --help too; phase 32's code review: a `_ctypes` a policy will not load, too."""

    def broken():
        raise error

    monkeypatch.setattr(process, "WINDOWS", True)
    monkeypatch.setattr(process, "_killed_on_close", broken)
    assert process.tie_children() is False


def test_both_programs_tie_what_they_start_to_themselves(monkeypatch) -> None:
    """The command and the MCP server each tie what they start to themselves, first: a tool's command, run as
    `python -m adk_spec`, ties its tests to itself, and the server its commands."""
    from adk_spec.interfaces import cli, mcp_server

    tied = []
    for module in (cli, mcp_server):
        monkeypatch.setattr(module, "tie_children", lambda: tied.append(1) or True)
    monkeypatch.setattr(mcp_server, "stop_on_signals", lambda: None)  # found by review: the real one stays installed
    monkeypatch.setattr(sys, "argv", ["adk-spec", "--help"])
    with pytest.raises(SystemExit):
        cli.run()

    class Idle:
        def run(self, _transport) -> None:
            return None

    monkeypatch.setattr(mcp_server, "build_server", lambda _root: Idle())
    mcp_server.main([])
    assert tied == [1, 1]
