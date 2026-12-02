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
  as their global excludes file already is (`git._filters`). Nothing else of that config is read.
- **Never a repository's own config**, so a repository adds no program; the programs run are the person's own, as
  their PATH's are. For every repository adk-spec runs git in: the driver is the person's, not the repository's.
- **`required` is kept**: a required filter that fails is git's refusal, said as an error, never a changed file.
- **adk-review keeps its strict environment**: it reads blobs through plumbing alone and never hashes a working-tree
  file, so no filter comes into play there. If it ever reads the working tree, it takes the same rule.

## After the cleanup review

One cleanup review, four angles, applied in one pass, each tested:

- **One reader of the person's own config** (`git._persons`), for the excludes file and the filter drivers alike,
  asked as their own git reads it: an `[include]` followed, as git follows it only when told (a driver or an excludes
  file in an included file was missed), and the variables that name its files kept (`GIT_CONFIG_GLOBAL`,
  `GIT_CONFIG_SYSTEM`, `GIT_CONFIG_NOSYSTEM`), which locate it as surely as a home does and key its cache with them.
- **A bare `required` is git's true**: read with `-z`, it came back with no value, which git reads as false, and a
  failing filter passed in silence.
- **Tests**: the person's driver tried in their home's file, an included file and a named one; the attributes
  committed with the file; a stat changed in place of a second's sleep.
- **Left**: one call for both reads (`--show-scope`): it would follow an `[include]` the scoped reads did not, and the
  excludes file's `--type=path` would reach the drivers; about 5 ms once a process.
