---
title: "Rank the files a reading reads first with codegraph's one-repository search"
status: accepted
date: 2026-12-22
applies_to:
  - "adk_spec/workspace/graph.py"
  - "adk_spec/orchestration/explore.py"
rejected:
  - "adk-spec's own word matching with PageRank over imports - ranked lower on adk-spec's and codegraph's commit histories"
  - "PageRank over uses and calls instead of imports - ranked lower than over imports"
  - "folding plurals in the request's words - no gain, measured"
revisit_when: "the ranking benchmark, run on a new codegraph release, ranks the search below the ranking it replaced"
supersedes: []
superseded_by:
---

## Context

The reading of `propose` and `init` starts from the files the graph ranks first for a request. The owner asked to move to codegraph 0.5.2 and to switch to its search (December 2026). Measurements: `docs/measurements/2026-12-02-ranking-plurals.md` (the method) and `docs/measurements/2026-12-16-codegraph-050.md` (each result).

## Decision

adk-spec asks `codegraph_rag.repository` for the files, with tests left out. It asks the request without its own headings and template words. It keeps only files that define something and that the reading may show, and ranks last a file matched by a dunder or a class made inside a function alone.

## Alternatives

adk-spec's own word matching with PageRank: tried; it ranked lower in each run of the benchmark, at the commit and at its parent.

PageRank over uses: tried; it ranked lower than over imports.

Folding plurals: tried; no gain, so the words stay as codegraph gives them.

## Consequences

The reading starts on the right files more often. A command spends a little more time building the search's words. adk-spec reads the search's why text to apply its own rules; a change in codegraph's wording would show in `tests/test_graph.py`.
