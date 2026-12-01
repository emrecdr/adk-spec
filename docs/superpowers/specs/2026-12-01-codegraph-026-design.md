# codegraph 0.2.7, and adk-spec using it fully: phase 33

Designed on 1 December 2026, after the owner asked "are we using codegraph properly and fully?" and adk-spec's
session asked codegraph's (amb #749-#763), each point checked by probe on both sides. The owner said "proceed as
recommended": codegraph's four additions, its push, and one adk-spec phase that moves the pin and uses them. No model
call, command, flag or `change.json` field.

## What codegraph's session found

- **One thing wrong:** adk-spec left out the Python files its reading withholds (a key's, a link, past the cap, not
  UTF-8). To codegraph such a file did not exist: an import of it read as another package's, its importers vanished,
  and the graph's "at least" did not count it. Reproduced here.
- **Fixes adk-spec lacked** (0.2.1-0.2.7): an `@overload`ed function read by name showed its first stub (reproduced
  here); `type X = ...` aliases; star-import cost; library code in a package's plain folder answering an import; a
  class named as its base read as its own parent. On adk-spec's own files the bump changes symbols only.
- **Right as it was:** ranking over local imports; hubs without packages' `__init__.py`; reading by exact id;
  keeping HEAD's graph only; `looks_like_test`.

## Goals

1. **The pin moves to `d987899` (codegraph 0.2.7)**, in the dependency itself: 0.2.7 came while this phase was
   reviewed (a `try`/`except ImportError` fallback name, a class defined twice), and changes no record of adk-spec's.
2. **A withheld file is listed unread** (`build(unread={path: why})`, the reading's own why, never its text): imports
   reach it, the floor counts it, and a repository holding a key-bearing Python file, adk-spec's own, keeps a graph,
   every file of the commit in it.
3. **The plan's reach counts a re-export's users** (`users`): `from pkg import Engine`, defined in `pkg/core.py`,
   uses `pkg/core.py`; `importers` keeps its meaning, as adk-review asked.
4. **The review's member leads ask codegraph** (`lookup`, `open_bases`, and a method's `self.x` as `Class.x`):
   adk-spec's own walk of bases and its `self.`/`cls.` match are gone; a base no class here stays open, Python's own
   asked by `hasattr`; a dunder is no lead, as no graph answers what every class has or a decorator makes.
5. **`path::name` finds the one definition of that name in that file** (`definition`), where a model names `read`
   for `Reader.read`; several, or none, read the file whole, as before.

## Left

- `Symbol.head`, a definition's decorators and signature where the whole is past a read's cap: it changes what a
  stage is shown, so a live measurement first.
- `File.main` beside the hubs, and type-checking imports weighed apart in the ranking: a measurement first.
- `users` counts no module a re-export passes on under another name (`from . import core as engine`), codegraph's
  stated limit.

## After the review

One cleanup review and one code review, applied in one pass, each tested:

- **A withheld file is never ranked:** listed unread, a key's file took import edges and ranked second, and the scout
  was sent to read what the reading refuses. Ranking keeps parsed files only, as the hubs and the reach do.
- **A graph is kept only where a key alone is unread:** a file past the cap, a link, one not UTF-8 or a failed read is
  adk-spec's policy or this machine's state, which another tool would read; such a graph is not the commit's.
- **What codegraph cannot see stays checked by the class's own lines:** a base that is a call (`namedtuple(...)`), an
  attribute set in a closure or through `__new__`'s own `self`. The `self.`/`cls.` match runs after `lookup` and
  `open_bases`, and a class with `__getattr__` may have any member.
- **A dunder is a lead unless `object` has it or a decorator makes it:** `Ctx.__enter__` on a class with none is one.
- **The "at least" note says "not read or not parsed"**, as unread files are counted there now.
- **Smaller:** `path::name` in one `definition` call; `_reason` counts the reach's users; `built` reads what it is
  given.
- **Left:** `_hubs` and the PageRank still read imports, not a re-export's users (a ranking change, to measure); a
  base spelled as its import binds it (`ConnectionError` from `requests.exceptions`) is matched by its short name to
  Python's own; a bare name Python also binds (`set`, `filter`) is never a lead, as before. Sent to codegraph's
  session for its next round: call bases, closure and `__new__` attributes, and an open base's full dotted name.

## Decided with the other sessions

codegraph's session built and pushed the additions at the owner's word (amb #763, 0.2.7 at #767). adk-review agreed
to all four (amb #772): a kept graph that lists a key's file unread keeps its label, read as "at least", unknown,
never absent. Its caution, a base that is no dotted name (`namedtuple(...)`, `make_base()`) recording no base, is
covered on adk-spec's side by the class's own lines and fixed in codegraph 0.2.8, which adk-spec takes once it is
pushed. Not modelled, it noted: members defined under an `if` or a `try` in a class's body, and name mangling
(`__x`); either can bend a lead, which the review weighs.

## Then 0.2.8 (phase 34)

codegraph pushed 0.2.8 (`d356835`, amb #774) once this phase merged, with adk-review's caution fixed at its source:
a base that is a call is written `namedtuple()` and read as open, and an outside base by its import's full name
(`pydantic.BaseModel`, `abc.ABC`), which `_KNOWN_BASES` already keys. The pin moves there with one test; the class's
own `self.`/`cls.` lines stay the check for what no graph sees (a closure's attribute, `__new__`'s).
