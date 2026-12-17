---
name: simplify
description: One cleanup pass over a branch's diff before it merges - reuse, simplification, efficiency and altitude - leaving what the code does as it was; step 1 of the owner's finishing rule. Use once per branch, before the code-review skill.
---

# Simplify a branch, once

<!-- shared word for word by codegraph, adk-spec and adk-review, front matter and title too; changed only together -->
Run it once per branch, over all of the branch's tasks, on `git diff main...HEAD` and any changes not yet committed.
Never while any feature or request the owner asked for is still in progress: only once every one is implemented, in
`develop` and ready to deploy, or when the owner clearly approves or asks to deploy what `develop` holds now. Once
running, it stops for a change request only if it has just started, and the owner is told; one that has run a while or
is near its end keeps running while the agent asks the owner whether to stop it, saying how long it has run, how far it
has got, what stopping would lose, and what it recommends. It is no bug hunt, which is `.github/skills/code-review`:
every change it makes leaves what the code does as it was.

Step 1 of the owner's rule, which `.github/skills/code-review` holds word for word, for an agent without Claude
Code's `/simplify`.

## How the pass runs

- **Four angles:**
  - **Reuse:** new code that does what a helper already does; name the helper to call instead.
  - **Simplification:** state that can be derived, copy and paste with a slight change, deep nesting, dead code (grep
    every caller), a convoluted condition, a docstring that restates the code; name the simpler form.
  - **Efficiency:** work repeated for every item that a cache or one pass would do once, anything that grows with the
    square of its input; measure before calling it costly.
  - **Altitude:** a special case laid over shared machinery where one rule at the right depth would serve; two places
    that decide one question, which drift apart.
- **Apply** each finding that holds up. Skip one that would change behaviour (it is the code review's) or reach well
  outside the diff, and say so.
- **Prove nothing moved** with this repository's proof below. One pass only. Report what was applied, what was
  skipped, and why.
- **Never** run a command that calls a model or spends the owner's quota without the owner's word, nor one this
  repository's limits forbid; each repository lists those commands in its own section.
<!-- end shared -->

## This repository

adk-spec's own part: the helpers to reuse, what a cleanup keeps, the proof and the limits.

- **Helpers to reuse:**
  - Text: `domain/text.py` (`quoted_at`, `first_of`, `counted`, `lines_of`, `plain`, `flat`).
  - Secrets: `domain/secrets.py` (`scrub`, `scrub_lines`), on everything sent to a model or a recording.
  - Markdown: `spec_md.fenced_or_none`, `brief_md.asks` and `markers`, and each grammar's render and parse in
    `domain/*_md.py`.
  - Gates: `lessons_md.coded(code, sentence)` for every gate sentence; `lifecycle.DEMANDS` for what a tier demands,
    never a test of the tier's name.
  - Files and programs: `workspace/files.py` (`write_text`, `write_all`), `workspace/process.py` (`run`, `started`,
    `on_path`), `workspace/git.py` (`git`).
  - What a stage is told: `workspace/context.py`, each input capped; instructions built by `stages.instruction()`.
- **What a cleanup keeps:**
  - The four layers, `domain` → `workspace` → `orchestration` → `interfaces`, as `tests/test_layering.py` holds them:
    `domain` does no I/O, only `workspace/process.py` starts a program, and `interfaces/cli.py` imports no engine
    at its top.
  - Every grammar renders and parses back the same text: a draft that does not read back as written is refused.
  - Python 3.14 syntax, such as `except A, B:`, is valid. McCabe complexity at most 10, lines of 120.
- **Prove nothing moved:**

  ```bash
  uv run ruff check . && uv run ruff format --check .
  uv run pyrefly check && uv run pyrefly check --python-platform windows
  uv run pytest -q
  ```

  Where the pass touched what a stage is told, `uv run python scripts/dump_instructions.py` before and after prints
  the same text (it builds the stages on the suite's fake model and sends nothing): an instruction that changes is
  the code review's, not a cleanup.
- **Limits:** never run `propose`, `plan`, `check` without `--no-model`, `verify`, `approve` on a standard or strict
  change whose check is missing or stale, `init` without `--no-explore`, `smoke`, `models`, `login`, `adk-spec-mcp`
  with a tool that runs one of these, or `python -m scripts.measure`: each sends a real model request (the Copilot
  instructions' "Hard limits"). Read no `.env` and no credentials. Never edit the owner's numbered files in
  `docs/reports/` and `docs/research_notes/`; never commit `docs/sources/`; stage files by name.
