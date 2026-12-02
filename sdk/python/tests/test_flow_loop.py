"""The app's loop: an event to its handlers and the flows it starts, a run a stretch further."""

import asyncio
import contextlib

import pytest

from pinecall import Heard, Step, _flow_loop, flow, voice_app
from pinecall._app_work import AppDoor
from pinecall._flow_loop import Working, entry_heard, pass_heard, work, worked_once
from pinecall.wire._names import JsonObject
from pinecall.wire.frames import Entry
from tests.fakes.kept import KeptApp


def entry(type_: str, data: JsonObject, *, ephemeral: bool = False) -> Entry:
    return Entry(
        seq=4, ts=1.0, call="CA_1", agent="front-desk", type=type_, ephemeral=ephemeral, data=data
    )


def working_on(door: AppDoor, reported: list[str]) -> tuple[Working, list[JsonObject]]:
    heard: list[JsonObject] = []

    @flow("remind-visit")
    async def remind(visit: JsonObject, step: Step) -> None:
        await step.sleep("1h")
        heard.append(visit)

    def booked(_: Heard, data: JsonObject) -> None:
        heard.append(data)

    app = voice_app("brightside").on("visit.booked", booked).on("visit.booked", remind)
    return Working(app, door, lambda _: None, reported.append), heard


async def test_an_event_reaches_its_handler_starts_its_flow_once_and_is_heard(
    door: AppDoor, kept: KeptApp
) -> None:
    reported: list[str] = []
    working, heard = working_on(door, reported)
    sent = kept.send("visit.booked", {"id": 7})
    await worked_once(working, 0.1)
    assert heard == [{"id": 7}]
    assert [run["flow"] for run in kept.runs.values()] == ["remind-visit"]
    assert (kept.heard, reported) == ([sent], [])
    # The run started is ready: the next pass advances it to its sleep.
    await worked_once(working, 0.1)
    assert next(iter(kept.runs.values()))["status"] == "sleeping"


async def test_a_logged_line_starts_its_flow_by_its_own_name_and_a_passing_entry_none(
    door: AppDoor, kept: KeptApp
) -> None:
    working, _ = working_on(door, [])
    await entry_heard(working, entry("custom", {"name": "visit.booked", "data": {"id": 7}}))
    await entry_heard(
        working, entry("custom", {"name": "visit.booked", "data": {"id": 8}}, ephemeral=True)
    )
    assert [run["input"] for run in kept.runs.values()] == [{"id": 7}]


async def test_a_pass_heard_on_a_call_has_it_take_the_teammates_voice(
    door: AppDoor, kept: KeptApp
) -> None:
    reported: list[str] = []
    working, _ = working_on(door, reported)
    await pass_heard(
        working,
        entry("custom", {"name": "handoff", "data": {"from": "front-desk", "to": "billing"}}),
    )
    assert kept.asked == ['POST /v1/calls/CA_1/stages {"agent":"billing"}']
    kept.staged = 500
    await pass_heard(working, entry("custom", {"name": "handoff", "data": {"to": "billing"}}))
    assert reported == ["CA_1 keeps the voice it had after its pass to billing: 500"]


async def worked_until(working: Working, kept: KeptApp, asks: int) -> None:
    """Run the loop until the gateway was asked `asks` things, then stop it."""
    loop = asyncio.create_task(work(working))
    for _ in range(500):
        if len(kept.asked) >= asks:
            break
        await asyncio.sleep(0.01)
    loop.cancel()
    # Awaited, so the request it was waiting on closes its connection before the test ends.
    with contextlib.suppress(asyncio.CancelledError):
        await loop


async def test_the_schedules_are_declared_whole_in_the_apps_zone_before_any_work(
    door: AppDoor, kept: KeptApp
) -> None:
    @flow("follow-up")
    async def follow_up(tick: JsonObject, step: Step) -> None:
        await step.sleep("1h")

    app = voice_app("brightside", timezone="America/Argentina/Buenos_Aires")
    app.cron("*/15 * * * *", follow_up)
    reported: list[str] = []
    await worked_until(Working(app, door, lambda _: None, reported.append), kept, 2)
    assert kept.asked[:2] == ["PUT /schedules", "POST /work"]
    assert kept.schedules == {
        "timezone": "America/Argentina/Buenos_Aires",
        "schedules": [{"flow": "follow-up", "cron": "*/15 * * * *"}],
    }
    assert reported == []


async def test_an_app_of_no_cron_declares_none_and_a_refusal_is_said_as_the_work_goes_on(
    door: AppDoor, kept: KeptApp
) -> None:
    reported: list[str] = []
    working, _ = working_on(door, reported)
    kept.refuses_schedules = "the gateway keeps no schedules"
    await worked_until(working, kept, 2)
    assert kept.asked[:2] == ["PUT /schedules", "POST /work"]
    assert reported == [
        (
            "the schedules were not declared: brightside/schedules:"
            " the gateway answered 400: the gateway keeps no schedules"
        )
    ]


async def test_the_schedules_are_declared_again_once_the_gateway_is_back(
    door: AppDoor, kept: KeptApp, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(_flow_loop, "RESTS_S", 0.01)
    reported: list[str] = []
    working, _ = working_on(door, reported)
    kept.away = 1
    await worked_until(working, kept, 4)
    assert kept.asked[:4] == ["PUT /schedules", "POST /work", "PUT /schedules", "POST /work"]
    assert kept.schedules == {"timezone": None, "schedules": []}
    assert reported == [
        "flows: brightside/work: the gateway answered 503: the gateway is restarting"
    ]
