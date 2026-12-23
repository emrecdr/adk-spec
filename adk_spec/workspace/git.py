"""Read-only git, run as a program and never through a shell.

Ported from the reference project's collector (`adk_review/collect/git.py`): the part that starts git, and nothing
of what it gathers. What that project measured, each before it was fixed, is why each rule is here:

- Git is started by its full path, found among PATH's absolute entries. Windows looks in the current folder first,
  and the current folder can be the checkout being read, whose own `git.exe` must never run.
- Its environment is the caller's with every `GIT_*` variable left out, and no config but the repository's own, what
  is fixed here, and three parts of the person's own: the file of what they ignore everywhere, their filter drivers
  and Git LFS's store (phase 39), each passed only where the repository does not set it itself. `GIT_DIR` read
  another repository under the requested folder's name; `GIT_DIFF_OPTS=-u0` took every context line out of a diff;
  a person's `core.fsmonitor` started a program beside a diff.
- Every call has a timeout. On Windows `git.exe` runs the real git as its child, which holds the output open, so
  the whole process tree is stopped before the output is read to its end.

Only verbs that read are used here, and `GIT_OPTIONAL_LOCKS=0` keeps even those from refreshing the index. A filter
of the person's runs as their own git would run it: Git LFS's stores what it cleans in their LFS store, as their own
`git status` does.
"""

from __future__ import annotations

import functools
import os
import re
from collections.abc import Iterable, Iterator, Sequence
from pathlib import Path

from ..domain.verify import parts_of_diff
from .layout import ROOT_NAME
from .process import Completed, TimedOut, on_path, run
from .skill import PLACES

#: How long one git command may run, in seconds.
GIT_TIMEOUT_S: float = 30
#: What a stage may be given of a diff, in characters. A diff past it is refused, never cut: half a diff would be
#: judged as the whole.
DIFF_MAX_CHARS = 200_000
#: Past this many files that git neither tracks nor ignores, a diff is refused: a virtual environment or a build
#: folder nobody ignored would be read file by file as new work.
UNTRACKED_MAX = 500
#: Past this many bytes of files git neither tracks nor ignores, a diff is refused by their size, before each is
#: diffed and held whole: four times what a stage may be given, as such a diff is refused once read anyway.
UNTRACKED_MAX_BYTES = 4 * DIFF_MAX_CHARS
#: Settings that change what git prints, reads or runs, fixed for every call. Set through the environment, they
#: outrank every config file, the repository's own included.
_SETTLED = {
    "core.fsmonitor": "false",
    "core.attributesFile": os.devnull,
    "core.autocrlf": "input",
    "core.quotePath": "false",
    "core.precomposeUnicode": "false",
    "diff.suppressBlankEmpty": "false",
    "diff.noprefix": "false",  # a diff's paths are read by their `a/` and `b/`
    "diff.mnemonicPrefix": "false",
}
_PLAIN = ("--no-color", "--no-ext-diff", "--no-textconv")
#: The folder's own files, without this package's tree, the skill `init` writes or the copy the README names: a
#: pathspec git reads from the folder it runs in. Found by the code review: listed with the code, the skill's rules
#: read as the code's own.
_LEFT_OUT = tuple(f":(exclude,icase){path}" for path in (ROOT_NAME, *("/".join(parts[:-1]) for parts, _ in PLACES)))


class GitError(Exception):
    """git could not answer: a reason to say, never an empty answer to read."""


def _environment(root: Path, trust: bool = True, *, filtered: bool = True) -> dict[str, str]:
    env = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
    env |= {"LC_ALL": "C", "LANGUAGE": ""}  # git's messages as written, whatever the person's language
    env |= {"GIT_NO_LAZY_FETCH": "1", "GIT_NO_REPLACE_OBJECTS": "1", "GIT_OPTIONAL_LOCKS": "0"}
    env |= {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_ATTR_NOSYSTEM": "1"}
    env |= {"GIT_TERMINAL_PROMPT": "0"}
    # With a person's own config unread, so is their list of safe folders: the repository adk-spec runs in is
    # trusted, whoever owns it. Git asks about the repository's top, not about the folder a command runs in. Another
    # repository a change names is not: git's own check of who owns it holds, so on a shared machine another
    # account's repository is not opened, and nothing of its config runs.
    settled = dict(_SETTLED)
    if trust:
        settled["safe.directory"] = _safe_directory(top(root))
    # And so are the parts of it `_THEIRS` names, which are read and passed on (phase 39). Its filters, and every other
    # driver git knows, the repository's own too, run only where git hashes a file it tracks, which has a stored form
    # to match: one it does not track has none, and Git LFS's filter stored a copy of each, where the person's own
    # `git status` stores none (its xhigh code reviews). An empty program is none.
    theirs, drivers = _theirs(root, trust=trust)
    settled |= theirs
    for name in () if filtered else sorted(drivers):
        settled |= {f"filter.{name}.{part}": "" for part in ("clean", "smudge", "process")}
        settled[f"filter.{name}.required"] = "false"
    env["GIT_CONFIG_COUNT"] = str(len(settled))
    for at, (key, value) in enumerate(settled.items()):
        env[f"GIT_CONFIG_KEY_{at}"], env[f"GIT_CONFIG_VALUE_{at}"] = key, value
    return env


def top(root: Path) -> Path:
    """The top of the repository `root` is in, found without asking git: the nearest folder at or above it that
    holds `.git`. `root` itself where none does."""
    return next((folder for folder in (root, *root.parents) if (folder / ".git").exists()), root)


#: What locates a person's own git config: their homes, and the variables that name its files.
_PERSON = ("HOME", "USERPROFILE", "XDG_CONFIG_HOME", "GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_NOSYSTEM")
#: What of a person's own config is read: the file of what they ignore in every repository; a filter driver's
#: settings, what git runs to store a file and to check it out, and whether it must succeed; and where Git LFS keeps
#: what its clean filter stores, which without it stored a rehashed file a second time in the repository's own store
#: (measured; the owner's, on adk-review's view, amb #860). A plain group, as git reads the pattern too, and POSIX's
#: has no `(?:`.
_THEIRS = re.compile(r"core\.excludesfile|lfs\.storage|filter\..+\.(clean|smudge|process|required)")
#: The scopes a setting is the person's in. One the repository sets itself, local or a worktree's, outranks theirs
#: in their own git, and adk-spec's git reads it as it is.
_OWN = frozenset({"system", "global"})


def _theirs(root: Path, *, trust: bool) -> tuple[dict[str, str], frozenset[str]]:
    """What of a person's own git config this layer reads for git run in `root`, asked of their git in its
    repository once for each place the process has found that config: the file of patterns they ignore in every
    repository; each filter driver, which a repository's attributes name to store a file, Git LFS's among them; and
    Git LFS's store. Left undefined, git read a file's content against what the filter stored, and an unchanged file
    as changed. Never a setting the repository makes itself, which outranks the person's as in their own git, so a
    repository adds no program; `required` kept, a bare one git's true, so a filter that fails is git's refusal,
    never a change; a bare program none (phase 39, agreed with adk-review, amb #842 to #848, and its code review).
    With them, every filter driver git knows there, whichever scope sets it: the ones an untracked file's diff
    switches off."""
    said = _asked(top(root), trust, *(os.environ.get(name, "") for name in _PERSON)).split("\0")
    found: dict[str, tuple[str, str]] = {}
    drivers: set[str] = set()
    for scope, entry in zip(said[0::2], said[1::2], strict=False):  # git's own pattern chose each key
        key, given, value = entry.partition("\n")
        if key.startswith("filter."):
            drivers.add(key.removeprefix("filter.").rpartition(".")[0])
        if given or key.endswith(".required"):
            found[key] = (scope, value if given else "true")  # the last a scope gives is the one git keeps
    return {key: value for key, (scope, value) in found.items() if scope in _OWN}, frozenset(drivers)


def _safe_directory(top: Path) -> str:
    """The repository at `top` as git's `safe.directory` names it: adk-spec's own git and the person's, asked for
    their config, trust it alike (phase 39's last cleanup review: they did not)."""
    return Path(os.path.realpath(top)).as_posix()


@functools.cache
def _asked(top: Path, trust: bool, *_finding: str) -> str:
    """Every setting `_THEIRS` names, with its scope, as the person's own git reads them in the repository at `top`:
    their environment, the variables that name its files kept, an `[include]` followed and an `includeIf` matched
    against that repository (phase 39's reviews: a driver in an included file, or one for a folder, was missed); and
    the repository trusted as adk-spec's own git trusts it, or their git, seeing another account's checkout as none,
    lists none of its settings, and theirs would outrank them (its last cleanup review).
    Nothing where git is not found or refuses: an included file that does not read refuses every command of theirs,
    and every read of their config, as before (probed). A read that does not answer or cannot start is a `GitError`,
    as any call's is, and asked again: kept, it was their having none (a code review, 2026-12-02)."""
    program = on_path("git")
    if program is None:
        return ""
    env = {name: value for name, value in os.environ.items() if not name.startswith("GIT_") or name in _PERSON}
    argv = [
        program,
        *(("-c", f"safe.directory={_safe_directory(top)}") if trust else ()),
        "-C",
        str(top),
        "config",
        "--includes",
        "--show-scope",
        "-z",
        "--get-regexp",
        rf"^({_THEIRS.pattern})$",
    ]
    try:
        done = run(argv, env=env | {"LC_ALL": "C"}, timeout=GIT_TIMEOUT_S)
    except (OSError, TimedOut) as exc:  # said, never kept as their having none (a code review, 2026-12-02)
        raise _refused("config", exc) from None
    return done.stdout.decode("utf-8", "replace") if done.returncode == 0 else ""


def _called(root: Path, *args: str, trust: bool = True) -> Completed[bytes]:
    """One git command in `root`, run to its end whatever its code. `GitError` where git is not found, cannot
    start, or does not answer in time."""
    verb = _verb(args)
    program = on_path("git")
    if program is None:  # Git for Windows can be installed for Git Bash alone
        raise GitError("git is not on PATH. Install git, with its folder among PATH's absolute entries")
    try:
        env = _environment(root, trust, filtered="--no-index" not in args)
        return run([program, "-C", str(root), *args], env=env, timeout=GIT_TIMEOUT_S)
    except (OSError, TimedOut) as exc:
        raise _refused(verb, exc) from None


def _refused(verb: str, exc: OSError | TimedOut) -> GitError:
    """A git call found that did not answer in time, or could not start, as it is said."""
    if isinstance(exc, TimedOut):
        # A filter, Git LFS's say, hashes about a gigabyte in 1.6 s (measured): where git hashes files, one may still
        # be at work (phase 39, and its xhigh code review: a verb that hashes none was told so too).
        hashing = "; a filter, Git LFS's say, may still be hashing" if verb in _HASHING else ""
        return GitError(f"git {verb} did not answer within {GIT_TIMEOUT_S:g} s{hashing}")
    return GitError(f"git {verb} could not start: {exc.strerror or exc}")


#: The verbs that hash a file of the working tree, through the person's filters where they apply.
_HASHING = frozenset({"status", "diff"})


def _verb(args: tuple[str, ...]) -> str:
    return next((arg for arg in args if not arg.startswith("-")), "")


def _refusal(done: Completed[bytes]) -> str:
    """Why git refused, in its own first line. Its advice (`hint: ...`) comes first at times, and is never the
    reason."""
    said = done.stderr.decode("utf-8", "replace").split("\n")
    lines = [line.strip() for line in said if line.strip() and not line.startswith("hint:")]
    return lines[0] if lines else f"exit {done.returncode}"


def git(root: Path, *args: str, ok: tuple[int, ...] = (0,), trust: bool = True) -> str:
    """One git command in `root`: its output as text. `GitError` where git is not found, does not answer in time,
    or ends with a code outside `ok`, with git's own first line as the reason. `trust` off for a repository other
    than the one adk-spec runs in."""
    done = _called(root, *args, trust=trust)
    if done.returncode not in ok:
        raise GitError(f"git {_verb(args)} failed: {_refusal(done)}")
    return done.stdout.decode("utf-8", "replace")


def _answered(root: Path, *args: str, no: tuple[int, ...] = (), trust: bool = True) -> str | None:
    """A question git answers with its output, or with no: an exit code of `no`, or its refusal where `root` is in
    no repository at all. Any other refusal is raised, never read as a no: a repository git will not open, say for
    whose it is, is there."""
    done = _called(root, *args, trust=trust)
    if done.returncode == 0:
        return done.stdout.decode("utf-8", "replace").strip()
    why = _refusal(done)
    if done.returncode in no or "not a git repository" in why:
        return None
    raise GitError(f"git {_verb(args)} failed: {why}")


def is_repository(root: Path, *, trust: bool = True) -> bool:
    """Whether `root` is inside a git work tree."""
    return _answered(root, "rev-parse", "--is-inside-work-tree", trust=trust) == "true"


def changed_from(root: Path, base: str, *, trust: bool = True) -> frozenset[str] | None:
    """The paths under `root`, from it, that the working tree changes since where it parted from `base`: what a pull
    request into `base` changes. None where `base` names no commit here, or shares no history with it."""
    commit = resolves(root, base, trust=trust)
    start = commit and _answered(root, "merge-base", commit, "HEAD", no=(1,), trust=trust)
    if not start:
        return None
    listed = git(root, "diff", *_PLAIN, "--name-only", "--no-renames", "-z", "--relative", start, trust=trust)
    return frozenset(path for path in listed.split("\0") if path)


def resolves(root: Path, ref: str, *, trust: bool = True) -> str | None:
    """The full ID of the commit `ref` names in `root`, or nothing where it names none. A name that starts with a
    hyphen is an option to git and a revision to nobody."""
    if not ref or ref.startswith("-"):
        return None
    return _answered(root, "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}", no=(1,), trust=trust) or None


def committed_text(root: Path, path: str, *, trust: bool = True) -> str | None:
    """`path` as the commit `root` has checked out holds it, or nothing where it holds none or there is no commit: read
    from the commit itself, from `root` as the folder `path` is in (`./`: plain, git reads it from the repository's
    top), and with no byte-order mark, as `files.read_text` reads a file. Found by the code review of phase 20: asked
    of `git status`, a file untracked where status lists none (`status.showUntrackedFiles`), or one the index marks
    unchanged, read as committed."""
    held = _answered(root, "show", f"HEAD:./{path}", no=(128,), trust=trust)
    return None if held is None else held.removeprefix("\ufeff")


def head(root: Path, *, trust: bool = True) -> str | None:
    """The commit checked out in `root`, or nothing: no repository, or no commit yet."""
    return resolves(root, "HEAD", trust=trust)


def committed(
    root: Path, *, suffixes: Sequence[str], names: Iterable[str] = (), trust: bool = True
) -> tuple[str, list[str]] | None:
    """The commit checked out in `root` and its files under `root` ending in one of `suffixes` or named one of `names`
    (a whole file name, at any depth), where those are exactly the commit's: none changed or untracked, and none git is
    told to look past, assume-unchanged or outside a sparse checkout, which `status` does not show (as
    `committed_text` found). Nothing otherwise. What a kept code graph is labelled by (the code review of phase 30)."""
    commit = head(root, trust=trust)
    if commit is None:
        return None
    spec = _here((), within=[*(f":(glob)**/*{one}" for one in suffixes), *(f":(glob)**/{one}" for one in names)])
    if git(root, "status", "--porcelain", "--untracked-files=normal", *spec, trust=trust).strip():
        return None
    tagged = [one for one in git(root, "ls-files", "-v", "-z", *spec, trust=trust).split("\0") if one]
    if any(one[0] == "S" or one[0].islower() for one in tagged):
        return None
    return commit, [one[2:] for one in tagged]


def _here(exclude: Sequence[str], within: Sequence[str] = (".",)) -> tuple[str, ...]:
    """What limits a git command to the files under the folder it runs in, or those of it `within` names: none of
    `.spec/`, and none a person excluded. Each of `exclude` is read as a `.gitignore` reads the common patterns, and
    never as less: `as_globs` says how. Handed to git as written, `*.pem` kept only the top folder's keys out, and
    `vendor/**` nothing of a `Vendor/` on a system where the two are one folder."""
    return ("--", *within, *_LEFT_OUT, *(f":(exclude,glob,icase){one}" for one in as_globs(exclude)))


def as_globs(exclude: Sequence[str]) -> tuple[str, ...]:
    """Each of `exclude` as the globs it is read as, from the workspace's root, as `.gitignore` reads it: one with a
    slash at its start or before its end, as a path from the root; one with none, or with a slash at its end alone,
    at any depth;
    either one as a file, or a folder and all it holds. Matched in either case. What git is handed, and what the
    installed libraries are held to, so that one pattern keeps a path out of both. Found by the third audit: `secrets/`
    was taken for a path from the root, and `config/secrets/b.txt` reached every command."""
    globs: list[str] = []
    for pattern in exclude:
        bare = pattern.removeprefix("/").rstrip("/")
        if not bare:
            continue
        base = bare if "/" in pattern.rstrip("/") else f"**/{bare}"  # a slash at its start anchors it too
        globs += [base] if base.endswith("/**") else [base, f"{base}/**"]
    return tuple(globs)


def _listed(root: Path, *which: str, exclude: Sequence[str], trust: bool = True) -> list[str]:
    listed = git(root, "ls-files", "-z", *which, *_here(exclude), trust=trust)
    return sorted(path for path in listed.split("\0") if path)


def files(root: Path, *, exclude: Sequence[str], trust: bool = True) -> list[str]:
    """Every file under `root` that git tracks or would: nothing it ignores, nothing of `.spec/`, and nothing a
    person excluded. Paths from `root`, with forward slashes. `exclude` has no default, here or in any reader of
    the repository: a caller that forgot it would read what a person asked to keep out, and no test would fail."""
    return sorted(set(_listed(root, "--cached", "--others", "--exclude-standard", exclude=exclude, trust=trust)))


def tracked(root: Path, *, exclude: Sequence[str], trust: bool = True) -> list[str]:
    """Every file under `root` that git tracks, as `files` lists them, less the files it does not track yet: a list
    that leaving a file out of a pull request's own `.gitignore` adds nothing to."""
    return sorted(set(_listed(root, "--cached", exclude=exclude, trust=trust)))


#: How many lines of one file a search gives back.
GREP_A_FILE = 5


def grep(root: Path, term: str, *, exclude: Sequence[str], trust: bool = True) -> list[str]:
    """Each `path:line:text` git finds for `term` among the text files it tracks or would track under `root`:
    nothing it ignores, nothing of `.spec/`, nothing a person excluded, and `GREP_A_FILE` lines of a file at most.
    `term` is a fixed string, never a pattern, its letters matched in either case."""
    asked = ("-n", "-I", "-F", "-i", "--untracked", "--no-color", f"--max-count={GREP_A_FILE}", "-e", term)
    return [line for line in git(root, "grep", *asked, *_here(exclude), ok=(0, 1), trust=trust).split("\n") if line]


def diff(root: Path, base: str, *, exclude: Sequence[str], prefix: str = "", trust: bool = True) -> str:
    """`base` against the working tree under `root`, as a stage is shown it: the first of `diffs`."""
    return diffs(root, base, exclude=exclude, prefix=prefix, trust=trust)[0]


#: The diff of the files git does not track yet, by the root, the exclusions, the prefix and the trust it was read
#: with: what `diffs` reads once for a command that diffs one repository from several bases, `status` and `validate`
#: with several verified changes (the audit of 23 December: the same text read again for each change).
Untracked = dict[tuple[str, tuple[str, ...], str, bool], str]


def diffs(
    root: Path,
    base: str,
    *,
    exclude: Sequence[str],
    prefix: str = "",
    trust: bool = True,
    untracked: Untracked | None = None,
) -> tuple[str, str]:
    """`base` against the working tree under `root`: one unified diff with paths from `root`, a moved file in it as
    a move, as a stage is shown it; and the text the work's fingerprint is taken of, which git's index does not
    move. A file git does not track yet reads as added: new work is new files, and a person may not have added them;
    read once into `untracked`, where one is given, for every diff of the command. `.spec/` is left out. `GitError`
    where `base` names no commit, or too many files are neither tracked nor ignored."""
    commit = resolves(root, base, trust=trust)
    if commit is None:
        raise GitError(f"`{base}` names no commit in {root}")
    # Paths as `a/` and `b/` say, whatever a person's settings say, and under `prefix` for another repository's diff.
    named = (f"--src-prefix=a/{prefix}", f"--dst-prefix=b/{prefix}")
    # Two runs of git, one for each text: a write between them, by a watcher say, is accepted, as one between the
    # verdicts and the fingerprint would be by any single run.
    changed = git(root, "diff", *_PLAIN, "-M", *named, "--relative", commit, *_here(exclude), trust=trust)
    unmoved = git(root, "diff", *_PLAIN, "--no-renames", *named, "--relative", commit, *_here(exclude), trust=trust)
    key = (str(root), tuple(exclude), prefix, trust)
    added = untracked.get(key) if untracked is not None else None
    if added is None:
        added = _added(root, exclude=exclude, named=named, trust=trust)
        if untracked is not None:
            untracked[key] = added
    return changed + added, _settled(unmoved + added)


def _added(root: Path, *, exclude: Sequence[str], named: tuple[str, str], trust: bool) -> str:
    """Each file under `root` git does not track yet, as a diff from nothing. `GitError` where they are too many or
    too large to be read for a diff."""
    new = _listed(root, "--others", "--exclude-standard", exclude=exclude, trust=trust)
    if len(new) > UNTRACKED_MAX:
        raise GitError(
            f"{len(new):,} files under {root} are neither tracked nor ignored. Add them to git, or ignore what is "
            "no source, such as a virtual environment or a build folder"
        )
    sizes = {path: _size(root / path) for path in new}
    if sum(sizes.values()) > UNTRACKED_MAX_BYTES:  # past the limit: what the repository's attributes show as binary
        for path in _binary(root, list(sizes), trust=trust):
            sizes[path] = 0
    if (size := sum(sizes.values())) > UNTRACKED_MAX_BYTES:  # the audit of 25 November, H2
        raise GitError(
            f"{size:,} bytes of files under {root} are neither tracked nor ignored, past what a diff is read for. Add "
            "them to git, or ignore what is no source, such as a data file or a build folder"
        )
    return "".join(
        git(root, "diff", *_PLAIN, *named, "--no-index", "--", "/dev/null", path, ok=(0, 1), trust=trust)
        for path in new
    )


def _binary(root: Path, paths: list[str], *, trust: bool) -> list[str]:
    """Which of `paths` the repository's own `.gitattributes` makes binary, `binary` or `-diff`, so that a diff shows
    each on one line: asked of git where the bytes alone were past the limit (the code review of phase 24), in
    command lines Windows holds (phase 36). `binary` unsets `diff`, so `diff` alone is asked."""
    found: list[str] = []
    for some in _within_a_command_line(paths):
        said = git(root, "check-attr", "-z", "diff", "--", *some, trust=trust).split("\0")
        found += [path for path, value in zip(said[0::3], said[2::3], strict=False) if value == "unset"]
    return found


#: The characters of paths one command line is given: Windows holds 32,767 in all, and git's own settings and each
#: path's quotes and space take a part (phase 36: 500 long paths passed it; its code review: 100 long ones did too).
PATHS_MAX_CHARS = 24_000


def _within_a_command_line(paths: Sequence[str]) -> Iterator[list[str]]:
    """`paths` in runs whose command line Windows holds, however long each path is."""
    some: list[str] = []
    size = 0
    for path in paths:
        if some and size + len(path) + 3 > PATHS_MAX_CHARS:
            yield some
            some, size = [], 0
        some.append(path)
        size += len(path) + 3
    if some:
        yield some


def _size(path: Path) -> int:
    """The bytes a file adds to a diff: what it holds, a link's own; none where it is gone, or where git shows it as
    binary, on one line, as it does a file whose first 8,000 bytes hold a NUL (the cleanup review of phase 24: an
    untracked image was counted whole)."""
    try:
        if path.is_symlink():
            return path.lstat().st_size
        with path.open("rb") as held:
            if b"\0" in held.read(8000):
                return 0
        return path.stat().st_size
    except OSError:
        return 0


def _settled(text: str) -> str:
    """A diff as the work's fingerprint is taken of it: a moved file as a deletion and an addition, no `index` line,
    whose names are as short as the repository allows, and each file's part in order. Found by the fourth audit: a
    new file came after every tracked one until it was added, and a moved file read as a move once it was, so a
    change verified and then committed read as drifted. The diff a stage is shown keeps a move short. Lines are
    broken at a newline alone: `splitlines` breaks at a form feed too, and a line's tail could pass for a header."""
    kept = (
        "\n".join(line for line in part.split("\n") if not line.startswith("index "))
        for _n, part in parts_of_diff(text)
    )
    return "".join(sorted(kept))
