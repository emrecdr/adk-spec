"""One seeded run through the engine: which of its two time limits a run that ended late is told of."""

from __future__ import annotations

import asyncio

import pytest
from google.adk.agents import LlmAgent
from google.adk.apps.app import App
from google.adk.models.base_llm import BaseLlm

from adk_spec.orchestration import models, run


class Silent(BaseLlm):
    """A model that never answers in time."""

    async def generate_content_async(self, llm_request, stream=False):  # noqa: ARG002
        await asyncio.sleep(30)
        yield None


async def ended(monkeypatch, *, call: float, whole: float) -> str | None:
    """How a run over a silent model says it failed, with these seconds for one call and for the whole run."""
    monkeypatch.setattr(models, "REQUEST_TIMEOUT_S", call)
    monkeypatch.setattr(run, "RUN_DEADLINE_S", whole)
    silent = LlmAgent(name="silent", model=models.bounded_over(Silent)(model="silent"), instruction="Answer.")
    return (await run.run_seeded(App(name="t", root_agent=silent), state={}, prompt="go")).failure


@pytest.mark.asyncio
async def test_a_call_without_an_answer_is_said_as_one_not_as_the_runs_own_limit(monkeypatch) -> None:
    """Found in a live run of 25 December 2026: a call that got no answer ended the run at its own limit, and the
    command named the run's longer one, so nobody could see that the model was silent."""
    failure = await ended(monkeypatch, call=0.05, whole=77)
    assert failure is not None and "no answer within 0.05 s" in failure and "77" not in failure


@pytest.mark.asyncio
async def test_a_run_past_its_own_limit_says_so(monkeypatch) -> None:
    assert await ended(monkeypatch, call=77, whole=0.05) == "the run did not finish within 0.05 s"
