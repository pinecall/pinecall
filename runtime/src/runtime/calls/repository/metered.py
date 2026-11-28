"""The metered entries no log holds: one written in the feed's own order, and a page of them after a cursor."""

from sqlalchemy import bindparam, select, text
from sqlalchemy.dialects.postgresql import JSONB

from runtime.calls.models import MeteredEntry
from runtime.calls.repository.entries import A_PAGE, Positioned
from runtime.calls.repository.writes import FEED_ORDER, FEED_ORDER_KEY
from runtime.enums import Env
from runtime.kit.repository import Repository
from runtime.kit.text import JsonObject
from runtime.wire.base import Entry

# Its position is the next of the logs' own, so the feed reads the two tables by one cursor.
WRITTEN = text("""
insert into metered_entries (position, org, env, ts, type, data)
values (nextval(pg_get_serial_sequence('call_log', 'position')), :org, :env, :ts, :type, :data)
""").bindparams(bindparam("data", type_=JSONB))


class MeteredRepository(Repository[MeteredEntry]):
    """What the usage feed reads beside the logs: the entries of no call and no agent."""

    model = MeteredEntry

    # The feed's lock is taken before the position, as the writer's fed lane takes it, and held to the
    # commit: of a log's entry and this one, the one that commits first has the lower position, and a
    # reader whose cursor passed one has seen every one before it. Whoever calls commits at once.
    async def write(self, org: str, env: Env, ts: float, kind: str, data: JsonObject) -> None:
        """Write the entry at the feed's next position, the feed's lock held to the commit."""
        await self.session.execute(FEED_ORDER, {"key": FEED_ORDER_KEY})
        await self.session.execute(WRITTEN, {"org": org, "env": env.value, "ts": ts, "type": kind, "data": dict(data)})

    # An entry as a feed's news is one: of no call, of no agent, with no seq in a log.
    async def list_after(self, after: int = 0, limit: int = A_PAGE) -> list[Positioned]:
        """One page of the entries above the cursor, by position, with their owners."""
        statement = select(MeteredEntry).where(MeteredEntry.position > after).order_by(MeteredEntry.position)
        return [
            Positioned(
                row.position,
                row.org,
                Entry.model_construct(
                    seq=0, ts=row.ts, call=None, agent="", type=row.type, ephemeral=False, data=row.data
                ),
            )
            for row in await self.all(statement.limit(limit))
        ]
