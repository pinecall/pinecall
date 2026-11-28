"""The usage feed's page: a summary carries the vendors its call ran on the box's own key and its simulated
caller's cost, both kept with its facts; and what no log holds is read with the logs' entries, by one cursor."""

import asyncio
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from runtime.actor import Scope
from runtime.calls.folds.usage import UsageRow
from runtime.calls.log.store import Store
from runtime.calls.repository.heads import Claim
from runtime.calls.service import metered, simulated
from runtime.enums import Env
from runtime.kit.text import JsonObject
from runtime.wire.parts import Cost
from runtime.wire.scores import ModelSpent
from tests.calls.factories import a_summary, claim_call, logs_on
from tests.conftest import Tenant, Ticking, needs_the_database

pytestmark = needs_the_database

STT: JsonObject = {"type": "stt_usage", "provider": "deepgram", "model": "flux", "audio_duration": 118.0}


# Every test shares the database: the feed is read whole, and the rows kept are this test's calls.
async def summaries_of(sessions: async_sessionmaker[AsyncSession], calls: set[str]) -> list[UsageRow]:
    found: list[UsageRow] = []
    after = 0
    while True:
        async with sessions() as session:
            page = await metered.read_page(session, after=after, limit=500, org=None)
        found += [row for row in page.rows if row.call in calls and row.type == "call.summary"]
        if page.next is None:
            return found
        after = page.next


async def test_a_summary_carries_the_vendors_its_call_ran_on_the_boxs_key_and_one_on_its_own_keys_none(
    store: Store, sessions: async_sessionmaker[AsyncSession], call: str, agent: str
) -> None:
    """The facts keep the lent vendors at the seal; the feed reads them onto the call's summary."""
    own = f"{call}-own"
    await store.write("entry", call, agent, "call.summary", a_summary([STT]))
    await store.write("entry", own, agent, "call.summary", a_summary([STT]))
    await store.writer.drain()
    async with sessions.begin() as session:
        await metered.keep_lent(session, call, ["deepgram", "google"])
    rows = {row.call: row for row in await summaries_of(sessions, {call, own})}
    assert (rows[call].lent, rows[call].used.lent_minutes) == (("deepgram", "google"), 2.0)
    assert (rows[own].lent, rows[own].used.lent_minutes) == ((), 0.0)


async def test_a_simulations_caller_cost_is_added_line_by_line_and_read_onto_its_summary(
    store: Store, sessions: async_sessionmaker[AsyncSession], call: str, agent: str
) -> None:
    """Each simulation that ends adds what its caller spent; the feed reads the sum onto the call's summary."""
    await store.write("entry", call, agent, "call.summary", {**a_summary([STT]), "simulated": True})
    await store.writer.drain()
    async with sessions.begin() as session:
        await simulated.add_caller_cost(session, call, 0.004)
        await simulated.add_caller_cost(session, call, 0.002)
        await simulated.add_caller_cost(session, call, 0.0)
    (row,) = await summaries_of(sessions, {call})
    assert (row.lent, round(row.used.caller_cost_usd, 6), row.used.simulations) == ((), 0.006, 1)


def a_models_request(run: str) -> ModelSpent:
    return ModelSpent(
        app="front-desk-app",
        flow="notice",
        run=run,
        env=Env.sandbox,
        turns=1,
        usage=[],
        cost=Cost(usd=0.0004, rows=[], unpriced=[]),
    )


async def test_what_no_log_holds_is_read_with_the_logs_entries_in_the_order_they_were_written_by_one_cursor(
    store: Store, sessions: async_sessionmaker[AsyncSession], tenant: Tenant, ticking: Ticking, call: str, agent: str
) -> None:
    """A summary, a flow's model and a summary again: three rows of the org's, a row a page, each after the last."""
    scope = Scope(tenant.org, Env.sandbox)
    feeds = logs_on(store).feeds
    later = f"{call}-later"
    for one in (call, later):
        await claim_call(store, one, agent, Claim(scope))
    await store.write("entry", call, agent, "call.summary", a_summary([STT]))
    await store.writer.drain()
    await metered.meter(sessions, feeds, scope, "model.spent", a_models_request("run_8f4a2c"), ticking())
    await store.write("entry", later, agent, "call.summary", a_summary([STT]))
    await store.writer.drain()
    read: list[UsageRow] = []
    after = 0
    while True:
        async with sessions() as session:
            page = await metered.usage_of(session, tenant.org, after=after, limit=1)
        read += page.rows
        if page.next is None:
            break
        assert page.next > after, "the cursor moves past every row read"
        after = page.next
    assert [(row.type, row.call, row.app) for row in read] == [
        ("call.summary", call, ""),
        ("model.spent", "", "front-desk-app"),
        ("call.summary", later, ""),
    ]
    assert [row.cursor for row in read] == sorted(row.cursor for row in read)


async def test_a_reader_following_the_feed_is_woken_by_what_no_log_holds_and_reads_it(
    store: Store, sessions: async_sessionmaker[AsyncSession], tenant: Tenant, ticking: Ticking
) -> None:
    """The usage's stream waits at the feed's end: a flow's model, on no log, reaches it as a log's entry does."""
    feeds = logs_on(store).feeds
    async with sessions() as session:
        end = (await metered.read_page(session, after=0, limit=500, org=tenant.org)).next or 0
    rows = metered.follow_metered(feeds, sessions, after=end, org=tenant.org)
    waiting = asyncio.ensure_future(anext(rows))
    await asyncio.sleep(0.2)
    assert not waiting.done(), "nothing of the org's was metered yet"
    await metered.meter(
        sessions, feeds, Scope(tenant.org, Env.sandbox), "model.spent", a_models_request("r1"), ticking()
    )
    row = await asyncio.wait_for(waiting, 5.0)
    assert (row.type, row.app, row.used.messages) == ("model.spent", "front-desk-app", 1)
    assert isinstance(rows, AsyncGenerator)
    await rows.aclose()
