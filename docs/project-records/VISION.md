# Vision

<!-- One page. Written once by a human. When the purpose changes, change it here and tell the reason in STORY.md. -->

## Why this project exists

`adk-spec` brings spec-driven development to Google ADK. It is a hybrid of OpenSpec and GitHub Spec Kit. Models draft and judge specs. Python owns the files, the gates, the approvals and the merge into one living spec for each capability.

The problem, as `README.md` (section "What it is for") states it: a coding assistant writes code straight from a chat
message, so what was meant gets lost, nothing records what was agreed, and nothing checks the result against it.
Who has it: anyone who builds with a coding assistant, such as GitHub Copilot, Claude Code or Cursor (same section).
What they used before: OpenSpec and GitHub Spec Kit, whose gates live mostly in prompt text and which do not check
the code (`docs/reports/Spec driven framework on Google ADK.md`). See decision `2026-12-22-models-draft-code-decides`.

## What success looks like

Not recorded yet.

## What we will not build

- Changes to application code: a person or a coding agent implements the tasks.
- More commands: the owner's golden rule is few commands and simple flows. Extend an existing command.
- All other non-goals: see `README.md`, section "Non-goals".

## Where it came from

The research that the project rests on is in `docs/reports/` and `docs/research_notes/`.

The first commit (`d35039f`, 21 November 2026) holds this research and the foundation plan.

Not recorded yet: the event that started the project.
