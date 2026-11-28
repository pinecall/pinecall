"""One metered entry no log holds: what an org spent outside every call and every agent."""

from typing import Any

from sqlalchemy import BigInteger, Float, ForeignKey, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from runtime.enums import Env
from runtime.kit.db import Kept, Model, StringEnum


# Every fact of a call is an entry of its log and what is of an agent is an entry of the agent's own: a
# flow's model, asked outside a call, is of neither. Its row is an entry as a log's is, and its position is
# the next of `call_log`'s own sequence, taken under the feed's lock (`repository.metered`), so the usage
# feed reads both tables by one cursor. The month's totals count it as it is written (migration 000043).
class MeteredEntry(Model):
    """A line of the usage feed that belongs to no log: its place in the feed, whose it is, its type and data."""

    __tablename__ = "metered_entries"
    __kept__ = Kept(not_exported="the box's meter of what the org's apps spent outside a call, read at /v1/usage")

    position: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    org: Mapped[str] = mapped_column(ForeignKey("orgs.id", ondelete="CASCADE"), nullable=False)
    env: Mapped[Env] = mapped_column(StringEnum(Env), nullable=False)
    # The runtime's clock when it was spent, as a log's entry is stamped.
    ts: Mapped[float] = mapped_column(Float, nullable=False)
    type: Mapped[str] = mapped_column(Text, nullable=False)
    data: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
