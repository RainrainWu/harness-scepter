"""Reads output specs: parses the JSON, and checks it against the JSON Schema 2020-12 metaschema."""

import json

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

from harness.entities.files import Spec, TextFile


class JsonSchemaReader:
    """Implements SpecReader with the standard json module and jsonschema."""

    def spec(self, file: TextFile) -> Spec:
        try:
            value = json.loads(file.text)
        except json.JSONDecodeError as problem:
            return Spec(json_problem=(problem.lineno, problem.msg))
        if not isinstance(value, dict):
            return Spec(value=value)
        try:
            Draft202012Validator.check_schema(value)
        except SchemaError as failure:
            place = failure.json_path if failure.path else "the top level"
            return Spec(value=value, schema_problem=f"not a valid JSON Schema at {place}: {failure.message}")
        return Spec(value=value)
