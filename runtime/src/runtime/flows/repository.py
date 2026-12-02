"""An app's owed events, its runs, each run's journal and its schedules: the queries and the leases."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime

from sqlalchemy import Select, delete, exists, or_, select, tuple_, update
from sqlalchemy.dialects.postgresql import insert

from runtime.actor import Scope
from runtime.calls.models import CallFact
from runtime.enums import PARKED, RunStatus
from runtime.flows.models import AppEvent, FlowMark, FlowRun, FlowSchedule, FlowStep
from runtime.kit.repository import Repository
from runtime.kit.text import JsonObject


# The two travel together through every query and every use case: until 2026-11 each took both.
@dataclass(frozen=True, slots=True)
class App:
    """An app as its events and runs are kept: the scope its key acts in, and its name."""

    scope: Scope
    name: str


@dataclass(frozen=True, slots=True)
class CalledRun:
    """A run that waits for its call no longer: whether the call ended, and how."""

    run: FlowRun
    ended: bool
    end_reason: str | None


class EventRepository(Repository[AppEvent]):
    """The events an app is owed, oldest first."""

    model = AppEvent

    async def lease_owed(self, app: App, now: datetime, until: datetime, most: int) -> Sequence[AppEvent]:
        """Take the app's unheard events nobody holds, and hold them until `until`."""
        scope = app.scope
        statement = (
            self.statement()
            .where(AppEvent.org == scope.org, AppEvent.env == scope.env, AppEvent.app == app.name)
            .where(AppEvent.heard_at.is_(None))
            .where((AppEvent.leased_until.is_(None)) | (AppEvent.leased_until < now))
            .order_by(AppEvent.id)
            .limit(most)
            .with_for_update(skip_locked=True)
        )
        owed = await self.all(statement)
        for event in owed:
            event.leased_until = until
        return owed

    async def list_named(self, app: App, name: str, most: int) -> Sequence[AppEvent]:
        """The app's events of one name, heard or not, newest first."""
        statement = (
            select(AppEvent)
            .where(
                AppEvent.org == app.scope.org,
                AppEvent.env == app.scope.env,
                AppEvent.app == app.name,
                AppEvent.name == name,
            )
            .order_by(AppEvent.id.desc())
            .limit(most)
        )
        return (await self.session.execute(statement)).scalars().all()

    async def mark_heard(self, app: App, event_id: int, now: datetime) -> bool:
        """The app heard it; whether it was the app's and still owed."""
        scope = app.scope
        statement = (
            update(AppEvent)
            .where(AppEvent.id == event_id, AppEvent.org == scope.org, AppEvent.env == scope.env)
            .where(AppEvent.app == app.name, AppEvent.heard_at.is_(None))
            .values(heard_at=now)
        )
        return await self.change(statement) > 0


class RunRepository(Repository[FlowRun]):
    """The runs of an app's flows."""

    model = FlowRun

    def _of(self, app: App) -> Select[FlowRun]:
        scope = app.scope
        return self.statement().where(FlowRun.org == scope.org, FlowRun.env == scope.env, FlowRun.app == app.name)

    async def find(self, app: App, run: str, *, locked: bool = False) -> FlowRun | None:
        """The app's run by its id, or None; `locked` holds its row until the transaction ends."""
        statement = self._of(app).where(FlowRun.id == run)
        return await self.one_or_none(statement.with_for_update() if locked else statement)

    # One statement decides who started the run: until 2026-11 the key was read and then the run added, and
    # of two starts of one key at once the loser met the unique index as a database error, not "the same run".
    async def create_once(self, app: App, run: str, flow: str, key: str, given: JsonObject, at: datetime) -> FlowRun:
        """Start the run under this id unless the key already started one; the run the key names, either way."""
        scope = app.scope
        made = insert(FlowRun).values(
            id=run,
            org=scope.org,
            env=scope.env,
            app=app.name,
            flow=flow,
            key=key,
            input=given,
            status=RunStatus.ready,
            started_at=at,
            moved_at=at,
        )
        await self.session.execute(made.on_conflict_do_nothing(index_elements=["org", "env", "app", "flow", "key"]))
        started = self._of(app).where(FlowRun.flow == flow, FlowRun.key == key)
        return await self.one(started.execution_options(populate_existing=True))

    async def lease_ready(self, app: App, now: datetime, until: datetime, most: int) -> Sequence[FlowRun]:
        """Take the app's ready runs nobody holds, and hold them until `until`."""
        statement = (
            self._of(app)
            .where(FlowRun.status == RunStatus.ready)
            .where((FlowRun.leased_until.is_(None)) | (FlowRun.leased_until < now))
            .order_by(FlowRun.moved_at)
            .limit(most)
            .with_for_update(skip_locked=True)
        )
        ready = await self.all(statement)
        for run in ready:
            run.leased_until = until
        return ready

    async def list_newest(self, app: App, flow: str | None, status: RunStatus | None, most: int) -> Sequence[FlowRun]:
        """The app's runs, newest first, of one flow or in one status when named."""
        statement = self._of(app)
        if flow is not None:
            statement = statement.where(FlowRun.flow == flow)
        if status is not None:
            statement = statement.where(FlowRun.status == status)
        return await self.all(statement.order_by(FlowRun.started_at.desc()).limit(most))

    async def list_waiting_on(self, app: App, name: str) -> Sequence[FlowRun]:
        """The app's runs waiting for an event of this name, their rows held."""
        statement = self._of(app).where(FlowRun.status == RunStatus.waiting, FlowRun.waits_for == name)
        return await self.all(statement.with_for_update(skip_locked=True))

    async def list_due(self, now: datetime, most: int) -> Sequence[FlowRun]:
        """Runs of any org whose sleep is over or whose wait gave up, their rows held."""
        statement = (
            self.statement()
            .where(FlowRun.status.in_((RunStatus.sleeping, RunStatus.waiting)), FlowRun.wake_at <= now)
            .order_by(FlowRun.wake_at)
            .limit(most)
            .with_for_update(skip_locked=True)
        )
        return await self.all(statement)

    # One statement, in order, of the runs there is something to do for. Until 2026-11 a pass took fifty
    # runs that were calling, in no order, and then asked for their calls' facts: fifty whose call never
    # showed an end filled every pass, and no other run that was calling, of any org, woke again. A run
    # reads the call's facts as its own table (flows stands above calls); only the run's row is held.
    async def list_called_and_over(self, now: datetime, most: int) -> list[CalledRun]:
        """Runs of any org whose call ended, or was waited for until its hour; the longest waiting first, rows held."""
        statement = (
            select(FlowRun, CallFact.ended_at, CallFact.end_reason)
            .outerjoin(CallFact, CallFact.call == FlowRun.call)
            .where(FlowRun.status == RunStatus.calling)
            .where(CallFact.ended_at.is_not(None) | (FlowRun.wake_at <= now))
            .order_by(FlowRun.moved_at)
            .limit(most)
            .with_for_update(skip_locked=True, of=FlowRun)
        )
        rows = (await self.session.execute(statement)).all()
        return [CalledRun(row[0], row[1] is not None, row[2]) for row in rows]

    # A schedule's runs are told apart by their input, which names the cron: one flow may run on two.
    async def find_waiting_tick(self, app: App, flow: str, cron: str, now: datetime) -> FlowRun | None:
        """A run a cron of the flow started that is ready and that no process holds now, or None."""
        statement = (
            self._of(app)
            .where(FlowRun.flow == flow, FlowRun.key.startswith("cron:"), FlowRun.input["cron"].astext == cron)
            .where(FlowRun.status == RunStatus.ready)
            .where((FlowRun.leased_until.is_(None)) | (FlowRun.leased_until < now))
            .order_by(FlowRun.started_at)
            .limit(1)
        )
        return await self.one_or_none(statement)

    async def count_parked(self, org: str) -> int:
        """How many of the org's runs wait for something."""
        return await self.count(self.statement().where(FlowRun.org == org, FlowRun.status.in_(PARKED)))


class StepRepository(Repository[FlowStep]):
    """A run's journal."""

    model = FlowStep

    async def list_of_run(self, run: str) -> Sequence[FlowStep]:
        """The run's steps in order."""
        return await self.all(self.statement().where(FlowStep.run == run).order_by(FlowStep.seq))

    async def list_of_runs(self, runs: Sequence[str]) -> Sequence[FlowStep]:
        """Every step of these runs, each run's in order."""
        if not runs:
            return []
        return await self.all(self.statement().where(FlowStep.run.in_(runs)).order_by(FlowStep.run, FlowStep.seq))

    async def count_of_run(self, run: str) -> int:
        """How many steps the run's journal holds."""
        return await self.count(self.statement().where(FlowStep.run == run))

    async def find_at(self, run: str, seq: int) -> FlowStep | None:
        """The run's step at this place, or None."""
        return await self.one_or_none(self.statement().where(FlowStep.run == run, FlowStep.seq == seq))

    async def find_open(self, run: str) -> FlowStep | None:
        """The run's step that is not over, or None."""
        statement = self.statement().where(FlowStep.run == run, FlowStep.result.is_(None)).order_by(FlowStep.seq)
        return await self.one_or_none(statement.limit(1))


class MarkRepository(Repository[FlowMark]):
    """The keys an app's runs marked."""

    model = FlowMark

    # One statement, so two runs that ask of the same key at once cannot both be told nobody passed: the
    # row is written or taken over only where no run that still stands holds it within the time asked.
    async def take(self, app: App, key: str, run: str, since: datetime | None, at: datetime) -> datetime | None:
        """Mark the key for the run; when another run that did not fail holds it since `since`, since when."""
        gone = ~exists().where(
            FlowRun.id == FlowMark.run, FlowRun.status.notin_((RunStatus.failed, RunStatus.cancelled))
        )
        free = [FlowMark.run == run, gone, *([] if since is None else [FlowMark.marked_at < since])]
        marked = (
            insert(FlowMark)
            .values(org=app.scope.org, env=app.scope.env, app=app.name, key=key, run=run, marked_at=at)
            .on_conflict_do_update(
                index_elements=[FlowMark.org, FlowMark.env, FlowMark.app, FlowMark.key],
                set_={"run": run, "marked_at": at},
                where=or_(*free),
            )
            .returning(FlowMark.run)
        )
        if (await self.session.execute(marked)).scalar_one_or_none() is not None:
            return None
        held = select(FlowMark.marked_at).where(
            FlowMark.org == app.scope.org, FlowMark.env == app.scope.env, FlowMark.app == app.name, FlowMark.key == key
        )
        return (await self.session.execute(held)).scalar_one()


class ScheduleRepository(Repository[FlowSchedule]):
    """The crons an app's flows run on."""

    model = FlowSchedule

    def _of(self, app: App) -> Select[FlowSchedule]:
        scope = app.scope
        return self.statement().where(
            FlowSchedule.org == scope.org, FlowSchedule.env == scope.env, FlowSchedule.app == app.name
        )

    async def list_of(self, app: App) -> Sequence[FlowSchedule]:
        """The app's schedules, by flow and cron."""
        return await self.all(self._of(app).order_by(FlowSchedule.flow, FlowSchedule.cron))

    # The set replaces the one before: a row it names again keeps when it was set and its last tick, and
    # takes the zone given; a row it does not name goes.
    async def put_set(self, app: App, timezone: str | None, pairs: Sequence[tuple[str, str]], at: datetime) -> None:
        """Make the app's schedules these (flow, cron) pairs, read in this zone."""
        scope = app.scope
        gone = delete(FlowSchedule).where(
            FlowSchedule.org == scope.org, FlowSchedule.env == scope.env, FlowSchedule.app == app.name
        )
        if pairs:
            gone = gone.where(tuple_(FlowSchedule.flow, FlowSchedule.cron).not_in(list(pairs)))
        await self.session.execute(gone)
        if not pairs:
            return
        rows = [
            {"org": scope.org, "env": scope.env, "app": app.name, "flow": flow, "cron": cron, "timezone": timezone}
            | {"set_at": at}
            for flow, cron in pairs
        ]
        made = insert(FlowSchedule).values(rows)
        await self.session.execute(
            made.on_conflict_do_update(
                index_elements=[
                    FlowSchedule.org,
                    FlowSchedule.env,
                    FlowSchedule.app,
                    FlowSchedule.flow,
                    FlowSchedule.cron,
                ],
                set_={"timezone": made.excluded.timezone},
            )
        )

    async def delete_of_app(self, app: App) -> int:
        """Delete every schedule of the app; how many went."""
        scope = app.scope
        statement = delete(FlowSchedule).where(
            FlowSchedule.org == scope.org, FlowSchedule.env == scope.env, FlowSchedule.app == app.name
        )
        return await self.change(statement)

    # Every row of every org, each held by the one gateway that ticks it: another passing at once skips it.
    async def lease_all(self) -> Sequence[FlowSchedule]:
        """Every schedule nobody else is ticking, their rows held until the transaction ends."""
        statement = self.statement().order_by(FlowSchedule.org, FlowSchedule.app).with_for_update(skip_locked=True)
        return await self.all(statement)
