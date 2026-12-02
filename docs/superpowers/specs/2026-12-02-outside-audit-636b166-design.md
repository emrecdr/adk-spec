# An outside audit of 636b166, checked here: phase 37

Designed on 2 December 2026 from the owner's request to double-check and validate an outside architectural audit of
`main` at `636b166` (the file named it `d6243e0`), then to proceed as recommended. Each of its code claims was probed
offline on that code; its other items were set against the decisions already recorded. No model call, command, flag
or `change.json` field.

## Goals

1. **A marker is found wherever a person or a model can write one in a delta or a task list**: a new capability's
   purpose, which reached the living spec's purpose at archive; a group's title; and a marker written with no colon
   (`[NEEDS CLARIFICATION how?]`), which the brief already refuses as malformed. `brief_md.asks` says whether a text
   begins a marker outside code, well formed or not, and replaces `open_markers`.
2. **A code fence indented up to three spaces is a fence**, as CommonMark reads one: in a list, say. A heading inside
   such a fence was read as a requirement of its own (`REQ-AUTH-009` in the probe), and a quoted marker as one that
   asks. Four spaces make an indented code line, no fence.
3. **What Python gives a class names no lead in the review**: `__replace__` (a dataclass's since 3.13),
   `__annotations__` and `__annotate__`; nor does the name of a file the repository lists, `Config.toml`, which read
   as a member of a class named `Config`.
4. **The scrub fails closed on a part it does not read**: anything but a text and a thought's flag and signature,
   a function's response, inline data, a file or a code run's result among them. No stage has a tool or an
   attachment today, and the whole suite passes with the refusal; a token in a function's response went to the model
   before.
5. **`path::name` is split at its last `::`**: a name never holds one, a path may.
6. **A graph narrower than its commit's is labelled as no commit's** (`working tree`): it was labelled by the commit,
   which a reader takes for the commit's whole graph. No code read the label; it is kept honest before one does.

## Left, with reasons

- **Not real**: `bounded_over` leaves its answer's generator open on a timeout (probed: the timeout's cancellation
  lands inside the generator and closes it); an unclosed backtick hiding a marker (the audit took it back itself; two
  backticks are a code span in CommonMark too).
- **Decided before**: the graph built from raw text, about 0.3 s a command (H5, phase 31); new warnings for a `TBD`
  purpose, a scenario named twice, capabilities against deltas or `skip_specs` against deltas (H10's other parts,
  phase 31: `validate --strict` in CI would fail a workspace that passes today); a test of the tool list against the
  commands, the model per role, a graph across `--with`, a note on files no task names (phase 31); `status --json`
  with the suspects (decided before phase 31); live proofs and prompt changes (waiting on the owner's go-ahead).
- **The owner's**: a strict change that drops a scenario on purpose (recorded at phase 36; the audit's
  `approve --override` would be a new flag); a job of each Windows test run's own (recorded at phase 32); the Git LFS
  filter and the codegraph pin, with adk-review; MCP progress notifications and a TUI, new features; the reach for
  the design stage and graph leads for `check` and `verify`, which change what a model is told and are measured live
  first; JavaScript and an incremental cache, codegraph's roadmap.
- **Not worth it**: the member rule's regex reading a comment or a docstring (a lead lost in a rare case; tokenizing
  a slice of a class's lines is fragile); `cli.py`'s arguments bundled into a dataclass (a refactor for little).

## After the cleanup review

One cleanup review, four angles, applied in one pass, each tested:

- **The scrub names what it reads**, the text and a thought's flag and signature, and refuses any other field a part
  holds: a list of what it refuses missed a tool's response, code, a call's arguments and a part's metadata, and a
  kind a later google-genai adds.
- **A file's name is one the repository lists**, in any case, not one with a known suffix: `json` and `lock` are
  members' names too, and a list of suffixes lost a real lead.
- **A task's files are read for a marker too.**
- **Smaller**: one label for the graph decided before it is built; the test of a purpose's marker made from the
  sample delta.
- **Left**: nothing the efficiency review measured is material (microseconds a command).

## After the code review

One code review, applied in one pass, each by a test that failed first:

- **A name may hold `::` too**: Rust's and C++'s do, so `path::name` is split at its first `::`, and at its last only
  where the first names no file. Split at the last alone, `src/lib.rs::Parser::parse` named no file, and nothing was
  read.
- **What Python gives a class is asked of a class Python made**, a dataclass with one field, on the Python running:
  a list of names (`__replace__`) fell behind the next ones (`__static_attributes__`, `__firstlineno__`,
  `__weakref__`).
- **A code block indented four spaces after a blank line quotes, as a fence does**: a requirement that showed the
  marker's syntax so was sent back on every try. A line indented as much that goes on with a paragraph still asks.
- **A file's name is any repository's or library's a stage may name**, a `--with` one's too.
- **The never-closed refusal says the indent**: three spaces at most, read since this phase.
- **The roadmap marks the phase done only once merged.**
