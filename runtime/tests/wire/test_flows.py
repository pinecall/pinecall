"""A flow's steps as an app's process sends them: what an extract step and a text step ask, read or refused."""

import pytest

from runtime.enums import StepKind
from runtime.exceptions import ValidationError
from runtime.wire.flows import ExtractStep, StepSent, TextStep

A_NOTICE = {"type": "object", "properties": {"phone": {"type": "string"}, "name": {"type": "string"}}}


def test_an_extract_step_reads_the_words_the_schema_and_what_to_look_for() -> None:
    asked = {"text": "Hay una consulta de Soledad, 11 3125 8777.", "schema": A_NOTICE}
    step = StepSent(seq=1, kind=StepKind.extract, asked={**asked, "instructions": "The person who asked."}).read()
    assert isinstance(step, ExtractStep)
    assert (step.shape, step.instructions, step.model) == (A_NOTICE, "The person who asked.", None)


@pytest.mark.parametrize(
    "schema",
    [{"type": "string"}, {"type": "object"}, {"type": "object", "properties": {}}],
    ids=["not an object", "no properties", "properties empty"],
)
def test_an_extract_step_whose_schema_is_no_object_with_properties_is_refused(schema: dict[str, object]) -> None:
    sent = StepSent(seq=1, kind=StepKind.extract, asked={"text": "Hola", "schema": schema})
    with pytest.raises(ValidationError, match="an extract step asks"):
        sent.read()


def test_an_extract_step_with_no_words_is_refused() -> None:
    sent = StepSent(seq=1, kind=StepKind.extract, asked={"text": "", "schema": A_NOTICE})
    with pytest.raises(ValidationError, match="an extract step asks"):
        sent.read()


def test_a_text_step_reads_its_channel_as_none_sms_or_whatsapp_and_refuses_any_other() -> None:
    asked = {"agent": "reminder", "to": "+5491155550134", "text": "Hola"}
    assert StepSent(seq=1, kind=StepKind.text, asked=asked).read() == TextStep.parse(asked, "")
    for channel in ("sms", "whatsapp"):
        step = StepSent(seq=1, kind=StepKind.text, asked={**asked, "channel": channel}).read()
        assert isinstance(step, TextStep) and step.channel == channel
    with pytest.raises(ValidationError, match="a text step asks"):
        StepSent(seq=1, kind=StepKind.text, asked={**asked, "channel": "telegram"}).read()
