"""An address's received mail, read off the app's events or its agent's conversations."""

from runtime.flows.service.mail import _of_conversation, _of_event  # pyright: ignore[reportPrivateUsage]
from runtime.wire.base import Entry


def test_an_email_an_app_read_is_read_off_its_event() -> None:
    """The event's sender, name, subject and words, at the time the box read it."""
    read = _of_event(
        7,
        1796200000.0,
        {
            "to": "avisos@inbox.pinecall.io",
            "from": "noreply@tokko.com",
            "from_name": "Tokko",
            "subject": "Nueva consulta",
            "text": "Edith consultó…",
        },
    )
    assert (read.id, read.at, read.sender, read.sender_name, read.subject, read.call) == (
        "event:7",
        1796200000.0,
        "noreply@tokko.com",
        "Tokko",
        "Nueva consulta",
        None,
    )


def test_each_email_of_a_conversation_is_one_received_and_the_agents_replies_are_none() -> None:
    """The person's turns are the emails received, under the thread's subject; the agent's words are not."""
    started: dict[str, object] = {
        "channel": "email",
        "direction": "inbound",
        "from": "ana@example.com",
        "to": "hola@clinica.com",
        "caller": {"name": "Ana", "email": "ana@example.com"},
        "metadata": {"subject": "Turno"},
    }
    entries = [
        _entry(1, "call.started", started),
        _entry(2, "turn.user", {"text": "¿Tienen turno el jueves?"}),
        _entry(3, "turn.agent", {"text": "Sí, a las diez."}),
        _entry(4, "turn.user", {"text": "Perfecto, gracias."}),
    ]
    read = _of_conversation("call_1", entries)
    assert [(one.id, one.sender, one.sender_name, one.subject, one.text) for one in read] == [
        ("call_1#2", "ana@example.com", "Ana", "Turno", "¿Tienen turno el jueves?"),
        ("call_1#4", "ana@example.com", "Ana", "Turno", "Perfecto, gracias."),
    ]
    assert _of_conversation("call_2", [_entry(2, "turn.user", {"text": "sin inicio"})]) == []


def _entry(seq: int, kind: str, data: dict[str, object]) -> Entry:
    return Entry(seq=seq, ts=float(seq), call="call_1", agent="front-desk", type=kind, ephemeral=False, data=data)
