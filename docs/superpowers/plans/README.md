# Plans and roadmap: where the project stands

## The golden rule

The owner's, 22 November 2026: few subcommands, simple flows, and no user overwhelmed with detail. The measure is
**easy to understand**, not the fewest commands.

How it is applied in every phase below:

- A command exists where a person decides something. The tool's own work happens inside it.
- A new capability goes inside an existing command. No phase below adds a subcommand.
- A command prints what it wrote, what needs the person, and the next command. Detail goes in files.

## How to read this

- A **phase** is one plan in this folder. It is built test first, cleaned up (`/simplify`), reviewed
  (`/code-review`), committed and merged to `main`. No phase ends with uncommitted work.
- A **design** comes before a plan where a phase is large or changes what a person does. It lives in `../specs/`
  and needs the owner's approval. A **plan** names the exact files and tests and is written once its design is
  approved.
- A detailed plan is written for one phase at a time, just before it is built, because each phase so far has
  changed the next. A phase further out has its expected shape below, which its own design confirms or changes.
- No live model call is made without the owner's go-ahead in so many words.

## Done and in progress

| # | Phase | Plan file | What it delivered | State |
|---|---|---|---|---|
| 1 | Foundation | `2026-11-21-adk-spec-foundation.md` | The `.spec/` tree; parsers and renderers; the validator; `init`, `new`, `validate`, `status`, `rebase`, `approve`, `archive`. No model. | Done |
| 2 | Model stages | `2026-11-22-adk-spec-model-stages.md` | `propose` and `plan`, each stage behind a gate; the token ledger; both provider arms. | Done, confirmed live on Copilot |
| 3 | Check and verify | `2026-11-21-adk-spec-check-and-verify.md` | `check` and `verify`, each finding held to a quote code finds; recordings; the measurement script. | Done, measured live twice. The Gemini arm and a run on Windows are the owner's |
| 4 | Questions in code | `2026-11-21-adk-spec-questions-in-code.md` | A brief names its open points and code asks them: one model call fewer a round. | Built and merged. Its live proof waits for the owner's go-ahead |
| 5 | The simple flow | `2026-11-22-adk-spec-simple-flow.md` | A standard change in four commands, a lean one in three: `propose` writes the whole change, `approve` records bases and makes the check. Help in three groups, progress lines, a `next` line. | Built, cleaned up, reviewed and merged. Its live proof waits for the owner's go-ahead |
| 6 | Brownfield, part 1 | `2026-11-22-adk-spec-brownfield-context.md` | `propose` reads the code that matters before it plans, and writes `context.md`, every statement with a quote code found. Secrets scrubbed from every request; `[repository] exclude`. | Built, cleaned up, reviewed and merged. Measured live: `integration` 5/5, and one `propose` on adk-spec |
| 7 | Brownfield, part 2 | `2026-11-22-adk-spec-across-repositories.md` | A change names the repositories it spans (`--with`); one reading covers them, a model reviews it, `context.md` says what is unknown; `verify` judges the work in all of them. | Built, cleaned up, reviewed and merged. Measured live: `across` caught 5/5 |
| 8 | Brownfield, part 3 | `2026-11-22-adk-spec-init-profile.md` | `init` reads the code, writes `.spec/profile.md`, drafts rules already true of the code into the template constitution; every change's reading starts from the profile. | Built, cleaned up, reviewed and merged. Measured live: `profile` 3/5 and 5/5, then a fix |
| 9 | Tests as evidence | `2026-11-22-adk-spec-verify-tests.md` | `verify` runs the test command a person wrote in `.spec/config.toml`, in every repository of the change; a failing run blocks "verified" unless overridden. | Built, cleaned up, reviewed and merged. Measured live: `propose` to `verify`, the tests run and passed |
| 10 and 11 | Sizing by rule; revising by instruction | `2026-11-22-adk-spec-sizing-and-revising.md` | The sizing rule was removed by the owner after review: the model sizes every request. `propose "<instruction>" --id <id>` revises an open change, keeping its tier, its IDs by name and what the instruction does not reach, and says what it added, changed and dropped. | Built, cleaned up, reviewed and merged. Measured live: sized by rule, revised with its IDs kept |
| 12 | A lessons file | `2026-11-22-adk-spec-lessons.md` | `.spec/lessons.md`, shared through git and read by every drafting stage: a person's corrections, and a line adk-spec adds in code for each fault a gate sent back that the next try fixed. `approve` names a drafted file a person edited, once. No model call. | Built, cleaned up, reviewed and merged. Measured live: a lesson written and counted |
| 13 | The `strict` tier | `2026-11-22-adk-spec-strict-tier.md` | A design always owed; `propose` stops after the brief and specs for a person to read, and `plan` goes on; two different names approve; a warning blocks, with no override. What each tier demands is one table in the domain. | Built, cleaned up, reviewed and merged. Measured live: the stop, a design, two names |
| 15 | Research during planning | `2026-11-23-adk-spec-research-during-planning.md` | `propose` reads the code, and the project's installed libraries offline, before the brief; the brief asks only what the code cannot answer, in order of what depends on what, and "yes" takes a suggestion; rules from the skills the owner pointed to in the brief, specs, tasks and check. | Built, cleaned up, reviewed and merged; measured live, a fault the first run found fixed |
| 14 | Inside a coding assistant | `2026-11-22-adk-spec-mcp-server.md` | `adk-spec-mcp` serves six commands as MCP tools to a coding assistant (`propose`, revising too, `plan`, `check`, `verify`, `status`, `validate`), each run as the terminal runs it; approving and archiving stay the person's. | Built, cleaned up, reviewed and merged. Its live proof, in VS Code and in Claude Code, waits for the owner |
| 16 | Evidence and review | `2026-11-24-adk-spec-evidence-and-review.md` | The approver's view of each requirement a change touches, and who else is changing it; unmet verdicts written as the next work; `verify`'s evidence kept beside each living spec, a requirement whose code is gone noted as suspect; `validate` as a merge gate with GitHub annotations; a pull request's summary and a changelog. No model call, command, flag or `change.json` field. | Built test first; five cleanup and code reviews, and a closing one; merged |
| 17 | Freshness and proof notes | `2026-11-25-adk-spec-freshness-and-proof-notes.md` | From an outside discovery report, each option checked by four verifiers: the profile's quotes checked against the code (`status`, `propose`); a drafted `[P]` held to its rule. A `verify` note on proofs the work removed was built and taken out after three reviews. No model call, command, flag or `change.json` field. | Built test first; merged after its cleanup and code review |
| 18 | Context kept and said | `2026-11-25-context-kept-and-said-design.md` | From the owner's question whether context is lost between the layers: the person's answers kept in `context.md`; the reading's cuts said (statements and unknowns past their budgets, the searches and listings made); unknowns and what was left out above the statements; a folded tree naming the top files; a cut test output marked. The exact scrubbed-quote check (a quote is looked for as it was shown) replaced phase 17's guess by shape. No model call, command, flag or `change.json` field. | Built test first; merged after its cleanup and code review |
| 19 | Secrets and links | `2026-11-26-adk-spec-secrets-and-links.md` | From the audit of 25 November, its P0, each checked again in the code: credential lines with a comment, a compose list mark, `set` or a command's option scrubbed, with `-e`, `--env` and `--build-arg`, bare or in quotes; a key held in a string withheld; a link under `.spec/` refused when the workspace is opened, Emacs' lock passed over. Left out: `.netrc` lines, Docker's `auth`, a connection string's password with no digit, a Dockerfile's legacy `ENV NAME value`; the walk costs 172 ms over 2,000 archived changes. No model call, command, flag or `change.json` field. | Built test first; merged after its cleanup and code review |
| 20 | Stopping and the verify tool | `2026-11-26-adk-spec-stopping-and-tool-verify.md` | From the audit of 25 November, its H1 and S4: SIGTERM and SIGHUP heard as Ctrl-C, and a command asked with SIGTERM before it is stopped whole, so a cancelled tool call, a closed terminal or a `kill` stops the tests it started; the MCP `verify` tool runs only a test command committed as it stands, and takes no `bases`. Windows unchanged (the job object waits). No model call, command, flag or `change.json` field. | Built test first; merged after its cleanup and code review |
| 21 | A typed seam and a loud fake | `2026-11-26-typed-seam-and-loud-fake-design.md` | From the audit of 25 November, its A1 and A2, with no change of behaviour: the CLI's seam with the engine typed under `TYPE_CHECKING` (the checker then found four ledgers that may be none); a rule of the tests' fake model that no request matched fails its test, `answers_if_asked` for a default. The 71 copied stage openings in the tests are left: a reworded one now fails loudly. | Built test first; merged after its cleanup and code review |
| 22 | Plainer output | `2026-11-26-plainer-output-design.md` | From the audit of 25 November, its U1-U8: progress in plain words with the time; one figure for what was spent; `verify` saying its outcome and naming each requirement, `remaining.md` too; the other repositories said before the reading, once; each command's help saying what it does and whether it calls a model; the question round said plainly, with a prompt at a terminal; `init` saying no test command is set; the README's samples as printed. No command or flag. | Built test first; merged after its cleanup and code review |
| 23 | The skill's routes and its refresh | `2026-11-26-skill-routes-and-refresh-design.md` | From the audit of 25 November, its C1-C3 and U12: the skill says what to run for what a person asks and stops at their decisions; it names where `reports/summary.md` is, as the MCP instructions do, and leaves remaining.md to the step `status` and `verify` print; `init --refresh` replaces a skill whose text adk-spec shipped, known by its hash, and keeps an edited one. C2 changed by validation: no second copy in `.agents/skills/`, which Copilot would list twice; the README says how to copy it for Antigravity. | Built test first; merged after its cleanup and code review |
| 24 | Small hardening | `2026-11-27-small-hardening-design.md` | From the audit of 25 November, its P2, triaged: the README's CI example pinned and read-only (S7); `login` loads LiteLLM in production mode (S8); a job-summary cell holds no Markdown of its own (S9); untracked files past what a diff is read for refused by their size (H2); an evidence check reads each file once, and none past the reading's cap (H3). Left, with reasons: H4, H5, S6, A3, A7. | Built test first; merged after its cleanup and code review |
| 25 | Evidence and test isolation | `2026-11-27-evidence-and-test-isolation-design.md` | From an outside audit of 171f1c4, checked item by item: evidence looked for only in files git tracks, through no link, with each repository's own exclusions, in scrubbed text (a probe had read `.git/config` and `.env` through it); a tool call's test run holds no provider key; a provider's error text scrubbed; no package folder read through a link; the SIGHUP test under a runner that ignores it; two help texts. Not real: its signal race. Its code review: tracked files alone (a pull request writes its own `.gitignore`), a value on the line after its name hidden in a diff too, a provider's error answer scrubbed. | Built test first; merged after its cleanup and code review |
| 26 | Plain lines | `2026-11-27-plain-lines-design.md` | From the audit of 25 November (U9, U10, U13, C6) and the outside audit (H7): one read line with the approver's view; one label column for `approved`, `archived` and `made`, a `next` line after `new` and `archive`, notes in `validate`'s count; tasks ticked in `status`; a brief to fill from `new`; a suspect requirement names `propose`; the living specs' cap checked before the reading. Left: bare commands (U11), a `tasks.md` skeleton. | Built test first; reviewed once with phase 27; merged after its cleanup and code review |
| 27 | Small refactors | `2026-11-27-small-refactors-design.md` | From the audit of 25 November (A4, A5, A6, A8): `counted` and `first_of` for 20 hand-written counts and lists; `layout`'s file names end in `_FILE` and the constitution's stage key is `RULES_TEXT`, so no alias is left; the MCP server's endings keyed by `EXIT_*`; two tests no longer wait out `DRAIN_S`. | Built test first; reviewed once with phase 26; merged after its cleanup and code review |
| 28 | MCP setup written by init | `2026-11-27-mcp-setup-design.md` | The owner's ask, over a terminal UI: `init` adds `adk-spec-mcp` to the repository-root `.mcp.json`, which VS Code's Copilot and Claude Code read, the same on every machine; other servers and a person's own entry kept; no second entry beside a `.vscode/mcp.json` that starts it; the install named where it is not on PATH. | Built test first; reviewed once with phases 26 and 27; merged after its cleanup and code review |
| 29 | The code graph beside the reading | `2026-11-27-code-graph-design.md` | The owner's: codegraph, a library of its own shared with adk-review, pinned by commit; a second opinion, never the source of truth. The scout sees files ranked for the request (rare words, a PageRank near them) beside the tree, `init` the most imported; a stage reads one definition by `path::Name`; `within` names the enclosing definition where the file agrees; the review is given files ranked first that no round read and names no code defines; the tasks stage what imports and tests the files found. Decided with adk-review's session. | Built test first; reviewed once; merged after its cleanup and code review |
| 30 | The graph kept for every tool | `2026-11-27-code-graph-design.md` | The owner's: whichever tool builds it, the graph is kept in `.codegraph/` under the project, so each uses the same one. adk-spec keeps a graph there only where it is exactly its commit's (no Python file changed, untracked, assume-unchanged, excluded or withheld), as its label promises every reader, and leaves the kept one alone otherwise; it does not read it back, as building costs about a second and another tool's graph keeps other rules. codegraph v0.2 holds the store, an ambiguous import's candidates, a strict reader, adk-review's ancestor rule and `load(commit=)`. Decided with adk-review's session. Also: two git tests read on Windows as elsewhere. | Built test first; reviewed once; merged after its cleanup and code review |
| 31 | An outside audit checked | `2026-12-01-outside-audit-1805963-design.md` | From an outside audit of `1805963`, its 30 items each checked in the code by four verifiers: a member is a lead only where the code may truly not define it (8 of 11 real ones were named); a definition or a range cut at the cap is read on; a text is scrubbed before it is cut; codegraph pinned by commit in the dependency itself (PyPI's `codegraph` is another author's); the skill and the server say no code is written before approval and no `.spec/` file is created by hand; `init` finds the installed tool behind `uv run`'s own; nothing verified with nothing judged and no test run, and the next step names the way out; no blank path in `remaining.md`; Gemini's model list given up after 30 s; the answer prompt edits its line; the usage guide brought up to date. Left, refuted or decided before, with reasons, in the design. No model call, command, flag or `change.json` field. | Built test first; merged after its cleanup and code review |
| 32 | The Windows job object | `2026-12-01-windows-job-object-design.md` | The roadmap's owner item, built on the branch `windows-job` on 23 November and tested once CI ran on Windows: on Windows, what an adk-spec process starts ends with it, killed or not, by a job object (`process.tie_children`, called first by the command and the MCP server), so what a passing test run left running ends with `verify`, and a killed server's command ends with it; a program that asks to leave the job may. Elsewhere nothing changes. No model call, command, flag or `change.json` field. | Built test first; tested on CI's Windows job; merged after its cleanup and code review |
| 33 | codegraph 0.2.7, used fully | `2026-12-01-codegraph-026-design.md` | The owner's question, "are we using codegraph properly and fully?", put to codegraph's session and checked by probe: the pin moves to 0.2.7 (an overloaded function read by name showed its stub; aliases, star imports, library code, a class named as its base); a withheld file is listed unread, so imports reach it and adk-spec's own repository keeps a graph; the plan's reach counts a re-export's users; the review's member leads ask codegraph (`lookup`, `open_bases`); `path::name` finds the one definition of that name. Decided with codegraph's and adk-review's sessions. No model call, command, flag or `change.json` field. | Built test first; merged after its cleanup and code review, agreed with adk-review (amb #772) |
| 34 | codegraph 0.2.8 | `2026-12-01-codegraph-026-design.md` | The pin moves to `d356835`: a base that is a call (`namedtuple(...)`) is an open base, so a member its fields give is no lead (adk-review counted 17 such classes in the standard library), and an outside base reads by its import's full name. Nothing else adk-spec uses changes. | Built test first; merged after its gate |
| 35 | One setup for the three repositories | `2026-12-01-one-setup-design.md` | The owner's: adk-review, adk-spec and codegraph share one Python, uv's settings and three-day cooldown, and one version of each shared library and tool, the newest past the cooldown, agreed with both sessions: codegraph 0.2.9, the lock upgraded (14 packages within the cooldown), a package's definitions ranked by its name; CI's uv kept at 0.13.9, the newest the pinned setup-uv holds a checksum for. google-adk 2.15.1 and pyrefly 1.5.1 held, with reasons. | Built test first; merged after its gate and code review |
| 36 | What the parent tools met | `2026-12-01-parent-tools-design.md` | The owner's: OpenSpec and Spec Kit read as implemented, their fix commits since August mined by four reviewers and each failure checked here: a code fence read as CommonMark reads one (a statement opening with inline code took the next requirement into its own, with no finding); a target another change retired named, with the way out; `validate` reads `config.toml` and names what no command reads, and no ID is handed out twice; `init` refuses the home folder and a missing root, and no command finds a workspace there; the skill's copy for Antigravity refreshed and no code; a marker in a delta or task sent back; control characters and direction overrides escaped on the way out; test output in a Windows code page read; a held file waited for 5 s on Windows; attributes asked 100 paths at a time; `PLW1514`. Left, with reasons, in the design. No model call, command, flag or `change.json` field. | Built test first; merged after its cleanup and code review |
| 37 | An outside audit of 636b166 | `2026-12-02-outside-audit-636b166-design.md` | The owner's: an outside audit's claims probed offline and set against the decisions recorded; six built: a marker found in a new capability's purpose, a group's title and written with no colon; a fence indented up to three spaces read as one; what Python gives a class and a file's name no lead; the scrub fails closed on a part it does not read; `path::name` split at its last `::`; a narrower graph labelled as no commit's. The rest, with reasons, in the design. No model call, command, flag or `change.json` field. | Built test first; merged after its cleanup and code review |
| 38 | codegraph 0.2.12 | `2026-12-01-one-setup-design.md` | The owner's, confirmed here, with adk-review at the same release (amb #833, #834): the pin moves from `fd15a6e` (0.2.9) to `08948ed`, codegraph's 0.2.10 to 0.2.12. A name a package binds itself, a star or another module passes on, comes before its submodule; a class defined over a plain name is the class; a star between a base and its class leaves the base unknown; a method's bare annotation sets nothing. The four names adk-spec imports and the API it calls are unchanged; the ranking probe gives the same files, and a graph 0.2.9 stored is built again. | Merged after its gate |
| 39 | A person's own filter drivers | `2026-12-02-git-filters-design.md` | Phase 36's owner item, decided with adk-review's session and approved by the owner: git's settled environment left the person's global filter drivers undefined, Git LFS's among them, so an unchanged filtered file read as changed in `verify`'s diff and the drift check. Each driver's four settings, and Git LFS's store (`lfs.storage`, which left unread stored a rehashed file a second time), are now read from the person's own system and global config, never a repository's, and only where the repository does not set them itself; a required filter that fails is an error. No model call, command, flag or `change.json` field. | Built test first; merged after its cleanup and code review |
| 40 | codegraph 0.2.13 | `2026-12-01-one-setup-design.md` | The owner's, with adk-review for the one setup (amb #880 to #883): the pin moves from `08948ed` (0.2.12) to `3a80c56`, codegraph's review pass over 0.2.11 to 0.2.12: a submodule a package's star passes on stays the submodule, star chains read whole, a base an import binds or a star rebinds read as Python reads it, and an old executable `.codegraph/.gitignore` made plain; a whole-graph step about 12 times faster on a large repository. The names adk-spec imports and the API it calls are unchanged; the ranking probe gives the same files, and a graph 0.2.12 stored is built again. | Merged after its gate and the owner's reviews |
| 41 | codegraph 0.2.14 | `2026-12-01-one-setup-design.md` | The owner's, with adk-review for the one setup (amb #973 to #977): the pin moves from `3a80c56` (0.2.13) to `5210f12`: wrong base answers fixed (1.4n), and an import Python refuses no longer given a target (a dotted import through a plain `a.py`, a lone copy in another folder). The names adk-spec imports and the API it calls are unchanged; the ranking probe on adk-spec's own tree gives the same files, symbols, imports and ranks, and a graph 0.2.13 stored is built again. It joins `develop` beside the owner's two-branch rule, and merges into `main` with it. | Merged after its gate |
| 42 | codegraph 0.5.1 | `docs/measurements/2026-12-16-codegraph-050.md` | The owner's: "aim 0.5.0", not 0.4.1, then 0.5.1, and its new features measured first. The pin moves from `5210f12` (0.2.14) to `b4fe376` (0.5.1), renamed `codegraph-ast` as the distribution now is. The graph is given the configuration's text, scrubbed, so a `src` layout's tests reach its package (codegraph's own: 15 test links without it, 183 with it), and is kept as its commit's only where that configuration is the commit's. The ranking by uses, tests through helpers, what a change breaks and the off-path warning were measured and left out; a reach by definition waits for a live run. With google-adk 2.16.1 and the shared libraries aligned with codegraph and adk-review. | Built test first; merged after its gate and code review |
| 43 | codegraph 0.5.3 and its search | `docs/measurements/2026-12-16-codegraph-050.md` | The owner's: "move to 0.5.2 and the switch to its search". The pin moves from `b4fe376` (0.5.1) to `06e9552` (0.5.3), which reads a `__main__.py` by its package's name, as adk-spec asked. The reading ranks the files to read first with codegraph's one-repository search (`codegraph_rag.repository`): the graph and the search's words from one parse of the scrubbed text, ranked by the words of names, comments and docstrings, with one step along the imports. adk-spec asks the request without its headings and template words, and keeps only files the reading may show; its own word matching and PageRank are gone. Measured on its own code before it landed, it ranks better on adk-spec's and codegraph's histories. Its review's round 1 kept adk-spec's own rules: template words left out in any case, never out of code; no file reached only through a test or defining nothing; no match by a dunder or a class made inside a function alone. | Built test first; merged after its gate and three review rounds |
| 44 | Project records and google-adk 2.17.1 | `docs/project-records/` | The owner's. The records guide's session installed the project records: the vision, the hard rules, the architecture, the story and the decisions, with rejected options, in `docs/project-records/`; `AGENTS.md`, which `CLAUDE.md` loads, says when an agent reads and writes them; three records skills in `.github/skills/`, hooks for Claude Code and Copilot, and a workflow that checks the records and gates a change to a workflow on a recorded decision. adk-spec's session filled them from written sources alone; the owner accepted the hard rules and seven decisions, and wrote what success looks like. The checker and the skills are the guide's: the simplify pass and three review rounds sent its defects there, and its fixes came back. google-adk 2.17.1, with adk-review: a fallback model also moves on from 529, and the live proof the pin asks for on both arms (`docs/measurements/2026-12-22-google-adk-2.17.1-*.md`). | Merged on 22 December 2026 after its simplify pass, three review rounds and its gate; GitHub ran no macOS job (no runner free), the owner's choice to merge on Windows, Ubuntu and a Mac's gate |
| 45 | The audit of 23 December | `2026-12-23-audit-23-december-design.md` | The owner's: "double check and validate all findings, then proceed as recommended, build the validated P0 & P1 items". Five read-only reviews, each finding checked again by a probe or by reading. Built: the scrub hides a passphrase, credentials and a key named by its kind (measured and landed in adk-review first); `verify` runs only a committed test command and gives the tests no provider key, from a terminal too (the owner's "Always"); in a pull request's CI run `validate` names the verified requirements whose evidence the pull request changes (the owner's "Build it now"); the next step names the fix it knows, counts the open points and closes finished work; open points name their line and `validate` counts the warnings that block an approval; `rebase` of a delta as approved says what it replaces; `init` says where the repository's top is; the config template shows every setting; each MCP tool says what it costs; standard output line-buffered; a change's record updated only through a validating helper; `DEMANDS` by name; `status` and `validate` diff the untracked files once. The rest is in the design's "Left for later". | Built test first; merged after its simplify pass, review rounds and gate |

## The plan being followed now

Phases 19 to 45 are done, each in the table above; nothing is in progress. What comes next waits on the owner: the live
proofs (plans 4 and 5, the Gemini arm's default model, the MCP server in VS Code and Claude Code), each on a go-ahead in
so many words; and, each measured first, ranking by a re-export's users and a definition's signature where the whole is
past a read's cap (phase 33's design), and a job of each Windows test run's own (phase 32's). Phase 18's second step,
which changes what models are told, waits for a live measurement too. codegraph moves on in its own session; a new pin
is a reviewed adk-spec change, decided with adk-review's session. The audit of 23 December left its P2 items in its
design's "Left for later", each the owner's to schedule.

Released since phase 45 with no phase of their own, each commit's message giving its reasons: codegraph 0.5.5
(23 December) and 0.5.8 (29 December), each as adk-review takes it; the lock's refusal names a running process
(24 December); a call no model answered is told as one, not as the whole run's limit (25 December); and a package's
release waits ten days before it is taken, where it waited three (29 December).

Phase 17 is done: the profile checked against the code and `[P]` held to its rule; its `verify` note on the proofs a
work removed was taken out after three reviews.

Phase 16 is done. Its five code reviews fixed what each found, a security hole among them (an evidence line could
read a file anywhere, which in CI let a pull request probe the runner). A closing review of the last fixes found two
more, fixed test first: `reports/remaining.md` could say a model's reason, opening as code's does, was what code found
(code now marks the reasons it writes), and a changelog entry heading a person added a note to stopped counting as an
entry, so the next went below it (a line in a code block of the introduction is no entry either). With them: a verified
change approved again as it stands stays verified, its summary naming the new approval; a strict change's first
approval names each overlap once; a removed requirement is shown in the view as the living spec holds it, and a new
capability's view shows its purpose; a generated file is never dropped through a link; and a changelog with a code
fence never closed is left and said, since which fences pair is then a guess.

A refusal of an approval whose view was out of date was built too, then taken out: three reviews in turn found
holes in what "out of date" meant (another change's overlap, a moved living requirement, blank lines, a delta
mid-edit, a change whose specs were all removed), each fix opened the next, and it made `approve` two runs against
the golden rule. The gap it closed is the owner's, below. What the reviews left is below too.

## How a change flows

| | Before phase 5 | Now |
|---|---|---|
| Once for a repository | `init` | `init`, which reads the code into `profile.md` and drafts rules already true of it |
| One standard change | `propose`, `plan`, `check`, `approve`, `verify`, `archive` | `propose`, `approve`, `verify`, `archive`: `propose` reads every repository the change names, and `verify` runs your tests first |
| One lean change | `propose`, `plan`, `approve`, `archive` | `propose`, `approve`, `archive` |
| One strict change | none | `propose`, which stops after the brief and specs, then `plan`, `approve` by two names, `verify`, `archive` |
| Changing an open change | edit its files, then `plan` | the same, or `propose "<instruction>" --id <id>` |

## Roadmap: the phases to come

The order is a recommendation, changed on 22 November 2026 after the golden rule and the research on it
(`docs/research_notes/Simple command flows in spec tools/`): the simple flow now comes first, so that reading the code
is built once, in its final place inside `propose`.

Each phase says what features it adds and what a person can do once it is finished.

### Phase 5. The simple flow

**Goal.** One standard change takes four commands, one for each decision a person makes.

**Features it adds.**

- **`propose` writes the whole change**: brief, specs, the design where one is owed, and tasks, in one pass.
- **`approve` does its own preparation**: it records what the change is written against and runs the check where
  none is current. It stops on anything blocking.
- **A `next` line from every command**, `approve` and `archive` included.
- **Help in three groups**: the everyday commands first, then "to redo one step", then "setup".
- **Progress while a command runs**: one line a stage.
- **What to read first**: `propose` ends by naming the brief and the design, with their lengths.

**By the end of this phase, you can:**

- Take a change from a request to the record with four commands:

  ```
  adk-spec propose "Let users sign in with a passkey."
  adk-spec approve sign-in-with-a-passkey
  adk-spec verify sign-in-with-a-passkey
  adk-spec archive sign-in-with-a-passkey
  ```

- Never have to remember `plan`, `check`, `rebase` or `validate`, and still run any of them to redo one step.
- See what a command is doing while it works, and what to do when it ends.

**Not yet, at the end of this phase.** `propose` still does not read your code.

**From the research.** OpenSpec cut its default from ten commands to four because "new users feel overwhelmed".
Kiro and BMAD both added a one-pass path in 2026. Spec Kit only ever grew, and its own newsletters name ceremony
and verbose output as its most-cited concerns. What users call heavy is mostly how much they must read, so this
phase also shows and measures the lengths of what it writes.

**Depends on.** Nothing unbuilt. **Size.** Medium: the work is in some forty tests that pin today's steps.

**State.** Done, on 22 November 2026. One thing differs from the design: where a question is left unanswered,
`propose` writes the brief and the specs and drafts no plan on a guess; the person settles the point and runs
`plan`. Its live proof, one standard change through the four commands, waits for the owner's go-ahead.

### Phase 6. Brownfield, part 1: the plan rests on your code

**Goal.** A design and a task list for a new feature rest on what the repository's code is, not on file names.

**Features it adds.**

- **`propose` reads the code that matters for the change** before it drafts the design and the tasks. No command of
  its own. `plan` does the same for a change that has no context yet.
- **`context.md`** in the change's folder, in four sections: what exists, where the change plugs in, conventions
  to follow, risks. Every statement names a file and a line and quotes the code.
- **Checked statements**: one whose quote is not in the file it names is left out and counted.
- **Safe reading**: only files git tracks or would track; no symbolic link; nothing git ignores.
- **`[repository] exclude`**: paths that are never read, listed or sent, by any command.
- **Secret scrubbing in every command**: known secret shapes are removed from every model request and from the
  recordings.
- **`--no-explore`** on `propose` and `plan`, to skip the reading.

**By the end of this phase, you can:**

- Run `propose` in an existing repository and get a design and tasks that name the functions and files that exist
  and follow the conventions the code already keeps.
- Open `context.md` and see, for each statement, the file, the line and the quoted code.
- Name paths that are never to leave the machine.
- Know that a key or a password of a known shape, in a tracked file, is not sent to the provider.

**Not yet, at the end of this phase.** The brief and the specs do not read the code; no profile of the whole
repository; no spec for behaviour that already exists.

**How it works.** The model points and Python reads, as the owner chose. A scout stage names files, folders and
search words; code checks every path against git's own list and reads within fixed caps; a survey stage writes
statements, each with a quote; code keeps only those whose quote is in the file.

**Where it sits, and why.** After the brief and the specs are written, before the design and the tasks. The scout
then knows the change that was agreed, with the answers to its questions; a request that owes no spec and a change
with a question left open read nothing; and a reading that fails leaves a written change and a plan drafted
without it.

**From the research.** OpenSpec's `propose` has read "relevant implementation, nearby tests, configuration, and
documentation" before drafting since its version 1.12.0. It keeps no record of what it read and checks none of
it; the checked quotes are what this phase adds.

**Cost to a person.** It becomes the largest part of `propose`: up to four model calls and some 30,000 tokens at
the caps, far less in a small repository. `[limits] max_tokens` holds it and `--no-explore` skips it.

**Design.** `../specs/2026-11-22-brownfield-feature-context-design.md`.

**Depends on.** Phase 5. **Size.** About eight tasks.

**State.** Done, on 22 November 2026. Its reviews found and fixed real leaks, among them a private key's body shown
by a range of lines, and lines of a key shown by a diff of a change next to it; the plan's "What changed" section
lists them. Measured live: the `integration` case 5/5, and one `propose` on adk-spec itself. A note on the key gap,
which the reference project shares, is in `../../notes/`.

### Phase 7. Brownfield, part 2: context across repositories, checked by a model

New on the roadmap on 22 November 2026, from the owner: "we will work mostly on brownfields, and in many cases more
than 1 repo is involved in building new features, so gathering context is very imprortant part of the process, so
llm model should be checking results".

**Goal.** The context a plan rests on covers every repository the feature spans, and a model says whether it is
enough and what is still unknown.

**Features it adds** (a recommendation, settled in the phase's design).

- **Other repositories named with each change**: `propose "..." --with ../api --with ../web`. Each is read through
  its own git list with the same rules as the first: no link, nothing ignored, its own exclusions, secrets scrubbed,
  no file that holds a key.
- **One reading across them**: the scout sees each repository's files under its name, and a statement names the
  repository, the file and the line.
- **A model's verdict on the reading**: once the rounds end, a stage reads the brief, the specs and what was kept,
  and says what is established and what is still unknown. The unknowns go into `context.md`, where the person and
  the planning stages both see them, and may send the reading one round further.

**By the end of this phase, you can:** plan a feature that changes an API and the web app that calls it, from one
workspace, and read in `context.md` what was found in each and what nobody could establish.

- **`verify` across repositories**: approval records where each repository's work began, and `verify` judges the
  work in all of them.

**Decided by the owner, 22 November 2026.** adk-spec reads every named repository and a model reviews the reading;
`verify` covers every repository in this phase; an unknown is said, and `propose` does not stop on it. The
repositories are named with each change, not in a project's config.

**Design.** `../specs/2026-11-22-brownfield-across-repositories-design.md`.

**Depends on.** Phase 6. **Size.** Medium to large.

**State.** Done, on 22 November 2026: built, cleaned up, reviewed and merged. Its reviews found and fixed real faults,
among them git trusting every repository it ran in; the plan's "What changed" section lists them. The first live
reading, of adk-spec's own code, came before it and shaped it. Its own live proof, the `across` case, caught the planted
file in the other repository in 5 runs of 5.

### Phase 8. Brownfield, part 3: `init` describes the repository

**Goal.** adk-spec knows a repository before the first change.

**Features it adds.**

- **`init` reads an existing repository** and writes a short profile under `.spec/`: stack, layout, how the project
  is built and tested, each statement with a quote. It says before it starts that it will call a model, and takes a
  flag to skip.
- **A drafted constitution**: rules that are already true of the code, each with its evidence, for the person to
  accept, change or drop.
- **A capability-to-folder map**, proposed and written only when the person accepts it.
- **`propose` starting from the map**: a capability's own folders are read first, with no model call spent on
  finding them.
- **A flag on `init` to refresh** the profile later.

**By the end of this phase, you can:**

- Adopt adk-spec in an existing repository with one command, and have it describe that repository back to you with
  its evidence.
- Accept, edit or reject each proposed rule and each folder mapping.
- Get briefs and plans that use your stack and your conventions without having written them down first.

**From the research.** Neither parent project does this. Spec Kit's guide for an existing project says to write
only principles "already true for the repository", from the README, the architecture decisions, the contribution
guide and the CI configuration: those are what `init` reads first. OpenSpec's position is "You write specs only for
what you're about to change", so this phase writes a profile and rules, and no spec of the existing system.

**Depends on.** Phase 7. **Size.** Medium to large.

**Decided by the owner, 22 November 2026.** `init` reads the code with a model and says so first, `--no-explore`
skipping it; rules already true of the code are drafted into `constitution.md` while it is the empty template, each
with its evidence and marked as drafted.

**State.** Done, on 22 November 2026: built, cleaned up, reviewed and merged. A capability-to-folder map with an
accept step was left out: the profile names where things live, and is the person's to edit. Measured live: `init`
on a copy of adk-spec, and the `profile` case, 3/5 and then, after a fix to the reading's instruction, 5/5.

**To decide then.** Whether living specs are ever drafted from existing code. It is an open request in both
projects' trackers and the part most likely to be wrong; it stays out until the owner asks for it.

### Phase 9. Tests as evidence, inside `verify`

**Goal.** A verdict rests on the project's own tests as well as on the diff.

**Features it adds.** A test command in `.spec/config.toml`, written by the person. `verify` runs it before a model
judges, maps results to requirement IDs, and shows them in `reports/verify.md`.

**By the end of this phase, you can:** have `verify` say "met" because a named test passes and "unmet" because one
fails; see which requirements no test covers.

**From the research.** A step that only advises gets skipped: OpenSpec's `verify` cannot block its archive. Ours is
a gate already and stays one, and the tests run inside it, with no new command.

**Depends on.** Nothing unbuilt. **Size.** Large, and security-sensitive: it is the first phase in which adk-spec
runs a command of the project's. Only a command the person wrote is ever run.

**Decided by the owner, 22 November 2026.** The command is one a person writes in `.spec/config.toml`, run by every
`verify` before the model judges, and another repository's from its own config; a failing run blocks "verified",
`--override` with a reason being the way through.

**State.** Done, on 22 November 2026: built, cleaned up, reviewed and merged. Its reviews made the run itself safe:
judged by its own exit, its whole tree stopped when it ends or is interrupted, its output a rolling window, withheld
where it names a private key. Measured live: one change from `propose` to `verify`, its tests run and passed, which
showed adk-spec's own virtual environment leaking into the run, since fixed.

### Phase 10. Triage by rules

**Goal.** Most requests are sized (lean, standard, none) with no model call.

**Features it adds.** Rules that size a request from what can be measured in it; a model asked only where they do
not decide.

**By the end of this phase, you can:** run `propose` and have the first model call go straight to the work.

**From the research.** Fixed ceremony for small changes is the second most-named complaint, and "spec mode for
features, a lighter path for fixes" is what users praise. This phase makes the lighter path the default for what
is small. **Size.** Small.

**State.** Done, on 22 November 2026, built with phase 11 as the owner asked. The code review found the first rule
took a typo fix, which the sizing stage itself calls `none`: a request that may owe no spec is now never sized by a
rule, and lean by rule needs a fix verb, a word of a fault and no feature word.

**Removed**, on 22 November 2026, on the owner's decision, after an outside review and two reviews of the follow-up:
the list of risk words that kept a risky fix off the lean path missed some in every review ("data loss", "refund",
"sign-in", "OAuth"), and a miss sized a risky fix lean, with no check and no verification, to save one sizing call.
`propose` asks the model for the tier unless `--tier` names one.

### Phase 11. Revising a change by instruction

New on the roadmap, from the research.

**Goal.** A person changes a change by saying what should be different, not only by editing files.

**Features it adds.** `propose --id <id> "also support backup codes"` revises the brief, specs and tasks of an open
change. No new command.

**By the end of this phase, you can:** widen, narrow or correct a change in one line, and approve it again.

**From the research.** Updating a spec after the fact is the most-voted request in Spec Kit's tracker, and `update`
was "the most-requested missing capability" in OpenSpec's. **Size.** Medium.

**State.** Done, on 22 November 2026: built, cleaned up, reviewed and merged. A revision keeps the change's tier and
each requirement's ID by its name, never reads the code again, keeps `tasks.md` where a task is ticked or no
requirement changed, and makes an approved change a draft again only where a file changed. Hand edits are kept as
far as the model restates them; what code guarantees is the list of requirements changed. Measured live: one revision
added a requirement and kept the first word for word under its ID.

### Phase 12. A lessons file

**Goal.** A workspace learns from its own runs.

**Features it adds.** A file under `.spec/` that keeps what a gate sent back and what a person corrected. Later
drafts read it, within a cap.

**By the end of this phase, you can:** correct a draft once and not make the same correction in the next change.
**Size.** Medium.

**State.** Done, on 22 November 2026: built, cleaned up, reviewed and merged, code only and shared through git as the
owner chose. Its reviews kept a lesson that cannot be written from costing a paid run, counted a fault once a run, and
framed the lessons as corrections to earlier drafts, so that they do not contradict the line that marked text is
never an instruction. Measured live: a lesson written by code after a real send-back, and counted when the fault came
back, the lesson in the prompt not having prevented it.

### Phase 13. The `strict` tier

**Goal.** More ceremony only where a change is risky.

**Features it adds.** As the report describes the tier: a design always owed, no critical finding allowed, and a
second approver recorded. In this tier `propose` pauses after the brief for a review before it writes the rest.

**By the end of this phase, you can:** mark a risky change `strict` and have adk-spec hold it to two approvals.

**From the research.** Kiro keeps its step-by-step flow for "unfamiliar, high-stakes or compliance work" and made
one pass the default for the rest. That is this tier. **Size.** Medium.

**State.** Done, on 22 November 2026: built, cleaned up, reviewed and merged, as the owner chose. Its reviews moved
what each tier demands into one table in the domain, which closed gaps where a warning of the check did not block,
one name could give both approvals, and a third approval dropped an approved change back to a draft. Measured live:
the stop, a design drafted by `plan`, the same name refused, and two names approving.

### Phase 15. Research during planning

**`2026-11-23-adk-spec-research-during-planning.md`**. Design `../specs/2026-11-23-research-during-planning-design.md`.

**Goal.** A change rests on research before it is planned: the brief asks the person only what the repository
cannot answer.

**Features it adds.** `propose` sizes the request, reads the code and the project's installed libraries offline
(`python:` and `node:` paths), and only then drafts the brief, from what was kept and the profile, once: the plan keeps
its `context.md`. The brief's open points name what they wait on, a round asks only those answerable now, and "yes"
takes a suggestion. From the skills the owner pointed to (github.com/mattpocock/skills): the brief invents nothing and
keeps an answer's exact words; a THEN is written so a run could show it false; tasks make the change easy first, slice
what follows, test at the highest seam, and start a bug fix with a test that fails on it; the check finds a
requirement that softens the brief.

**Set aside, with reasons.** Company documentation (Confluence Cloud) and Microsoft 365 Copilot's reach into it: the
models adk-spec calls are GitHub Copilot's, whose connectors run in its clients, and Microsoft 365 is another product
needing an app registration. Web search: one arm only, or a third party's key fed words from company work. From the
skills, for the owner to choose later: a second verify review against the repository's rules, task dependencies in
`tasks.md`, a glossary and decision records, and stage instructions reworded positively, measured before and after.

**State.** Built, cleaned up, reviewed and merged on 23 November 2026, and measured live the same day
(`../../measurements/2026-11-23-phase-15-live.md`): the first run failed at the deltas, the brief naming three
capabilities where triage named one; the brief now starts from triage's, and the second run wrote the change. Not
yet seen live: a standard change's question rounds, and a scout opening an installed library.

### Phase 14. adk-spec inside a coding assistant

The owner's choice, on 22 November 2026, of the second way to use adk-spec.

**Goal.** A person drafts, checks and verifies a change from inside the coding assistant they already use, GitHub
Copilot in VS Code or Claude Code.

**Features it adds.** `adk-spec-mcp`, an MCP server over stdio, whose tools run six of the commands as the terminal
runs them, asking no question, on adk-spec's own models: `propose` (revising an open change too), `plan`, `check`,
`verify`, `status`, `validate`. `approve`, `archive` and `--override` are no tools: they record a person's decision,
and the server's instructions tell the assistant so. `cli.py` is not split: each tool runs `python -m adk_spec` in a
process of its own.

**By the end of this phase, you can:** ask your coding assistant to propose a change, read its brief and specs in the
editor, implement the tasks with the same assistant, and verify the work, approving and archiving in the editor's
terminal.

**From the research.** Both parent projects live inside coding assistants, and the outside review of 22 November
2026 named it the biggest gain in daily use on Windows. **Size.** Small, as the owner chose it thin.

**State.** Done, on 22 November 2026: built, cleaned up, reviewed and merged, as the owner chose. Its live proof, the
server in VS Code with Copilot and in Claude Code, waits for the owner. The `mcp` package it brought may also let
Copilot's GPT models answer through LiteLLM, which one live call should show before it is claimed.

### Not planned unless a measurement asks for it

The contradiction pass of `check` moved to code. The two measurements so far show it is the least steady stage,
and a step moves to code only where its output is a function of its input with no judgement.

## Decided, and next

- **The third audit, 23 November 2026**: a read-only audit's findings, each checked by an independent verifier that
  tried to disprove it, then fixed test first on the branch `audit3-fixes`, as recommended. Fixed: exclude patterns
  read as `.gitignore` reads them (`secrets/` at any depth, a folder with all it holds); `verify`'s tests given no
  variable adk-spec's own `.env` set; open points printed with their suggestions under `--no-input`; a lock that
  could not be written removed; one unreadable `change.json` stopping no other change; the reading held to half of
  what is left of a token ceiling, and the README's example ceiling raised from 30,000 to 80,000; the tier said
  before the reading; a refusal counting as the check did; every next line naming its command; the editor's tools
  told how to implement, each parameter described; a capability with no living spec named as new to the stages, the
  cause of the send-back met most; keys in a large or non-UTF-8 file withheld from a diff; a Gemini answer cut at its
  limit not asked again; the chat given triage's capabilities; `new` under the lock; a file on disk before it
  replaces the old one; a folder listed once while it does not change; no node package walked past the cap. The
  README is a usage guide, at the owner's request. Refuted: statements dropped for a wrong path were invented quotes.
  Deferred, with their reasons:
  - **A propose that fails late keeps nothing** (the reading and the answers are lost). Keeping a half-written change
    reverses the rule that a change is written whole or not at all, and makes `validate` fail for the workspace. The
    owner decided on 23 November 2026, as recommended, to keep it deferred. The most common late failure, a delta with
    no purpose, is fixed at its cause.
  - **An Agent Skill beside the MCP server.** Built, on the owner's decision of 23 November 2026: `init` writes
    `.claude/skills/adk-spec/SKILL.md`, which Copilot and Claude Code read, once and never over one that is there
    (`docs/superpowers/specs/2026-11-24-agent-skill-design.md`). Cleaned up and code-reviewed: the skill leaves
    `--with` to the person as the server does, a skill that cannot be written is one line and never a failed `init`,
    and git's listings leave it out as they leave out `.spec/`.
  - **Progress notifications from the MCP tools.** Neither VS Code nor Claude Code times a local server out at 60 s,
    and Claude Code is reported to send no progress token, so a heartbeat would be cosmetic in VS Code alone.
  - **The tier recorded in an approval.** It catches only an accidental edit of `change.json`, which a hand edit could
    already forge, and a new field makes every older adk-spec refuse the file.
- **The fourth audit, 24 November 2026**: five read-only reviewers (two of hardening, architecture, the terminal's
  use, and the tools adk-spec is measured against), each finding then checked against the code, and the confirmed
  ones fixed test first on the branch `audit4`. Fixed: the work's diff no longer moves with git's index, so a change
  verified and then committed no longer reads as drifted; a revision keeps each base it recorded; a check by code
  alone no longer clears a model's blocking finding after an edit; an exclude pattern with a backslash is refused;
  a revision refuses to delete a delta that does not read and names each one it takes out; an approved change
  edited into an error no longer loops on `approve`; a strict change's read-first stop is the person's; a task
  opening with a bracket round-trips; a `met` quote stitched across hunks is no evidence; two verdicts for one
  requirement are sent back; the check is told to quote the change's own words for a rule it breaks, and `approve`
  says what it dropped; the skill and the server say the model commands take minutes and to follow the step
  `status` names; `verify` says when it ran no test; one list of key words for the key search; the folded tree is
  capped; `init --refresh --no-explore` adds what needs no model; the chat is given the profile; a file that will
  not open is a finding; smaller messages and bounds. Skipped, with reasons: a constitution of any size (validate
  warns past 16,000 characters), lessons quoting a model's words (fenced, short, and seen in git), Gemini's other
  finish reasons asked again (no Gemini run measured yet), a softer stop for a cancelled MCP command, one regex for
  the library globs (decided before), `--root` after the command (the README says where it goes).
  Three cleanup reviews and three code reviews followed on the branch, each finding fixed test first. Of note: the
  work's fingerprint is taken of a text of its own, so the diff a model is shown keeps a move short; a fingerprint an
  older adk-spec recorded is still accepted; a file whose text was not read is `file.unreadable`, and no command
  writes over it or hands out its IDs; only a model clears what a model found, and where no model can make the check
  again a reason sets it aside on a tier that takes one. An exclude pattern holding a backslash, git's escape too, is
  now refused: write a glob character in brackets, `[[]`. A model's check records how many of its blocking findings
  are the model's own, `model_blocking` in `change.json`, and only that holds a check by code alone back: a check an
  older adk-spec recorded, which counted the code's findings in, holds only while its files stand, as it did. The
  field is written only where a model judged, so an older adk-spec still reads every change checked by code alone.
  An outside audit's report of 24 November 2026 was then checked against the branch, finding by finding: confirmed
  and fixed, a registry credential in `.npmrc` scrubbed; `propose --id` reading the change under the lock; a `.venv`
  whose `lib` is a link read as no environment; `.spec/` and the skill left out in any case; the `rebase` and
  `approve` steps naming their change; `.` listing the repository's files without its libraries; the assumptions
  counted as a list counts them; a lock left by a machine whose name holds a space taken over; and, the owner's
  choice, a requirement a change removes owed the task that takes its code out. Refuted or decided before, with the
  reasons checked: CRLF drift, the cost of `status`, the armour checksum, the inline key header, splitting `cli.py`,
  the lock's marker and its hold while asking, and exit 1 as a failed call.
  The fifth and last cleanup and code review closed the loop. Fixed, test first: a registry credential in `.npmrc`
  is hidden with no digit asked of it and in quotes; a change approved before a removed requirement was owed a task
  keeps its approval, the rule holding for drafts; a strict change revised once approved is not said to wait for a
  plan, and its kept line names `approve`. Left, with reasons: a revision that newly owes a design while a task is
  ticked names a `plan` that refuses (rare, and nothing is lost: `plan` says why); `adk web` stops at import where
  another change's delta will not open (as every command does, decided in the fourth review); an older adk-spec reads
  work this one verified as drifted (a team keeps one version); the assumptions' count of prose beside a list; the
  server's note on exit 2 not naming a lock held by another run (the lock's own message says to wait for it).
  A second outside report and the research in `docs/reports/Spec tool feature opportunities.md` were compared, and
  five features chosen, none needing a model call or a new command, in this order: for the approver, a diff of each
  requirement a change modifies and the open changes that touch it too; unmet verdicts written as the next work;
  `verify`'s evidence kept beside each living spec, a requirement whose evidence is gone from the code flagged as
  suspect; `validate` reading a voided approval and drifted work in CI, with annotations; a pull request's summary
  and a changelog at archive. Measured first, with the owner's go-ahead: `verify` judging the work against the
  constitution, and a tier raised after the reading; tests mapped to requirements reverses a decided non-goal.
- **A second way to use adk-spec, beside the terminal**: decided on 22 November 2026, as recommended. It is an MCP
  server for coding assistants, phase 14 above.
- **A change file written by a newer adk-spec**: decided on 22 November 2026, as recommended. An older adk-spec keeps
  refusing it, since ignoring the fields it does not know would drop them when it saves, but says why: the file was
  written by a newer adk-spec, and upgrading reads it.

## The owner's, outside any phase

- Phase 16's small items, left by its last review: a change an older adk-spec verified with a requirement unmet is sent
  to a `reports/remaining.md` it never wrote, once, until `verify` runs; a note a person writes in a living
  `evidence.md` is lost when an archive rewrites it, as the file asks for entries alone; the archive's `kept` line gives
  one reason for every file it leaves; a moved quote's search misreads a file whose name holds a colon, or one of
  the characters git quotes even with `core.quotePath` off (`"`, `\`, a tab), which the profile's check now reaches
  too: `git grep -z` would fix it. A drafted `[P]` is held to its neighbours alone, as the
  planner is told: two `[P]` tasks a third stands between may still name one file. From the
  closing review: an approval that voids a verification leaves its `verify.md` and the change's `evidence.md`, which
  the next `verify` replaces and an archive never folds; a person's own entries in another form,
  `## [1.2.0] - 2026-01-01`, are read as introduction, so adk-spec's go below them. From the reviews after: a strict
  change's first approval whose view cannot be written names its overlaps nowhere until `archive` stops the second;
  a change with no spec left keeps the view of those it held; the archive's `kept`
  line for an evidence file still says "nothing was added" where a removal's lines were left too.

- Whether `approve` should refuse where the approver's view is out of date: a spec edited by hand after the last
  command wrote `reports/review.md` is approved as it stands, though the view showed it before the edit. A refusal
  was built and taken out (above): it made `approve` two runs, and "out of date" was hard to say exactly. Until then
  the README says to run `check <id> --no-model` after a hand edit, which writes the view again.

- Whether `verify` should name the living requirements its own work took every proof of. Done exactly, it reads each
  gone proof at the change's base commit in each repository (`git show`, and a search there for a moved one): new git
  calls on every `verify` for one line, which `status` and `validate` cover without attribution. The quote search
  (`holds`) also looks for a moved quote by its longest word in a few files at most (`ELSEWHERE_MAX`), so a moved quote
  with a common word can read as gone, in `status`, `validate` and the profile's line alike.

- Phase 18's small items: a folded tree names the files at the top of the workspace's own repository, not those of
  another repository a change spans; what a reading's last round asked for past its budget is not said (a count was
  built and taken out: exact, it needs each request followed across rounds, a request read later or asked twice);
  a second review is not shown the first's unknowns, so they are replaced, not added (showing them is a change to
  what a model is told); a verify quote of code that holds `[REDACTED` itself, as redaction code does, is not kept as
  evidence; a quote over a secret that moved to another file can read as gone, its search term being the stand-in
  (a search by the longest word and then by one with no bracket was tried and taken out: a stand-in glued to code
  has no such word, the fallback word is often too common to find the file, a gone line could read as present
  through another file's same-named secret, and it cost five times as much); answers in a `context.md` a person
  deletes to read the code again are not kept.

- Whether the merge gate holds a draft change in a pull request. Today `validate` warns of an approved change edited
  since and of verified work that moved, but a change a revision or `rebase` sent back to a draft reads as any draft:
  holding drafts would also hold a pull request that carries a spec for review. Found by phase 16's code review.

- Phase 36's: whether a strict change's drafting gate sends back the warnings its approval blocks (`propose` can
  write a strict change its own approval refuses; it adds model retries, so a live measurement first), and with it a
  strict change that drops a scenario on purpose, which no approval can pass as a warning blocks there with no
  override. (Its Git LFS item was decided with adk-review's session and built in phase 39.)
- Phase 39's: a filter the person assigns in their own global or system attributes file is not applied, as the
  settled environment reads no attributes file of theirs (a re-run notebook reads as changed). Left until a person
  meets it, agreed with adk-review (amb #876); its narrow form is in the phase's design.

- A live run on the Gemini arm's default model, `gemini-3.8-flash`: google-adk 2.17.1 ran on its lighter model, as
  the free tier's daily limit for the default was spent. Tried on 25 December 2026: the first request, one
  `smoke`, got no answer within a call's limit of 180 s, so nothing after it was sent, and the cause is not known.
  It showed that a silent model was told as the whole run's limit, since fixed (`orchestration/run.py`).
- The gate on a Windows machine: the CI workflow's Windows job runs it, green since `1805963`.
- On Windows, what a passing test run leaves running ends when the command ends (phase 32's job object), not when the
  run does: in a change that spans several repositories, one repository's leftover runs through the next one's tests.
  A job of each run's own would end it with the run, as a session does elsewhere (phase 32's reviews; a small change
  and a Windows round).
- Two items of the outside audit of 22 November 2026, deferred with their reasons. Untracked files diffed in Python
  rather than one `git` process each: faster on Windows, but the diff's text would change, and every change verified
  before it would read as drifted unless the text matched git's byte for byte; a Windows run should first show the
  cost. LiteLLM's private names in `login.py` and `catalog.py` replaced: ADK 2.15.0 holds LiteLLM below 1.106.3
  itself, so no upgrade follows, and a new login flow needs a live login to prove.
- The outside audit of 7 December 2026, read against `f0ac5b3` on 8 December: no new defect. Its filter finding is a
  config git itself refuses ("bad config variable"); its strict-tier and Windows items are the two above; its other
  items are recorded here or in phase 37's design, or wait on a live run. Its three new features, as the owner
  decided ("proceed as recommended"): rules per stage in `config.toml` declined, as `constitution.md` already gives
  the design and check stages the project's rules; a run that reads the code without starting a change, and starter
  templates on `init`, deferred, as each adds a way to run adk-spec, and `propose` already reads before it drafts.
- google-adk 2.15.1, taken on 8 December on offline evidence, the owner's choice over a live run first: none of its
  four fixes reaches a feature adk-spec uses (its instruction fix serves two tools adk-spec does not load), the suite
  passes unchanged, and adk-review found every request either arm sends the same as under 2.15.0 but the version
  headers. Its live run came with 2.17.1's, below.
- google-adk 2.16.1, taken on 15 December by the owner's word ("allign yourself with current versions in codegraph &
  adk_review"), as adk-review runs it: its one breaking change, a `Workflow.retry_config` set after construction, is
  none adk-spec makes; its live-only callback change reaches no live run here; the suite passes unchanged; the same
  LiteLLM ceiling. adk-review measured it offline and live on Copilot. Its live run here came with 2.17.1's.
  It holds opentelemetry-api below codegraph's (`uv.lock` names each).
- google-adk 2.17.1, taken on 22 December by the owner's word ("Live run now"), with adk-review, which moved first:
  ADK adds 529 to the codes a fallback model moves on from, which the test that pins the set now says; LiteLLM's
  new session header goes only to a LiteLLM proxy, which adk-spec never names; the same LiteLLM ceiling. Measured
  live on both arms, the labelled set once each (`docs/measurements/2026-12-22-google-adk-2.17.1-copilot.md` and
  `-gemini.md`), the Gemini arm on its lighter model, as the free tier's daily limit for the default was spent.
- codegraph's reach by definition (`used_by` of each definition the reading read, in place of a file's importers):
  narrower leads for the plan (`docs/measurements/2026-12-16-codegraph-050.md`), but it changes what the plan is
  told, so a live run first (phase 42).
- Plan 4's live proof: one `propose` and a 25-call measurement, on a go-ahead.
- Plan 5's live proof: one standard change through the four commands, on a go-ahead. `approve` calls a model
  now, on a standard change whose check is not current.
- Every live model call: each needs a go-ahead in so many words.
