"""The `.spec` tree: where each file is, and each file read into the domain's types or written from them.

    .spec/
      config.toml                       the workspace's settings
      constitution.md                   the rules every change follows
      specs/<capability>/spec.md        the living spec of one capability
      changes/<id>/change.json          a change's state
      changes/<id>/brief.md, design.md, tasks.md
      changes/<id>/specs/<capability>/spec.md   the change's delta for one capability

A file off its grammar is a finding with its path and line, never an exception: one bad file does not hide what the
others show. The state file is the code's own, so one that does not read as it was written is refused by name.
"""

from __future__ import annotations

import contextlib
import os
import shutil
from collections.abc import Callable, Collection, Iterable, Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path

from pydantic import ValidationError

from ..domain.brief_md import parse_brief
from ..domain.check import coverage_of
from ..domain.delta_md import changed_ids, parse_delta
from ..domain.ids import REQ_ID, slug_problem
from ..domain.lessons_md import TEMPLATE as LESSONS_TEMPLATE
from ..domain.lessons_md import learned
from ..domain.lifecycle import approval_files, owes_design
from ..domain.model import Change, ChangeState, Finding, GrammarError, Spec, Tier
from ..domain.spec_md import parse_spec, render_spec
from ..domain.tasks_md import parse_tasks
from ..domain.validate import UNREAD, finding, validate_change
from .config import DEFAULT, Config, load_config
from .files import NotTextError, read_text, write_all, write_text
from .paths import PathError, inside, refuse_links

ROOT_NAME = ".spec"
CONFIG, CONSTITUTION, SPECS, CHANGES = "config.toml", "constitution.md", "specs", "changes"
#: A repository's profile, written by `init` from a reading of its code: no part of any approval.
PROFILE = "profile.md"
#: What every draft of the workspace follows: written by people, and by adk-spec for what a gate sent back.
LESSONS = "lessons.md"
STATE_FILE, BRIEF_FILE, DESIGN_FILE, TASKS_FILE, SPEC_FILE = (
    "change.json",
    "brief.md",
    "design.md",
    "tasks.md",
    "spec.md",
)
#: The folder of a change's generated reports, which no approval fingerprints.
REPORTS = "reports"
#: The approver's view of a change, under its `reports/`.
REVIEW = "review.md"
#: What a verification left to do, under its `reports/`.
REMAINING = "remaining.md"
#: What a reviewer of the pull request reads, under its `reports/`.
SUMMARY = "summary.md"
#: The lines `verify` proved each requirement with: in a change's folder, then beside each living spec.
EVIDENCE = "evidence.md"
#: An entry for each archived change, in `.spec/`.
CHANGELOG = "changelog.md"
#: What a reading of the repository's code found for a change. Supporting material: no approval covers it.
CONTEXT_FILE = "context.md"
#: The writer's lock, and the marker a run makes while it takes over a lock left behind: a run's own, ignored by git.
LOCK, TAKING = ".lock", ".lock.taking"
#: What `adk-spec init` writes: the sections teams have found a constitution useful for.
CONSTITUTION_TEXT = """\
# Constitution

Version: 1

The rules every change in this repository follows. Keep it short, and give each rule its reason.

## Scope

## Domain context

## Technology and versions

## Coding standards

## Repository structure
"""


class WorkspaceError(ValueError):
    """The workspace cannot do what was asked: one sentence for the person."""


@dataclass(frozen=True)
class LoadedChange:
    """A change read from its folder, and the faults of the files that did not read, their paths relative to it."""

    change: Change
    problems: list[Finding]


def findings_of(loaded: LoadedChange, living: Mapping[str, Spec], unreadable: Collection[str] = ()) -> list[Finding]:
    """Everything a change shows: the faults of its files, then what the validator finds in the ones that read. A
    file that did not read is not also reported as missing. `unreadable` names the capabilities whose living spec is
    there and does not read: a delta on one cannot be checked, and is said so once, never taken for a delta that
    creates the capability."""
    unread = {problem.path or "" for problem in loaded.problems}
    blind = {
        f"{SPECS}/{capability}/{SPEC_FILE}": capability
        for capability in unreadable
        if capability in loaded.change.deltas
    }
    found = list(loaded.problems)
    found += [
        finding(
            "delta.living-unreadable",
            f"The living spec of `{capability}` does not read, so this delta cannot be checked. Fix that spec first: "
            "`adk-spec validate` names its fault.",
            path=path,
        )
        for path, capability in sorted(blind.items())
    ]
    for held in validate_change(loaded.change, living):
        if held.path in blind:
            continue
        # A file that did not read is not also missing: a finding about it, or about the folder it stands in, waits.
        if held.path and any(path == held.path or path.startswith(f"{held.path}/") for path in unread):
            continue
        found.append(held)
    # With any living spec or one of the change's own deltas unread, what a task may name is unknown: a task may
    # serve a requirement of a capability the change does not touch.
    if not unreadable and not any(path.startswith(f"{SPECS}/") for path in unread):
        found += coverage_of(loaded.change, living)
    return found


class Workspace:
    """One repository's `.spec` tree."""

    def __init__(self, root: Path) -> None:
        #: The folder that holds `.spec`.
        self.root = root

    @property
    def home(self) -> Path:
        return self.root / ROOT_NAME

    @classmethod
    def find(cls, start: Path) -> Workspace:
        """The workspace `start` is in: the nearest folder at or above it that holds `.spec`. `PathError` where that
        tree is a link or holds one, before any command reads it: `refuse_links`, which passes over Emacs' lock."""
        passed = ""
        for folder in (start, *start.parents):
            home = folder / ROOT_NAME
            if not (home.is_dir() or home.is_symlink() or home.is_junction()):
                continue
            if _is_home(folder):  # holds no workspace: one made before phase 36 is passed over, and named
                passed = f": {home} is passed over, as your home folder holds none"
                continue
            refuse_links(home)
            return cls(folder)
        raise WorkspaceError(
            f"no {ROOT_NAME} folder at or above {start}{passed}. Run `adk-spec init` in the repository's root"
        )

    @classmethod
    def init(cls, repo: Path) -> Workspace:
        """The tree made under `repo`, which must hold none yet, and not be the home folder."""
        if _is_home(repo):
            raise WorkspaceError(f"{repo} is your home folder. Run `adk-spec init` in a repository's root")
        workspace = cls(repo)
        if workspace.home.exists(follow_symlinks=False):  # a dangling link too: written through, it leads elsewhere
            raise WorkspaceError(f"{workspace.home} is already there. Nothing was changed")
        made = {CONFIG: DEFAULT, CONSTITUTION: CONSTITUTION_TEXT, LESSONS: LESSONS_TEMPLATE}
        made[".gitignore"] = f"{LOCK}\n{TAKING}\n"
        write_all({workspace.home / name: text for name, text in made.items()})
        for folder in (SPECS, CHANGES):
            (workspace.home / folder).mkdir()
        return workspace

    def shown(self, path: Path) -> str:
        """`path` as a person reads it: from the repository's root, with forward slashes on every system."""
        return path.relative_to(self.root).as_posix()

    def config(self) -> Config:
        return load_config(self.home / CONFIG)

    def _holding(self, folder: Path, file: str) -> list[str]:
        """The sorted names of the folders in `folder` that hold `file`."""
        return _listed(folder, file)[0]

    def capabilities(self) -> list[str]:
        return self._holding(self.home / SPECS, SPEC_FILE)

    def changes(self) -> list[str]:
        return self._holding(self.home / CHANGES, STATE_FILE)

    def specs(self) -> tuple[dict[str, Spec], list[Finding]]:
        """Every living spec that reads, by capability, and the faults of the rest, their paths from the root."""
        specs: dict[str, Spec] = {}
        problems: list[Finding] = []
        for capability in self.capabilities():
            path = self.home / SPECS / capability / SPEC_FILE
            if why := slug_problem(capability):
                problems.append(_misnamed(why, self.shown(path)))
                continue
            spec = _read(path, parse_spec, self.shown(path), problems)
            if spec is None:
                continue
            if spec.capability != capability:
                problems.append(_misplaced(spec.capability, capability, self.shown(path)))
            else:
                specs[capability] = spec
        return specs, problems

    def write_specs(
        self, specs: Mapping[str, Spec], *, state: ChangeState | None = None, files: Mapping[str, str] | None = None
    ) -> None:
        """Each spec written in its canonical form and, where given, a change's state and other `files` beside them,
        each by its path from `.spec/`: every file, or none, as far as the file system allows."""
        written = {
            inside(self.home, SPECS, capability, SPEC_FILE): render_spec(spec) for capability, spec in specs.items()
        }
        if state is not None:
            written[inside(self.home, CHANGES, state.id, STATE_FILE)] = state.model_dump_json(indent=2)
        for path, text in (files or {}).items():
            written[inside(self.home, *path.split("/"))] = text
        write_all(written)

    def writable(self, *parts: str) -> bool:
        """Whether `write_specs` may hold a file of `.spec/` by these parts: its path rules refuse a link, or a name
        another file's differs from only by case. Found by the code review: one such stopped the whole archive."""
        try:
            inside(self.home, *parts)
        except PathError:
            return False
        return True

    def _folder(self, change_id: str) -> Path:
        """The folder of an existing change."""
        try:
            folder = inside(self.home, CHANGES, change_id)
        except PathError as exc:
            raise WorkspaceError(f"there is no change `{change_id}`: {exc}") from exc
        if not (folder / STATE_FILE).is_file():
            raise WorkspaceError(f"there is no change `{change_id}`. `adk-spec status --all` lists every change")
        return folder

    def free(self, change_id: str) -> Path:
        """The folder a new change of this name would take. `WorkspaceError` where the name cannot be a change's, or
        something holds it already: a change, or a folder that is none."""
        if why := slug_problem(change_id):
            raise WorkspaceError(f"a change cannot be named so: {why}")
        try:
            folder = inside(self.home, CHANGES, change_id)
        except PathError as exc:
            raise WorkspaceError(f"a change cannot be named so: {exc}") from exc
        if folder.exists():
            raise WorkspaceError(f"the change `{change_id}` exists already")
        return folder

    def names_held(self) -> list[str]:
        """Every name under `changes/`, a change's or not: none of them is free for a new change."""
        folder = self.home / CHANGES
        return sorted(entry.name for entry in folder.iterdir()) if folder.is_dir() else []

    def new_change(self, change_id: str, tier: Tier, files: Mapping[str, str] | None = None) -> Path:
        """A new draft change's folder, holding its state file and `files`, each by its path in the folder: a person's
        to fill, so none is recorded as drafted, and filling it asks for no lesson (the code review of phase 26)."""
        state = ChangeState(id=change_id, tier=tier, needs_design=owes_design(tier))
        return self.write_change(state, files or {}, record=False)

    def taken(self, specs: Mapping[str, Spec]) -> set[str]:
        """Every requirement ID that is spoken for: in a living spec of `specs`, retired there, or spelled in a
        delta of an open change. A new requirement is numbered past all of its capability's, so two open changes
        never share one, in a capability a spec holds or in one they both create.

        A delta is read as text, not parsed: one that is off its grammar, mid-edit, still holds the IDs it adds."""
        taken = {held.id for spec in specs.values() for held in (*spec.requirements, *spec.retired)}
        for _change_id, text in self._open_deltas():
            taken.update(spelled.group(0) for spelled in REQ_ID.finditer(text))
        return taken

    def touching(self, change_id: str) -> dict[str, list[str]]:
        """Each requirement another open change modifies or removes, and those changes, sorted. A delta is read as
        text, as `taken` reads it, but an ID counts only as a requirement's heading under the MODIFIED or REMOVED
        section: one a statement mentions is not changed by it."""
        held: dict[str, set[str]] = {}
        changes = set(self.changes())  # a folder that holds none is never archived, and stops no change's archive
        for other, text in self._open_deltas():
            if other != change_id and other in changes:
                for req_id in changed_ids(text):
                    held.setdefault(req_id, set()).add(other)
        return {req_id: sorted(others) for req_id, others in held.items()}

    def _open_deltas(self) -> Iterator[tuple[str, str]]:
        """Each delta of each change not archived, as text, with its change: one that is off its grammar, mid-edit,
        still holds its IDs. A change whose state does not read is taken to be open, so its IDs are never handed out
        twice; a delta that will not open stops the command (found by the code review: its IDs went free)."""
        for change_id in self.names_held():
            folder = self.home / CHANGES / change_id
            try:  # a folder that holds no state is taken to be open too (phase 36, from OpenSpec 09a999b)
                archived = self._state(folder, change_id).status == "archived"  # history grows, and is not read
            except WorkspaceError:
                archived = False
            if archived:
                continue
            for capability in self._holding(folder / SPECS, SPEC_FILE):
                yield (
                    change_id,
                    (folder / SPECS / capability / SPEC_FILE).read_bytes().decode("utf-8", errors="replace"),
                )

    def unread(self, change_id: str | None = None) -> list[Finding]:
        """What stands where a command looks and none reads: a name under the living `specs/` that is no folder
        holding `spec.md`, and one under `changes/` that is no folder holding `change.json`; or, given a change, one
        under its `specs/` (phase 36, from OpenSpec 09a999b and e01ed07). A name with a leading dot, `.gitkeep` say, is
        passed over. `validate` alone says them: a stray is no fault of a file that is read, and every command that
        reads a folder stops on such a fault (the code review of phase 36: a `README.md` stopped `rebase`)."""
        specs = self._folder(change_id) / SPECS if change_id else self.home / SPECS
        found = [_unread_spec(self.shown(specs / name)) for name in _listed(specs, SPEC_FILE)[1]]
        if change_id:
            return found
        return found + [
            finding(
                "change.unread",
                f"No command reads it: a change is a folder of {CHANGES}/ holding {STATE_FILE}. Restore its "
                f"{STATE_FILE}, or move it out of {CHANGES}/.",
                path=self.shown(self.home / CHANGES / name),
            )
            for name in _listed(self.home / CHANGES, STATE_FILE)[1]
        ]

    def _placed(self, folder: Path, files: Mapping[str, str]) -> dict[Path, str]:
        """Each of `files` by the path it takes in `folder`. `WorkspaceError` for a path that leaves it."""
        try:
            return {inside(folder, *path.split("/")): text for path, text in files.items()}
        except PathError as exc:
            raise WorkspaceError(f"the change cannot be written: {exc}") from exc

    def write_change(self, state: ChangeState, files: Mapping[str, str], *, record: bool = True) -> Path:
        """A new change made whole: its folder, each of `files` by its path in the folder, and its state, written
        as one set, each file recorded as drafted where `record`. Where the write fails the folder is removed again,
        so no half-made change is left."""
        folder = self.free(state.id)
        texts = self._placed(folder, files)
        drafted = state.model_copy(update={"drafted": approval_files(files) if record else {}})
        texts[folder / STATE_FILE] = drafted.model_dump_json(indent=2)
        try:
            write_all(texts)
        except BaseException:
            shutil.rmtree(folder, ignore_errors=True)
            raise
        return folder

    def rewrite_change(self, state: ChangeState, files: Mapping[str, str], gone: Iterable[str] = ()) -> Path:
        """An existing change written anew: each of `files` by its path in its folder, and its state, as one set;
        then each of `gone` taken out, and its folder with it where nothing else is left in it, a delta of a
        capability a revision no longer touches. Each file of `files` is recorded as drafted. Its folder."""
        folder = self._folder(state.id)
        texts = self._placed(folder, files)
        gone = list(gone)
        held = {name: mark for name, mark in state.drafted.items() if name not in gone}
        drafted = {**held, **approval_files(files)}
        texts[folder / STATE_FILE] = state.model_copy(update={"drafted": drafted}).model_dump_json(indent=2)
        write_all(texts)
        for path in self._placed(folder, dict.fromkeys(gone, "")):
            path.unlink(missing_ok=True)
            with contextlib.suppress(OSError):  # a folder that holds something else stays
                path.parent.rmdir()
        return folder

    def write_into(self, change_id: str, files: Mapping[str, str]) -> list[Path]:
        """Each of `files` written into an existing change's folder, by its path there, as one set."""
        texts = self._placed(self._folder(change_id), files)
        write_all(texts)
        return list(texts)

    def write_report(self, change_id: str, name: str, text: str) -> Path:
        """A generated report of a change, under its `reports/` folder: written whole, replacing the one before."""
        return self.write_into(change_id, {f"{REPORTS}/{name}": text})[0]

    def drop(self, change_id: str, path: str) -> None:
        """A file adk-spec generated in a change's folder removed, where there is one: what it said no longer holds.
        One that will not go, held open on Windows, is left: found by the code review, its refusal lost a
        verification paid for and not yet recorded."""
        with contextlib.suppress(OSError, PathError):  # through a link, refused: found by a review, as a write is
            inside(self._folder(change_id), *path.split("/")).unlink(missing_ok=True)

    def learn(self, sent_back: Iterable[tuple[str, str]]) -> None:
        """Each of `sent_back`, a stage and a problem its gate sent back that the next try fixed, noted in the lessons
        file, which is made where there is none. Where nothing is learned, nothing is written."""
        path = self.home / LESSONS
        held = read_text(path) if path.is_file() else LESSONS_TEMPLATE
        if (after := learned(held, sent_back)) != held:
            self.write_home(LESSONS, after)

    def drafted(self, section: str) -> bool:
        """`section` added at the end of the constitution, only while it is exactly the template `init` wrote:
        whether it was. A constitution a person wrote in is theirs, and never written to."""
        path = self.home / CONSTITUTION
        if not section or read_text(path) != CONSTITUTION_TEXT:
            return False
        write_text(path, CONSTITUTION_TEXT.rstrip("\n") + "\n\n" + section)
        return True

    def write_home(self, name: str, text: str) -> Path:
        """A file of the `.spec` tree's own, beside the constitution, written whole: where it is."""
        path = inside(self.home, name)
        write_text(path, text)
        return path

    def save_state(self, state: ChangeState, *, files: Mapping[str, str] | None = None) -> list[Path]:
        """A change's state written, with `files` of its folder, by their paths there, as one set: all, or none as
        far as the file system allows. The paths of `files` as written."""
        texts = self._placed(self._folder(state.id), files) if files else {}
        written = list(texts)
        texts[inside(self.home, CHANGES, state.id, STATE_FILE)] = state.model_dump_json(indent=2)
        write_all(texts)
        return written

    def _state(self, folder: Path, change_id: str) -> ChangeState:
        """A change's state file alone. `WorkspaceError` where it does not read, or names another change."""
        try:
            state = ChangeState.model_validate_json(read_text(folder / STATE_FILE))
        except (NotTextError, OSError) as exc:  # found by the code review: UTF-16, as PowerShell 5.1's `>` writes
            raise WorkspaceError(f"{self.shown(folder / STATE_FILE)} does not read: {exc}") from exc
        except ValidationError as exc:
            shown = self.shown(folder / STATE_FILE)
            # A field it does not know is a newer adk-spec's: ignored, it would be dropped by the next save.
            if unknown := [error for error in exc.errors() if error["type"] == "extra_forbidden"]:
                held = ".".join(str(part) for part in unknown[0]["loc"])
                raise WorkspaceError(
                    f"{shown} was written by a newer adk-spec: it holds `{held}`, which this one does not know. "
                    "upgrade adk-spec to read it"
                ) from exc
            first = exc.errors()[0]
            where = ".".join(str(part) for part in first["loc"]) or "the file"
            raise WorkspaceError(f"{shown} does not read: `{where}`: {first['msg']}") from exc
        if state.id != change_id:  # a renamed or copied folder: each save would go to the other change's file
            raise WorkspaceError(
                f"{self.shown(folder / STATE_FILE)} names the change `{state.id}`, and its folder is `{change_id}`. "
                "Make the two the same"
            )
        return state

    def state(self, change_id: str) -> ChangeState:
        """A change's state file alone, read before anything else of it is: enough to pass an archived change over."""
        return self._state(self._folder(change_id), change_id)

    def load_change(self, change_id: str) -> LoadedChange:
        """The change read from its folder. `WorkspaceError` where there is none, or its state file does not read."""
        folder = self._folder(change_id)
        state = self._state(folder, change_id)
        problems: list[Finding] = []
        raw = _read(folder / BRIEF_FILE, str, BRIEF_FILE, problems) if (folder / BRIEF_FILE).is_file() else None
        brief = _parsed(raw, parse_brief, BRIEF_FILE, problems) if raw is not None else None
        tasks = (
            _read(folder / TASKS_FILE, parse_tasks, TASKS_FILE, problems) if (folder / TASKS_FILE).is_file() else None
        )
        deltas = {}
        for capability in self._holding(folder / SPECS, SPEC_FILE):
            shown = f"{SPECS}/{capability}/{SPEC_FILE}"
            if why := slug_problem(capability):
                problems.append(_misnamed(why, shown))
                continue
            delta = _read(folder / SPECS / capability / SPEC_FILE, parse_delta, shown, problems)
            if delta is None:
                continue
            if delta.capability != capability:
                problems.append(_misplaced(delta.capability, capability, shown))
            else:
                deltas[capability] = delta
        design = _read(folder / DESIGN_FILE, str, DESIGN_FILE, problems) if (folder / DESIGN_FILE).is_file() else None
        change = Change(state=state, brief=brief, brief_raw=raw, deltas=deltas, tasks=tasks, design=design)
        return LoadedChange(change, problems)

    def approval_texts(self, change_id: str) -> dict[str, str]:
        """The text of each file an approval covers, by its path in the change's folder."""
        folder = self._folder(change_id)
        paths = [BRIEF_FILE, DESIGN_FILE, TASKS_FILE]
        paths += [f"{SPECS}/{capability}/{SPEC_FILE}" for capability in self._holding(folder / SPECS, SPEC_FILE)]
        return {path: _text_or_bytes(folder / path) for path in paths if (folder / path).is_file()}


def _text_or_bytes(path: Path) -> str:
    """A file's text for a fingerprint. One that is not UTF-8 is read with its bad bytes replaced: the loader names
    its fault as a finding, and its fingerprint must not stop every other change from being read."""
    try:
        try:
            return read_text(path)
        except NotTextError:
            return path.read_bytes().decode("utf-8", errors="replace")
    except OSError as exc:  # found by the fourth audit: one file that would not open stopped every command
        return f"(the file could not be opened: {exc.strerror or exc})"


def _is_home(folder: Path) -> bool:
    """Whether `folder` is the person's home folder, which holds no workspace: the skill written there is one their
    assistant loads in every project, and every repository below would find it (phase 36, from OpenSpec ee9038a).
    The same folder however it is spelled: `resolve` keeps the letter case typed, which macOS and Windows do not
    tell apart (the code review of phase 36). `expanduser` never raises where `Path.home` may."""
    try:
        return os.path.samefile(folder, os.path.expanduser("~"))
    except OSError:  # one that is not there is no home
        return False


def _listed(folder: Path, file: str) -> tuple[list[str], list[str]]:
    """The sorted names in `folder`: the folders that hold `file`, and the rest, which no command reads, but a name with
    a leading dot, `.gitkeep` say."""
    if not folder.is_dir():
        return [], []
    held, strays = [], []
    for entry in sorted(folder.iterdir()):
        if (entry / file).is_file():
            held.append(entry.name)
        elif not entry.name.startswith("."):
            strays.append(entry.name)
    return held, strays


def _unread_spec(shown: str) -> Finding:
    return finding(
        "spec.unread",
        f"No command reads it: a spec is <capability>/{SPEC_FILE}. Move it there, or out of {SPECS}/.",
        path=shown,
    )


def _misnamed(why: str, shown: str) -> Finding:
    return finding("spec.folder-bad-name", f"The folder cannot name a capability: {why}. Rename it.", path=shown)


def _misplaced(titled: str, folder: str, shown: str) -> Finding:
    return finding(
        "spec.folder-mismatch",
        f"The file is titled for `{titled}` and stands in the folder `{folder}`. Make the two the same.",
        path=shown,
    )


def _read[T](path: Path, parse: Callable[[str], T], shown: str, problems: list[Finding]) -> T | None:
    """`path` read and parsed, or None with its fault added to `problems`."""
    try:
        text = read_text(path)
    except NotTextError as exc:
        problems.append(finding(UNREAD, str(exc), path=shown))
        return None
    except OSError as exc:  # held open by another program, or a cloud placeholder: one file, not every change
        problems.append(finding(UNREAD, f"the file could not be opened: {exc.strerror or exc}", path=shown))
        return None
    return _parsed(text, parse, shown, problems)


def _parsed[T](text: str, parse: Callable[[str], T], shown: str, problems: list[Finding]) -> T | None:
    try:
        return parse(text)
    except GrammarError as exc:
        problems.append(finding("syntax", f"{exc.message}.", path=shown, line=exc.line))
        return None
