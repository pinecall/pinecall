"""A flow's model, asked outside a call: the object it read, and its request metered with no log and no agent."""

from collections.abc import AsyncGenerator, Mapping, Sequence
from contextlib import asynccontextmanager
from typing import Any

import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from runtime.actor import Scope
from runtime.calls.folds.usage import UsageRow
from runtime.calls.service import metered
from runtime.enums import Env
from runtime.exceptions import UpstreamError
from runtime.live.service import extracting
from runtime.providers import service as providers
from runtime.providers.service.questions import Answer, Line
from runtime.providers.stage import Running
from runtime.wire.metrics import LLMModelUsage
from tests.conftest import Tenant, needs_the_database
from tests.live.conftest import Side

A_NOTICE = {"type": "object", "properties": {"phone": {"type": "string"}, "name": {"type": "string"}}}
SPENT = LLMModelUsage(provider="gemini", model="flash-lite", input_tokens=3080, output_tokens=60)


class FakeModel:
    """A model that answers every question with the arguments it was given, or in words when given none."""

    def __init__(self, arguments: Mapping[str, object] | None) -> None:
        self.arguments = arguments
        self.asked: list[tuple[Sequence[Line], Mapping[str, Any]]] = []

    async def ask_by_tool(self, lines: Sequence[Line], tool: Mapping[str, Any], **_: object) -> Answer:
        self.asked.append((lines, tool))
        return Answer(text="I cannot tell.", arguments=self.arguments, usage=SPENT)


def _on_a_model(monkeypatch: pytest.MonkeyPatch, model: FakeModel) -> None:
    @asynccontextmanager
    async def opened(running: Running) -> AsyncGenerator[FakeModel]:
        yield model

    def chosen(*_: object, **__: object) -> Running:
        return Running(vendor="google", credentials="the box's", model="gemini-3.5-flash-lite", lent=True)

    monkeypatch.setattr(providers, "open_answerer", opened)
    monkeypatch.setattr(providers, "stage_on_its_key", chosen)


def _asked(run: str) -> extracting.Extracting:
    words = "Hay una nueva consulta de Soledad, teléfono 11 3125 8777."
    return extracting.Extracting("front-desk-app", "notice", run, words, A_NOTICE, "Who asked.")


# Every test shares the database: the feed is read as the org reads it, and the rows kept are the org's.
async def _metered_of(sessions: async_sessionmaker[AsyncSession], org: str) -> list[UsageRow]:
    async with sessions() as session:
        return (await metered.read_page(session, after=0, limit=500, org=org)).rows


@needs_the_database
async def test_the_model_reads_the_words_into_the_object_and_its_request_is_metered_with_no_log_and_no_agent(
    side: Side, sessions: async_sessionmaker[AsyncSession], tenant: Tenant, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The schema is the tool the model must call; the request is one written turn of the org's, named by its app."""
    model = FakeModel({"phone": "+541131258777", "name": "Soledad"})
    _on_a_model(monkeypatch, model)
    async with sessions.begin() as session:
        read = await extracting.extract(session, side.parts, Scope(tenant.org, Env.sandbox), _asked("run_8f4a2c"))
    assert read == {"phone": "+541131258777", "name": "Soledad"}
    [(lines, tool)] = model.asked
    assert (tool["name"], tool["parameters"]) == ("extracted", A_NOTICE)
    assert "Who asked." in lines[0].text and lines[1].text.startswith("Hay una nueva consulta")
    [row] = await _metered_of(sessions, tenant.org)
    assert (row.type, row.app, row.agent, row.call) == ("model.spent", "front-desk-app", "", "")
    assert (row.used.messages, row.used.input_tokens, row.used.output_tokens) == (1, 3080, 60)


@needs_the_database
async def test_a_model_that_will_not_answer_by_the_schema_is_refused_and_its_request_metered_all_the_same(
    side: Side, sessions: async_sessionmaker[AsyncSession], tenant: Tenant, monkeypatch: pytest.MonkeyPatch
) -> None:
    """It was asked and it spent: the step that asked fails, and what was spent stays written."""
    _on_a_model(monkeypatch, FakeModel(None))
    with pytest.raises(UpstreamError, match="answered without calling extracted"):
        async with sessions.begin() as session:
            await extracting.extract(session, side.parts, Scope(tenant.org, Env.sandbox), _asked("run_1b7e90"))
    [row] = await _metered_of(sessions, tenant.org)
    assert (row.type, row.used.messages, row.used.input_tokens) == ("model.spent", 1, 3080)
