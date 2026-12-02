"""A flow on a cron: five fields of the right shape, one space apart, once per flow."""

import pytest

from pinecall import DeclarationRefused, flow
from pinecall._cron import scheduled
from pinecall.flows import Step
from pinecall.wire._names import JsonObject


@flow("follow-up")
async def follow_up(tick: JsonObject, step: Step) -> None:
    await step.sleep("1h")


def test_a_cron_is_five_fields_kept_one_space_apart() -> None:
    assert scheduled(" */15  * * * * ", follow_up, []) == (follow_up, "*/15 * * * *")
    assert scheduled("0,30 9-20 * * 1-5", follow_up, []) == (follow_up, "0,30 9-20 * * 1-5")


@pytest.mark.parametrize("expression", ["*/15 * * *", "0 9 * * MON", "@daily", "0 9 * * * *"])
def test_anything_but_five_fields_of_digits_stars_commas_dashes_and_slashes_is_refused(
    expression: str,
) -> None:
    with pytest.raises(DeclarationRefused, match="is no cron: five fields"):
        scheduled(expression, follow_up, [])


def test_one_flow_on_one_cron_twice_is_refused() -> None:
    with pytest.raises(DeclarationRefused, match='follow-up runs on "0 9 \\* \\* \\*" already'):
        scheduled("0  9 * * *", follow_up, [(follow_up, "0 9 * * *")])
