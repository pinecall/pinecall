"""What a log meters: each summary, score and try a usage row, and the totals per org."""

from runtime.calls.folds.usage import UNOWNED, bill_row, total_by_org, usage_row
from runtime.calls.log.writer import METERED_TYPES
from runtime.calls.models import Opener
from runtime.calls.repository.entries import Positioned
from runtime.kit.text import JsonObject
from tests.calls.factories import CALL, a_summary, entry

LLM: JsonObject = {
    "type": "llm_usage",
    "provider": "anthropic",
    "model": "haiku",
    "input_tokens": 900,
    "output_tokens": 150,
}
TTS: JsonObject = {
    "type": "tts_usage",
    "provider": "cartesia",
    "model": "sonic",
    "characters_count": 320,
}
STT: JsonObject = {
    "type": "stt_usage",
    "provider": "deepgram",
    "model": "nova",
    "audio_duration": 118.0,
}
A_SCORE: JsonObject = {
    "passed": True,
    "judges": [],
    "judge_calls": 3,
    "evals": 2,
    "judge_cost_usd": 0.004,
}


def metered(
    position: int, org: str | None, kind: str, data: JsonObject, call: str = CALL, opened_by: Opener | None = None
) -> Positioned:
    return Positioned(
        position=position,
        org=org,
        entry=entry(position, kind, data).model_copy(update={"call": call}),
        opened_by=opened_by,
    )


def test_a_summary_counts_minutes_turns_the_llms_tokens_and_the_tts_characters() -> None:
    row = usage_row(metered(7, "dental", "call.summary", a_summary([LLM, TTS, STT])))
    assert (row.cursor, row.org, row.call, row.type) == (7, "dental", CALL, "call.summary")
    used = row.used
    assert (used.calls, used.minutes, used.messages) == (1, 2.0, 8)
    assert (used.input_tokens, used.output_tokens, used.characters) == (900, 150, 320)
    assert (used.cost_usd, used.judge_calls, used.evals, used.simulations) == (0.02, 0, 0, 0)


def test_a_summary_a_simulated_caller_played_counts_one_simulation_and_no_minutes() -> None:
    simulated = {**a_summary([LLM]), "simulated": True}
    used = usage_row(metered(7, "dental", "call.summary", simulated)).used
    assert (used.simulations, used.calls, used.minutes) == (1, 1, 0.0)


def test_a_written_call_the_gateway_opened_spends_messages_and_no_minutes() -> None:
    """J F9: two seconds of chat were two seconds of the org's minutes, and of the minutes its plan bills."""
    written = usage_row(metered(7, "dental", "call.summary", a_summary([LLM]), opened_by=Opener.gateway)).used
    assert (written.calls, written.minutes, written.messages, written.input_tokens) == (1, 0.0, 8, 900)


def test_an_sms_conversations_segments_are_metered_and_billed_only_on_the_boxs_own_account() -> None:
    """Twilio bills the org for a number of its own account; the box's plan bills what the box's account carried."""
    own: JsonObject = {**a_summary([LLM]), "sms_segments": 7, "sms_lent": False}
    lent: JsonObject = {**a_summary([LLM]), "sms_segments": 7, "sms_lent": True}
    on_theirs = usage_row(metered(7, "dental", "call.summary", own, opened_by=Opener.gateway)).used
    on_ours = usage_row(metered(8, "dental", "call.summary", lent, opened_by=Opener.gateway)).used
    assert (on_theirs.sms_segments, on_theirs.lent_sms_segments) == (7, 0)
    assert (on_ours.sms_segments, on_ours.lent_sms_segments) == (7, 7)
    assert usage_row(metered(9, "dental", "call.summary", a_summary([LLM]))).used.sms_segments == 0


def test_a_spoken_call_the_fleet_or_an_app_opened_spends_minutes_and_no_messages() -> None:
    """One quota for each kind of call: a call's turns were messages whoever spoke them."""
    for opener in (Opener.fleet, Opener.app):
        spoken = usage_row(metered(7, "dental", "call.summary", a_summary([LLM]), opened_by=opener)).used
        assert (spoken.calls, spoken.minutes, spoken.messages, spoken.input_tokens) == (1, 2.0, 0, 900)


def test_a_call_opened_before_heads_said_who_opened_it_counts_as_it_always_did() -> None:
    unknown = usage_row(metered(7, "dental", "call.summary", a_summary([LLM]), opened_by=None)).used
    assert (unknown.calls, unknown.minutes, unknown.messages) == (1, 2.0, 8)


def test_a_written_calls_minutes_are_not_billed_as_lent_either() -> None:
    row = usage_row(metered(1, "dental", "call.summary", a_summary([STT]), opened_by=Opener.gateway))
    assert bill_row(row, ("google",)).used.lent_minutes == 0.0


def test_a_written_golden_of_an_eval_run_counts_no_minutes_and_no_simulation() -> None:
    run = {**a_summary([LLM]), "run": "run_8f4a2c"}
    used = usage_row(metered(7, "dental", "call.summary", run)).used
    assert (used.simulations, used.calls, used.minutes, used.messages) == (0, 1, 0.0, 8)


def test_a_judge_tried_counts_its_evals_and_none_on_the_orgs_own_key() -> None:
    tried: JsonObject = {
        "kind": "try",
        "name": "grounded",
        "env": "sandbox",
        "calls": ["CA_1", "CA_2"],
        "evals": 2,
        "judge_calls": 2,
        "judge_cost_usd": 0.002,
    }
    used = usage_row(metered(9, "dental", "evals.spent", tried)).used
    assert (used.evals, used.judge_calls, used.calls, used.minutes) == (2, 2, 0, 0.0)
    own = usage_row(metered(9, "dental", "evals.spent", {**tried, "own_key": True})).used
    assert own.evals == 0


def test_a_score_counts_its_judge_calls_its_evals_and_their_cost_and_nothing_else() -> None:
    used = usage_row(metered(8, "dental", "call.score", A_SCORE)).used
    assert (used.judge_calls, used.evals, used.cost_usd) == (3, 2, 0.004)
    assert (used.calls, used.minutes, used.simulations) == (0, 0.0, 0)


def test_a_score_judged_on_the_orgs_own_key_bills_no_eval_and_still_counts_its_calls() -> None:
    own = {**A_SCORE, "own_key": True}
    used = usage_row(metered(8, "dental", "call.score", own)).used
    assert (used.evals, used.judge_calls) == (0, 3)


def test_a_score_nobody_judged_costs_nothing_although_its_cost_is_null() -> None:
    nobody: JsonObject = {
        "passed": None,
        "not_judged": "no judge",
        "judges": [],
        "panel": None,
        "judge_calls": 0,
        "judge_cost_usd": None,
    }
    assert usage_row(metered(9, "dental", "call.score", nobody)).used.cost_usd == 0.0


def test_a_flows_model_counts_one_message_its_tokens_and_its_cost_and_nothing_else() -> None:
    """An extract step asks a model outside a call: one written turn, as a chat's, and the month's spend."""
    spent: JsonObject = {
        "kind": "extract",
        "app": "front-desk",
        "flow": "notice",
        "run": "run_8f4a2c",
        "env": "sandbox",
        "turns": 1,
        "usage": [
            {
                "type": "llm_usage",
                "provider": "google",
                "model": "gemini-3.5-flash-lite",
                "input_tokens": 3080,
                "output_tokens": 60,
            }
        ],
        "cost": {"usd": 0.0011, "rows": [], "unpriced": []},
    }
    row = usage_row(metered(9, "dental", "model.spent", spent))
    used = row.used
    assert row.app == "front-desk", "the row names the app whose flow asked: it is of no call"
    assert (used.messages, used.input_tokens, used.output_tokens, used.cost_usd) == (1, 3080, 60, 0.0011)
    assert (used.calls, used.minutes, used.evals, used.simulations) == (0, 0.0, 0, 0)


def test_a_log_nobody_claimed_is_filed_as_unowned_rather_than_dropped() -> None:
    assert usage_row(metered(1, None, "call.summary", a_summary([]))).org == UNOWNED


def test_a_metered_entry_nobody_can_read_counts_nothing_and_does_not_stop_the_count() -> None:
    row = usage_row(metered(2, "dental", "call.summary", {"duration_s": "long"}))
    assert (row.cursor, row.used.calls, row.used.minutes) == (2, 0, 0.0)


def test_totals_add_up_per_org_and_count_a_call_once_for_its_summary() -> None:
    rows = [
        usage_row(metered(1, "dental", "call.summary", a_summary([LLM]), "CA_1")),
        usage_row(metered(2, "dental", "call.score", A_SCORE, "CA_1")),
        usage_row(metered(3, "taller", "call.summary", a_summary([LLM]), "CA_2")),
        usage_row(metered(4, "dental", "call.summary", a_summary([]), "CA_3")),
    ]
    totals = total_by_org(rows)
    assert list(totals) == ["dental", "taller"]
    assert (totals["dental"].calls, totals["dental"].judge_calls, totals["dental"].minutes) == (
        2,
        3,
        4.0,
    )
    assert (totals["dental"].messages, totals["taller"].input_tokens) == (16, 900)
    assert (totals["dental"].evals, totals["taller"].evals) == (2, 0)


def test_the_metered_types_are_the_summary_the_score_a_try_and_a_flows_model_and_nothing_else() -> None:
    assert METERED_TYPES == ("call.summary", "call.score", "evals.spent", "model.spent")


def test_a_summary_whose_call_ran_on_the_boxs_key_counts_its_minutes_as_lent_and_one_on_its_own_keys_none() -> None:
    lent = bill_row(usage_row(metered(1, "dental", "call.summary", a_summary([STT]), "CA_1")), ("deepgram", "google"))
    own = bill_row(usage_row(metered(2, "dental", "call.summary", a_summary([STT]), "CA_2")), ())
    assert (lent.lent, lent.used.minutes, lent.used.lent_minutes) == (("deepgram", "google"), 2.0, 2.0)
    assert (own.lent, own.used.minutes, own.used.lent_minutes) == ((), 2.0, 0.0)
    assert total_by_org([lent, own])["dental"].lent_minutes == 2.0


def test_a_simulated_calls_caller_cost_is_counted_beside_the_calls_own() -> None:
    simulated = {**a_summary([STT]), "simulated": True}
    row = bill_row(usage_row(metered(1, "dental", "call.summary", simulated, "CA_1")), ("google",), 0.012)
    assert (row.used.cost_usd, row.used.caller_cost_usd, row.used.simulations) == (0.02, 0.012, 1)
    assert total_by_org([row, row])["dental"].caller_cost_usd == 0.024
