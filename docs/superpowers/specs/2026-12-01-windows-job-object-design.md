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

What a passing run left behind now ends as the adk-spec process ends, not as the run does. For one repository's
tests that is nearly the same moment; a change that spans several runs each repository's tests in turn, and on
Windows what the first run left, a server on a port say, runs on through the next run, the work's second reading and
the model's judging. Left for now, below.

## Calls made (the builder's)

- **`main` merged into the branch, not the branch rebased:** the branch is on the remote, and a rebase would need a
  force push over it. The review reads `main...windows-job` either way.
- **No test ties the test process:** an autouse fixture keeps `cli.run`'s tie out of the suite, as a kill-on-close
  job would hold every process the suite starts after it.
- **The tie comes before `interrupt_on_signals`** in `cli.run`: phase 20's signals are unchanged, and the job only
  adds what Windows had no signal for.

## After the review

One cleanup review and one code review, applied in one pass; CI's Windows job ran the job-object tests and passed
(the two kinds of end, killed or not, and a program leaving the job):

- **No state:** the list that held the job's handle held nothing open, as no one closes the handle until the process
  ends; it only kept a second call from making a second job, and each process calls once.
- **A tie that fails in any way goes on**, a `_ctypes` an application-control policy blocks too: it raised
  `ImportError` past the catch, and every command, `--help` too, would have stopped.
- **The suite is never tied:** the tests refuse the job where it is made, so neither program can tie the test process.
- **The comments say "where the tie was made"**: the tie is best-effort, and `scripts/measure.py` and `adk web` run
  the commands without it.
- **The Windows test kills only a process it saw running**, as an ended one's number may already be another's.
- **Left, with reasons:**
  - A job of each test run's own, so that what a passing run left ends with the run, as a session does elsewhere
    (both reviews): about 20 lines of Windows code and another Windows round, for a change spanning several
    repositories whose tests leave something running. On the roadmap.
  - A background program git starts and means to outlive it, its file-system monitor where `core.fsmonitor` is set,
    ends with the adk-spec command on Windows, unless it asks to leave the job: the next git command starts it again
    and scans once. Elsewhere it lives on.
  - The Windows-only tests' helpers (a pid file read twice, a second wait-until loop beside `test_mcp_server.py`'s):
    they passed on CI's Windows job, and reshaping them costs another Windows round for a few lines.
