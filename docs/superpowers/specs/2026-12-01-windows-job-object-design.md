# The Windows job object: phase 32

Designed on 1 December 2026 from the roadmap's owner item "A Windows job object, to stop what a passing test run
leaves running there". It was built and reviewed on the branch `windows-job` on 23 November and waited for a Windows
machine to test it on; CI's Windows job runs since the owner fixed the account's billing. The owner said "proceed as
recommended": bring the branch onto `main`, test it on CI's Windows job, review it once, merge. No model call,
command, flag or `change.json` field.

## Intent

Elsewhere a run is started in a session of its own and stopped whole. On Windows `taskkill` finds a tree by its root,
so what a passing test run left running, a server say, ran on once the run ended; and an MCP server an editor killed,
which hears no signal on Windows, left its command running, spending and holding the lock.

## How

`process.tie_children()` puts the adk-spec process into a job object that kills every process in it once its last
handle closes, which happens as the process ends, killed or not; what it starts after joins the job by itself. Both
programs call it first: `cli.run` and `adk-spec-mcp`'s `main`. A program that asks to leave the job may
(`JOB_OBJECT_LIMIT_BREAKAWAY_OK`): a project's test that starts a helper outside its job, as it may by hand, is not
refused. Where the tie fails in any way, things go on as before, and no command stops for it. Elsewhere it does
nothing.

What a passing run left behind now ends as the adk-spec process ends, not as the run does: `verify` is one process a
command, so it is the same moment for a person.

## Calls made (the builder's)

- **`main` merged into the branch, not the branch rebased:** the branch is on the remote, and a rebase would need a
  force push over it. The review reads `main...windows-job` either way.
- **No test ties the test process:** an autouse fixture keeps `cli.run`'s tie out of the suite, as a kill-on-close
  job would hold every process the suite starts after it.
- **The tie comes before `interrupt_on_signals`** in `cli.run`: phase 20's signals are unchanged, and the job only
  adds what Windows had no signal for.
