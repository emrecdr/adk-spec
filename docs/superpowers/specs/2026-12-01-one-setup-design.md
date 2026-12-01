# One setup for adk-review, adk-spec and codegraph: phase 35

Designed on 1 December 2026 from the owner's request: the three repositories use one Python, the same uv settings and
cooldown, and the same version of every library and tool they share, the newest past the three-day cooldown. Agreed
over the agent messageboard with adk-review's session (amb #784, #786) and codegraph's (#785, #787). No model call,
command, flag or `change.json` field.

## The shared setup (1 December 2026)

- Python `>=3.14,<3.15`, a `.python-version` of `3.14` (3.14.10 resolves); uv `exclude-newer = "P3D"`,
  `required-version = ">=0.12"`; Dependabot's cooldown 3 days.
- CI: `actions/checkout` v7.0.1 and `astral-sh/setup-uv` v10.4.0, pinned by the same commits; uv 0.13.10.
- Tools: ruff 0.17.6, pyrefly 1.5.0, pytest 9.2.0, pytest-asyncio 1.5.0 (adk-spec and adk-review), hatchling >= 1.27.
- Shared runtime (adk-spec and adk-review): google-adk 2.15.0, litellm 1.106.2, pydantic 2.14.4, and every other
  package the two locks share at one version, each lock upgraded within the cooldown the same day.

## What adk-spec changed

1. **CI's uv 0.13.9 to 0.13.10**, in `ci.yml` and `copilot-setup-steps.yml`. setup-uv v10.4.0's table of checksums
   holds none for 0.13.10, so it checks the download against the checksum uv's release manifest gives (it refuses a
   download with neither): the trust is the release host's, not the action's pinned table's.
2. **codegraph 0.2.9** (`fd15a6e`): a module's both-defined-and-imported names, nested bases, unread stars, a graph's
   records checked whole, `object` never an open base.
3. **`uv lock --upgrade`**: 15 packages moved within the cooldown (httpx 0.28.1 to 0.29.0 the one minor; the gate
   passes). google-adk and litellm are pinned and did not move.
4. **A package's definitions rank by its name**, as codegraph 0.2.9 reads them (`widgets` for `widgets/__init__.py`):
   the stem `__init__` matched every `__init__.py` definition to a request saying "init".

## Held, and why

- **google-adk 2.15.1** (past the cooldown): a google-adk bump lands only measured live on both arms, in adk-spec and
  adk-review alike; the owner's go-ahead for live calls first. litellm stays under ADK's own ceiling.
- **pyrefly 1.5.1** clears the cooldown on 3 December: the three move together then.
- **`tests_for` for the reach's tests:** codegraph 0.2.9's also counts a test matched by its name alone, which the reach
  leaves out by decision (phase 29); the reach keeps `users(path, tests=True)` less `users(path)`.
