# codegraph 0.2.6, and adk-spec using it fully: phase 33

Designed on 1 December 2026, after the owner asked "are we using codegraph properly and fully?" and adk-spec's
session asked codegraph's (amb #749-#763), each point checked by probe on both sides. The owner said "proceed as
recommended": codegraph's four additions, its push, and one adk-spec phase that moves the pin and uses them. No model
call, command, flag or `change.json` field.

## What codegraph's session found

- **One thing wrong:** adk-spec left out the Python files its reading withholds (a key's, a link, past the cap, not
  UTF-8). To codegraph such a file did not exist: an import of it read as another package's, its importers vanished,
  and the graph's "at least" did not count it. Reproduced here.
- **Fixes adk-spec lacked** (0.2.1-0.2.6): an `@overload`ed function read by name showed its first stub (reproduced
  here); `type X = ...` aliases; star-import cost; library code in a package's plain folder answering an import; a
  class named as its base read as its own parent. On adk-spec's own files the bump changes symbols only.
- **Right as it was:** ranking over local imports; hubs without packages' `__init__.py`; reading by exact id;
  keeping HEAD's graph only; `looks_like_test`.

## Goals

1. **The pin moves to `743b4f5` (codegraph 0.2.6)**, in the dependency itself.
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

## Decided with the other sessions

codegraph's session built and pushed the additions at the owner's word (amb #763). adk-review was asked how adk-spec
uses them and whether a kept graph may list a commit's file as unread (amb #759); the merge waits on its answer.
