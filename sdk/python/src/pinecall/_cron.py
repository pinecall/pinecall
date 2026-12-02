"""A flow on a cron, as an app declares it: the expression's shape; the gateway parses it."""

import re

from pinecall.errors import DeclarationRefused
from pinecall.flows import Flow

A_FIELD = re.compile(r"[*\d,/-]+")
FIELDS = 5


def scheduled(expression: str, flow: Flow, before: list[tuple[Flow, str]]) -> tuple[Flow, str]:
    """The flow and its cron, fields one space apart; refused unless five, or when it is there."""
    fields = expression.split()
    if len(fields) != FIELDS or not all(A_FIELD.fullmatch(one) for one in fields):
        raise DeclarationRefused(
            f'"{expression}" is no cron: five fields (minute hour day month weekday)'
            ' of digits, *, commas, dashes and slashes, like "*/15 * * * *"'
        )
    cron = " ".join(fields)
    if any(one is flow and kept == cron for one, kept in before):
        raise DeclarationRefused(f'{flow.name} runs on "{cron}" already')
    return flow, cron
