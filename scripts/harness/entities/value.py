"""The base of every model in harness: immutable, strict and closed.

strict means a value of the wrong type is an error, never converted: the string "true" stays a
string. extra="forbid" means a misspelt field name is an error, never ignored.
"""

from typing import TypeVar

from pydantic import BaseModel, ConfigDict

ValueT = TypeVar("ValueT", bound="Value")


class Value(BaseModel):
    model_config = ConfigDict(frozen=True, strict=True, extra="forbid")

    def replace(self: ValueT, **changes: object) -> ValueT:
        """A copy with these fields changed, validated as a new value; model_copy(update=...) would skip validation."""
        return self.model_validate({**dict(self), **changes})
