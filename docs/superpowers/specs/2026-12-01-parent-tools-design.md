# What the parent tools met, checked here: phase 36

Designed on 1 December 2026 from the owner's request to analyse OpenSpec and Spec Kit as implemented and find
improvement and hardening options. The owner gave four dumps of the two repositories (`docs/sources/`, not committed);
macOS kept this session from `~/Downloads`, so both were cloned at the same commits instead (OpenSpec `5ef1c35`, Spec
Kit `b2f5ebe`, release 1.4.6), and the dumps were compared with the clones file by file: identical, but for files a
dump held as empty or binary and Spec Kit's version line one commit older. The owner said "double check and validate,
then proceed as recommended". No model call, command, flag or `change.json` field.

## How it was found

Four read-only reviewers, one angle each: OpenSpec's parsing, merge and validation; OpenSpec's skills, updates and
lifecycle; Spec Kit's quality checks and templates; Spec Kit's encoding, Windows and file-safety fixes. Each mined the
fix commits since August (about 180 in OpenSpec, 310 in Spec Kit: each a failure someone met) and checked whether
adk-spec can meet the same one, most by an offline probe. Then every finding built here was checked again in the code,
and its probe run again, in this session.

Most of OpenSpec's parser fixes do not apply: it parses loosely, keys requirements by name and drops or warns, where
adk-spec keeps a strict grammar, keys by ID and refuses. Most of Spec Kit's fixes do not apply either: adk-spec already
reads a byte-order mark and CRLF, decodes git as UTF-8, prints UTF-8, writes atomically and keeps a person's edits.

## Goals

1. **A code fence is read as CommonMark reads one** (`spec_md.fenced_lines`): three or more backticks or tildes; a
   backtick fence's info string holds no backtick; only a line of the same character, at least as long, with nothing
   after it, closes it. A statement opening with inline code (```` ```make``` builds ````) took the next requirement
   into its own, with no finding (OpenSpec a6cd3bc met it). A tilde fence or a longer fence round a shorter one was
   misread too: the owner's open changelog item (a longer fence holding a line of three) is this cause.
2. **A modified or removed ID that another change retired is said so**: the living spec names the change that removed
   it, and the way out (take it out of this delta; to keep its behaviour, add it under ADDED as a new requirement).
   The refusal said "add it under ADDED", which `delta.added-exists` then refuses.
3. **`validate` reads `.spec/config.toml`**: a broken one is an ERROR, `config.invalid`, naming the fault. Every other
   command refused it while the merge gate passed it (OpenSpec ae7ad75).
4. **`validate` names what no command reads, and no ID is handed out twice**: a folder under `changes/` with no
   `change.json`, an entry under `specs/` that is no folder holding `spec.md`, and the same in a change's `specs/`, each
   a WARNING. The IDs a change folder with no `change.json` spells stay taken, as those of a change whose state does not
   read do (OpenSpec 09a999b, e01ed07). A name with a leading dot (`.gitkeep`, `.DS_Store`) is passed over.
5. **`init` refuses the home folder and a root that does not exist**: in the home folder it wrote
   `~/.claude/skills/adk-spec/SKILL.md`, which Claude Code loads in every project, and every repository below then
   found that workspace (OpenSpec ee9038a, 0671026, 137404b).
6. **The skill copy the README gives Antigravity is no code**: `.agents/skills/adk-spec` is left out of the
   repository's listings as `.claude/skills/adk-spec` is (phase 23's review found the first), and `init --refresh`
   refreshes it where it is there and holds a text adk-spec shipped; it never makes one (OpenSpec a0993e9).
7. **A delta or task holding a `[NEEDS CLARIFICATION]` marker is sent back** by its drafting gate: an open point
   belongs in the brief, where it is asked and blocks the approval; in a delta it blocked nothing and reached the living
   spec at archive (Spec Kit's spec template puts markers in requirements). The brief's own pattern, so no false hit.
8. **Control characters never reach the terminal**: everything the command prints passes one filter at the process
   boundary, a control character but a tab or a line end printed as its escape (`\x1b`). A spec line holding an
   escape sequence repainted the terminal through `validate`'s finding (Spec Kit strips them, 68815a8 and others).
9. **Test output in a Windows code page is read**: each line decoded as UTF-8, else in the locale's encoding, else
   with replacement marks, after a cut line is dropped as bytes. A cp1254 test name came back as replacement marks to
   the `verify` model and `verify.md` (Spec Kit 17b4a98).
10. **On Windows a held file is waited for about 5 s, not 0.3 s**: the move is tried 9 times, each wait doubling. An
    antivirus scans a file just closed (OpenSpec b30672c).
11. **`git check-attr` is asked 100 paths at a time**: 500 long paths passed Windows' command-line limit.
12. **The lint holds every text open to an encoding** (ruff `PLW1514`, a preview rule selected alone): none is
    missing today; CI's Windows job sets `PYTHONUTF8`, so a slip would pass it (Spec Kit met about 20).

## Left, with reasons

- **The strict tier's drafting gate sending back the warnings its approval blocks** (Spec Kit's reviewer's main
  point; confirmed: `propose` can write a strict change its own approval refuses). It adds model retries to every strict
  draft with a warning: a live measurement first. With it, the owner's: a strict change that drops a scenario on purpose
  cannot be approved, as a warning blocks there with no override, and the warning says "confirm it is meant to go".
- **A scenario step or retired entry wrapped over two lines** (OpenSpec c170dc7): refused loudly today, and a formatter
  wraps only where set to.
- **Two requirements whose names differ in case or spacing; an ADDED name a living requirement holds** (OpenSpec
  767d63c): two new codes whose severity is the owner's.
- **Two open changes that create one capability** named in the approver's view: rare, and `archive` says what to do.
- **The skill's implementing steps** (tick only what is done, say a narrowed scope, name each repository's folder in a
  change that spans several): text the assistant is told; with the live proof in an editor.
- **A global clean filter (Git LFS) dropped by git's settled environment**: an unchanged file can read as changed after a
  checkout. That environment is shared with adk-review: decided with its session.
- Lower value: `status` naming an out-of-date skill; `Spec.md` read on macOS and not on Linux; a restart hint after
  `.mcp.json` changes; a Windows long-path hint; Spec Kit's checks that are noise in code (vague words, measured at 59%
  precision before), or prompt changes (failure-path scenarios), or need the question round measured live first.

## After the review

One cleanup review, four angles, applied in one pass:

- **One listing gives a folder's held names and the rest**, and `validate` reads no change's state twice. (It had a
  stray said wherever its folder is read; the code review took that back, below.)
- **The home folder is no workspace for any command**: `Workspace.find` passes over it, so `init --refresh` from a
  folder below no longer wrote the skill there; a missing root stays the command line's refusal.
- **Direction overrides are escaped too** (`U+202E` and its kin), which turn round the text after them; Python's
  wider "not printable" was not taken, as it holds the joiners Persian and Hindi text needs.
- **Smaller**: one table of the skill's places, which `init` and the listing both read; a config error's reason held
  apart from its path; one way to say why a file would not read; one render a gate try; git asked `diff` alone, as
  `binary` unsets it; output decoded whole where it is UTF-8; the fence tests folded into two.
- **Left**: the marker held in `validate` too, for a delta written by hand (the H10 decision keeps it at the gate);
  the 5 s wait on Windows for a write that is only best-effort, until a Windows run shows it; one helper for a cut
  line in bytes and in text, which the type checker refused.
- One test's fence was closed by a line with text after it, which CommonMark reads as no closing line: the test was
  wrong, as goal 1 says.

## After the code review

One code review, and a second cleanup review the owner asked for, applied in one pass, each finding by a test that
failed first:

- **A stray is said by `validate` alone, as goal 4 says**: every command that reads the living specs stops on any of
  their faults, so one `specs/README.md` stopped `approve`, `archive`, `plan` and `rebase` as a spec that does not
  read, and a note beside a change's deltas stopped `rebase` and a revision as a delta that does not read. A stray is
  no fault of a file that is read: a reading gives again only the faults of the files it reads.
- **A marker quoted as code asks nothing**: one in a code span or a fence names the syntax, and a requirement or task
  that named it was sent back on every try. It is looked for once the text reads back, where every fence closes.
- **A folder that holds no change is no overlap**: its IDs stay taken, but the approver's view named it as another
  open change whose archive would stop this one.
- **The home folder's `.spec`, passed over, is named** in the refusal, for a repository whose root is the home folder
  (dotfiles, or a container whose home is the project), which read as no `.spec` at all.
- **A config that does not read is a `ConfigError` too** (the second cleanup review): `init`'s guard for a config fault
  let a UTF-16 one past, and a refresh ended as a refusal after the skill was written. One that will not open is now a
  refusal, exit code 2, as every other config fault is.
- **Smaller**: `writelines` passes the same filter as `write`; the fence reader tests its opener once; the move's
  docstring says it waits about 5 s; two tests bind a result once.
- **Left**: a living spec that read before can stop reading after the upgrade (a `~~~` line, a closing line with text
  after it): that is goal 1, and the refusal names the line and how to close it, which `validate` says too. A Windows
  move that can never succeed, onto a read-only file, still waits its 5 s: an antivirus' hold fails the same way at
  first, and telling them apart costs more than the delay. Test output in the OEM code page (`dotnet test`): which one
  a program writes is unknown, and the locale's is goal 9's case. One loop for the capability folders `specs()` and a
  change's reading both walk: it predates the phase.

## After the owner's second code review

The owner ran a deeper code review after the merge; its findings applied in one pass, each by a test that failed
first:

- **Help in no colour**: Python 3.14's argparse colours help on a terminal, and the filter spelled each colour out
  (`\x1b[1;34musage:`) on every `--help` and usage error. The command's parser is made with `color=False`, which
  each command's parser takes from it. A traceback, a bug's, and LiteLLM's log lines in a live run still have their
  colours spelled out: the switches for them are private or reach the programs a run starts.
- **No stream, no wrapping**: with stdout closed, or under `pythonw`, the filter wrapped `None`, and `init` stopped
  after making `.spec`. A missing stream stays missing, and `print` writes nothing to it, as before.
- **A removal's name is none of the draft's**: a removal names its requirement as the living spec does, and one named
  with a marker before this phase could never be removed. (Taken further below.) The send-back now says how to name
  the syntax: quote it as code.
- **A cut test output starts at a line end, a carriage return too**: cut at a line feed alone, a progress line's every
  update went with the first line; and a window with no line end kept half a character, so that line was read in
  the code page. What is left of the character is dropped instead.
- **The home folder however it is spelled**: `resolve` keeps the letter case typed, so `/users/emrec` passed the
  guard on macOS and `init` wrote there. The folders are compared as files (`samefile`).
- **Smaller**: a copy of the skill reached through a link is the file it leads to, never skipped at each refresh; a
  removal of a retired target is told it is removed already, not to add it back; `write` returns the count it was
  given.
- **Left**: the brief counts a marker in code as an open point still: its markers are rendered from its open points by
  code, never quoted, and changing what it counts reaches the question round and the approval. `git check-attr` is
  asked 100 paths a call, not by length: past the limit takes paths of more than 327 characters on average.

## After the owner's deep cleanup review

The owner asked for a cleanup review of the whole phase, each change read with its callers; applied in one pass:

- **The marker gate reads what the model wrote**: the delta without its removals, and each removal's reason. A
  removal's name alone is copied from the living spec, by code. Subtracting every marker the living spec held let an
  added requirement repeat one, and rendered the living spec on every try.
- **One line end in a test output**: the decoder reads a line a carriage return ends on its own too, as the cut and
  `normalise` do; a cut drops only what is left of a character cut in two, and the first line goes as it did before
  this phase. The pattern for a first line is gone.
- **What the review passes left behind**: the config's read faults are a `ConfigError` alone, so the catches of a
  `NotTextError` or `OSError` around it went, and a docstring that still named one; `_why` went back into its one
  caller; colour is turned off on the command's parser alone; the listing that gave a folder's held names and its
  strays together, when no caller used both, is two again; the sentence for a file not UTF-8 is held once.
- **Tests**: the marker tests share two helpers; the two tests of `init`'s guard for a config fault are one; a test
  fake of a held file is the shared one; an assertion another test makes went.
- **Left**: nothing the efficiency review measured is material (a few milliseconds a command or a try at most).

## After the owner's third code review

The owner ran a third code review and asked for every validated finding fixed; applied in one pass, each by a test
that failed first:

- **A marker is the validator's to find, whoever wrote it**: `delta.marker` and `tasks.marker` are WARNINGs that hold
  the approval at every tier, as the brief's open point does, so one a person writes into a delta or `tasks.md` no
  longer reaches the living spec at archive. The drafting gates send back what the validator finds, warning or not,
  and their own marker check went. A warning, not an error: plain `validate` in CI still passes a workspace that
  passed before, as H10 asks; `--strict` fails on it, as on the brief's.
- **A gate never raises on a reason**: a removal's reason opening like a fence, read alone, was a fence never
  closed. Markers are now read with no fence where one does not close, as `changed_ids` reads them.
- **A fence written before this phase is refused with the rule it breaks**: the refusal names the line and says that
  only a line of the fence's character alone closes it, and that a fence holding another needs more of it. Read the
  old way, such a file was misread as CommonMark renders it; the person fixes it once, told how.
- **A traceback in no colour**: `sys.excepthook` is `traceback.print_exception`, which colours nothing, as Python
  3.14's own does on a terminal. The last of the colour family, LiteLLM's log lines, stays: its switch is the
  environment, which reaches the programs a run starts.
- **A `--root` that is not a folder is refused by every command**: it found the workspace above it.
- **A file put back is waited for as a file moved is**: the rollback of a set is retried on Windows as the move is.
- **A code page's own characters stay**: a cut drops at most three bytes left of a UTF-8 character, and only where
  what follows reads as UTF-8; a line holding a whole UTF-8 character is read as UTF-8 with a stray byte replaced,
  not in the code page.
- **`git check-attr` is asked by the length of its command line**, not 100 paths a call: long paths passed Windows'
  limit at 100 too.
