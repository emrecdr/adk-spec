"""Read-only git: started by its full path, under an environment of this package's own, and stopped past its time."""

from __future__ import annotations

import os
import stat

import pytest
from conftest import _git, owned_by_another, repository

from adk_spec.domain.text import sha256_of
from adk_spec.workspace import git as layer
from adk_spec.workspace.git import GitError, diff, diffs, files, git, head, is_repository, on_path, resolves


def changed(root) -> None:
    (root / "src/app.py").write_text("def login():\n    return passkey()\n", encoding="utf-8")


def test_a_diff_is_the_base_against_the_working_tree_without_the_spec_tree(tmp_path) -> None:
    base = repository(tmp_path, {"src/app.py": "def login():\n    return password()\n", ".spec/config.toml": "# a\n"})
    changed(tmp_path)
    (tmp_path / ".spec/config.toml").write_text("# changed\n", encoding="utf-8")
    text = diff(tmp_path, base, exclude=())
    assert "+    return passkey()" in text and "-    return password()" in text and ".spec/" not in text
    assert "+++ b/src/app.py" in text


def test_a_file_git_does_not_track_yet_reads_as_added(tmp_path) -> None:
    """New work is new files, and a person may not have added them yet: left out, the diff would hide the change."""
    base = repository(tmp_path)
    (tmp_path / "src/new.py").write_text("def passkey():\n    return True\n", encoding="utf-8")
    (tmp_path / ".gitignore").write_text("build/\n", encoding="utf-8")
    (tmp_path / "build").mkdir()
    (tmp_path / "build/out.txt").write_text("generated\n", encoding="utf-8")
    text = diff(tmp_path, base, exclude=())
    assert "+++ b/src/new.py" in text and "+def passkey():" in text and "generated" not in text
    assert files(tmp_path, exclude=()) == [".gitignore", "src/app.py", "src/new.py"], (
        "what git tracks or would: nothing ignored"
    )


@pytest.mark.parametrize("end", ["\n", "\r\n"], ids=["LF", "CRLF"])
def test_the_works_fingerprint_text_is_the_same_once_it_is_added_or_committed(tmp_path, end) -> None:
    """Found by the fourth audit: a new file read as untracked came after every tracked one, and a moved file as a
    deletion and an addition until it was added, then as a rename. The work's fingerprint moved with git's index,
    so a change verified and then committed read as drifted, and `archive` refused it. The diff a stage is shown
    keeps a move short: shown whole, a refactor that moved files was past what `verify` is given. The fingerprint is
    compared, as `archive` does: with CRLF, as on Windows, a file git keeps as written shows `\\r` once added that
    its untracked or unstaged diff did not, and the fingerprint settles line ends (Windows CI)."""
    base = repository(tmp_path, {"z.py": "x = 1\n", "old.py": "def f():\n    return 1\n"})
    (tmp_path / "z.py").write_bytes(f"x = 2{end}".encode())
    (tmp_path / "a.py").write_bytes(f"y = 1{end}".encode())
    (tmp_path / "old.py").rename(tmp_path / "moved.py")
    _shown, before = diffs(tmp_path, base, exclude=())
    _git(tmp_path, "add", "-A")
    shown, staged = diffs(tmp_path, base, exclude=())
    assert sha256_of(staged) == sha256_of(before) and "rename from old.py" in shown and "+def f():" not in shown
    _git(tmp_path, "commit", "-q", "-m", "the work")
    assert sha256_of(diffs(tmp_path, base, exclude=())[1]) == sha256_of(before)


def test_the_works_fingerprint_is_the_same_once_a_crlf_file_is_committed_as_it_is(tmp_path) -> None:
    """Asked by the code review: a file with CRLF ends, committed by a git that keeps them, shows `\\r` lines in the
    diff that it did not show untracked. The fingerprint is taken of the text with its line ends settled."""

    base = repository(tmp_path, {"z.py": "x = 1\n"})
    _git(tmp_path, "config", "core.autocrlf", "false")
    (tmp_path / "new.txt").write_bytes(b"a\r\nb\r\n")
    before = diffs(tmp_path, base, exclude=())[1]
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-q", "-m", "the work")
    assert sha256_of(diffs(tmp_path, base, exclude=())[1]) == sha256_of(before)


def test_a_spec_folder_spelled_in_another_case_is_left_out_as_spec_is(tmp_path) -> None:
    """Found by an outside audit: `.Spec/`, renamed so on a system that reads it as `.spec/`, was listed as code."""
    repository(tmp_path, {".Spec/config.toml": "x = 1\n", "src/a.py": "a = 1\n"})
    assert files(tmp_path, exclude=()) == ["src/a.py"]


def test_a_diff_of_a_subfolder_names_paths_from_that_folder(tmp_path) -> None:
    base = repository(tmp_path, {"service/src/app.py": "a = 1\n", "other/x.py": "x = 1\n"})
    (tmp_path / "service/src/app.py").write_text("a = 2\n", encoding="utf-8")
    (tmp_path / "other/x.py").write_text("x = 2\n", encoding="utf-8")
    text = diff(tmp_path / "service", base, exclude=())
    assert "+++ b/src/app.py" in text and "other/" not in text
    assert files(tmp_path / "service", exclude=()) == ["src/app.py"]


def test_git_is_never_started_from_the_current_folder(tmp_path, monkeypatch) -> None:
    repository(tmp_path)
    monkeypatch.setenv("PATH", f".{os.pathsep}relative/bin")
    monkeypatch.chdir(tmp_path)
    assert on_path("git") is None
    with pytest.raises(GitError, match="PATH"):
        git(tmp_path, "status")


def test_a_persons_own_git_settings_change_nothing(tmp_path, monkeypatch) -> None:
    base = repository(tmp_path / "one")
    repository(tmp_path / "other", {"else.py": "x = 1\n"})
    changed(tmp_path / "one")
    plain = diff(tmp_path / "one", base, exclude=())
    monkeypatch.setenv("GIT_DIR", str(tmp_path / "other/.git"))
    monkeypatch.setenv("GIT_EXTERNAL_DIFF", "a-program-that-must-not-run")
    monkeypatch.setenv("GIT_DIFF_OPTS", "-u0")
    assert diff(tmp_path / "one", base, exclude=()) == plain and "def login():" in plain, (
        "the context line is still there"
    )


def test_a_folder_that_is_no_repository_and_a_ref_that_is_none(tmp_path) -> None:
    assert not is_repository(tmp_path) and head(tmp_path) is None
    sha = repository(tmp_path / "repo")
    assert is_repository(tmp_path / "repo") and head(tmp_path / "repo") == sha and len(sha) == 40
    assert resolves(tmp_path / "repo", "main") == sha and resolves(tmp_path / "repo", "no-such") is None
    assert resolves(tmp_path / "repo", "--version") is None, "an option is no revision"
    with pytest.raises(GitError, match="no-such"):
        diff(tmp_path / "repo", "no-such", exclude=())
    with pytest.raises(GitError):
        diff(tmp_path, "HEAD", exclude=())


def test_a_repository_with_no_commit_has_no_head(tmp_path) -> None:
    repository(tmp_path / "full")
    git(tmp_path, "init", "-q", str(tmp_path / "empty"))
    assert is_repository(tmp_path / "empty") and head(tmp_path / "empty") is None


@pytest.mark.skipif(os.name == "nt", reason="the stand-in is a shell script")
def test_a_command_past_its_time_is_stopped(tmp_path, monkeypatch) -> None:
    stand_in = tmp_path / "bin/git"
    stand_in.parent.mkdir()
    stand_in.write_text("#!/bin/sh\nexec /bin/sleep 5\n", encoding="utf-8")  # PATH holds this folder alone
    stand_in.chmod(stand_in.stat().st_mode | stat.S_IXUSR)
    monkeypatch.setenv("PATH", str(stand_in.parent))
    monkeypatch.setattr(layer, "GIT_TIMEOUT_S", 0.2)
    with pytest.raises(GitError, match=r"did not answer within 0\.2 s"):
        git(tmp_path, "status")


def test_a_failure_is_gits_own_first_line_and_never_an_empty_answer(tmp_path) -> None:
    repository(tmp_path)
    with pytest.raises(GitError, match="git cat-file failed"):
        git(tmp_path, "cat-file", "-p", "0" * 40)


def test_what_a_person_ignores_everywhere_is_no_new_work(tmp_path, monkeypatch) -> None:
    """Found by the code review: with a person's own git config left unread, the files they ignore in every
    repository, a `.env` among them, were read as new work, sent to the model and kept in the recording."""
    home = tmp_path / "home"
    home.mkdir()
    (home / ".gitignore_global").write_text(".env\n.idea/\n", encoding="utf-8")
    (home / ".gitconfig").write_text("[core]\n\texcludesfile = ~/.gitignore_global\n", encoding="utf-8")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    base = repository(tmp_path / "repo")
    (tmp_path / "repo/.env").write_text("API_KEY=supersecret-value\n", encoding="utf-8")
    (tmp_path / "repo/.idea").mkdir()
    (tmp_path / "repo/.idea/ws.xml").write_text("<x/>\n", encoding="utf-8")
    changed(tmp_path / "repo")
    text = diff(tmp_path / "repo", base, exclude=())
    assert "supersecret-value" not in text and ".idea" not in text and "+    return passkey()" in text
    assert files(tmp_path / "repo", exclude=()) == ["src/app.py"]


def test_a_subfolder_of_a_repository_another_account_owns_is_still_a_repository(tmp_path, monkeypatch) -> None:
    """Found by the code review: the folder named was trusted where git asks about the repository's top, so a
    workspace in a subfolder of a bind mount or a shared folder was told it is in no git repository."""
    sha = repository(tmp_path / "repo", {"service/src/app.py": "a = 1\n"})
    owned_by_another(monkeypatch)
    assert is_repository(tmp_path / "repo/service") and head(tmp_path / "repo/service") == sha


def test_a_refusal_of_gits_that_is_no_missing_repository_is_said_and_never_read_as_none(tmp_path, monkeypatch) -> None:
    repository(tmp_path / "repo")
    own = layer._environment

    def distrusted(root, trust=True, **_):
        # Only the settings adk-spec passes go, its trust of the folder with them: the machine's own config stays
        # unread, as adk-spec leaves it. GitHub's runners trust every folder in theirs, and read it, git opened all.
        env = {**own(root, trust), "GIT_TEST_ASSUME_DIFFERENT_OWNER": "1"}
        passed = ("GIT_CONFIG_COUNT", "GIT_CONFIG_KEY_", "GIT_CONFIG_VALUE_")
        return {name: value for name, value in env.items() if not name.startswith(passed)}

    monkeypatch.setattr(layer, "_environment", distrusted)
    with pytest.raises(GitError, match="dubious ownership"):
        is_repository(tmp_path / "repo")
    with pytest.raises(GitError, match="dubious ownership"):
        head(tmp_path / "repo")


def test_a_repositorys_own_diff_settings_change_no_path(tmp_path) -> None:
    base = repository(tmp_path)
    _git(tmp_path, "config", "diff.noprefix", "true")
    _git(tmp_path, "config", "diff.mnemonicPrefix", "true")
    changed(tmp_path)
    assert "+++ b/src/app.py" in diff(tmp_path, base, exclude=())


# Paths a person keeps out of every command: `[repository] exclude`.


def test_an_excluded_path_is_never_listed(tmp_path) -> None:
    repository(tmp_path, {"src/app.py": "x = 1\n", "vendor/lib.py": "y = 2\n", "keys/prod.pem": "k\n"})
    (tmp_path / "vendor/untracked.py").write_text("z = 3\n", encoding="utf-8")
    assert files(tmp_path, exclude=()) == ["keys/prod.pem", "src/app.py", "vendor/lib.py", "vendor/untracked.py"]
    assert files(tmp_path, exclude=("vendor/**", "**/*.pem")) == ["src/app.py"]


def test_an_excluded_path_is_no_part_of_the_diff_tracked_or_not(tmp_path) -> None:
    commit = repository(tmp_path, {"src/app.py": "x = 1\n", "vendor/lib.py": "y = 2\n"})
    for path, text in {
        "src/app.py": "x = 2\n",
        "vendor/lib.py": "y = 3\n",
        "vendor/new.py": "n = 1\n",
        "src/new.py": "m = 1\n",
    }.items():
        (tmp_path / path).write_text(text, encoding="utf-8")
    whole, kept = diff(tmp_path, commit, exclude=()), diff(tmp_path, commit, exclude=("vendor/**",))
    assert "vendor/lib.py" in whole and "vendor/new.py" in whole
    assert "src/app.py" in kept and "src/new.py" in kept and "vendor" not in kept


def test_a_pattern_is_read_as_a_person_means_it_at_any_depth_and_in_either_case(tmp_path) -> None:
    """Handed to git as written, `*.pem` left out the keys of the top folder alone, and `vendor/**` no file of a
    `Vendor/` on a system where the two are one folder: what a person asked to keep out was read and sent."""
    names = ["top.pem", "keys/b.pem", "keys/deep/c.PEM", "Vendor/lib.py", "secrets/a.txt", "src/secrets/c.txt"]
    repository(tmp_path, {**dict.fromkeys(names, "x\n"), "secretsfile": "x\n", "src/app.py": "x = 1\n"})
    assert files(tmp_path, exclude=("*.pem",)) == [
        "Vendor/lib.py",
        "secrets/a.txt",
        "secretsfile",
        "src/app.py",
        "src/secrets/c.txt",
    ]
    assert "Vendor/lib.py" not in files(tmp_path, exclude=("vendor/**",))
    assert files(tmp_path, exclude=("secrets", "*.pem", "vendor/")) == ["secretsfile", "src/app.py"]
    assert "src/secrets/c.txt" in files(tmp_path, exclude=("secrets/**",)), "one with a slash is read from the root"


def test_a_diff_names_its_paths_under_a_prefix(tmp_path) -> None:
    """Another repository's diff stands beside this one's, its paths under its name, its new files too."""
    from adk_spec.domain.verify import lines_of_diff

    base = repository(tmp_path, {"src/app.py": "x = 1\n"})
    (tmp_path / "src/app.py").write_text("x = 2\n", encoding="utf-8")
    (tmp_path / "src/new.py").write_text("y = 1\n", encoding="utf-8")
    text = diff(tmp_path, base, exclude=(), prefix="api/")
    assert "diff --git a/api/src/app.py b/api/src/app.py" in text and "+++ b/api/src/new.py" in text
    assert lines_of_diff(text)["api/src/app.py"] == ([["x = 2"]], [["x = 1"]])


def test_another_repository_is_given_no_trust_of_its_own(tmp_path, monkeypatch) -> None:
    """The workspace's repository is trusted whoever owns it: the person runs adk-spec there. Another repository a
    change names gets git's own check of who owns it: on a shared machine, another account's repository is not
    opened, and nothing of its config runs."""
    repository(tmp_path / "repo")
    owned_by_another(monkeypatch)
    assert is_repository(tmp_path / "repo")
    with pytest.raises(GitError, match="dubious ownership"):
        is_repository(tmp_path / "repo", trust=False)


def test_a_pattern_ending_in_a_slash_keeps_that_folder_out_at_any_depth(tmp_path) -> None:
    """Found by the third audit: `secrets/` was taken for a path from the root, and kept out the top folder alone,
    where `.gitignore` reads it at any depth; `config/secrets/b.txt` reached every command."""
    names = ["secrets/a.txt", "config/secrets/b.txt", "deep/x/secrets/c.txt", "src/app.py"]
    repository(tmp_path, dict.fromkeys(names, "x\n"))
    assert files(tmp_path, exclude=("secrets/",)) == ["src/app.py"]
    assert files(tmp_path, exclude=("config/secrets",)) == ["deep/x/secrets/c.txt", "secrets/a.txt", "src/app.py"]
    assert layer.as_globs(("vendor/**",)) == ("vendor/**",), "a pattern that holds its folder's contents as written"


def test_a_pattern_opening_with_a_slash_is_anchored_at_the_root_as_gitignore_reads_it(tmp_path) -> None:
    """Found by the code review: `/build`, `.gitignore`'s way to keep out the top folder alone, was refused, and
    nothing else could anchor a single name."""
    repository(tmp_path, dict.fromkeys(["build/a.txt", "src/build/b.txt", "src/app.py"], "x\n"))
    assert files(tmp_path, exclude=("/build",)) == ["src/app.py", "src/build/b.txt"]


def test_a_committed_file_is_read_from_the_folder_asked_of_with_no_byte_order_mark(tmp_path) -> None:
    """Found by the second code review of phase 20: `HEAD:path` is read from the repository's top, and a workspace in a
    subfolder found no config; and a config saved with a byte-order mark did not read as TOML."""
    from adk_spec.workspace.git import committed_text

    repository(tmp_path, {"svc/.spec/config.toml": "\ufeff[project]\n", ".spec/config.toml": "the top's\n"})
    assert committed_text(tmp_path / "svc", ".spec/config.toml") == "[project]"
    assert committed_text(tmp_path / "svc", ".spec/absent.toml") is None


def test_untracked_files_past_what_a_diff_is_read_for_are_refused_by_their_size(tmp_path, monkeypatch) -> None:
    """The audit of 25 November (H2): a data file nobody ignored was diffed and held whole, several times over, by
    every `status` of a verified change, before the diff was refused for its length."""
    monkeypatch.setattr(layer, "UNTRACKED_MAX_BYTES", 100)
    commit = repository(tmp_path, {"src/a.py": "x = 1\n"})
    (tmp_path / "dump.csv").write_bytes(b"a,b\n" * 50)  # bytes: text mode writes CRLF on Windows, 250 of them
    with pytest.raises(layer.GitError, match="200 bytes of files"):
        layer.diffs(tmp_path, commit, exclude=())


def test_an_untracked_binary_file_is_no_size_a_diff_reads(tmp_path, monkeypatch) -> None:
    """Found by the cleanup review of phase 24: git shows a binary file on one line, and an untracked image was
    counted whole against the limit."""
    monkeypatch.setattr(layer, "UNTRACKED_MAX_BYTES", 100)
    commit = repository(tmp_path, {"src/a.py": "x = 1\n"})
    (tmp_path / "logo.png").write_bytes(b"\x89PNG\0" + b"x" * 500)
    changed, _settled = layer.diffs(tmp_path, commit, exclude=())
    assert "logo.png" in changed


def test_an_untracked_file_its_attributes_make_binary_is_no_size_a_diff_reads(tmp_path, monkeypatch) -> None:
    """Found by the code review of phase 24: a `*.csv binary` file is one line of the diff, and was counted whole."""
    monkeypatch.setattr(layer, "UNTRACKED_MAX_BYTES", 100)
    commit = repository(tmp_path, {"src/a.py": "x = 1\n", ".gitattributes": "*.csv binary\n"})
    (tmp_path / "data.csv").write_text("a,b\n" * 50, encoding="utf-8")
    changed, _settled = layer.diffs(tmp_path, commit, exclude=())
    assert "data.csv" in changed


def test_attributes_are_asked_in_command_lines_windows_holds(tmp_path, monkeypatch) -> None:
    """Phase 36: 500 long paths on one command line passed Windows' limit of 32,767 characters, and `verify` stopped;
    and by the code review, 100 paths a call passed it too where each was long."""
    repository(tmp_path, {"src/a.py": "x = 1\n", ".gitattributes": "*.csv binary\n"})
    deep = "/".join(["generated"] * 30)  # 299 characters
    paths = [f"{deep}/{at:03}.{'csv' if at % 2 else 'txt'}" for at in range(250)]
    asked = []
    real = layer.git

    def counted(root, *args, **kwargs):
        asked.append(sum(len(arg) + 3 for arg in args))
        return real(root, *args, **kwargs)

    monkeypatch.setattr(layer, "git", counted)
    assert layer._binary(tmp_path, paths, trust=True) == [path for path in paths if path.endswith(".csv")]
    assert len(asked) > 1 and max(asked) < 30_000


def test_a_commit_is_said_only_where_its_python_files_are_exactly_the_commits(tmp_path) -> None:
    """What a kept code graph is labelled by (the code review of phase 30): HEAD and its Python files, where none
    under the folder is changed, untracked, or one git is told to look past, which `status` does not show."""
    python = (".py", ".pyi")
    commit = repository(tmp_path, {"app/a.py": "x = 1\n", "README.md": "# A\n"})
    assert layer.committed(tmp_path, suffixes=python) == (commit, ["app/a.py"])
    (tmp_path / "README.md").write_text("# B\n", encoding="utf-8")
    assert layer.committed(tmp_path, suffixes=python) == (commit, ["app/a.py"]), "a document is no Python"
    (tmp_path / "app/b.py").write_text("y = 1\n", encoding="utf-8")
    assert layer.committed(tmp_path, suffixes=python) is None, "an untracked Python file"
    (tmp_path / "app/b.py").unlink()
    (tmp_path / "app/a.py").write_text("x = 2\n", encoding="utf-8")
    assert layer.committed(tmp_path, suffixes=python) is None, "a changed Python file"
    _git(tmp_path, "update-index", "--assume-unchanged", "app/a.py")
    assert layer.committed(tmp_path, suffixes=python) is None, "a file git is told to look past"


#: A filter driver as `git lfs install` writes Git LFS's to a person's global config, written as a plain program.
UPPER = '[filter "up"]\n\tclean = tr a-z A-Z\n\tsmudge = cat\n'


def _as_the_person(
    monkeypatch,
    tmp_path,
    driver: str,
    *,
    where: str = "home",
    attributes: str = "",
):
    """A person whose own git config holds `driver`, in their home's file, a file it includes, or one
    `GIT_CONFIG_GLOBAL` names; and a repository whose `a.txt` and `attributes` their own git committed, reading it."""

    for name in [name for name in os.environ if name.startswith("GIT_")]:
        monkeypatch.delenv(name)
    home, repo = tmp_path / "home", tmp_path / "repo"
    home.mkdir(exist_ok=True)
    repo.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    if where == "included":
        (home / "more.gitconfig").write_text(driver, encoding="utf-8")
        driver = "[include]\n\tpath = more.gitconfig\n"
    config = home / ".gitconfig"
    if where == "named":
        config = tmp_path / "elsewhere.gitconfig"
        monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(config))
    config.write_text(f"[user]\n\tname = t\n\temail = t@example.invalid\n{driver}", encoding="utf-8")
    (repo / "a.txt").write_text("hello\n", encoding="utf-8")
    if attributes:
        (repo / ".gitattributes").write_text(attributes, encoding="utf-8")
    for argv in (["init", "-q"], ["add", "-A"], ["commit", "-qm", "one"]):
        _as_them(repo, *argv)
    return repo


def _as_them(repo, *argv: str) -> None:
    """`git *argv` in `repo` as the person's own git runs it, their config read: conftest's `_git` reads none. Where
    it fails, git's own words are said (the code review of the deep cleanup since phase 36's)."""
    import subprocess

    done = subprocess.run(["git", *argv], cwd=repo, capture_output=True, text=True, check=False)
    assert done.returncode == 0, f"git {' '.join(argv)}: {done.stderr}"


@pytest.mark.skipif(os.name == "nt", reason="the filter is a POSIX program")
@pytest.mark.parametrize("where", ["home", "included", "named"])
def test_a_persons_own_filter_reads_an_unchanged_file_as_unchanged(tmp_path, monkeypatch, where: str) -> None:
    """Phase 39, agreed with adk-review (amb #842-#848): git's settled environment left the person's global filter
    drivers undefined, Git LFS's among them, and git read a file's content against what the filter stored: an
    unchanged file touched, or racy after a checkout, read as changed in `verify`'s diff and the drift check. Its
    cleanup review: in a file their config includes, or one `GIT_CONFIG_GLOBAL` names, as their own git reads it."""
    repo = _as_the_person(monkeypatch, tmp_path, UPPER, where=where, attributes="*.txt filter=up\n")
    os.utime(repo / "a.txt", (0, 0))  # its stat changed, git hashes it again
    assert git(repo, "status", "--porcelain") == ""


@pytest.mark.skipif(os.name == "nt", reason="the filter is a POSIX program")
@pytest.mark.parametrize("required", ["required = true", "required"], ids=["true", "bare"])
def test_a_required_filter_that_fails_is_an_error_and_no_change(tmp_path, monkeypatch, required: str) -> None:
    """Phase 39, adk-review's point: a driver the person marks required is kept so, and where it fails git refuses,
    which adk-spec says, never reading the file as changed. Its cleanup review: a bare `required`, git's true."""
    repo = _as_the_person(monkeypatch, tmp_path, f'[filter "bad"]\n\tclean = false\n\t{required}\n')
    (repo / ".gitattributes").write_text("*.txt filter=bad\n", encoding="utf-8")
    os.utime(repo / "a.txt", (0, 0))
    with pytest.raises(GitError):
        git(repo, "status", "--porcelain")


@pytest.mark.skipif(os.name == "nt", reason="the filter is a POSIX program")
def test_a_repositorys_own_driver_outranks_the_persons(tmp_path, monkeypatch) -> None:
    """Phase 39's code review: the person's drivers were passed as a command's settings, which outrank the
    repository's own, so a driver the repository sets itself (`git lfs install --local`) gave way to theirs."""
    repo = _as_the_person(monkeypatch, tmp_path, UPPER)
    _git(repo, "config", "filter.up.clean", "cat")
    (repo / ".gitattributes").write_text("*.txt filter=up\n", encoding="utf-8")
    os.utime(repo / "a.txt", (0, 0))
    assert git(repo, "status", "--porcelain") == "?? .gitattributes\n"


@pytest.mark.skipif(os.name == "nt", reason="the filter is a POSIX program")
def test_a_driver_included_for_a_folder_is_read_for_that_repository(tmp_path, monkeypatch) -> None:
    """Phase 39's code review: an `includeIf "gitdir:"` was matched against the folder adk-spec ran in, not the
    repository it read."""
    repo_dir = (tmp_path / "repo").resolve()
    driver = f'[includeIf "gitdir:{repo_dir}/"]\n\tpath = work.gitconfig\n'
    (tmp_path / "home").mkdir()
    (tmp_path / "home" / "work.gitconfig").write_text(UPPER, encoding="utf-8")
    (tmp_path / "elsewhere").mkdir()
    repo = _as_the_person(monkeypatch, tmp_path, driver, attributes="*.txt filter=up\n")
    monkeypatch.chdir(tmp_path / "elsewhere")
    os.utime(repo / "a.txt", (0, 0))
    assert git(repo, "status", "--porcelain") == ""


@pytest.mark.skipif(os.name == "nt", reason="the filter is a POSIX program")
def test_a_system_config_the_person_leaves_out_is_left_out(tmp_path, monkeypatch) -> None:
    """Phase 39's code review: `git config --system` reads the system file whatever `GIT_CONFIG_NOSYSTEM` says, so a
    driver the person's git never runs ran under adk-spec, and a failing required one refused."""
    repo = _as_the_person(monkeypatch, tmp_path, "")
    system = tmp_path / "system.gitconfig"
    system.write_text('[filter "bad"]\n\tclean = false\n\trequired = true\n', encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_SYSTEM", str(system))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    (repo / ".gitattributes").write_text("*.txt filter=bad\n", encoding="utf-8")
    os.utime(repo / "a.txt", (0, 0))
    assert git(repo, "status", "--porcelain") == "?? .gitattributes\n"


def test_a_bare_program_is_no_program(tmp_path, monkeypatch) -> None:
    """Phase 39's code review: a bare `clean`, which the person's own git refuses, became the program `true`, which
    stored every file as empty, and an unchanged one read as changed."""
    repo = _as_the_person(monkeypatch, tmp_path, "")
    with (tmp_path / "home" / ".gitconfig").open("a", encoding="utf-8") as config:
        config.write('[filter "x"]\n\tclean\n')
    (repo / ".gitattributes").write_text("*.txt filter=x\n", encoding="utf-8")
    os.utime(repo / "a.txt", (0, 0))
    assert git(repo, "status", "--porcelain") == "?? .gitattributes\n"


def test_a_call_past_its_time_names_a_filter_that_may_be_hashing(tmp_path, monkeypatch) -> None:
    """Phase 39's code review: a person's filter runs in every call now, Git LFS's on files of gigabytes (measured:
    1.6 s a gigabyte), and a call past its time said nothing of it."""
    from adk_spec.workspace.process import TimedOut

    real = layer.run

    def late(argv, **kwargs):
        if "config" in argv:  # the read of the person's config answers
            return real(argv, **kwargs)
        raise TimedOut(argv, 30.0)

    repository(tmp_path)
    monkeypatch.setattr(layer, "run", late)
    with pytest.raises(GitError, match="filter"):
        git(tmp_path, "status")
    # The code review of xhigh: a verb that hashes no file is told nothing of it.
    with pytest.raises(GitError) as caught:
        git(tmp_path, "ls-files")
    assert "filter" not in str(caught.value)


def test_a_read_of_the_persons_config_past_its_time_is_an_error_and_asked_again(tmp_path, monkeypatch) -> None:
    """The code review of the deep cleanup since phase 36's: a read of the person's config that did not answer was
    kept as their having none for the life of the process: in `adk web` their Git LFS driver went unset, and its
    files read as changed until a restart. It is an error, as a call of adk-spec's own past its time is."""
    from adk_spec.workspace.process import TimedOut

    real = layer.run

    def late(argv, **kwargs):
        if "config" in argv:
            raise TimedOut(argv, 30.0)
        return real(argv, **kwargs)

    repository(tmp_path)
    monkeypatch.setattr(layer, "run", late)
    with pytest.raises(GitError, match="git config did not answer"):
        git(tmp_path, "status", "--porcelain")
    monkeypatch.setattr(layer, "run", real)
    git(tmp_path, "status", "--porcelain")  # asked again: answered now


def test_the_persons_lfs_store_is_passed_and_a_repositorys_own_is_not(tmp_path, monkeypatch) -> None:
    """Phase 39, the owner's on adk-review's view (amb #860): `lfs.storage` says where Git LFS keeps what its clean
    filter stores, and left unread, a file rehashed under adk-spec was stored a second time in the repository's own
    store. Passed by the drivers' rule: the person's alone, never a repository's own, which git reads itself."""
    repo = _as_the_person(monkeypatch, tmp_path, "[lfs]\n\tstorage = /elsewhere/lfs\n")
    assert layer._theirs(repo, trust=True)[0].get("lfs.storage") == "/elsewhere/lfs"
    _git(repo, "config", "lfs.storage", "own")
    layer._asked.cache_clear()
    assert "lfs.storage" not in layer._theirs(repo, trust=True)[0]


@pytest.mark.skipif(os.name == "nt" or on_path("git-lfs") is None, reason="needs git-lfs, and its install as tested")
def test_a_rehashed_lfs_file_is_stored_once_in_the_persons_store(tmp_path, monkeypatch) -> None:
    """Phase 39, measured: with the person's `lfs.storage` unread, `git status` under adk-spec stored a second copy
    of a touched file in the repository's own `.git/lfs/objects`, where the person's own git stored none."""

    store = tmp_path / "store"
    repo = _as_the_person(monkeypatch, tmp_path, f"[lfs]\n\tstorage = {store}\n")
    for argv in (["lfs", "install"], ["lfs", "track", "*.bin"]):
        _as_them(repo, *argv)
    (repo / "big.bin").write_bytes(os.urandom(1 << 20))
    for argv in (["add", "-A"], ["commit", "-qm", "two"]):
        _as_them(repo, *argv)
    os.utime(repo / "big.bin", (0, 0))
    assert git(repo, "status", "--porcelain") == ""
    assert not list((repo / ".git" / "lfs" / "objects").rglob("*")), "no second copy in the repository's own store"


@pytest.mark.skipif(os.name == "nt", reason="the filter is a POSIX program")
def test_a_repositorys_own_driver_outranks_the_persons_in_another_accounts_checkout(tmp_path, monkeypatch) -> None:
    """Phase 39's last cleanup review: adk-spec trusts the repository it runs in, whoever owns it, but the person's
    git asked for their config did not, saw no repository, listed none of its own settings, and passed theirs over
    the repository's again. Asked with the same trust."""
    repo = _as_the_person(monkeypatch, tmp_path, UPPER)
    _git(repo, "config", "filter.up.clean", "cat")
    (repo / ".gitattributes").write_text("*.txt filter=up\n", encoding="utf-8")
    os.utime(repo / "a.txt", (0, 0))
    real = layer.run
    monkeypatch.setattr(
        layer, "run", lambda argv, *, env, **kw: real(argv, env={**env, "GIT_TEST_ASSUME_DIFFERENT_OWNER": "1"}, **kw)
    )
    assert git(repo, "status", "--porcelain") == "?? .gitattributes\n"


@pytest.mark.skipif(os.name == "nt" or on_path("git-lfs") is None, reason="needs git-lfs, and its install as tested")
@pytest.mark.parametrize("scope", [(), ("--local",)], ids=["the persons", "the repositorys own"])
def test_an_untracked_file_is_diffed_with_no_filter_of_the_persons(
    tmp_path, monkeypatch, scope: tuple[str, ...]
) -> None:
    """Phase 39's xhigh code review: `git diff --no-index` ran the person's Git LFS filter on each untracked file, which
    stored a copy in their LFS store where their own `git status` stores none, and showed the file as a pointer. An
    untracked file has nothing stored to be hashed as: it is diffed as it was before phase 39."""

    repo = _as_the_person(monkeypatch, tmp_path, "")
    for argv in (["lfs", "install", *scope], ["lfs", "track", "*.bin"]):  # the code review: the repository's own too
        _as_them(repo, *argv)
    _git(repo, "add", ".gitattributes")
    _git(repo, "commit", "-qm", "two")
    (repo / "new.bin").write_bytes(b"new\n")
    shown, _ = diffs(repo, head(repo), exclude=())
    assert "+new" in shown and "git-lfs.github.com/spec" not in shown
    assert not list((repo / ".git" / "lfs" / "objects").rglob("*")), "nothing stored for a file git does not track"


@pytest.mark.skipif(os.name == "nt", reason="the filter is a POSIX program")
def test_an_untracked_file_is_diffed_through_no_filter_the_repository_sets_either(tmp_path, monkeypatch) -> None:
    """Phase 39's last code review: only the person's drivers were left out of an untracked file's diff, and one the
    repository sets itself, as plain `nbstripout --install` does in `.git/config` and `.git/info/attributes`, still
    ran on it. Every driver git knows is switched off there: an empty program is none."""
    repo = _as_the_person(monkeypatch, tmp_path, "")
    _git(repo, "config", "filter.strip.clean", "tr a-z A-Z")
    (repo / ".git" / "info" / "attributes").write_text("*.nb filter=strip\n", encoding="utf-8")
    (repo / "new.nb").write_text("untracked lower\n", encoding="utf-8")
    shown, _ = diffs(repo, head(repo), exclude=())
    assert "+untracked lower" in shown


def test_diffs_that_share_a_record_of_untracked_files_read_them_once(tmp_path, monkeypatch) -> None:
    """Found by the audit of 23 December: `status` and `validate` diffed the untracked files once for each verified
    change, each time the same text: with six such changes and forty new files, 278 git processes. Given one record
    for the command, the second diff reads them from it, and says the same."""
    first = repository(tmp_path, {"a.py": "x = 1\n"})
    (tmp_path / "new.py").write_text("y = 2\n", encoding="utf-8")
    second = repository(tmp_path, {"b.py": "z = 3\n"})
    (tmp_path / "later.py").write_text("w = 4\n", encoding="utf-8")
    calls = []
    real = layer.git

    def counted(root, *args, **held):
        calls.append(args)
        return real(root, *args, **held)

    monkeypatch.setattr(layer, "git", counted)
    record: layer.Untracked = {}
    one = diffs(tmp_path, first, exclude=(), untracked=record)
    two = diffs(tmp_path, second, exclude=(), untracked=record)
    assert sum("--no-index" in args for args in calls) == 1, "the second read the record"
    assert two == diffs(tmp_path, second, exclude=()) and "later.py" in one[0] and "later.py" in two[0]


def test_the_files_a_pull_request_changes_are_read_from_where_it_parts_from_its_base(tmp_path) -> None:
    first = repository(tmp_path, {"a.py": "x = 1\n", "b.py": "y = 1\n"})
    _git(tmp_path, "branch", "base", first)
    repository(tmp_path, {"a.py": "x = 2\n"})
    (tmp_path / "c.py").write_text("z = 1\n", encoding="utf-8")
    assert layer.changed_from(tmp_path, "base") == frozenset({"a.py"})
    assert layer.changed_from(tmp_path, "no-such-branch") is None
