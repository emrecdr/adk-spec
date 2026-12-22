---
title: "On Windows, tie every child process to adk-spec's process with a job object"
status: accepted
date: 2026-12-22
applies_to:
  - "adk_spec/workspace/process.py"
rejected:
  - "taskkill on the run's root process - a process the run left, a server say, ran on after the run, and an MCP server an editor killed heard no signal and left its command running"
  - "a job object for each test run - left for later; with one job for the process, what a run leaves ends with the command, not with the run"
revisit_when: "on Windows, a change that spans several repositories meets a process from one repository's tests while the next repository's tests run"
supersedes: []
superseded_by:
---

## Context

Elsewhere adk-spec starts a test run in a session of its own and stops it whole. Windows has no such session. Source: `docs/superpowers/specs/2026-12-01-windows-job-object-design.md` (phase 32). It was tested on the Windows job of the CI workflow.

## Decision

Both programs, the command and `adk-spec-mcp`, first put their own process into a job object that ends every process in it when the last handle closes. Where the tie fails, nothing stops; things go on as before.

## Alternatives

taskkill on the run's root: tried, as the way before; it missed what the run left running, as the design says.

A job object for each test run: considered only, and left for later in `docs/superpowers/plans/README.md`.

## Consequences

What adk-spec starts on Windows ends when adk-spec ends, killed or not. In a change that spans several repositories, one repository's leftover can still run during the next one's tests until the command ends.
