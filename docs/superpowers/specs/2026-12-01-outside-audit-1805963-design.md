# An outside audit checked: phase 31

Designed on 1 December 2026 from an outside audit of `1805963` (Antigravity's, read as data). Three read-only
verifiers and this session checked each of its 30 items in the code, each tried to disprove it, and reproduced what
could be reproduced offline. The owner said "double check and validate, then proceed as recommended with validated
tasks": this phase builds the twelve that held and are worth their cost. No model call, command, flag or
`change.json` field.

## Goals

1. **H2: a member is a lead only where the code may truly not define it.** On adk-spec itself `undefined()` named 8
   of 11 real members as defined nowhere: an attribute set in a method (`self.names = ...`), which the graph does not
   hold, and a member a class takes from a base outside the repository (`BaseModel.model_copy`). Now a class with a
   base outside the repository (`object` aside) is open, and a member whose name stands in its class's own lines is
   defined. Checked and left: holding a statement to the classes its file defines or imports, which the audit asked
   for, would hide a member named in a note about a file that never imports its class, a lead the review needs.
2. **H4: a cut read is read on.** A `path::Name` or `path:N-M` read cut at the round's cap could not be read on:
   named again, its key was already asked, and the round ended with nothing new. Each such read now remembers where it
   stopped, and named again it reads from there, as the survey is told.
3. **H13: a text is scrubbed before it is cut.** `context.md`, `profile.md`, `lessons.md` and a reading's text were
   cut at their cap before the `Scrub` plugin saw them, so a secret across the cut lost the shape a pattern needs
   (reproduced: a quoted password's head was sent). Each is scrubbed whole first, as `source.py` says of every file.
4. **H1: codegraph pinned where every installer reads it.** `[project] dependencies` named a bare `codegraph`, and
   PyPI holds an unrelated package of that name (1.2.0, another author): a `pip install` of adk-spec took that one. The
   dependency is now a direct reference by commit, which Hatch is allowed to keep, and Dependabot leaves it: a bump
   stays a reviewed change of the rev, decided with adk-review's session.
5. **U5: the skill and the MCP server say where planning stops.** A request to build or fix something through
   adk-spec writes no project code until `status` shows the change approved; and no file in `.spec/` is created by
   hand: `propose` writes a change, and `init` is the person's.
6. **H6: `init` names an install only where an editor would not find it.** Run through `uv run`, the checkout's own
   `.venv` stands first on PATH, and the installed tool after it was never looked for.
7. **H10: no change is verified with nothing judged and no test run.** A change with no delta (`skip_specs`, set by
   hand) and no test command came out `verified`; it now stays approved unless a person gives a reason. Its brief
   needs no capability.
8. **H14: no blank path in `remaining.md`.** A task naming `./` no longer adds an empty entry.
9. **H7: listing Gemini's models gives up after 30 seconds**, as listing Copilot's does.
10. **U3: the answer prompt edits its line** on macOS and Linux, through `readline`, where arrow keys printed `^[[D`.
11. **U1: the docs say what is built.** The usage guide gains the skill, `.mcp.json` and the code graph; the README's
    tree shows `.mcp.json`; the roadmap's Windows line says CI runs there now.

## The rest, and why

| Item | Call | Why |
|---|---|---|
| H5 | Later | Building the graph from raw text is 2.5 times as fast (397 ms to 154 on adk-spec), about 0.25 s before calls that take minutes, and it touches the reading's guards |
| H9 | Later | Code fences of four backticks or `~~~`: only a file written by hand meets them, the drafting gates refuse them, and a changed parser can change a requirement's fingerprint |
| H10, its other parts | Later | New warnings (a `TBD` purpose, a scenario named twice, capabilities against deltas) would fail `validate --strict` in CI for a workspace that passes today |
| H11.4, H14.1, A2, C6a | Later | A test of the tool list against the commands; the recorded model per role; a graph across `--with`; a note on edited files no task names, whose noise is not measured |
| A5 | codegraph | `importers` misses a caller through a re-export: a change request to codegraph's session (amb #740) |
| H3, A1, H6.2, H7.2, H11.1-3, H12.3, H13.2, H14.2 | Not real | `adk web` builds no graph; codegraph costs 4 ms of a 100 ms start; the destructive hint is a tested choice; the test output is capped; the signal handler runs on the event loop's thread; the scrub hides a key's block whole; the Copilot variables name files |
| H7.3, H8, H12.1, H13.3, U1.3, U2.2, U3.1, A3, A4, C4 | Decided before | The roadmap and the phase 17, 22, 23, 24 and 30 designs |
| C1, C6b | Waits | Live calls: the owner's go-ahead |

## After the review

One cleanup review (four reviewers) and one code review, their findings applied in one pass, each tested:

- **Nothing judged names its way out.** Left approved, the change's next step said to verify again, which ended the
  same way each time, and over MCP no `--override` can be given. `Verification.judged` is now the one rule:
  `verified` reads it, and the next step names the test command to set, or `verify <id> --override "<why>"`.
- **The member rule, tightened** (both reviews): a base the repository makes some other way than a class is open; one
  of Python's own (`object`, `Exception`, `ABC`, `Protocol`, `Generic`) is asked for the member rather than taken as
  open; a member counts as set only through `self.` or `cls.`, as a word in a docstring or `self.handle.close()` hid
  a lead; the graph is asked before a file is read; and the class's lines are this repository's own
  (`Source.undefined`), as a path under a `--with` repository's name was read from that one.
- **One rule for PATH less adk-spec's own environment** (`process.without_own`), used by the test runner and by
  `init`'s hint, which had grown a second, different one.
- **`.` is the top folder too**, as `./` is, in a task's `files`.
- **The skill and the server say "create no file in `.spec/` by hand"**, not "write none": a step `status` names may
  be an edit of one.
- **Smaller:** a cut read's chain resolved where it is recorded; a read's end computed once; one timeout for both
  arms' model lists; test helpers reused.
- **Left:** a task naming the top folder still reads as touching no file beside a `[P]` neighbour (rare, and before
  this phase too); a `context.md` written past its cap is scrubbed again on each read, about 4 ms.

## Calls made in the design (the builder's)

- **H2 reads the class's own lines** rather than asking codegraph to hold attributes set in methods: adk-spec reads
  the file anyway, the graph checks and the reading confirms, and codegraph's session was asked whether it plans them.
- **H4 changes nothing for a plain path**, which reads on from the line it reached, as before.
- **H13 scrubs only a text past its cap**: one within it reaches the plugin whole.
- **H10 asks for one verdict or one test run**: a change with a delta always has a verdict, so only the hand-set
  `skip_specs` meets the rule. A change verified before this phase with nothing judged keeps its status.
