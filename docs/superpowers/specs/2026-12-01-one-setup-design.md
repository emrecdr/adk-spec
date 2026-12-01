# One setup for adk-review, adk-spec and codegraph: phase 35

Designed on 1 December 2026 from the owner's request: the three repositories use one Python, the same uv settings and
cooldown, and the same version of every library and tool they share, the newest past the three-day cooldown. Agreed
over the agent messageboard with adk-review's session (amb #784, #786, #796) and codegraph's (#785, #787, #789, #795);
the owner said "proceed as recommended" to merging and pushing it (relayed in #797, and in this session). No model
call, command, flag or `change.json` field.

## The shared setup (1 December 2026)

- Python `>=3.14,<3.15`, a `.python-version` of `3.14` (3.14.10 resolves); uv `exclude-newer = "P3D"`,
  `required-version = ">=0.12"`; Dependabot's cooldown 3 days.
- CI: `actions/checkout` v7.0.1 and `astral-sh/setup-uv` v10.4.0, pinned by the same commits; uv 0.13.9, the newest
  the pinned setup-uv holds a checksum for (below).
- Tools: ruff 0.17.6, pyrefly 1.5.0, pytest 9.2.0, pytest-asyncio 1.5.0 (adk-spec and adk-review), hatchling >= 1.27.
- Shared runtime (adk-spec and adk-review): google-adk 2.15.0, litellm 1.106.2, pydantic 2.14.4, and every other
  package the two locks share at one version, each lock upgraded within the cooldown the same day.

## What adk-spec changed

1. **CI's uv stays 0.13.9.** 0.13.10 is past the cooldown, but setup-uv v10.4.0's table, fixed in the action at the
   commit pinned, holds no checksum for it; the action then checks the download only against a checksum the release
   host serves beside it, which a compromised host would serve too. adk-review's rule (the owner's, from its review of
   13 November) is no uv newer than the pinned setup-uv holds a checksum for; codegraph went back to 0.13.9 on the same
   ground, and adk-spec, which had moved on its branch, followed the code review back. The three move together when a
   setup-uv release lists the next.
2. **codegraph 0.2.9** (`fd15a6e`): a module's both-defined-and-imported names, nested bases, unread stars, a graph's
   records checked whole, `object` never an open base. Two meet adk-spec: `lookup` finds a private `__x` on the class
   alone, as Python mangles it; `users` no longer counts a file that takes a definition through `from pkg import *`.
3. **`uv lock --upgrade`**: 14 packages moved within the cooldown, besides codegraph. Minor moves: httpx 0.28.1 to
   0.29.0, fastapi 0.163.2 to 0.165.0, uvicorn 0.54.0 to 0.55.0, google-auth 2.62.2 to 2.63.1, packaging 26.3 to 26.4;
   the rest are patches. The gate passes; the code review read httpx's diff (`FunctionAuth` added, messages changed)
   and built ADK's web app offline with fastapi 0.165. google-auth backs the Gemini arm, which no offline test reaches.
   google-adk and litellm are pinned and did not move.
4. **A package's definitions rank by its name**, as codegraph 0.2.9 reads them (`widgets` for `widgets/__init__.py`):
   the stem `__init__` matched every `__init__.py` definition to a request saying "init"; a `__main__.py`'s, "main",
   likewise (the code review).

## Held, and why

- **google-adk 2.15.1** (past the cooldown): a google-adk bump lands only measured live on both arms, in adk-spec and
  adk-review alike; the owner's go-ahead for live calls first. litellm stays under ADK's own ceiling.
- **pyrefly 1.5.1** clears the cooldown on 3 December: the three move together then.
- **`tests_for` for the reach's tests:** codegraph 0.2.9's also counts a test matched by its name alone, which the reach
  leaves out by decision (phase 29); the reach keeps `users(path, tests=True)` less `users(path)`.
