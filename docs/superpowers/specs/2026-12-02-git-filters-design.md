# A person's own filter drivers under the settled git environment: phase 39

Designed on 2 December 2026, the owner's open item of phase 36, decided with adk-review's session (amb #842 to #848)
and approved by the owner. No model call, command, flag or `change.json` field.

## What happened

adk-spec runs git with the person's global and system config unread (`GIT_CONFIG_GLOBAL=/dev/null`,
`GIT_CONFIG_NOSYSTEM=1`), so that no setting of theirs changes what git prints, reads or runs. `git lfs install` writes
its filter driver there (`filter.lfs.clean`, `smudge`, `process`, `required`); Git for Windows writes it to the system
config. Under the settled environment the driver was undefined, and git hashed a filtered file's working-tree bytes
with no clean filter: an unchanged file, touched or racy after a checkout, read as changed. Probed offline: with a
global filter, the person's `git status` was clean and adk-spec's said ` M a.txt`. `verify`'s diff carried a
pointer against its content, drift read verified work as moved, and the graph was never kept, the tree read as dirty.

## Decided

- **The person's own filter drivers are passed through**: each `filter.<name>.clean|smudge|process|required` of
  their system and global config, the global's last, asked of their own git once for each home the process has had,
  as their global excludes file already is (`git._theirs`). Nothing else of that config is read.
- **Never a repository's own config**, so a repository adds no program; the programs run are the person's own, as
  their PATH's are. For every repository adk-spec runs git in: the driver is the person's, not the repository's.
- **`required` is kept**: a required filter that fails is git's refusal, said as an error, never a changed file.
- **adk-review keeps its strict environment**: it reads blobs through plumbing alone and never hashes a working-tree
  file, so no filter comes into play there. If it ever reads the working tree, it takes the same rule.

## After the cleanup review

One cleanup review, four angles, applied in one pass, each tested:

- **One reader of the person's own config** (`git._theirs` today), for the excludes file and the filter drivers alike,
  asked as their own git reads it: an `[include]` followed, as git follows it only when told (a driver or an excludes
  file in an included file was missed), and the variables that name its files kept (`GIT_CONFIG_GLOBAL`,
  `GIT_CONFIG_SYSTEM`, `GIT_CONFIG_NOSYSTEM`), which locate it as surely as a home does and key its cache with them.
- **A bare `required` is git's true**: read with `-z`, it came back with no value, which git reads as false, and a
  failing filter passed in silence.
- **Tests**: the person's driver tried in their home's file, an included file and a named one; the attributes
  committed with the file; a stat changed in place of a second's sleep.
- **Left**: one call for both reads (`--show-scope`): it would follow an `[include]` the scoped reads did not, and the
  excludes file's `--type=path` would reach the drivers; about 5 ms once a process.

## After the code review

One code review, applied in one pass, each by a test that failed first:

- **A setting the repository makes itself outranks the person's**, as in their own git: passed as a command's
  settings, theirs outranked the repository's (`git lfs install --local`). Their config is now asked once a
  repository, with its scopes (`--show-scope`), and a setting is passed only where its last word is the system's or
  the person's global one; the repository's own is git's to read, as before.
- **Asked in the repository read**: an `includeIf "gitdir:"` was matched against the folder adk-spec ran in. The one
  read runs in the repository (`git -C <top>`), keyed by it.
- **A system config the person leaves out is left out**: `git config --system` reads the system file whatever
  `GIT_CONFIG_NOSYSTEM` says. Asked with no scope, git honours it, as their own git does.
- **A bare program is none**: a bare `clean`, which the person's own git refuses, became the program `true`.
- **A call past its time names a filter that may be hashing**: Git LFS's rehashed a touched gigabyte in 1.6 s
  (measured), so the 30 s a call waits holds about 18 GB; past it the error says a filter of theirs may be at work.
- **The module's docstring** names the two parts of the person's config it reads, and that Git LFS's filter stores
  what it cleans in the repository's own store.
- **Left**: a broken included file drops the excludes file, as the review found, but no read through git can keep
  it: git refuses every command then, the person's own included, and did before this phase (probed: exit 128 for
  the read of `core.excludesFile` as it was). Git LFS's own `lfs.*` settings were not passed then: widening what
  is read was adk-review's to agree too (taken up below).

## Git LFS's store

adk-review's view (amb #860), measured here and approved by the owner: `lfs.storage` is passed by the drivers' rule,
the person's alone, never a repository's own. Measured offline with git-lfs 3.8.1 and a global `lfs.storage`, a
touched 10 MB file: the person's own `git status` stored nothing new, adk-spec's stored a second copy in the
repository's own `.git/lfs/objects`, and with `lfs.storage` passed, none. git-lfs's config documentation names two
settings that touch what a clean stores: `lfs.storage`, and `lfs.extension.<name>.clean`, an experimental feature
seldom used, left until a case needs it; the rest steer fetching, pushing, locking and credentials, which a `status`
never does. The README says that reading a Git LFS repository runs the person's git-lfs, which stores what it
rehashes in their LFS store.

## After the owner's cleanup review of the whole phase

The owner's rule from today: before a merge, `/simplify --fix`, then `/code-review xhigh`. The cleanup review of the
whole phase, four angles, applied in one pass:

- **The person's git is asked with the trust adk-spec's own git gives**: adk-spec trusts the repository it runs in,
  whoever owns it, but the person's git asked for their config did not, saw another account's checkout as no
  repository, listed none of its settings, and passed theirs over the repository's own again. The same
  `safe.directory` is given to that read, and the trust keys its cache.
- **One way to key the read** (`git._theirs`), which `_environment` and the tests share, so each asks git once.
- **A call past its time says a filter may still be hashing, whatever the person's config holds**: keyed on their
  global drivers, the hint missed a repository's own Git LFS and fired for everyone with a global one. `_filtered`
  went.
- **Smaller**: a key git's own pattern chose is not matched again; the tests write a repository's own setting
  through conftest's `_git`, and the helper's `home_made` went; the comments name the parts read in one place.
- **Measured, nothing material**: a read is about 5 ms once a repository a command, and a cached one 45 µs a call.

## After the owner's xhigh code review

One code review at xhigh, applied in one pass, each by a test that failed first:

- **A file git does not track is diffed through none of the person's filters**: `git diff --no-index` ran Git LFS's
  filter on each untracked file, which stored a copy in their LFS store where their own `git status` stores none,
  and showed the file as a pointer (reproduced with git-lfs 3.8.1). An untracked file has nothing stored to be
  hashed as; its diff is what it was before this phase. Their excludes file is still read there.
- **A call past its time names a filter only where git hashes files** (`status`, `diff`): `ls-files` past its time
  on a slow share was told a filter may be at work.
- **Left, with reasons**:
  - A driver the person assigns in their own global attributes file (`nbstripout --install --global` writes
    `~/.config/git/attributes`), or their system one (`--system`), is passed and never named, as
    `core.attributesFile` stays unread and `GIT_ATTR_NOSYSTEM` is set: attributes change what a diff prints, so
    reading them is a wider rule. Agreed with adk-review (amb #876): left until a person meets it, and the README
    says such a filter is not applied, and how a repository assigns one instead. If it comes, adk-review's narrow
    form keeps git's config unread but for named parts: pass as `core.attributesFile` a file adk-spec writes holding,
    in order, every `filter` state of the person's own attributes file with its pattern (set, `-filter`, `!filter`)
    and any `[attr]` macro that carries one, the file found as their git finds it (`core.attributesFile`, else
    `$XDG_CONFIG_HOME/git/attributes`), so their filters are named as their git names them and none of their `diff=`,
    `-text` or `eol` reaches what adk-spec prints (its last code review: `filter=` lines alone would apply a filter
    their git unsets).
  - A process that stays up, `adk web`, keeps the config it first read for a repository: a driver set there later
    is read on its next start.
  - Verified work that holds a Git LFS file reads as moved once after the upgrade, as its diff now shows the file
    as git stores it: the README says so.

## After the owner's last code review

- **An untracked file is diffed through no filter at all**: only the person's drivers were left out, and one the
  repository sets itself (plain `nbstripout --install`, `git lfs install --local`) still ran on it, Git LFS's storing
  a copy in the repository's store. Every driver git knows in any scope is switched off for that diff, by its
  programs set empty and `required` false on git's command line, which outranks every config file (probed with
  git-lfs 3.8.1: the pointer and the copy go). One cache, on the read of the person's config, serves both.
- **The README** names the system attributes file too, says that verified work reads as moved where a global filter
  is not applied, and that an untracked file goes through no filter, the repository's included.

## After the owner's deep cleanup review

A deep cleanup review of everything merged since phase 36's, four angles reading each function with its callers,
applied in one pass. It changed one thing adk-spec does, found by its code review: an untracked file's diff is given
the person's `lfs.storage` too, where only their excludes file was, and no filter runs there to read it:

- **One function reads the person's config** (`git._theirs`): their settings and every driver git knows, from one
  parse of the one cached answer, where three helpers parsed it twice; `_environment` merges their settings always
  and switches the drivers off for an untracked file's diff. The trusted folder is named once (`_safe_directory`),
  for adk-spec's own git and for theirs, whose disagreeing was the last cleanup review's bug.
- **One rule for a fence that never closes** (`spec_md.fenced_or_none`), which the markers' reader and
  `changed_ids` both wrote out.
- **A move and a file put back are retried by one call** (`files._retried(act, *args)`), its one-line wrapper gone.
- **Tests**: one conftest helper for a repository another account owns, which passes on all `_environment` is
  given; one for git run as the person.
- **Measured, nothing material**: each cost the merged work added is 1.6% of the work around it or less.

## After that cleanup's code review

The owner's xhigh code review of the cleanup, and one run beside it, each finding probed; every one fixed, test first:

- **What is left of a character cut in two at a test output's window start shows again** (the cleanup's own
  regression): a full window whose last lines are blank is one line once `normalise` drops them, shown whole, its
  half character read in the code page. Phase 36's `_uncut` is back, tested with a full window.
- **A rollback stopped by a temporary that would not go**: one an antivirus still holds raised before any file was
  put back, and the set was left half written. The files are put back first; each temporary is then removed, tried
  again as a move is, and one that stays is left.
- **A read of the person's config that did not answer was kept as their having none** for the life of the process:
  in `adk web`, their Git LFS driver unset and its files read as changed until a restart. It is a `GitError` now,
  as any git call past its time is, and asked again next time; a refusal is still their having none.
- **A marker in a list item's own paragraph asked nothing**: four spaces after a blank line were read as a code block,
  where under a list item CommonMark reads them as the item's text, and the marker passed `validate` into a living
  spec (a scenario's steps refuse such a line; a list in a requirement's text does not). Under an item, a block is
  four spaces past its text.
- **Nits**: the design's claim above corrected; a failing setup step in `test_git.py` says git's own words.
