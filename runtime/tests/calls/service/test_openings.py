"""Tests for what a call carries on: the earlier conversations' turns, and the state the agent left there."""

import os
from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from runtime.agents.declaration import Declaration
from runtime.calls.context import CallContext, Route, new_call_id
from runtime.calls.folds.state import reduce
from runtime.calls.log.store import Store
from runtime.calls.log.writer import Writer
from runtime.calls.service.openings import (
    CARRIED_READ_AT_MOST,
    keep_opening,
    read_carried,
    read_carried_state,
    read_conversation,
)
from runtime.enums import Channel, Direction, Env
from runtime.kit.crypto import Vault
from tests.calls.factories import GOLDEN
from tests.conftest import Tenant, needs_the_services


def _opened(tenant: Tenant, agent: str, call: str, continues: str | None = None) -> CallContext:
    route = Route(org=tenant.org, agent=agent, channel=Channel.whatsapp, env=Env.sandbox, number="+5491100000000")
    return CallContext(
        call, Channel.whatsapp, Direction.inbound, "+34600000000", route, date.today(), continues=continues
    )


async def _carried_on(
    tenant: Tenant, agent: str, sessions: async_sessionmaker[AsyncSession], *, by: str | None = None
) -> tuple[str, str]:
    """The golden call, and a second one that carries it on, answered by `by` (the same agent unless named)."""
    first, second = new_call_id(), new_call_id()
    ticks = iter(entry.ts for entry in GOLDEN)
    store = Store(sessions, Writer(sessions), clock=lambda: next(ticks))
    for entry in GOLDEN:
        await store.write("entry", first, agent, entry.type, entry.data, ephemeral=entry.ephemeral)
    await store.writer.drain()
    async with sessions.begin() as session:
        await keep_opening(session, tenant.org, _opened(tenant, agent, first), Declaration(slug=agent))
        then = by or agent
        await keep_opening(session, tenant.org, _opened(tenant, then, second, first), Declaration(slug=then))
    return first, second


def _said_turns() -> list[str]:
    return [
        f"{'Agent' if entry.type == 'turn.agent' else 'Contact'}: {str(entry.data['text']).strip()}"
        for entry in GOLDEN
        if entry.type in ("turn.user", "turn.agent") and str(entry.data.get("text") or "").strip()
    ]


def _called_tools() -> list[str]:
    return [str(entry.data["name"]) for entry in GOLDEN if entry.type == "tool.call"]


@needs_the_services
async def test_a_call_that_carries_on_another_is_said_its_turns_line_by_line_and_one_of_its_own_nothing(
    tenant: Tenant, agent: str, sessions: async_sessionmaker[AsyncSession]
) -> None:
    vault = Vault(os.environ["PINECALL_VAULT_KEY"])
    first, second = await _carried_on(tenant, agent, sessions)
    async with sessions() as session:
        carried = await read_carried(session, vault, second)
        alone = await read_carried(session, vault, first)
    assert _said_turns() and _called_tools(), "the golden call has turns and tool calls"
    assert len(carried) <= CARRIED_READ_AT_MOST + 2
    assert all(line in carried for line in _said_turns())
    assert all(f"[tool call: {name}(" in carried for name in _called_tools())
    assert "[tool answer: " in carried, "what a tool answered the agent is read with the turns"
    assert alone == ""


@needs_the_services
async def test_the_conversation_a_call_is_read_as_holds_the_turns_of_the_calls_it_carries_on_whole(
    tenant: Tenant, agent: str, sessions: async_sessionmaker[AsyncSession]
) -> None:
    vault = Vault(os.environ["PINECALL_VAULT_KEY"])
    first, second = await _carried_on(tenant, agent, sessions)
    async with sessions() as session:
        carried_on = await read_conversation(session, vault, second)
        its_own = await read_conversation(session, vault, first)
    assert carried_on == its_own == "\n".join(_said_turns())


@needs_the_services
async def test_a_call_that_carries_on_its_agents_last_opens_on_the_state_that_call_ended_in(
    tenant: Tenant, agent: str, sessions: async_sessionmaker[AsyncSession]
) -> None:
    vault = Vault(os.environ["PINECALL_VAULT_KEY"])
    first, second = await _carried_on(tenant, agent, sessions)
    async with sessions() as session:
        carried = await read_carried_state(session, vault, second)
        alone = await read_carried_state(session, vault, first)
    assert carried == reduce(GOLDEN).app_state != {}
    assert alone == {}


@needs_the_services
async def test_a_call_that_carries_on_another_agents_call_opens_on_no_state_of_it(
    tenant: Tenant, agent: str, sessions: async_sessionmaker[AsyncSession]
) -> None:
    vault = Vault(os.environ["PINECALL_VAULT_KEY"])
    _, second = await _carried_on(tenant, agent, sessions, by=f"{agent}-other")
    async with sessions() as session:
        carried = await read_carried_state(session, vault, second)
    assert carried == {}
