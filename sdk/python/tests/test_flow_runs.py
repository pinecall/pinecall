"""A run taken a stretch further: what it returned is kept, a held key is seen, a send retried."""

from pinecall import Agent, Step, flow
from pinecall._app_work import AppDoor
from pinecall._flow_runs import advance, started
from pinecall.wire._names import JsonObject
from tests.fakes.kept import KeptApp


class Reminder(Agent):
    """You remind patients of their visit."""


def _slug_of(agent: type) -> str | None:
    return "brightside-reminder" if agent is Reminder else None


async def test_a_run_keeps_what_its_function_returned(door: AppDoor, kept: KeptApp) -> None:
    @flow("notice")
    async def notice(_lead: JsonObject, _step: Step) -> str:
        return "written to already"

    @flow("quiet")
    async def quiet(_lead: JsonObject, _step: Step) -> None:
        return None

    said = await started(door, notice, "mail-1", {})
    silent = await started(door, quiet, "mail-2", {})

    assert (await advance(door, notice, said, _slug_of)).status == "done"
    assert (await advance(door, quiet, silent, _slug_of)).status == "done"
    assert kept.runs[said.id]["result"] == "written to already"
    assert "result" not in kept.runs[silent.id]


async def test_a_key_is_seen_once_another_run_that_stands_marked_it(
    door: AppDoor, kept: KeptApp
) -> None:
    answers: list[bool] = []

    @flow("notice")
    async def notice(lead: JsonObject, step: Step) -> None:
        answers.append(await step.seen(f"{lead['phone']} DAP5899325", within="30d"))

    lead: JsonObject = {"phone": "+5491131258777"}
    first, second, third = [await started(door, notice, f"mail-{n}", lead) for n in (1, 2, 3)]

    await advance(door, notice, first, _slug_of)
    await advance(door, notice, second, _slug_of)
    kept.runs[first.id]["status"] = "failed"
    await advance(door, notice, third, _slug_of)

    assert answers == [False, True, False]
    asked = kept.runs[second.id]["steps"][0]["asked"]  # type: ignore[index]
    assert asked == {"key": "+5491131258777 DAP5899325", "within_s": 2592000}


async def test_a_note_is_left_for_a_contact_as_it_is_written(door: AppDoor, kept: KeptApp) -> None:
    @flow("notice")
    async def notice(lead: JsonObject, step: Step) -> None:
        notice: JsonObject = {"codigo": "DAP3705152", "escribio_primero": True}
        await step.note(str(lead["phone"]), "aviso", notice, for_="30d")

    run = await started(door, notice, "mail-1", {"phone": "+5491155550199"})
    assert (await advance(door, notice, run, _slug_of)).status == "done"
    [step] = kept.runs[run.id]["steps"]  # type: ignore[misc]
    assert step["kind"] == "note"
    assert step["asked"] == {
        "to": "+5491155550199",
        "key": "aviso",
        "data": {"codigo": "DAP3705152", "escribio_primero": True},
        "for_s": 2592000,
    }


async def test_a_template_is_tried_again_while_what_refused_it_may_pass(
    door: AppDoor, kept: KeptApp
) -> None:
    @flow("remind-visit")
    async def remind(visit: JsonObject, step: Step) -> bool:
        sent = await step.template(
            str(visit["phone"]), Reminder, "visit_reminder", language="en_US", retry=(3, "10m")
        )
        return sent.sent

    kept.templated = {"sent": False, "refused": "Conflict", "message": "nobody", "transient": True}
    run = await started(door, remind, "visit-7", {"phone": "+14155550142"})

    assert (await advance(door, remind, run, _slug_of)).status == "parked"
    kinds = [step["kind"] for step in kept.runs[run.id]["steps"]]  # type: ignore[union-attr]
    assert kinds == ["template", "sleep"]

    kept.templated = {
        "sent": False,
        "refused": "UpstreamError",
        "message": "no",
        "transient": False,
    }
    kept.wake(run.id, None)
    woken = await started(door, remind, "visit-7", {"phone": "+14155550142"})
    assert (await advance(door, remind, woken, _slug_of)).status == "done"
    kinds = [step["kind"] for step in kept.runs[run.id]["steps"]]  # type: ignore[union-attr]
    assert (kinds, kept.runs[run.id]["result"]) == (["template", "sleep", "template"], False)
