# The audit of 23 December 2026: what holds, and what phase 45 builds

The owner asked for a read-only audit of hardening, performance, architecture, the user's experience and the market,
then: "double check and validate all findings, then proceed as recommended, build the validated P0 & P1 items".
Five agents read the code at `8720bbb` in parallel, each offline, with no model call. Each finding below was
checked again before it was kept: by a probe in a temporary repository, or by reading the code it names.

## Method

- Hardening: probes of the scrub, the lock, the config reader and the grammars (16,000 mutated files raised only
  `GrammarError`; 12,000 odd model answers passed the drafting gates without a crash).
- Performance: a logging `git` on `PATH` counted processes; the fake model ran `propose` and `plan` on a copy of
  this repository. The machine was loaded by other sessions, so counts and ratios hold and wall times are rough.
- Architecture: complexity near the limit, the suite's durations, line coverage through `sys.monitoring`.
- The user's experience: every offline journey, in temporary repositories, with `SPEC_PROVIDER` set to an arm that
  does not exist, so no model could be called.
- The market: the competitors' changelogs and releases from November and December 2026, each claim with its source.
  It builds on `docs/reports/Spec tool feature opportunities.md` (November), whose options 1 to 5 phase 16 built.

## What is sound, and stays

- Four layers, enforced on the syntax tree and at run time; offline commands import no engine module.
- All-or-nothing writes with rollback; the writer lock; signals and process trees; the Windows job object.
- Git hardened (no person's config, no external diff, a timeout on every call); paths a model names held to git's
  list, links refused, a key's file withheld.
- The scrub plugin fails closed; recordings scrubbed and ignored; terminal output escapes control characters; CI
  annotations escaped.
- One table of what each tier demands, one quote check; stages and gates small and shared; the fake model goes
  through ADK's real registry.
- Ahead of the market (the research, with sources): evidence checked in code at the level of a quote; evidence kept
  after the change is archived, with suspect requirements; approval by a person, as file fingerprints; a merge gate
  with no model call; overlaps between open changes found at approval.

## The owner's decisions

- The test command `verify` runs is held to the committed `.spec/config.toml`, and the provider keys are kept from
  the tests, from the terminal too, not only under the MCP server: "Always".
- The requirements whose evidence a pull request changes are listed by `validate` in CI, in this phase: "Build it
  now".

## Phase 45 builds (P0 and P1)

P0:

1. The scrub misses common secret names: `passphrase`, `private_key`, `credentials`, and keys named `signing`,
   `encryption`, `master`, `client` or `access`; and `curl -u user:pass`, `mysql -p<password>`. Confirmed by probe:
   each passes unchanged. A missed secret reaches the model and can be quoted into `context.md`, `profile.md` or
   `evidence.md`, which are committed. The new words are measured over the installed packages and this repository
   first, as `domain/secrets.py` asks of every rule. Built as adk-review measured and landed them, in their final
   form after five review rounds there (`a892911`): the names, their first letters asked first, a passphrase and a
   key's kind read by patterns of their own, and the type annotation read in one pass on the name's line. `curl -u` and `mysql -p` were left out there, as no line of 3.2 million measured held one (below).

P1:

2. `verify` holds the test command to the commit, and keeps the provider keys from the tests, everywhere (the
   owner's decision above). Confirmed by reading `interfaces/cli.py` (`_tested`: both under `SPEC_TOOL_CALL` only).
3. `new` writes a brief whose `Capabilities` section is empty with no hint, so `validate` refuses it with nothing to
   follow; it gets an open point that names the form. The README's "Writing a change by hand" gets one complete
   small delta and task list, as the grammar reads them. Confirmed by probe.
4. A requirement ID with a short number, `REQ-AUTH-1`, is said not to carry its capability, when the number is what
   is wrong. Confirmed by probe.
5. The next step says "fix what `adk-spec validate <id>` lists" where one kind of finding holds the change and its own
   step is known: a delta based on a living spec that moved says to read the review, update the delta and rebase.
   Confirmed by probe.
6. Open points in a brief are warnings that block approval: `validate` passes with exit 0, then `approve` refuses.
   The summary counts the ones that block, and each names its line. Confirmed by probe.
7. `rebase` records new bases for a delta nobody updated, voids the approval, and says nothing of it: approved and
   archived again, the delta replaces what the other change archived. Confirmed by probe (three failed attempts
   became seven). `rebase` now says the delta is as approved, and what that means.
8. In a pipe or a CI log, standard output comes after standard error, so "the finding above" points down. Standard
   output is line-buffered. Confirmed by probe.
9. `init` in a folder below a git repository's top, or with no git at all, writes `.spec`, the skill and
   `.mcp.json` and says nothing; an editor opened at the top reads neither file. A note says so. With
   `--no-explore` the next step names the empty constitution. Confirmed by probe.
10. When every task is ticked, the next step still says to implement `tasks.md`; it says to run the closing command.
    Confirmed by probe.
11. The `config.toml` that `init` writes shows none of the settings that keep a file from a model or cap the spend,
    and says the tier is for "a new change" where it is `new`'s alone. Confirmed by reading `workspace/config.py`.
12. The MCP tools' descriptions say nothing of a model call or of minutes of waiting; `status`'s "Waiting on you"
    reads to an assistant as itself; the change's ID is described as "The change". Confirmed by reading.
13. An update of a saved change record (`model_copy(update=...)`) is not validated: a misspelt key is dropped and a
    wrong value saved, refused only by the next read. Confirmed by probe. Updates go through one validating helper.
14. `DEMANDS`, the one table a reader should read, is eight positional values a row, six of them booleans. Its rows
    name their fields.
15. `status` and `validate` diff the untracked files once for each verified change, the same text each time: with
    six verified changes and forty new files, 278 git processes (measured). The untracked part is read once a
    command for each repository.
16. The new feature: in CI, `validate` lists each living requirement whose evidence names a file the pull request
    changes, as a notice that blocks nothing (the owner's decision above).

## Left for later (P2), with the reason

- The code graph is built again by every `propose`, `plan` and `init` (about 1.2 s on this repository), and its
  `graph.json` is written again at the same commit and never read by adk-spec; codegraph 0.5.3's kept records would
  parse only changed files. Small beside a model's latency.
- The evidence quote checks flatten a whole file for each quote (about 8 ms a quote, growing with each archive);
  every offline command imports codegraph (about 15% of its start).
- Stages send their stable material in different orders, so a provider cannot reuse a cached prefix; it changes
  what a model is told, so a live measurement first.
- `cli.py` keeps building each app's starting state by key, twice for `propose` (the command and `adk web`); the
  argparse object is threaded into helpers; 59 lines pad their label by hand. A split of `cli.py` still does not pay.
- A task's `verify:` command is in `tasks.md` and in what the verify stage is sent, and no command runs it (corrected
  on 24 December: this said it is shown to nobody); MCP tools read repositories a committed `change.json` names;
  deeply nested TOML raises `RecursionError` (probed on 24 December: about two thousand brackets deep, so left).
- Built on 24 December: the lock's refusal could lead an assistant to remove a live lock. It now names the process of
  a run still going, to be waited for, and speaks of removing the file only where the code cannot tell.
- `--root` after the command; findings unsorted and without lines in general; `status --json`'s task count as a
  string; messages that show internals; the README's length and the guide's phase labels.
- The market's other openings, each a design of its own with the owner: the offline checks in the assistants'
  hooks; `met` backed by test coverage of its evidence lines; the skill served over MCP (against a recorded
  decision); a `REVIEW.md` bridge to AI reviewers; spend shown before and after; structured MCP results.
- A password on a command line, `curl -u user:pass` and `mysql -p<password>`: adk-review measured the shapes and
  left them out, as no line of the code it measured held one; the scrub shapes change there first.
- The suite in parallel (`pytest-xdist`): time it once on an idle machine; it is a tool all three repositories
  share.
