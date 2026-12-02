"""An app's events and its flows on the served gateway: owed until heard, journaled in order, woken by the clock."""

from datetime import timedelta
from typing import Any

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from runtime.flows.models import FlowMark
from runtime.flows.service import runs
from runtime.kit.time import now
from tests.conftest import Gateway, Tenant, needs_the_services

APP = "/v1/apps/brightside"


async def _post(gateway: Gateway, tenant: Tenant, path: str, body: dict[str, Any] | None = None) -> Any:
    answered = await gateway.http.post(f"{APP}{path}", json=body or {}, headers=tenant.person)
    assert answered.status_code < 300, answered.text
    return answered.json() if answered.content else None


async def _work(gateway: Gateway, tenant: Tenant) -> dict[str, Any]:
    owed: dict[str, Any] = await _post(gateway, tenant, "/work", {"wait_s": 0})
    return owed


async def _started(gateway: Gateway, tenant: Tenant, key: str = "evt-1") -> str:
    run = await _post(gateway, tenant, "/runs", {"flow": "remindVisit", "key": key, "input": {"visit": "v-812"}})
    return str(run["id"])


@needs_the_services
async def test_an_event_is_owed_until_the_app_says_it_heard_it(gateway: Gateway, tenant: Tenant) -> None:
    """Handed to one process at a time, and gone once heard: a process that is down loses nothing."""
    sent = await _post(gateway, tenant, "/events", {"name": "visit.cancelled", "data": {"id": "v-812"}})
    owed = (await _work(gateway, tenant))["events"]
    assert [(event["id"], event["name"], event["data"]) for event in owed] == [
        (sent["id"], "visit.cancelled", {"id": "v-812"})
    ]
    assert (await _work(gateway, tenant))["events"] == []
    await _post(gateway, tenant, f"/events/{sent['id']}/heard")
    refused = await gateway.http.post(f"{APP}/events/{sent['id']}/heard", headers=tenant.person)
    assert refused.status_code == 404, refused.text


@needs_the_services
async def test_a_key_starts_a_flow_once_and_the_run_is_handed_out_with_its_journal(
    gateway: Gateway, tenant: Tenant
) -> None:
    run = await _started(gateway, tenant)
    assert await _started(gateway, tenant) == run
    ready = (await _work(gateway, tenant))["runs"]
    assert [(one["id"], one["flow"], one["input"], one["steps"]) for one in ready] == [
        (run, "remindVisit", {"visit": "v-812"}, [])
    ]


@needs_the_services
async def test_a_run_sleeps_until_its_hour_and_goes_on_from_its_journal(
    gateway: Gateway, tenant: Tenant, sessions: async_sessionmaker[AsyncSession]
) -> None:
    """What a step came to is read back, never run again; the clock is the gateway's."""
    run = await _started(gateway, tenant)
    await _post(gateway, tenant, f"/runs/{run}/steps", {"seq": 1, "kind": "run", "result": {"sent": True}})
    past = (now() - timedelta(seconds=5)).isoformat()
    slept = await _post(gateway, tenant, f"/runs/{run}/steps", {"seq": 2, "kind": "sleep", "asked": {"until": past}})
    assert slept["status"] == "sleeping"
    assert (await _work(gateway, tenant))["runs"] == []
    async with sessions.begin() as session:
        assert await runs.wake_due(session) >= 1
    [woken] = (await _work(gateway, tenant))["runs"]
    assert [(step["kind"], step["over"], step["result"]) for step in woken["steps"]] == [
        ("run", True, {"sent": True}),
        ("sleep", True, None),
    ]
    ended = await _post(gateway, tenant, f"/runs/{run}/end", {"status": "done"})
    assert ended["status"] == "done"


@needs_the_services
async def test_a_run_waits_for_the_event_that_matches_and_for_no_other(gateway: Gateway, tenant: Tenant) -> None:
    run = await _started(gateway, tenant)
    asked = {"event": "refund.decided", "match": {"id": "r-1"}}
    waiting = await _post(gateway, tenant, f"/runs/{run}/steps", {"seq": 1, "kind": "wait", "asked": asked})
    assert (waiting["status"], waiting["waits_for"]) == ("waiting", "refund.decided")
    await _post(gateway, tenant, "/events", {"name": "refund.decided", "data": {"id": "r-2", "approved": True}})
    assert (await _work(gateway, tenant))["runs"] == []
    await _post(gateway, tenant, "/events", {"name": "refund.decided", "data": {"id": "r-1", "approved": True}})
    [woken] = (await _work(gateway, tenant))["runs"]
    assert woken["steps"][0]["result"] == {"id": "r-1", "approved": True}


@needs_the_services
async def test_a_wait_that_gives_up_comes_to_nothing(
    gateway: Gateway, tenant: Tenant, sessions: async_sessionmaker[AsyncSession]
) -> None:
    run = await _started(gateway, tenant)
    past = (now() - timedelta(seconds=5)).isoformat()
    await _post(
        gateway, tenant, f"/runs/{run}/steps", {"seq": 1, "kind": "wait", "asked": {"event": "x", "until": past}}
    )
    async with sessions.begin() as session:
        await runs.wake_due(session)
    [woken] = (await _work(gateway, tenant))["runs"]
    assert (woken["steps"][0]["over"], woken["steps"][0]["result"]) == (True, None)


@needs_the_services
async def test_the_journal_is_written_in_order_and_a_step_sent_again_is_the_one_written(
    gateway: Gateway, tenant: Tenant
) -> None:
    """A retry writes nothing twice, and a flow whose code changed under a run is told so."""
    run = await _started(gateway, tenant)
    skipped = await gateway.http.post(f"{APP}/runs/{run}/steps", json={"seq": 2, "kind": "run"}, headers=tenant.person)
    assert skipped.status_code == 409 and "written in order" in skipped.text
    await _post(gateway, tenant, f"/runs/{run}/steps", {"seq": 1, "kind": "run", "result": 1})
    await _post(gateway, tenant, f"/runs/{run}/steps", {"seq": 1, "kind": "run", "result": 2})
    read = (await gateway.http.get(f"{APP}/runs/{run}", headers=tenant.person)).json()
    assert [step["result"] for step in read["steps"]] == [1]
    other = await gateway.http.post(f"{APP}/runs/{run}/steps", json={"seq": 1, "kind": "sleep"}, headers=tenant.person)
    assert other.status_code == 409 and "code changed under a run" in other.text


@needs_the_services
async def test_a_call_nobody_can_place_is_the_steps_answer_and_the_run_goes_on(
    gateway: Gateway, tenant: Tenant
) -> None:
    run = await _started(gateway, tenant)
    asked = {"agent": "reminder", "to": "+14155550142"}
    called = await _post(gateway, tenant, f"/runs/{run}/steps", {"seq": 1, "kind": "call", "asked": asked})
    assert called["status"] == "ready"
    read = (await gateway.http.get(f"{APP}/runs/{run}", headers=tenant.person)).json()
    assert read["steps"][0]["result"]["refused"] == "no_app"


@needs_the_services
async def test_a_text_nobody_can_send_is_the_steps_answer_and_one_with_no_contact_is_refused(
    gateway: Gateway, tenant: Tenant
) -> None:
    run = await _started(gateway, tenant)
    asked = {"agent": "reminder", "to": "+14155550142", "text": "Your cleaning is tomorrow at 9:30."}
    texted = await _post(gateway, tenant, f"/runs/{run}/steps", {"seq": 1, "kind": "text", "asked": asked})
    assert texted["status"] == "ready", "a text is over as it is written"
    read = (await gateway.http.get(f"{APP}/runs/{run}", headers=tenant.person)).json()
    assert (read["steps"][0]["result"]["sent"], read["steps"][0]["result"]["refused"]) == (False, "no_app")
    # An email's words may be left to the agent since 2026-11, so a step with none is read; one with no contact is not.
    to_nobody = {"seq": 2, "kind": "text", "asked": {"agent": "reminder", "text": "Your cleaning is tomorrow."}}
    refused = await gateway.http.post(f"{APP}/runs/{run}/steps", json=to_nobody, headers=tenant.person)
    assert refused.status_code == 400 and "a text step asks {agent, to, text?" in refused.text


@needs_the_services
async def test_a_template_in_the_sandbox_is_answered_as_simulated_and_one_with_no_language_is_refused(
    gateway: Gateway, tenant: Tenant
) -> None:
    run = await _started(gateway, tenant)
    asked = {"agent": "reminder", "to": "+14155550142", "template": "visit_reminder", "language": "en_US"}
    sent = await _post(gateway, tenant, f"/runs/{run}/steps", {"seq": 1, "kind": "template", "asked": asked})
    assert sent["status"] == "ready", "a template is over as it is answered"
    read = (await gateway.http.get(f"{APP}/runs/{run}", headers=tenant.person)).json()
    kept = {"sent": True, "simulated": True, "message_id": None, "from": None, "call": None}
    assert read["steps"][0]["result"] == kept
    stopped = {"seq": 2, "kind": "template", "asked": {**asked, "to": "14155550142"}}
    refused = await _post(gateway, tenant, f"/runs/{run}/steps", stopped)
    assert refused["status"] == "ready"
    read = (await gateway.http.get(f"{APP}/runs/{run}", headers=tenant.person)).json()
    assert (read["steps"][1]["result"]["sent"], read["steps"][1]["result"]["refused"]) == (False, "ValidationError")
    assert read["steps"][1]["result"]["transient"] is False, (
        "a number that is no number is refused again if asked again"
    )
    bare = {"seq": 3, "kind": "template", "asked": {"agent": "reminder", "to": "+14155550142", "template": "x"}}
    unread = await gateway.http.post(f"{APP}/runs/{run}/steps", json=bare, headers=tenant.person)
    assert unread.status_code == 400 and "a template step asks {agent, to, template, language" in unread.text


@needs_the_services
async def test_an_extract_nothing_can_run_is_the_steps_answer_and_one_with_no_object_schema_is_refused(
    gateway: Gateway, tenant: Tenant
) -> None:
    """A model nobody keyed for the tenant refuses the step, which the flow reads; nothing was asked, nothing spent."""
    run = await _started(gateway, tenant)
    schema = {"type": "object", "properties": {"phone": {"type": "string"}}}
    asked = {"text": "Hay una consulta de Soledad.", "schema": schema, "model": "nobody/none"}
    read_it = await _post(gateway, tenant, f"/runs/{run}/steps", {"seq": 1, "kind": "extract", "asked": asked})
    assert read_it["status"] == "ready", "an extraction is over as it is answered"
    read = (await gateway.http.get(f"{APP}/runs/{run}", headers=tenant.person)).json()
    assert read["steps"][0]["result"]["data"] is None and read["steps"][0]["result"]["refused"]
    flat = {"seq": 2, "kind": "extract", "asked": {**asked, "schema": {"type": "string"}}}
    unread = await gateway.http.post(f"{APP}/runs/{run}/steps", json=flat, headers=tenant.person)
    assert unread.status_code == 400 and "an extract step asks {text, schema" in unread.text


async def _seen(gateway: Gateway, tenant: Tenant, run: str, asked: dict[str, Any]) -> dict[str, Any]:
    await _post(gateway, tenant, f"/runs/{run}/steps", {"seq": 1, "kind": "seen", "asked": asked})
    read = (await gateway.http.get(f"{APP}/runs/{run}", headers=tenant.person)).json()
    answer: dict[str, Any] = read["steps"][0]["result"]
    return answer


@needs_the_services
async def test_a_key_is_seen_by_the_next_run_and_free_again_once_its_run_failed(
    gateway: Gateway, tenant: Tenant
) -> None:
    """The first run to ask marks it; a run that could not do what it marked it for leaves it to the next."""
    key = {"key": "+5491131258777 DAP5899325"}
    first, second, third = [await _started(gateway, tenant, key=f"mail-{n}") for n in (1, 2, 3)]
    assert await _seen(gateway, tenant, first, key) == {"seen": False, "at": None}
    again = await _seen(gateway, tenant, second, key)
    assert again["seen"] is True and again["at"], "another run holds it, and since when is said"
    assert (await _seen(gateway, tenant, second, {"key": "+5491131258777 DAP0000001"}))["seen"] is True, (
        "a step sent again is the one written: the journal answers, and nothing is marked twice"
    )
    await _post(gateway, tenant, f"/runs/{first}/end", {"status": "failed", "error": "Meta never took it"})
    assert await _seen(gateway, tenant, third, key) == {"seen": False, "at": None}
    unread = await gateway.http.post(
        f"{APP}/runs/{third}/steps", json={"seq": 2, "kind": "seen", "asked": {}}, headers=tenant.person
    )
    assert unread.status_code == 400 and "a seen step asks {key, within_s?}" in unread.text


@needs_the_services
async def test_a_mark_older_than_the_time_asked_counts_no_more(
    gateway: Gateway, tenant: Tenant, sessions: async_sessionmaker[AsyncSession]
) -> None:
    # A key of this test alone, aged alone: the tests of one module run side by side on one database.
    key = "+5491131258777 DAP7249564"
    first, second, third = [await _started(gateway, tenant, key=f"mail-{n}") for n in (1, 2, 3)]
    assert (await _seen(gateway, tenant, first, {"key": key}))["seen"] is False
    async with sessions.begin() as session:
        await session.execute(
            update(FlowMark)
            .where(FlowMark.org == tenant.org, FlowMark.key == key)
            .values(marked_at=now() - timedelta(days=31))
        )
    assert (await _seen(gateway, tenant, second, {"key": key, "within_s": 3600 * 24 * 365}))["seen"] is True
    assert (await _seen(gateway, tenant, third, {"key": key, "within_s": 3600 * 24 * 30}))["seen"] is False


@needs_the_services
async def test_a_run_keeps_what_its_function_returned(gateway: Gateway, tenant: Tenant) -> None:
    """A sentence of what came of it, read on the run and on the list; one too long to keep is refused."""
    run = await _started(gateway, tenant)
    said = "ya escribió al WhatsApp de la inmobiliaria"
    ended = await _post(gateway, tenant, f"/runs/{run}/end", {"status": "done", "result": said})
    assert (ended["status"], ended["result"]) == ("done", said)
    listed = (await gateway.http.get(f"{APP}/runs", headers=tenant.person)).json()["runs"]
    assert [(one["id"], one["result"]) for one in listed] == [(run, said)]
    other = await _started(gateway, tenant, key="evt-2")
    long = await gateway.http.post(
        f"{APP}/runs/{other}/end", json={"status": "done", "result": "x" * 20000}, headers=tenant.person
    )
    assert long.status_code == 422 and "a run's result is 16384 bytes" in long.text


@needs_the_services
async def test_a_cancelled_run_stays_cancelled_and_is_listed_by_its_status(gateway: Gateway, tenant: Tenant) -> None:
    run = await _started(gateway, tenant)
    assert (await _post(gateway, tenant, f"/runs/{run}/cancel"))["status"] == "cancelled"
    assert (await _post(gateway, tenant, f"/runs/{run}/end", {"status": "done"}))["status"] == "cancelled"
    listed = (await gateway.http.get(f"{APP}/runs", params={"status": "cancelled"}, headers=tenant.person)).json()
    assert [one["id"] for one in listed["runs"]] == [run]


@needs_the_services
async def test_a_note_step_leaves_a_note_for_the_contact_that_the_notes_door_reads(
    gateway: Gateway, tenant: Tenant
) -> None:
    """What a flow read of a notice stands for whoever writes from the number, until it ends; a bad one is refused."""
    run = await _started(gateway, tenant)
    asked = {"to": "+54 9 11 5555-0199", "key": "aviso", "data": {"codigo": "DAP3705152"}, "for_s": 3600}
    await _post(gateway, tenant, f"/runs/{run}/steps", {"seq": 1, "kind": "note", "asked": asked})
    read = (await gateway.http.get(f"{APP}/runs/{run}", headers=tenant.person)).json()
    [step] = read["steps"]
    assert step["kind"] == "note" and step["over"] is True and step["result"]["noted"] is True
    listed = await gateway.http.get("/v1/contacts/+5491155550199/notes", headers=tenant.person)
    assert listed.status_code == 200, listed.text
    assert [(one["contact"], one["key"], one["data"]) for one in listed.json()["notes"]] == [
        ("+5491155550199", "aviso", {"codigo": "DAP3705152"})
    ]
    refused = await gateway.http.post(
        f"{APP}/runs/{run}/steps",
        json={"seq": 2, "kind": "note", "asked": {"to": "+5491155550199", "key": "aviso", "data": 1, "for_s": 0}},
        headers=tenant.person,
    )
    assert refused.status_code == 400 and "a note step asks {to, key, data, for_s}" in refused.text


@needs_the_services
async def test_an_apps_schedules_are_put_whole_read_back_and_refused_with_a_sentence(
    gateway: Gateway, tenant: Tenant
) -> None:
    """The set replaces the one before; a cron that does not read is a 400 naming it, and changes nothing."""
    asked = {"timezone": "Europe/Madrid", "schedules": [{"flow": "remind-visit", "cron": "*/15 * * * *"}]}
    put = await gateway.http.put(f"{APP}/schedules", json=asked, headers=tenant.person)
    assert put.status_code == 200, put.text
    [row] = put.json()["schedules"]
    assert (row["flow"], row["cron"], row["timezone"], row["last_tick"]) == (
        "remind-visit",
        "*/15 * * * *",
        "Europe/Madrid",
        None,
    )
    assert row["next_tick"]
    read = await gateway.http.get(f"{APP}/schedules", headers=tenant.person)
    assert read.json()["schedules"] == [row]
    wrong = {"schedules": [{"flow": "remind-visit", "cron": "*/15 * * *"}]}
    refused = await gateway.http.put(f"{APP}/schedules", json=wrong, headers=tenant.person)
    assert refused.status_code == 400 and "a cron has five fields" in refused.text
    emptied = await gateway.http.put(f"{APP}/schedules", json={"schedules": []}, headers=tenant.person)
    assert emptied.json() == {"schedules": []}
