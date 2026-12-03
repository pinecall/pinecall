"""What an agent's process reads of a conversation it serves: the state it carries on, and a model's reading."""

from sqlalchemy.ext.asyncio import AsyncSession

from runtime.calls import service as calls
from runtime.exceptions import PinecallError
from runtime.live.parts import LiveParts
from runtime.live.served import Served
from runtime.live.service.extracting import Extracting, extract
from runtime.wire.flows import ConversationExtract, Extracted
from runtime.wire.worker import CarriedState

# What an end hook's model spent is metered as a flow's is: the agent as its app, this as its flow, the call its run.
END_HOOK = "onEnd"


# Asked by the SDK as the call opens, before its start hook: the hook then reads the state it carries on.
async def read_carried(session: AsyncSession, live: LiveParts, served: Served) -> CarriedState:
    """The agent's state as the call this one carries on ended; empty for a call of its own."""
    return CarriedState(state=await calls.read_carried_state(session, live.vault, served.call))


# The whole conversation, the calls it carried on included, so a contact who went quiet and wrote again is
# read as the one conversation the agent had. A refusal is the answer, as a flow's extract step's is.
async def extract_of_call(
    session: AsyncSession, live: LiveParts, served: Served, asked: ConversationExtract
) -> Extracted:
    """The object a model read from the call's conversation, or the refusal that kept it from reading one."""
    text = await calls.read_conversation(session, live.vault, served.call)
    reading = Extracting(served.agent, END_HOOK, served.call, text, asked.shape, asked.instructions, asked.model)
    try:
        return Extracted(data=await extract(session, live, served.scope, reading))
    except PinecallError as refused:
        return Extracted(data=None, refused=type(refused).__name__, message=refused.message)
