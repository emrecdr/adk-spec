---
title: "Models draft and judge; code owns the files, the IDs, the gates, the approvals and the merge"
status: accepted
date: 2026-12-22
applies_to:
  - "adk_spec/domain/**"
  - "adk_spec/orchestration/gate.py"
rejected:
  - "a model merges a change into the living spec, as OpenSpec's skill-driven sync does - the merge would be the model's guess, not a checked step"
  - "a model alone checks the code against the spec, as OpenSpec's verify and Spec Kit's converge do - a report nobody can hold to the code"
revisit_when: "OpenSpec or Spec Kit moves its merge or its code check from prompt text into code, and the comparison in the report is redone"
supersedes: []
superseded_by:
---

## Context

The project began from a reading of OpenSpec and GitHub Spec Kit as implemented. Its finding: both are small coded cores wrapped in prompt text, and neither checks the code. See `docs/reports/Spec driven framework on Google ADK.md`, the table of what each enforces in code and what it only asks of the model.

## Decision

Python owns the files, the requirement IDs, the gates, the approvals and the merge into one living spec per capability. A model drafts and judges, and its words count only where code finds the quote it cites. `CLAUDE.md`, sections "What this is" and "Rules that span files", says how.

## Alternatives

A merge done by a model, as OpenSpec's sync skill does it: considered only, from the report's reading of OpenSpec.

A check of the code done by a model alone, as OpenSpec's `verify` and Spec Kit's `converge` do it: considered only, from the same reading.

## Consequences

A gate holds whatever a model writes, and a person approves files, not a model's summary. The cost is code to keep: a grammar for each file, a gate for each stage, and a refused answer sent back to the model, at most three times. If models start to write files that the gates refuse often, the retries and their cost will show it.

## Updates

- 2026-12-22: "at most three times" above counts the tries, not the send-backs. Each stage is asked at most three
  times (`MAX_TRIES` in `adk_spec/orchestration/gate.py`), so a refused answer goes back to the model at most twice.
