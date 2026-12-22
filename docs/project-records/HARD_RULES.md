# Hard rules

<!--
Rules that must never break. Only a human changes this file.
Start with three to five. A preference is not a hard rule.
Other texts call them invariants.
"Enforced by" names a file in backticks, and that file must contain the ID. If no check is possible, write: review - who checks it, and when.
Never delete an entry. Add "- Status: retired, REASON" to it.

Example:
  RULE-001: Webhooks are idempotent
  - Rule: A repeated webhook MUST change nothing.
  - Why: The payment provider sends duplicates. See docs/project-records/incidents/2026-03-02-double-refund.md.
  - Enforced by: `tests/test_webhook.py`
Write the ID line as a level-two heading.
-->

## RULE-001: Layers import one way
- Rule: A layer MUST import only itself and the layers before it: `domain`, `workspace`, `orchestration`, `interfaces`.
- Why: The domain must stay pure, and the offline commands must start without ADK.
- Enforced by: `tests/test_layering.py`

## RULE-002: Secrets never reach a model or a recording
- Rule: Everything that is sent or recorded MUST be scrubbed first. A file that holds a private key MUST be withheld whole.
- Why: The tool reads whole repositories and test output, and both can hold secrets.
- Enforced by: `tests/test_plan.py`, `tests/test_secrets.py`, `tests/test_plugins.py`

## RULE-003: Only a person approves and archives
- Rule: The MCP server MUST NOT offer a tool that approves, archives, overrides or names another repository. Any edit of an approved file MUST void the approval, except a ticked task.
- Why: An approval records the decision of a person. A model must not give it.
- Enforced by: `tests/test_mcp_server.py`, `tests/test_lifecycle.py`

## RULE-004: Every change works on Windows and macOS
- Rule: Lint, the type check and the full test suite MUST pass on Windows, macOS and Linux.
- Why: Both systems are supported. Processes, paths and line endings differ between them.
- Enforced by: `.github/workflows/ci.yml`

## RULE-005: A model's words count only where code finds them
- Rule: A statement, a finding or a verdict of a model MUST quote text, and code MUST find the quote in the file or the diff that it names.
- Why: A model can invent evidence. A report that nobody can hold to the code proves nothing.
- Enforced by: `tests/test_explore.py`, `tests/test_check.py`, `tests/test_verify.py`
