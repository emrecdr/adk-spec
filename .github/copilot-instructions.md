# Copilot instructions for adk-spec

These instructions carry the same guidance as `CLAUDE.md` at the repository root; change the two together. Rules for
particular folders are in `.github/instructions/`.

## What this is

`adk-spec`: spec-driven development on Google ADK, a hybrid of OpenSpec and GitHub Spec Kit. Models draft specs and
judge them; Python owns the files, the requirement IDs, the gates, the approvals and the merge into one living spec
per capability. It writes specs and plans and judges the work; it never edits application code. Python 3.14, uv,
macOS and Windows, two model arms: GitHub Copilot (through LiteLLM) and Gemini.

## Hard limits

- **Never run a command that calls a model.** A Copilot token may be cached on the owner's machine, so these send real
  requests on the owner's account: `adk-spec propose`, `plan`, `check` (without `--no-model`), `verify`, `approve` on
  a standard or strict change whose check is missing or stale, `init` (without `--no-explore`), `smoke`, `models`,
  `login`, `adk-spec-mcp` with a tool that runs one of these, and `python -m scripts.measure`. Only the owner starts
  them. `--help`, `status`, `validate`, `new`, `rebase`, `archive` and the test suite call none. The tests' fake model
  exists only inside pytest; a command run from a shell has no offline model.
- **Never read or print a secret**: no `.env` file, nothing under `~/.config/litellm`, no key or token in a log, a
  test or a commit.
- **The owner's numbered research files are theirs**: `docs/reports/01-…` to `03-…` and
  `docs/research_notes/Spec driven framework on Google ADK/01-…` to `06-…`. Do not edit them.
- **Golden rule, the owner's:** few commands and simple one-pass flows, little detail on screen. Do not add a
  subcommand; make an existing command do more.

## Commands

```
uv sync --locked                     # install
uv run ruff check .                  # the gate, before every commit, all four
uv run ruff format --check .
uv run pyrefly check
uv run pytest -q
uv run pytest tests/test_revise.py -q -k "keeps_its_tier"    # one file, one test
uv run adk-spec --help               # the command; `python -m adk_spec` runs it too
uv run python scripts/dump_instructions.py                   # every stage's instruction, as a model is sent it
```

CI runs the four gate commands on Windows, Ubuntu and macOS with `PYTHONUTF8=1`. Ruff keeps complexity at 10 and lines
at 120. Pins: uv resolves with `exclude-newer = "P3D"` (a three-day cooldown on every release). `litellm` is held at
1.106.2 because the pinned `google-adk` caps it; `login.py` also uses LiteLLM's private Copilot names. `codegraph` (the
code graph, shared with adk-review) is pinned by commit in the dependency itself (its distribution is `codegraph-ast`,
its import `codegraph`; PyPI's `codegraph` is another author's): a bump is a reviewed change of the commit, decided with
adk-review's session. adk-review, adk-spec and codegraph share one setup: Python, uv's settings and cooldown, and one
version of each library and tool they share (phase 35). Do not raise either pin.

## Architecture

Four layers, each importing only itself and the ones before it: `domain` → `workspace` → `orchestration` →
`interfaces`. `tests/test_layering.py` enforces it and more: each layer's `__init__.py` docstring says what it may
import; `domain` does no I/O; `workspace` imports no network module; only `workspace/process.py` imports
`subprocess` and starts a program; `interfaces/cli.py` imports no engine module at its top, so offline commands start
without ADK; nothing builds at import except `adk_spec/agent.py`, the shape `adk web` loads.

- **domain**: pure. Pydantic models (`model.py`), the Markdown grammars each rendered and parsed back (`*_md.py`; a
  draft that does not read back as written is refused), validation, the change's life (`lifecycle.py`), secret
  scrubbing (`secrets.py`), conversion of model drafts (`drafts.py` → `convert.py`).
- **workspace**: the `.spec/` tree (`layout.py`), atomic writes (`files.py`), the writer lock (`lock.py`), git and the
  set of repositories a change spans (`git.py`, `source.py`), the project's installed libraries a reading may open
  offline as `python:`/`node:` paths (`installed.py`), the Agent Skill `init` writes into the repository (`skill.py`; a
  refresh replaces one whose text is in `SHIPPED`), the MCP entry it adds to the root `.mcp.json` (`mcp_setup.py`), the
  code graph beside the reading, a hint and leads a stage confirms, never the source of truth, kept in the root's
  `.codegraph/` for every tool (`graph.py`), config, what
  stages are given (`context.py`), running the project's tests and other programs, on Windows tied to the
  adk-spec process by a job object so they end with it (`tests.py`, `process.py`).
- **orchestration**: ADK `Workflow` graphs (`graph.py`), one schema-bound `LlmAgent` per stage (`stages/`), the gate
  after each stage (`gate.py`), the code reading (`explore.py`), plugins every app carries (`plugins.py`: schema
  mismatch, token ledger, scrub), the two provider arms (`models.py`, `settings.py`).
- **interfaces**: `cli.py` (argparse, the commands and their printing), `login.py` (Copilot device flow),
  `mcp_server.py` (`adk-spec-mcp`: six commands as MCP tools, each running `python -P -m adk_spec` in its own process;
  no tool approves, archives, overrides or names another repository, which stay the person's; the `verify` tool passes
  no `--base`, so it diffs from the approval's base; `verify` runs only a committed test command, from a terminal too,
  and `SPEC_TOOL_CALL` has it ask the person to commit an edited one).

Rules that span files and are easy to break:

- **A model's words count only where code finds them.** A statement, a check finding and a verify verdict each quote
  text, and are kept only where `domain/text.py`'s `quoted_at` finds the quote in the file or diff it names.
- **Each stage answers in a schema and passes a gate in code**, at most three tries; the gate's findings go back to
  the stage. Every gate sentence is `coded(code, sentence)` (`domain/lessons_md.py`): drafting gates' send-backs
  that a retry fixed become lines of `.spec/lessons.md`.
- **What each tier demands is one table**, `DEMANDS` in `lifecycle.py` (questions, check, verification, design, the
  stop before the plan, approvers, warnings, override). Read it rather than testing `tier == ...`.
- **An approval is the fingerprints of the change's files** (`lifecycle.approval_files`); any edit voids it, ticking
  a task box does not. `change.json` also records what adk-spec drafted, so `approve` can name a draft a person
  edited. An older adk-spec refuses a `change.json` with a field it does not know.
- **A model is copied with changes through `model.updated`**, which checks the copy as a new one is:
  `model_copy(update=...)` checks nothing, so a misspelt field was dropped and a wrong value saved.
  `tests/test_layering.py` holds it; ADK's own answer is the one copy made otherwise.
- **Secrets never reach a model or a recording**: `secrets.scrub`/`scrub_lines` on everything sent, the `Scrub`
  plugin on every app (fail closed), and files or test output holding a private key withheld whole. A text is
  scrubbed whole before anything is cut from it (`context._cut`, `source.py`), as a secret across a cut loses the
  shape a pattern needs. A link under `.spec/` is refused once, where `Workspace.find` opens the tree
  (`paths.refuse_links`), not at each read.
- **`propose` reads before it drafts**: triage alone, then the reading (`explore.py`) aimed by the request, then the
  brief and deltas from its `context.md` and the profile; the plan reuses that `context.md`. A brief's open points
  name what they wait on (`depends_on`), and a round asks only those answerable now.
- **What a stage is told goes through `workspace/context.py`**, each input capped; stage instructions are built in
  `stages/__init__.py` (`instruction()`, shared sections, the retry findings just before the ending).

`.spec/` in a repository using adk-spec: `config.toml`, `constitution.md`, `profile.md` (written by `init`),
`lessons.md`, `changelog.md` (an entry per archive), `specs/<capability>/spec.md` (living specs) and `evidence.md`
beside it (the lines `verify` proved each requirement with, one entry a line, folded in at archive), `changes/<id>/`
(`brief.md`, `specs/<capability>/spec.md` deltas, `design.md`, `tasks.md`, `context.md`, `evidence.md`, `reports/`
with `review.md`, `verify.md`, `remaining.md`, `summary.md`, `change.json`), `runs/` (recordings, git-ignored). None
of the evidence, changelog or report files enters an approval's fingerprints.

## Working conventions

- **Hard rule, the owner's: no number that goes stale.** Do not write a number that a later change makes wrong (a
  count of tests, files, lines or findings; a measured size or time) in a code comment, a docstring or a living doc,
  unless the text needs it. Name the command or the file that gives the current number instead. A dated record keeps
  its numbers, as it describes one point in time: a measurement in `docs/measurements/`, a design, a finished phase's
  roadmap row, a commit message.
- Build test first: write the test, watch it fail, then make it pass, and run the whole gate before a commit.
- Before building, read the code, the plan and the sources it rests on, and confirm each assumption. Leave out a big
  or risky change that buys little, and say so.
- Code, docstrings and messages are plain sentences of what a thing is or does. Error messages say what is wrong and
  what to do next.
- Docs: designs in `docs/superpowers/specs/`, plans in `docs/superpowers/plans/`, the roadmap and every phase's state
  in `docs/superpowers/plans/README.md`, live measurements in `docs/measurements/`, and why the project is the way it
  is (vision, hard rules, decisions) in `docs/project-records/`, as `AGENTS.md` says. Its `tools/` and the records
  skills in `.github/skills/` (`record-decision`, `record-problem`, `audit-records`) are the records guide's, the same
  in each repository: a change to them goes to the guide. A phase is designed with the owner's decisions recorded,
  built test first, then finished as **Finishing a branch** says.

## Finishing a branch

The owner's rule. `main` is production; `develop` gathers the work. Each approved task is built on its own feature
branch cut from `develop`, in its own worktree where several run at once, and joins `develop` with no gate, CI run,
simplify pass or review of its own: they run once, over `develop`. Every approved task, done or in progress, releases
together. A task approved while `develop` is open joins it, and a release in flight waits for it. The release waits for
each approved task still in progress or unable to join yet (it conflicts, or waits on another repository), unless the
owner explicitly approves releasing the rest apart: the agent asks, and says why. A task not approved yet stays on its
branch. Steps 1–5 never start while any feature or request the owner asked for is still in progress: the owner sees no
simplify pass and no code review until every one is implemented, in `develop` and ready to deploy, unless the owner
clearly approves or asks to deploy what `develop` holds now. A simplify pass or a code review already running is
valuable and costly: where a change request means stopping it under this rule, the agent first checks how far it has
got. One just started stops, and the owner is told; one that has run a while or is near its end keeps running while the
agent asks the owner whether to stop it, saying how long it has run, how far it has got, what stopping would lose, and
what it recommends. Then, before `develop` merges into `main` and before calling the work finished:

1. **Simplify, once.** Run a cleanup pass (Claude Code's `/simplify --fix`) on the branch's diff. Apply what holds
   up. One pass only.
2. **Review round 1.** Run a code review at the highest effort (Claude Code's `/code-review xhigh --include-nits
   --include-pre-existing`) on the branch, from the commit the last review round ran on, so that what an earlier release
   changed after its last round is read too: the only round at that effort.
3. **Validate every finding before fixing it.** Reproduce it with a probe or a test that fails first. A finding that
   does not reproduce is reported, never fixed.
4. **Fix every valid finding.** Use the smallest sound fix. Where a fix would be large and the case is rare, a
   sentence in the guide that names the limit may be the fix. Name each declined finding with its reason. Before fixing
   a finding, look for the same defect elsewhere in the branch's change, and fix every case that reproduces at once.
   Where a fix changes what the code accepts or finds, run the code before the fix and the code after it over the same
   inputs, made-up ones among them, and explain each difference. Where two rounds in a row find a major in the same
   place, stop before patching it again: use a simpler design, take the code out or name the limit, and patch only
   where none of these fits, saying why.
5. **More rounds only for majors** (a major is a real defect at major severity or above):
   - **Round 2** runs only if round 1 found at least one major, with a code review at high effort (Claude Code's
     `/code-review high`).
   - **Round 3** runs only if round 2 found **two or more** majors, with a code review at high effort too.
   - Otherwise, fix every valid finding of the last round and finish there.
   - **Round 4, then round 5,** run only where the round before found a major that the previous round's own fixes
     caused: a code review alone, at high effort too, over those fixes alone.
   - **Never run a sixth round.**
   - **Every round** reports nits and older defects too, which Claude Code's command leaves out without
     `--include-nits --include-pre-existing`. The severity that counts is this repository's own definition, not the
     command's label.
6. **Gate and merge.** Run lint, the type check and the full test suite, then commit, push and wait for CI on all
   platforms. Merge `develop` into `main` only when CI is green.
7. **Clean up** once `main` holds the work: delete each merged feature branch, here and on `origin`, with its worktree,
   and remove the temporary files the work made; `git fetch --prune` drops what `origin` no longer holds. Then check the
   clean state: `main` and `develop` match `origin`, and nothing the work made is left: no branch, worktree, stash or
   uncommitted file of its own. Report any other branch, worktree or stash, and delete none the work did not make.
   `develop` stays.

**Skip steps 1–5** for a version-number bump, a very small change or a docs-only change. Steps 6 and 7 still apply. The
agent decides which case applies and says why.

**Simplest design first.** Build the simplest design that does what was asked. Name a harder one as an option for the
owner; never build it unasked.

A fix that cannot wait branches from `main`, with the owner's word, and merges under the same steps; `develop` then
takes it in.

Copilot runs steps 1 to 5 with `.github/skills/simplify` and `.github/skills/code-review`. Each file's part above
`<!-- end shared -->` is the same in codegraph and adk-review, and changes only with them.

## Reviewing a change

Check, beyond correctness:

- The layering rules above, and that a program is started only through `workspace/process.py`.
- Tier behaviour read from `DEMANDS`, not from a test of the tier's name.
- A model's quoted text checked with `quoted_at` before it is kept; everything sent to a model scrubbed.
- A new gate sentence written as `coded(code, sentence)`.
- A test for each behaviour, named as a sentence of it, and no test that would call a real model.
- No new subcommand, and no more detail printed than the person needs.
- No change that breaks a hard rule or goes against an accepted decision in `docs/project-records/` (`AGENTS.md`
  says when to read and write the records).
- No choice between real alternatives without a decision record or a `Decision:` line.
