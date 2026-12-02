"""The flows tables: app_events an app is owed, flow_runs, flow_steps (each run's journal), marks and schedules."""

from datetime import datetime
from typing import Any

from sqlalchemy import TIMESTAMP, BigInteger, ForeignKey, Index, Integer, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from runtime.enums import Env, RunStatus, StepKind
from runtime.kit.db import Kept, Model, StringEnum, utc_now

# What an app's own process was owed and did: the box's record of work, which the app's code and the calls
# an export carries say again.
WORK = "the box's record of what an app's process was owed and did, not what the org wrote: an export leaves it"


class AppEvent(Model):
    """One event sent to an app, kept until the app's process says it heard it."""

    __tablename__ = "app_events"
    __table_args__ = (Index("app_events_owed", "org", "env", "app", "id", postgresql_where="heard_at IS NULL"),)
    __kept__ = Kept(not_exported=WORK)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    org: Mapped[str] = mapped_column(ForeignKey("orgs.id", ondelete="CASCADE"), nullable=False)
    env: Mapped[Env] = mapped_column(StringEnum(Env), nullable=False)
    app: Mapped[str] = mapped_column(Text, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    data: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    sent_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, default=utc_now)
    # Handed to a process until then, and to the next one that asks after it.
    leased_until: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True))
    heard_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True))


# A run names the call it placed while it waits for it to end, by its id alone: what the call was is in
# its log, and what the run asked of it is in the journal's step.
class FlowRun(Model):
    """One run of a flow: what it was started with, where it stands, and what it waits for."""

    __tablename__ = "flow_runs"
    __table_args__ = (
        Index("flow_runs_by_app", "org", "env", "app", "started_at"),
        Index("flow_runs_started_once", "org", "env", "app", "flow", "key", unique=True),
        Index(
            "flow_runs_waiting", "status", "wake_at", postgresql_where="status IN ('sleeping', 'waiting', 'calling')"
        ),
    )
    __kept__ = Kept(call="call", not_exported=WORK)

    id: Mapped[str] = mapped_column(Text, primary_key=True)
    org: Mapped[str] = mapped_column(ForeignKey("orgs.id", ondelete="CASCADE"), nullable=False)
    env: Mapped[Env] = mapped_column(StringEnum(Env), nullable=False)
    app: Mapped[str] = mapped_column(Text, nullable=False)
    flow: Mapped[str] = mapped_column(Text, nullable=False)
    # What started it, said once: the same key starts no second run.
    key: Mapped[str] = mapped_column(Text, nullable=False)
    input: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    status: Mapped[RunStatus] = mapped_column(StringEnum(RunStatus), nullable=False, default=RunStatus.ready)
    # When a sleep ends, a wait gives up, or a call is waited for no longer; the event a wait is for and
    # what of its data must match; the call placed. All four are empty unless the run is parked.
    wake_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True))
    waits_for: Mapped[str | None] = mapped_column(Text)
    waits_match: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    call: Mapped[str | None] = mapped_column(Text)
    error: Mapped[str | None] = mapped_column(Text)
    # What the flow's function returned: a sentence or a few facts of what came of the run, for whoever reads the list.
    result: Mapped[Any | None] = mapped_column(JSONB)
    leased_until: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True))
    started_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, default=utc_now)
    moved_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, default=utc_now)


# A flow asks "did a run pass here for this already?" (the same person about the same property, an order
# confirmed once): the key is the app's own words, and the mark names the run that holds it. A mark counts
# while its run did not fail and was not cancelled, so what a run marked and then could not do is free again.
class FlowMark(Model):
    """One key a run of an app marked: who holds it, and since when."""

    __tablename__ = "flow_marks"
    __kept__ = Kept(not_exported=WORK)

    org: Mapped[str] = mapped_column(ForeignKey("orgs.id", ondelete="CASCADE"), primary_key=True)
    env: Mapped[Env] = mapped_column(StringEnum(Env), primary_key=True)
    app: Mapped[str] = mapped_column(Text, primary_key=True)
    key: Mapped[str] = mapped_column(Text, primary_key=True)
    run: Mapped[str] = mapped_column(ForeignKey("flow_runs.id", ondelete="CASCADE"), nullable=False)
    marked_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, default=utc_now)


class FlowStep(Model):
    """One step of a run's journal: what was asked, and once it is over, what it came to."""

    __tablename__ = "flow_steps"
    __kept__ = Kept(not_exported=WORK)

    run: Mapped[str] = mapped_column(ForeignKey("flow_runs.id", ondelete="CASCADE"), primary_key=True)
    seq: Mapped[int] = mapped_column(Integer, primary_key=True)
    org: Mapped[str] = mapped_column(ForeignKey("orgs.id", ondelete="CASCADE"), nullable=False)
    kind: Mapped[StepKind] = mapped_column(StringEnum(StepKind), nullable=False)
    asked: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False, default=dict)
    # NULL while the step is not over; {"value": …} once it is: a step that came to nothing is not one still open.
    result: Mapped[dict[str, Any] | None] = mapped_column(JSONB)
    at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, default=utc_now)


# An app's process says its whole set of schedules when its flow loop starts; the box ticks them, so a
# schedule fires with the app's process down and a release that drops one drops it. A tick before `set_at`
# never fires: a schedule set at 14:05 for every hour first starts a run at 15:00.
class FlowSchedule(Model):
    """One cron of an app's flow: the zone it is read in, when the app set it, and the last tick that fired."""

    __tablename__ = "flow_schedules"
    __kept__ = Kept(not_exported=WORK)

    org: Mapped[str] = mapped_column(ForeignKey("orgs.id", ondelete="CASCADE"), primary_key=True)
    env: Mapped[Env] = mapped_column(StringEnum(Env), primary_key=True)
    app: Mapped[str] = mapped_column(Text, primary_key=True)
    flow: Mapped[str] = mapped_column(Text, primary_key=True)
    cron: Mapped[str] = mapped_column(Text, primary_key=True)
    # An IANA zone; NULL is UTC.
    timezone: Mapped[str | None] = mapped_column(Text)
    set_at: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True), nullable=False, default=utc_now)
    # The last tick dealt with: its run started, or skipped while the one before still waited.
    last_tick: Mapped[datetime | None] = mapped_column(TIMESTAMP(timezone=True))
