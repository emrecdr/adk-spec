# Architecture

<!-- The system as it is now, not how it got here. Change it in the pull request that changes a boundary.
Stop at the container level. Do not describe classes, functions or columns: the code does that better.
Does a design document exist already? Link to it, and delete each section below that it covers. -->

`CLAUDE.md`, section "Architecture", describes the four layers and the rules that span files. Designs are in `docs/superpowers/specs/`, and the state of every phase is in `docs/superpowers/plans/README.md`. This file does not repeat it.

## Context

```mermaid
flowchart LR
    person(["Person"]) -->|"request, answers, approval"| tool["adk-spec"]
    tool -->|"scrubbed text"| models["Copilot or Gemini"]
    graphlib["codegraph library"] --> tool
    tool -->|"specs and tasks"| spec[(".spec folder in the repository")]
    spec --> agent["Coding agent that writes the code"]
```
