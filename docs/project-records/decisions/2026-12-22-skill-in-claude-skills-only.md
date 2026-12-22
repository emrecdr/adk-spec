---
title: "Write adk-spec's skill to .claude/skills only"
status: accepted
date: 2026-12-22
applies_to:
  - "adk_spec/workspace/skill.py"
rejected:
  - ".agents/skills as well - VS Code lists a skill of the same name found in two folders twice, with no rule for which wins, and duplicates cost context"
  - ".github/skills as well - GitHub Copilot already reads .claude/skills"
revisit_when: "GitHub Copilot stops reading .claude/skills, or VS Code lists a skill found in two folders once"
supersedes: []
superseded_by:
---

## Context

`init` writes an Agent Skill into the person's repository. An outside audit proposed a second copy in `.agents/skills`. Sources: `docs/superpowers/specs/2026-11-24-agent-skill-design.md` and `docs/superpowers/specs/2026-11-26-skill-routes-and-refresh-design.md`, its non-goals.

## Decision

`init` writes the skill to `.claude/skills/adk-spec/SKILL.md` only. Claude Code reads that folder alone, and GitHub Copilot reads it too.

## Alternatives

A second copy in `.agents/skills`: considered only; checked that VS Code lists the skill twice. A person who uses Antigravity can make that copy.

A copy in `.github/skills`: considered only; Copilot already reads `.claude/skills`.

## Consequences

Each skill is listed once in both assistants. An assistant that reads only `.agents/skills` does not see it until the person copies it there.
