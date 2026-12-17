"""The code graph a reading has beside the code: codegraph's (shared with adk-review), built from this repository's
Python files as a reading may be shown them, scrubbed, a key's file listed unread and never read.

The owner, 27 November 2026: use it to cross-check, to validate and to improve the output, never as the only source of
truth about the code. So what it ranks is a hint beside the tree of paths, and what it finds is a lead a stage confirms
by reading: files ranked for a request that no round read, the tests that import the files a reading found, and a
member a statement names that its class defines nowhere. Ranking is adk-spec's own policy, kept here on top of the
graph's facts: adk-review ranks nothing."""

from __future__ import annotations

import abc
import builtins
import math
import re
import typing
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass

from codegraph import Graph, Symbol, build
from codegraph.config import NAMES as CONFIG_NAMES
from codegraph.model import module_parts, stem_of
from codegraph.words import words_of

from ..domain.model import Statement
from ..domain.text import counted, first_of

#: As many files as one round of the reading reads.
RANKED_SHOWN = 12
#: The files a plan is told the reach of, and how many importers and tests of each are named.
REACH_FILES = 8
REACH_NAMED = 5
#: How many names a ranked file's reason gives, and how many undefined members the review is told of.
NAMES_SAID = 3
UNDEFINED_SAID = 8
#: Past this much Python a repository gets no graph, and its reading runs as before: reading, scrubbing and building
#: it come before the first model call, and grow with the code (`docs/measurements/2026-12-16-codegraph-050.md`).
GRAPH_MAX_BYTES = 10_000_000
#: Words a request is full of and a name seldom holds, adk-spec's own template words among them: as the rarest, they
#: would weigh the most (the code review of phase 29: "change" and "request" ranked `Change` first for every request).
_COMMON = frozenset(
    [
        "a",
        "add",
        "all",
        "also",
        "an",
        "and",
        "any",
        "are",
        "as",
        "at",
        "be",
        "by",
        "can",
        "change",
        "changes",
        "each",
        "every",
        "for",
        "from",
        "given",
        "has",
        "in",
        "into",
        "is",
        "it",
        "its",
        "make",
        "must",
        "new",
        "no",
        "not",
        "of",
        "on",
        "one",
        "only",
        "or",
        "request",
        "requested",
        "shall",
        "should",
        "so",
        "that",
        "the",
        "then",
        "there",
        "this",
        "to",
        "use",
        "was",
        "what",
        "when",
        "which",
        "who",
        "will",
        "with",
    ]
)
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
_BUILT: dict[tuple[str, tuple[str, ...]], Graph] = {}


def built(
    paths: Iterable[str],
    lines: Callable[[str], list[str] | str],
    *,
    commit: str,
    config: Mapping[str, str] | None = None,
) -> Graph:
    """The graph of the Python files among `paths`, each as `lines` gives it, which is how a reading may show it: a file
    `lines` will not give (a key's, a link, past what a reading reads) is listed unread with `lines`' why, and never
    read: imports of it still reach it, and the graph's "at least" counts it (codegraph 0.2.6). `commit` labels what it
    was built from. `config` is the text of the files that say how the code runs (`configured`): without it, since
    codegraph 0.4.0, a `src` layout's tests read their own package as outside."""
    sources: dict[str, str] = {}
    unread: dict[str, str] = {}
    for path in paths:
        if isinstance(held := lines(path), list):
            sources[path] = "\n".join(held)
        else:
            unread[path] = held
    return build(sources, commit=commit, unread=unread, config=config)


def configured(paths: Iterable[str]) -> list[str]:
    """The files among `paths` that say how the code runs, which codegraph reads for where an import resolves from:
    each `pyproject.toml`, `setup.cfg`, `setup.py`, `tox.ini` and pytest's own files (`codegraph.config.NAMES`)."""
    return [path for path in paths if path.rsplit("/", 1)[-1] in CONFIG_NAMES]


def shared(root: str, paths: Sequence[str], make: Callable[[], Graph]) -> Graph:
    """The graph of the repository at `root`, made once a command: a plan that read the code asks for the one its
    reading built (the code review of phase 29: it was built twice). The last two are kept."""
    key = (root, tuple(paths))
    if key not in _BUILT:
        while len(_BUILT) >= 2:
            _BUILT.pop(next(iter(_BUILT)))
        _BUILT[key] = make()
    return _BUILT[key]


def empty() -> Graph:
    return build({}, commit="none")


def ranked(graph: Graph, text: str, limit: int = RANKED_SHOWN) -> list[tuple[str, str]]:
    """The files to read first for `text`, each with why: by the rare words of the request that the names they define
    share, then on through their imports, by a personalised PageRank kept near those files. With no `text`, the most
    imported files, which `init`'s reading is shown. Tests are left out: their names are sentences, and measured on
    adk-spec they outweighed the code in every request's matches."""
    tests = {file.path for file in graph.files if file.test}
    if not text.strip():
        return _hubs(graph, tests, limit)
    names = _matched(graph, text, tests)
    shown = {file.path for file in graph.files if file.parsed}  # a file the reading withholds is never ranked
    if not names:
        return []
    seeds = {path: held[0][0] for path, held in names.items()}
    scores = _pagerank(graph, seeds)
    order = sorted(
        (path for path, score in scores.items() if score > 0 and path not in tests and path in shown),
        key=lambda one: (-round(scores[one], 9), one),
    )
    return [(path, _reason(graph, path, names, seeds)) for path in order[:limit]]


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


def _matched(graph: Graph, text: str, tests: set[str]) -> dict[str, list[tuple[float, str]]]:
    """Each file's names that share words with `text`, best first, each scored by how rare its shared words are among
    the code's names: a smoothed inverse document frequency, so a word every name holds still counts a little. A
    section's heading is left out, as adk-spec writes its own around a request, and the words of its own title are
    common ones; so is a dunder, `__init__`, which is Python's name, not the code's, and matched "init" in every
    request saying it."""
    held = [
        (symbol, set(words_of(symbol.qualname)) | set(words_of(_module(symbol.path))))
        for symbol in graph.symbols
        if symbol.path not in tests and not _dunder(symbol.qualname.rsplit(".", 1)[-1]) and not local(symbol.qualname)
    ]
    spread = Counter(word for _symbol, words in held for word in words)
    said = "\n".join(line for line in text.split("\n") if not line.lstrip().startswith("##"))  # a title counts
    wanted = set(words_of(said)) - _COMMON
    names: dict[str, list[tuple[float, str]]] = {}
    for symbol, words in held:
        if shared_words := wanted & words:
            score = math.fsum(math.log(1 + len(held) / spread[word]) for word in sorted(shared_words))
            names.setdefault(symbol.path, []).append((round(score, 9), symbol.qualname))
    return {path: sorted(found, key=lambda one: (-one[0], one[1])) for path, found in names.items()}


def _reason(graph: Graph, path: str, names: Mapping[str, list[tuple[float, str]]], seeds: Mapping[str, float]) -> str:
    if path in names:
        return "defines " + ", ".join(f"`{name}`" for _score, name in names[path][:NAMES_SAID])
    near = [
        seed
        for one in graph.imports
        if one.local and one.path == path
        # Through a re-export the package's `__init__.py` is the target, the file defining it its symbol's (amb #893).
        for seed in (one.target, one.symbol.rpartition("::")[0])
        if seed in seeds
    ]
    if near:
        return f"imports {min(near)}"
    return f"imported by {counted(len(graph.users(path)), 'file')}"


def _hubs(graph: Graph, tests: set[str], limit: int) -> list[tuple[str, str]]:
    """The files most files import, each with how many: a package's `__init__.py`, run on the way to what it holds, is
    no hub of its own."""
    counts = {
        file.path: len(graph.importers(file.path))
        for file in graph.files
        if file.parsed and file.path not in tests and stem_of(file.path) != "__init__"
    }
    order = sorted((path for path, count in counts.items() if count), key=lambda one: (-counts[one], one))
    return [(path, f"imported by {counted(counts[path], 'file')}") for path in order[:limit]]


def _pagerank(
    graph: Graph, seeds: Mapping[str, float], *, damping: float = 0.5, iterations: int = 30
) -> dict[str, float]:
    """A walk that follows imports, both ways, and restarts at `seeds` by weight. It restarts often (0.5), so the rank
    stays near the files the request named: measured on adk-spec, the file asked about stood a place or more higher
    than at the usual 0.85. Fixed iterations and sorted orders, so the same answer every time, on every system."""
    links: dict[str, dict[str, float]] = {}
    for one in graph.imports:
        if one.local:
            for source, target, weight in ((one.path, one.target, 1.0), (one.target, one.path, 0.5)):
                held = links.setdefault(source, {})
                held[target] = held.get(target, 0.0) + weight
    nodes = sorted(file.path for file in graph.files)
    total = math.fsum(seeds[one] for one in sorted(seeds))
    restart = {node: seeds.get(node, 0.0) / total for node in nodes}
    out = {node: math.fsum(links.get(node, {}).values()) for node in nodes}
    adjacent = {node: sorted(links.get(node, {}).items()) for node in nodes}
    rank = dict(restart)
    for _ in range(iterations):
        dangling = math.fsum(rank[node] for node in nodes if not out[node])
        step = {node: (1 - damping + damping * dangling) * restart[node] for node in nodes}
        for node in nodes:
            for target, weight in adjacent[node]:
                step[target] += damping * rank[node] * weight / out[node]
        rank = step
    return rank


def _module(path: str) -> str:
    """The name a file's definitions are read by, as codegraph 0.2.9 reads them: the module's own, `widgets` for
    widgets/__init__.py, where its stem, `__init__`, matched "init" in every request saying it; a dunder stem, as
    `__main__`, by its package's (phase 35's code review)."""
    named = [part for part in module_parts(path) if not _dunder(part)]
    return named[-1] if named else ""


def local(qualname: str) -> bool:
    """Whether a definition is made inside a function, `outer.<locals>.Cls`, as codegraph 0.5.0 lists it: no name of
    the code's own that a request, a statement or a bare read means, and `<locals>` is codegraph's mark, no word."""
    return "<locals>" in qualname


def _dunder(name: str) -> bool:
    return name.startswith("__") and name.endswith("__")
