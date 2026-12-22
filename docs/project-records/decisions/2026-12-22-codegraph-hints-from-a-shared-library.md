---
title: "Take the code graph from codegraph, a small library shared with adk-review, and use it as hints a stage confirms"
status: accepted
date: 2026-12-22
applies_to:
  - "adk_spec/workspace/graph.py"
  - "adk_spec/workspace/source.py"
rejected:
  - "graphify as a dependency - the owner asked for a simplified version of it, never graphify itself"
  - "a reading from the graph alone - the research's graph-only agent used fewer tokens and answered worse (83% against 92%)"
  - "a graph built inside adk-spec alone - the owner asked that adk-review use the same graph"
revisit_when: "codegraph is no longer kept in its own repository, or adk-review stops building on it"
supersedes: []
superseded_by:
---

## Context

On 27 November 2026 the owner asked for "our simplified version of graphify", and asked that adk-review use the same graph. The two sessions agreed an architecture, and the owner approved it. Sources: `docs/superpowers/specs/2026-11-27-code-graph-design.md` and `docs/reports/2026-11-27-code-graph-research.md`.

## Decision

The graph comes from `codegraph`, its own repository, pinned by commit, with no dependency of its own. adk-spec gives it the text a reading may show, scrubbed. A ranked file, a reach or a member defined nowhere is a lead that a stage confirms by reading the code, never the source of truth.

## Alternatives

graphify as a dependency: considered only; the owner ruled it out.

A reading from the graph alone: considered only, on the research's measured result.

A graph built in adk-spec alone: considered only; the owner wanted one graph for both tools.

## Consequences

Both tools read the same facts, and a fix in codegraph reaches both. Each pin move is a reviewed change, agreed with adk-review. If a lead is wrong, a stage reads the code and drops it, so a wrong graph costs reading time, not a wrong spec.
