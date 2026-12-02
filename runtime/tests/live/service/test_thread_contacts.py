"""Who a written conversation is with, read off its `call.started`."""

from runtime.live.service.thread_contacts import contact_in
from runtime.wire.base import Entry


def test_a_conversation_names_its_contact_as_their_message_would() -> None:
    """Off `call.started`: ours and theirs by direction, Meta's id bare, no contact for a call that is no thread."""
    read = contact_in(_started("whatsapp", "inbound", frm="+34600000001", to="+5491100000000"))
    assert read is not None and (read.number, read.wa_id, read.caller) == (
        "+5491100000000",
        "34600000001",
        "+34600000001",
    )
    out = contact_in(_started("whatsapp", "outbound", frm="+5491100000000", to="+34600000001"))
    assert out is not None and (out.number, out.caller) == ("+5491100000000", "+34600000001")
    page = contact_in(_started("messenger", "inbound", frm="messenger:2933518", to="353487019177"))
    assert page is not None and (page.wa_id, page.caller) == ("2933518", "messenger:2933518")
    assert contact_in(_started("web", "inbound", frm="web_c523", to="front-desk")) is None


def _started(channel: str, direction: str, *, frm: str, to: str) -> Entry:
    data = {"channel": channel, "direction": direction, "from": frm, "to": to, "caller": None, "started_at": 1.0}
    return Entry(seq=1, ts=1.0, call="call_1", agent="front-desk", type="call.started", ephemeral=False, data=data)
