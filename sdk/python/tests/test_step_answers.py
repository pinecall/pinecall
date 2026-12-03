"""What a flow's steps came to: each answer as the flow reads it."""

from pinecall import Called, Templated, Texted


def test_each_steps_answer_says_what_it_came_to_and_nothing_else_by_default() -> None:
    assert Called(answered=True, call="call_7").call == "call_7"
    assert Texted(sent=False, refused="Forbidden").refused == "Forbidden"
    assert Texted(sent=True).from_ is None
    assert Texted(sent=True).simulated is False
    assert Templated(sent=True).simulated is False
