"""Bounded body-only synthetic commands; reject ambiguous duplicate/non-finite JSON."""

import json

from rest_framework.exceptions import ParseError
from rest_framework.parsers import BaseParser


def unique_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError
        value[key] = item
    return value


def reject_constant(value):
    raise ValueError


class SyntheticCommandParser(BaseParser):
    media_type = "application/json"

    def parse(self, stream, media_type=None, parser_context=None):
        raw = stream.read(8193)
        if len(raw) > 8192:
            raise ParseError("Synthetic command exceeds byte limit")
        try:
            return json.loads(raw, object_pairs_hook=unique_object, parse_constant=reject_constant)
        except ValueError, UnicodeError:
            raise ParseError("Invalid synthetic command") from None
