"""The code graph a reading has beside the code: codegraph's (shared with adk-review), built from this repository's
Python files as a reading may be shown them, scrubbed, a key's file listed unread and never read.

The owner, 27 November 2026: use it to cross-check, to validate and to improve the output, never as the only source of
truth about the code. So what it ranks is a hint beside the tree of paths, and what it finds is a lead a stage confirms
by reading: files ranked for a request that no round read, the tests that import the files a reading found, and a
member a statement names that its class defines nowhere. The ranking is codegraph's search for one repository
(`codegraph_rag.repository`), which reads names, comments and docstrings and ranked better on adk-spec's history
(docs/measurements/2026-12-16-codegraph-050.md); adk-spec chooses what it asks, the request without its template."""

from __future__ import annotations

import abc
import builtins
import re
import typing
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass

from codegraph import Graph, Symbol
from codegraph.config import NAMES as CONFIG_NAMES
from codegraph.model import LOCALS, stem_of
from codegraph_rag.repository import Indexed, indexed
from codegraph_rag.repository import ranked as searched
from codegraph_rag.search import question

from ..domain.model import Statement
from ..domain.text import counted, first_of

#: As many files as one round of the reading reads.
RANKED_SHOWN = 12
#: The files a plan is told the reach of, and how many importers and tests of each are named.
REACH_FILES = 8
REACH_NAMED = 5
#: How many undefined members the review is told of.
UNDEFINED_SAID = 8
#: How many words a span between backticks holds at most to be read as code, as `make test` is.
CODE_WORDS = 3
#: Past this much Python a repository gets no graph, and its reading runs as before: reading, scrubbing and building
#: it come before the first model call, and grow with the code (`docs/measurements/2026-12-16-codegraph-050.md`).
GRAPH_MAX_BYTES = 10_000_000
#: adk-spec's own template words, which a request is full of: asked, they ranked the code that names them first (the
#: code review of phase 29: "change" and "request" ranked `Change` first for every request), "delta" of each delta's
#: heading among them. Left out of what the search is asked in any case, but never out of code: a span in backticks, or
#: a name that a dot, a hyphen or a slash joins (`request.state`, `new.py`). codegraph's search drops the plain English
#: words itself (`codegraph_rag.search.STOP`).
_COMMON = frozenset(
    [
        "add",
        "change",
        "changes",
        "delta",
        "every",
        "given",
        "make",
        "must",
        "new",
        "request",
        "requested",
        "shall",
        "should",
        "use",
        "will",
    ]
)
_SAID_COMMONLY = re.compile(
    r"(?<![\w-])(?<!\w[./])(?:" + "|".join(sorted(_COMMON)) + r")(?![\w(-])(?![./]\w)", re.IGNORECASE
)
_NAMED = re.compile(r"`([^`]+)`")
_MEMBER = re.compile(r"`([A-Z]\w*)\.([A-Za-z_]\w*)`")
#: The bases outside the repository whose members Python can list: a member none of them has is no member of a class
#: built on them. Any other outside base is open.
_KNOWN_BASES: dict[str, object] = {
    **{name: held for name, held in vars(builtins).items() if isinstance(held, type)},
    "ABC": abc.ABC,
    "abc.ABC": abc.ABC,
    "Protocol": typing.Protocol,
    "typing.Protocol": typing.Protocol,
    "Generic": typing.Generic,
    "typing.Generic": typing.Generic,
}


@dataclass
class _Given:
    """A class as Python makes one and `@dataclass` adds to it, on the Python running: a member it has, every such
    class may, asked of no graph (`__match_args__`, `__replace__` since 3.13, `__static_attributes__`, a class's
    annotations; an outside audit of 636b166 and its code review, where a list of them fell behind). `__slots__` is a
    dataclass's only where it asks for them."""

    held: int


#: Each repository's graph, built once a command however many sources ask: by its root and its Python files.
_BUILT: dict[tuple[str, tuple[str, ...]], Indexed] = {}


def built(
    paths: Iterable[str],
    lines: Callable[[str], list[str] | str],
    *,
    commit: str,
    config: Mapping[str, str] | None = None,
) -> Indexed:
    """The graph of the Python files among `paths`, with its search's words from the same parse, each as `lines` gives
    it, which is how a reading may show it: a file `lines` will not give (a key's, a link, past what a reading reads) is
    listed unread with `lines`' why, and never read: imports of it still reach it, and the graph's "at least" counts it
    (codegraph 0.2.6). `commit` labels what it was built from. `config` is the text of the files that say how the code
    runs (`configured`): without it, since codegraph 0.4.0, a `src` layout's tests read their own package as outside."""
    sources: dict[str, str] = {}
    unread: dict[str, str] = {}
    for path in paths:
        if isinstance(held := lines(path), list):
            sources[path] = "\n".join(held)
        else:
            unread[path] = held
    return indexed(sources, commit=commit, unread=unread, config=config)


def configured(paths: Iterable[str]) -> list[str]:
    """The files among `paths` that say how the code runs, which codegraph reads for where an import resolves from:
    each `pyproject.toml`, `setup.cfg`, `setup.py`, `tox.ini` and pytest's own files (`codegraph.config.NAMES`)."""
    return [path for path in paths if path.rsplit("/", 1)[-1] in CONFIG_NAMES]


def shared(root: str, paths: Sequence[str], make: Callable[[], Indexed]) -> Indexed:
    """The graph of the repository at `root`, made once a command: a plan that read the code asks for the one its
    reading built (the code review of phase 29: it was built twice). The last two are kept."""
    key = (root, tuple(paths))
    if key not in _BUILT:
        while len(_BUILT) >= 2:
            _BUILT.pop(next(iter(_BUILT)))
        _BUILT[key] = make()
    return _BUILT[key]


def empty() -> Indexed:
    return indexed({}, commit="none")


def ranked(held: Indexed, text: str, limit: int = RANKED_SHOWN) -> list[tuple[str, str]]:
    """The files to read first for `text`, each with why, as codegraph's search ranks them: by the words of their names,
    comments and docstrings, with one step along the imports, the files defining a name the request spells first. With
    no `text`, the most imported files, which `init`'s reading is shown. Tests are left out: their names are sentences,
    and measured on adk-spec they outweighed the code in every request's matches."""
    graph = held.graph
    if not text.strip():
        return _hubs(graph, limit)
    shown = {file.path for file in graph.files if file.parsed}  # a file the reading withholds is never ranked
    defining = {one.path for one in graph.symbols if not local(one.qualname) and not _dunder(_last(one.qualname))}
    asked = _asked(text)
    found = searched(graph, held.words, asked, limit=max(1, len(graph.files)), tests="left out")
    # No place to start reading (rounds 1 to 3 of phase 43's review): a file that defines nothing of its own (a
    # package's re-exports, a lone import line, an `__all__`), and one lifted next to no file the request named, only
    # to a test.
    found = [one for one in found if one.path in shown and one.path in defining]
    matched = {one.path for one in found if one.why.startswith(("defines ", "mentions "))}
    words = set(question(asked))
    first: list[tuple[str, str]] = []
    last: list[tuple[str, str]] = []
    for one in found:
        if one.path not in matched:
            if (near := _NAMED.search(one.why)) and near[1] in matched:
                first.append((one.path, one.why))
            continue
        why, named = _why(one.why)
        if named:
            first.append((one.path, why))
        else:  # its own words, the ones it shares with the request, are why (round 3), not a dunder's name
            last.append((one.path, _mentions(held.words.files.get(one.path, {}), words) or why))
    return [*first, *last][:limit]


def _mentions(bag: Mapping[str, int], words: set[str]) -> str:
    said = sorted(words & bag.keys())
    return "mentions " + ", ".join(said) if said else ""


def _why(why: str) -> tuple[str, bool]:
    """codegraph's why for a ranked file, and whether the request named one of the file's own definitions: one only
    Python's (a dunder, `__init__`) or made inside a function (`local`) names none a request means, and such a file
    ranks after the rest, its why naming each without codegraph's `<locals>` mark (rounds 1 and 2 of phase 43's
    review: ranked first, `__init__` beat the code meant; dropped, a docstring's match was lost)."""
    if not why.startswith("defines "):
        return why, True
    names = _NAMED.findall(why)
    plain = [name for name in names if not local(name) and not _dunder(_last(name))]
    said = plain or [name.rsplit("<locals>.", 1)[-1] for name in names]
    return "defines " + ", ".join(f"`{name}`" for name in said), bool(plain)


def _asked(text: str) -> str:
    """What the search is asked: `text` without the section headings adk-spec writes around a request, a requirement's
    or a scenario's title without its id, and without the template words a request is full of (`_COMMON`) where prose
    writes them."""
    lines = []
    for line in text.split("\n"):
        head = line.lstrip()
        if head.startswith("###"):  # a requirement's or a scenario's own title counts, never its id or its label
            lines.append(head.lstrip("#").split(":", 1)[-1])
        elif not head.startswith("##"):  # a title counts; a section's heading is adk-spec's own
            lines.append(line)
    parts = "\n".join(lines).split("`")  # each odd part is code, between backticks, and stays as written
    paired = len(parts) % 2 == 1  # one backtick too many opens no code: the part after it is prose
    return "`".join(
        part if _code(part, index, paired or index < len(parts) - 1) else _SAID_COMMONLY.sub(" ", part)
        for index, part in enumerate(parts)
    )


def _code(part: str, index: int, closed: bool) -> bool:
    """Whether a part between backticks is code: an odd one, closed by a backtick after it, of a few words at most, as a
    name or a command is; a longer one is prose a stray backtick opened (round 3 of phase 43's review)."""
    return bool(index % 2) and closed and len(part.split()) <= CODE_WORDS


def ranked_text(found: Sequence[tuple[str, str]]) -> str:
    """The ranked files as a stage is shown them, a line each."""
    return "\n".join(f"- {path}: {reason}" for path, reason in found)


def reach_text(graph: Graph, paths: Sequence[str]) -> str:
    """For each of the first files a reading found, what imports it and the tests that import it: leads for the tasks,
    which keep the importers working and run those tests. A test matched by its name alone is left out, as a task's
    check would rest on the graph alone. A file with neither is left out."""
    known = {file.path for file in graph.files if file.parsed}
    lines = []
    for path in [one for one in dict.fromkeys(paths) if one in known][:REACH_FILES]:
        said = []
        if users := graph.users(path):
            said.append(f"imported by {first_of(users, REACH_NAMED)}")
        if testing := [one for one in graph.users(path, tests=True) if one not in users]:
            said.append(f"tested by {first_of(testing, REACH_NAMED)}")
        if said:
            lines.append(f"- {path}: {'; '.join(said)}")
    return "\n".join(lines)


def undefined(
    graph: Graph,
    statements: Sequence[Statement],
    lines: Callable[[str], list[str] | str],
    *,
    files: Iterable[str] = (),
) -> list[tuple[int, str]]:
    """Each `Class.member` a statement's note names where the class is this repository's and the code may truly not
    define the member, with the statement's number: a lead for the review, which may dispute it. Only that form:
    measured by the code review of phase 29, any other backticked name (an attribute, a parameter, a file) read as
    defined nowhere. A risk is left out, as it may name what is missing; so is what every class has or a decorator
    makes (`__init__`, `__match_args__`), which no graph answers, and the name of a file among `files`, in any case
    (`Config.toml`; an outside audit of 636b166, and its cleanup review: a list of suffixes lost a real `Store.lock`).
    `lines` gives a file as the reading shows it."""
    named = {path.rsplit("/", 1)[-1].casefold() for path in files}
    classes: dict[str, list[Symbol]] = {}
    for symbol in graph.symbols:
        if symbol.kind == "class" and not local(symbol.qualname):
            classes.setdefault(symbol.qualname.rsplit(".", 1)[-1], []).append(symbol)
    found: list[tuple[int, str]] = []
    for number, one in enumerate(statements, 1):
        for cls, member in [] if one.kind == "risk" else dict.fromkeys(_MEMBER.findall(one.note)):
            if cls not in classes or member in vars(builtins) or hasattr(_Given, member) or member == "__slots__":
                continue
            if f"{cls}.{member}".casefold() in named:
                continue
            if not any(_member_of(graph, held, member, lines) for held in classes[cls]):
                found.append((number, f"{cls}.{member}"))
    return found[:UNDEFINED_SAID]


def _member_of(graph: Graph, cls: Symbol, member: str, lines: Callable[[str], list[str] | str]) -> bool:
    """Whether the class `cls` may define `member` (the outside audit of 1805963 found 8 of 11 real members named
    defined nowhere): codegraph finds it, on the class, an attribute a method sets, or a base here (`lookup`; a private
    `__x` on the class alone, as Python mangles it, since 0.2.9), or the class answers any name (`__getattr__`); a base
    no class here may define it (`open_bases`), as pydantic's `BaseModel` does, one the repository makes otherwise
    (`Base = declarative_base()`) or a call (`namedtuple(...)`), Python's own asked; or the class's own lines set it
    through `self.` or `cls.`, which no graph sees in a closure or `__new__` (phase 33's code review). A class whose
    lines the reading cannot give is not checked."""
    if any(graph.lookup(cls.id, name) for name in (member, "__getattr__", "__getattribute__")):
        return True
    if any(base not in _KNOWN_BASES or hasattr(_KNOWN_BASES[base], member) for base in graph.open_bases(cls.id)):
        return True
    text = lines(cls.path)
    said = re.compile(rf"\b(?:self|cls)\.{re.escape(member)}\b")
    return not isinstance(text, list) or bool(said.search("\n".join(text[cls.first - 1 : cls.last])))


def _hubs(graph: Graph, limit: int) -> list[tuple[str, str]]:
    """The files most files import, each with how many: a package's `__init__.py`, run on the way to what it holds, is
    no hub of its own."""
    counts = {
        file.path: len(graph.importers(file.path))
        for file in graph.files
        if file.parsed and not file.test and stem_of(file.path) != "__init__"
    }
    order = sorted((path for path, count in counts.items() if count), key=lambda one: (-counts[one], one))
    return [(path, f"imported by {counted(counts[path], 'file')}") for path in order[:limit]]


def local(qualname: str) -> bool:
    """Whether a definition is made inside a function, `outer.<locals>.Cls`, as codegraph 0.5.0 lists it: no class a
    statement names, nor the definition a bare `path::name` read means."""
    return LOCALS in qualname


def _dunder(name: str) -> bool:
    return name.startswith("__") and name.endswith("__")


def _last(qualname: str) -> str:
    return qualname.rsplit(".", 1)[-1]
