"""What the bridge hands a call of its conversation: the state it carries on, a model's reading."""

import logging

from pinecall import _state
from pinecall._calls import Call
from pinecall.agent import Agent
from pinecall.call import Extracting
from pinecall.client import Client
from pinecall.wire._names import JsonObject

logger = logging.getLogger("pinecall")


async def carried_of(client: Client, call: Call) -> JsonObject | None:
    """The agent's state as the contact's last conversation with it ended, for a written call.

    None for a spoken call, which carries nothing on, and None, said, when the gateway cannot say.
    """
    if call.medium != "text":
        return None
    try:
        state = await client.carried_state(call.id)
    except Exception as failed:  # noqa: BLE001 - the call opens either way, on its own state
        logger.warning(
            "%s: opens without the state of the conversation it carries on: %s", call.id, failed
        )
        return None
    return state or None


# A class that changed since the last conversation may not take the state it left (a stage it no
# longer has): the call opens on its own state, and the process says so.
def open_on(agent: Agent, carried: JsonObject, call: str) -> None:
    """Open the agent on the state its last conversation left, or on its own when it cannot."""
    own = dict(_state.store_of(agent).values)
    try:
        agent.start_in(carried)
    except Exception as failed:  # noqa: BLE001 - the call opens either way, on its own state
        agent.restore(own)
        logger.warning(
            "%s: opens without the state of the conversation it carries on: %s", call, failed
        )


def extracting(client: Client, call: Call) -> Extracting:
    """The gateway's reading of the call's conversation, for this call."""
    return lambda asked: client.extract_conversation(call.id, asked)
