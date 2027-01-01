# Project story

<!--
How the project got here. Add one entry when a milestone closes, the direction changes or a phase is abandoned.
Not for each pull request. At most ten lines for each entry. Newest entry last. Link to records, do not repeat them.

Format:
  YYYY-MM-DD: milestone name (commit)       <- write this line as a level-two heading
  - Where we stood:
  - What we set out to do:
  - What happened:
  - What changed our mind:                  <- link the decisions, incidents and lessons
  - Where we stand now:
-->

## 2026-11-21: foundation, model stages, check and verify (d35039f, 12de54b)
- Where we stood: research on OpenSpec, Spec Kit and Google ADK, in `docs/reports/` and `docs/research_notes/`.
- What we set out to do: a hybrid where models draft and code decides. See decision `2026-12-22-models-draft-code-decides`.
- What happened: plans 1 to 3 built the `.spec/` tree, the parsers, `propose`, `plan`, `check` and `verify`, on both model arms, with CI on Windows, macOS and Linux (`docs/superpowers/plans/README.md`, rows 1 to 3).
- Where we stand now: confirmed live on Copilot (`docs/measurements/`). The Gemini arm has not run live.

## 2026-11-22: inside coding assistants, as an MCP server
- What happened: the owner chose an MCP server over a web workbench or a terminal UI. See decision `2026-12-22-mcp-server-for-coding-assistants`.

## 2026-11-27: a code graph beside the reading (d6243e0)
- What happened: phase 29 added the graph from codegraph, a library shared with adk-review. See decision `2026-12-22-codegraph-hints-from-a-shared-library`.

## 2026-12-01: one setup with adk-review and codegraph, and the Windows job object (a6b0af0, f1af586)
- What happened: phase 35 gave the three repositories one Python, one uv setup and one version of each shared tool; phase 32 tied child processes to adk-spec on Windows. See decision `2026-12-22-windows-job-object`.

## 2026-12-17: codegraph 0.5.3 and its search in the reading (f640817)
- What happened: phases 42 and 43 moved to codegraph 0.5.3 and ranked the reading with its search.
- What changed our mind: the ranking benchmark (`docs/measurements/2026-12-16-codegraph-050.md`). See decision `2026-12-22-ranking-by-codegraph-search`.

## 2026-12-22: project records added
- Where we stood: the project works, and its history is in Git and in `CLAUDE.md`.
- What we set out to do: keep decisions, rejected options and lessons where every coding agent finds them.
- What happened: the records system was added. See decision `2026-12-22-project-records`.
- Where we stand now: the entries above record the path up to today, from `docs/superpowers/plans/README.md` and Git.

## 2026-12-23: the audit of 23 December (1c468db)
- Where we stood: five read-only reviews of the whole project; each finding was checked again by a probe or by reading.
- What we set out to do: build the findings that held and mattered most, and leave the rest with their reasons.
- What happened: phase 45. The scrub hides more kinds of secret, `verify` runs only a committed test command and gives the tests no provider key, `validate` names the verified requirements a pull request reaches, and the next step names the fix it knows. See `docs/superpowers/specs/2026-12-23-audit-23-december-design.md`.
- Where we stand now: the smaller findings are in that design's "Left for later". The live proofs wait for the owner's word.
