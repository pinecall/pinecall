"""What a model reads words into: the schema it is asked by, its answer read, and its refusal."""

import pytest
from pydantic import BaseModel

from pinecall import ExtractRefused, PinecallError
from pinecall._schemas import asked_of, read_answer
from pinecall.wire._names import JsonObject


class Interest(BaseModel):
    """What a contact was interested in."""

    interested: bool
    property: str | None = None


SHAPE: JsonObject = {"type": "object", "properties": {"interested": {"type": "boolean"}}}


def test_a_model_is_asked_by_its_json_schema_and_only_what_was_said_beside_it() -> None:
    assert asked_of(Interest, None, None) == {"schema": Interest.model_json_schema()}
    assert asked_of(SHAPE, "One property.", "google/gemini-3.5-flash-lite") == {
        "schema": SHAPE,
        "instructions": "One property.",
        "model": "google/gemini-3.5-flash-lite",
    }


def test_an_answer_is_read_into_the_model_given_or_kept_as_the_object_it_is() -> None:
    said: JsonObject = {"data": {"interested": True, "property": "Quinquela 1200"}}
    assert read_answer(said, Interest) == Interest(interested=True, property="Quinquela 1200")
    assert read_answer(said, SHAPE) == said["data"]


def test_an_answer_with_no_object_raises_what_refused_it() -> None:
    said: JsonObject = {"data": None, "refused": "QuotaExceeded", "message": "no messages left"}
    with pytest.raises(ExtractRefused, match="no messages left") as raised:
        read_answer(said, Interest)
    assert raised.value.refused == "QuotaExceeded"
    with pytest.raises(ExtractRefused, match="nothing read") as unanswered:
        read_answer({}, SHAPE)
    assert unanswered.value.refused == "unanswered"


def test_an_extraction_refused_is_a_pinecall_error_naming_what_refused_it() -> None:
    refused = ExtractRefused("Forbidden", "google is not lent to the org")
    assert isinstance(refused, PinecallError)
    assert (refused.refused, str(refused)) == ("Forbidden", "google is not lent to the org")
