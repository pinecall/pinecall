"""What a model reads words into: the JSON Schema it answers by, what it is told, its refusal."""

from typing import TypeVar, cast

from pydantic import BaseModel

from pinecall.errors import PinecallError
from pinecall.wire._names import JsonObject

ModelT = TypeVar("ModelT", bound=BaseModel)


class ExtractRefused(PinecallError):
    """A model read nothing into the schema: no key ran it, no messages were left, or no answer."""

    def __init__(self, refused: str, message: str) -> None:
        """What refused it, and why."""
        super().__init__(message)
        self.refused = refused


def asked_of(
    schema: type[BaseModel] | JsonObject, instructions: str | None, model: str | None
) -> JsonObject:
    """What the gateway is asked to read with: the schema as JSON Schema, and what was said."""
    shape = schema if isinstance(schema, dict) else schema.model_json_schema()
    asked: JsonObject = {"schema": cast("JsonObject", shape)}
    if instructions is not None:
        asked["instructions"] = instructions
    if model is not None:
        asked["model"] = model
    return asked


def read_answer(said: JsonObject, schema: type[ModelT] | JsonObject) -> ModelT | JsonObject:
    """The object the model read, into the pydantic model when given one; ExtractRefused if none."""
    data = said.get("data")
    if not isinstance(data, dict):
        refused = said.get("refused") or "unanswered"
        raise ExtractRefused(str(refused), str(said.get("message") or "nothing read"))
    return cast("JsonObject", data) if isinstance(schema, dict) else schema.model_validate(data)
