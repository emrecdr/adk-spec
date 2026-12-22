---
title: "Serve adk-spec inside coding assistants through an MCP server, not a separate user interface"
status: accepted
date: 2026-12-22
applies_to:
  - "adk_spec/interfaces/mcp_server.py"
  - "adk_spec/workspace/mcp_setup.py"
rejected:
  - "standalone web workbench - not chosen by the owner on 22 November 2026"
  - "terminal UI (TUI) - not chosen; the owner asked for the MCP setup in init instead (phase 28)"
  - "MCP elicitation (a tool asks the person a question) - tools ask no question; open points come back in the output"
  - "MCP progress notifications - neither VS Code nor Claude Code times a local server out at 60 s, so a heartbeat would only be cosmetic"
revisit_when: "VS Code or Claude Code stops a local MCP tool call before a propose ends, or the owner asks for a separate interface"
supersedes: []
superseded_by:
---

## Context

The owner decided on 22 November 2026 how adk-spec is used beside the terminal. Sources: `docs/full-usage-guide.md`, the section on phases 23 and 28; `docs/superpowers/plans/README.md`, row 28 and the list of what waits on the owner; `docs/superpowers/specs/2026-11-25-freshness-and-proof-notes-design.md`, its non-goals.

## Decision

`adk-spec-mcp` serves the commands that need no decision of a person as tools to VS Code GitHub Copilot and Claude Code, each run as the terminal runs it. `init` adds the server to the repository's `.mcp.json`. Approving, archiving, overriding and naming another repository stay with the person, in a terminal.

## Alternatives

A standalone web workbench and a terminal UI: considered only, and not chosen by the owner.

MCP elicitation: considered only; it is against the recorded rule that tools ask no question.

Progress notifications: considered only, and deferred for the reason in the rejected list.

## Consequences

No second interface to build or keep, and a person's decisions cannot be taken by a model through a tool. A long `propose` shows nothing until it ends in VS Code. If a host starts to time out long tool calls, progress notifications come back to the table.
