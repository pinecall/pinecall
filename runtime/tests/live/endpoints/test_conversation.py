"""What an agent's process reads of a conversation it serves: the state it carries on, and a model's reading of it."""

import json
import secrets

import pytest

from tests.conftest import Gateway, Tenant, holding, needs_the_services, received, say_the_opening
from tests.live.endpoints.test_chat import sealed_log

A_SCHEMA = {"type": "object", "properties": {"interested": {"type": "boolean"}}}


@pytest.fixture
def agent() -> str:
    """A slug of this test alone: a slug is one org's, and tests of other orgs run beside it."""
    return f"agent-{secrets.token_hex(4)}"


@needs_the_services
async def test_a_call_of_its_own_carries_on_no_state_and_a_reading_nothing_can_run_is_the_answer(
    gateway: Gateway, tenant: Tenant, agent: str
) -> None:
    """The app's key reads both doors on a call it serves; a model nobody keyed is a refusal, never an error."""
    async with (
        holding(gateway, tenant, agent) as app,
        gateway.socket(f"/v1/chat?agent={agent}", tenant.server) as chat,
    ):
        call = str((await received(chat, "call.started"))["call"])
        await say_the_opening(app, agent, call)
        await chat.send(json.dumps({"text": "quiero ver el departamento de Quinquela"}))
        await received(chat, "turn.agent")
        carried = await gateway.http.get(f"/v1/calls/{call}/carried", headers=tenant.server)
        asked = {"schema": A_SCHEMA, "instructions": "Interest in one property.", "model": "nobody/none"}
        read = await gateway.http.post(f"/v1/calls/{call}/extract", json=asked, headers=tenant.server)
    assert carried.status_code == 200, carried.text
    assert carried.json() == {"state": {}}
    assert read.status_code == 200, read.text
    assert read.json()["data"] is None and read.json()["refused"], read.json()


@needs_the_services
async def test_a_reading_asks_an_object_schema_and_a_sealed_call_is_read_no_more(
    gateway: Gateway, tenant: Tenant, agent: str
) -> None:
    """A schema that is not an object's is refused as the request it is; once the log is sealed the door is closed."""
    async with (
        holding(gateway, tenant, agent) as app,
        gateway.socket(f"/v1/chat?agent={agent}", tenant.server) as chat,
    ):
        call = str((await received(chat, "call.started"))["call"])
        await say_the_opening(app, agent, call)
        flat = await gateway.http.post(
            f"/v1/calls/{call}/extract", json={"schema": {"type": "string"}}, headers=tenant.server
        )
        await chat.send(json.dumps({"text": "hola"}))
        await received(chat, "turn.agent")
    await sealed_log(gateway, tenant, call)
    late = await gateway.http.post(f"/v1/calls/{call}/extract", json={"schema": A_SCHEMA}, headers=tenant.server)
    assert flat.status_code in (400, 422), flat.text
    assert late.status_code == 409, late.text
