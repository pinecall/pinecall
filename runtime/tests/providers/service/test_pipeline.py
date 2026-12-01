"""A stage on its key carries the row's options and request for its model, on the box's key as on the org's;
a realtime model runs on the org's own alone; an agent's fallbacks take the place of the stage's."""

from collections.abc import Sequence
from dataclasses import dataclass

import pytest

from runtime.enums import Stage
from runtime.exceptions import Conflict, ServiceUnavailable
from runtime.providers.catalog import Catalog
from runtime.providers.service import keyring, pipeline, transcription
from runtime.providers.service.keyring import Keyring
from runtime.providers.service.transcription import Asked
from runtime.providers.stage import Model, Voice
from tests.conftest import configured
from tests.fakes import acme, talker
from tests.fakes.plugins import install_plugin

THE_ROWS_OPTIONS = {"max_tokens": 4096, "caching": "ephemeral"}
THE_ROWS_REQUEST = {"output_config": {"effort": "low"}}


@dataclass(frozen=True)
class Stages:
    """What an agent's declaration says of its stages: nothing but what a test names."""

    language: str | None = None
    llm: Model | None = None
    stt: Model | None = None
    voice: Voice | None = None
    judge: Model | None = None
    realtime: Model | None = None
    stt_fallbacks: Sequence[Model] = ()
    tts_fallbacks: Sequence[Model] = ()


def _tuned() -> Catalog:
    row = configured().model_dump(mode="json")
    row["tuning"][f"llm/{acme.ACME}/{acme.MODEL}"] = {"options": THE_ROWS_OPTIONS, "request": THE_ROWS_REQUEST}
    return Catalog.model_validate(row)


def test_the_boxs_key_runs_the_model_with_the_rows_options_as_the_orgs_own_does() -> None:
    """The judge on the box's key is built like any stage: its ceiling, its caching and its effort apply."""
    named = Model(vendor=acme.ACME, model=acme.MODEL)
    lent = pipeline.stage_on_its_key(Stage.llm, named, _tuned(), Keyring(box={acme.ACME: "box-key"}))
    own = pipeline.stage_on_its_key(Stage.llm, named, _tuned(), Keyring(own={acme.ACME: "own-key"}))
    assert lent.lent and not own.lent
    assert lent.options == own.options == THE_ROWS_OPTIONS
    assert lent.request == own.request == THE_ROWS_REQUEST


# An open model run in this process (a livekit plugin whose classes take no key) needs no key of the
# org's nor the box's: the keyring runs it on none instead of refusing the call.
class OpenLLM:
    """A model this process runs itself: its class takes a model and no key."""

    def __init__(self, *, model: str = "open-1") -> None:
        self.model = model


OPEN = install_plugin("open", LLM=OpenLLM)


def test_a_vendor_whose_plugin_takes_no_key_runs_on_none() -> None:
    assert keyring.takes_a_key("acme") is True
    with pytest.raises(ServiceUnavailable, match="acme has no key"):
        keyring.running_on(Keyring(), "acme", None)
    assert keyring.takes_a_key(OPEN) is False
    ran = keyring.running_on(Keyring(), OPEN, "open-1")
    assert (ran.vendor, ran.credentials, ran.model, ran.lent) == (OPEN, "", "open-1", False)


# A realtime model runs on the org's own key alone, as a plugin's own class does; told the agent's options.
def test_a_realtime_model_runs_on_the_orgs_own_key_with_its_options_and_never_on_a_lent_one() -> None:
    vendor = talker.install()
    named = Model(vendor=vendor, model="voice-3", options={"voice": "eve"})
    own = pipeline.talking_of(named, Keyring(own={vendor: "own-key"}))
    assert (own.credentials, own.model, own.options, own.lent) == ("own-key", "voice-3", {"voice": "eve"}, False)
    with pytest.raises(Conflict, match=f"runs on the org's own {vendor} key"):
        pipeline.talking_of(named, Keyring(box={vendor: "box-key"}))


def test_the_pipeline_carries_the_realtime_model_beside_the_llm_where_the_agent_names_one() -> None:
    vendor = talker.install()
    keys = Keyring(own={acme.ACME: "acme-key", vendor: "own-key"})
    assert pipeline.build_pipeline(Stages(), configured(), keys).realtime is None
    built = pipeline.build_pipeline(Stages(realtime=Model(vendor=vendor, model="voice-3")), configured(), keys)
    assert built.realtime is not None
    assert (built.realtime.vendor, built.realtime.model, built.llm.vendor) == (vendor, "voice-3", acme.ACME)


# Google retired gemini-2.5-flash under "new users", the model its plugin runs when told none: a test
# room that sets only the temperature named the vendor alone, and every call of it died at the first turn.
def test_a_vendor_named_alone_runs_the_defaults_model_where_the_default_is_that_vendor() -> None:
    """No model and no `models` row: the default's model, never the plugin's own; another vendor's stays None."""
    alone = Model(vendor=acme.ACME, model="")
    ran = pipeline.stage_on_its_key(Stage.llm, alone, _tuned(), Keyring(box={acme.ACME: "box-key"}))
    assert ran.model == acme.MODEL
    row = _tuned().model_dump(mode="json")
    row["defaults"]["llm"] = {"vendor": "other", "model": "other-1"}
    keys = Keyring(box={acme.ACME: "box-key"})
    assert pipeline.stage_on_its_key(Stage.llm, alone, Catalog.model_validate(row), keys).model is None


# The production symptom whole: a test room that sets the temperature alone, the agent on the default's
# vendor, names that vendor with no model; the pipeline runs the default's model, not the plugin's own.
def test_a_test_room_that_sets_the_temperature_alone_runs_the_defaults_model() -> None:
    thinking = Stages(llm=Model(vendor=acme.ACME, model="", temperature=0.2))
    built = pipeline.build_pipeline(thinking, _tuned(), Keyring(box={acme.ACME: "box-key"}))
    assert (built.llm.model, built.llm.options["temperature"]) == (acme.MODEL, 0.2)


# Sonnet 5.5 refused a kickboxing agent's temperature 0.2 on every turn of its simulations (2026-12-01).
def test_a_model_the_row_says_takes_no_temperature_is_asked_without_the_agents() -> None:
    """The row's `takes_temperature: false` leaves the agent's temperature out; its other options stay."""
    row = _tuned().model_dump(mode="json")
    row["tuning"][f"llm/{acme.ACME}/{acme.MODEL}"]["takes_temperature"] = False
    thinking = Stages(llm=Model(vendor=acme.ACME, model=acme.MODEL, temperature=0.2))
    ran = pipeline.thinking_of(thinking, Catalog.model_validate(row), Keyring(box={acme.ACME: "box-key"}))
    assert "temperature" not in ran.options
    assert ran.options == THE_ROWS_OPTIONS


def test_an_agents_own_fallbacks_take_the_place_of_the_stages_and_one_with_no_key_is_left_out() -> None:
    keys = Keyring(
        box={acme.ACME: "box-key"},
        lends=frozenset({f"{acme.ACME}/{acme.MODEL}", f"{acme.ACME}/{acme.EARS}", f"{acme.ACME}/{acme.VOICE}"}),
    )
    unlent = Model(vendor=acme.ACME, model="acme-ears-nobody-lends")
    named = (unlent, Model(vendor=acme.ACME, model=acme.EARS))
    assert pipeline.build_pipeline(Stages(), _tuned(), keys).stt.fallbacks == ()
    backed = pipeline.build_pipeline(Stages(stt_fallbacks=named), _tuned(), keys)
    assert [one.model for one in backed.stt.fallbacks] == [acme.EARS]


WIDE_EARS = "acme-ears-wide"
MIXED_EARS = "acme-ears-mixed"
ANOTHER = acme.install("another")


# The default's ears hear English and Spanish in the one call; the row's others are ears told one
# language of many, and ears of another vendor that hear Arabic and English in the one call.
def _by_language() -> Catalog:
    row = configured().model_dump(mode="json")
    row["heard"] = {
        f"stt/{acme.ACME}/{acme.EARS}": ["en", "es"],
        f"stt/{acme.ACME}/{WIDE_EARS}": ["ar", "en", "es", "hi"],
        f"stt/{ANOTHER}/{MIXED_EARS}": ["ar", "en"],
    }
    row["multilingual"] = [f"stt/{acme.ACME}/{acme.EARS}", f"stt/{ANOTHER}/{MIXED_EARS}"]
    row["ears"] = [{"vendor": acme.ACME, "model": WIDE_EARS}, {"vendor": ANOTHER, "model": MIXED_EARS}]
    row["hints"] = ["es", "en"]
    return Catalog.model_validate(row)


# Deepgram's Flux hears ten languages and wrote a call in Arabic as English that sounds alike: the agent
# read "Detail it Morattossel" and said it could not hear (2026-11-17).
def test_a_call_in_a_language_the_defaults_ears_do_not_hear_runs_the_ears_that_do() -> None:
    """Spanish and no language stay on the default's ears; Arabic, by any tag, runs the row's ears for the rest."""
    keys = Keyring(box={acme.ACME: "box-key"})
    spanish = pipeline.build_pipeline(Stages(language="es"), _by_language(), keys).stt
    assert (spanish.model, spanish.language, spanish.hints) == (acme.EARS, "es", ("es",))
    unsaid = pipeline.build_pipeline(Stages(), _by_language(), keys).stt
    assert (unsaid.model, unsaid.language, unsaid.hints) == (acme.EARS, None, ("es", "en"))
    arabic = pipeline.build_pipeline(Stages(language="ar-EG"), _by_language(), keys).stt
    assert (arabic.model, arabic.language, arabic.hints) == (WIDE_EARS, "ar", ("ar",))


def test_a_call_in_several_languages_runs_ears_that_hear_them_in_the_one_call() -> None:
    """Spanish and English are the default's, told no one language; Arabic and English, the ears that mix them."""
    keys = Keyring(box={acme.ACME: "box-key", ANOTHER: "box-key"})
    both = pipeline.build_pipeline(Stages(language="es, en"), _by_language(), keys).stt
    assert (both.model, both.language, both.hints) == (acme.EARS, None, ("es", "en"))
    mixed = pipeline.build_pipeline(Stages(language="arabic, english"), _by_language(), keys).stt
    assert (mixed.vendor, mixed.model, mixed.language, mixed.hints) == (ANOTHER, MIXED_EARS, None, ("ar", "en"))


# Until 2026-11-18 the first of the row's ears that heard the language was chosen whoever could run it,
# and an org lent nothing of that vendor had its call refused.
def test_ears_the_org_has_no_key_for_are_never_chosen_and_the_call_runs_on_its_main_language() -> None:
    """Without the vendor that mixes them, Arabic and English run the ears that hear Arabic, told Arabic."""
    keys = Keyring(box={acme.ACME: "box-key"})
    ears = pipeline.build_pipeline(Stages(language="ar, en"), _by_language(), keys).stt
    assert (ears.vendor, ears.model, ears.language, ears.hints) == (acme.ACME, WIDE_EARS, "ar", ("ar", "en"))
    the_defaults = frozenset(f"{acme.ACME}/{model}" for model in (acme.MODEL, acme.EARS, acme.VOICE))
    unlent = Keyring(box={acme.ACME: "box-key"}, lends=the_defaults)
    assert pipeline.build_pipeline(Stages(language="ar"), _by_language(), unlent).stt.model == acme.EARS


# A voice note sent to an agent whose callers speak Arabic was heard by the default's ears, told nothing.
def test_a_note_is_heard_by_the_ears_for_the_languages_its_agent_says() -> None:
    """Arabic and English run the ears that mix them, as a call does; a note asked in no language, the default's."""
    keys = Keyring(box={acme.ACME: "box-key", ANOTHER: "box-key"})
    ears = transcription.ears_for(Asked(language="ar, en"), _by_language(), keys)
    assert (ears.model, ears.language, ears.hints) == (MIXED_EARS, None, ("ar", "en"))
    unsaid = transcription.ears_for(Asked(), _by_language(), keys)
    assert (unsaid.model, unsaid.language, unsaid.hints) == (acme.EARS, None, ())


def test_ears_an_agent_names_stay_its_own_and_are_told_the_languages_they_hear_alone() -> None:
    """Named ears are never swapped; a language they do not hear is not sent, since the vendor refuses it."""
    keys = Keyring(box={acme.ACME: "box-key"})
    named = Stages(language="ar, es", stt=Model(vendor=acme.ACME, model=acme.EARS))
    ears = pipeline.build_pipeline(named, _by_language(), keys).stt
    assert (ears.model, ears.hints) == (acme.EARS, ("es",))


def test_a_language_no_listed_ears_hear_stays_on_the_defaults() -> None:
    """With nothing else to run, the default's ears take the call: the report warns, the call is not refused."""
    keys = Keyring(box={acme.ACME: "box-key"})
    assert pipeline.build_pipeline(Stages(language="ja"), _by_language(), keys).stt.model == acme.EARS


WIDE_VOICE = "acme-voice-wide"


# The default's voice speaks English and Spanish; its stand-in is another vendor's English voice.
def _speaking() -> Catalog:
    row = configured().model_dump(mode="json")
    row["defaults"]["tts"]["fallbacks"] = [{"vendor": ANOTHER, "model": "another-voice-en"}]
    row["spoken"] = {
        f"tts/{acme.ACME}/{acme.VOICE}": ["en", "es"],
        f"tts/{acme.ACME}/{WIDE_VOICE}": ["ar", "en", "es"],
        f"tts/{ANOTHER}/another-voice-en": ["en"],
    }
    row["multilingual"] = [f"tts/{acme.ACME}/{acme.VOICE}", f"tts/{acme.ACME}/{WIDE_VOICE}"]
    row["speakers"] = [{"vendor": acme.ACME, "model": WIDE_VOICE}]
    row["voices"] = {f"{ANOTHER}/es": "another-voice-es"}
    return Catalog.model_validate(row)


def test_a_voice_nobody_named_is_one_whose_model_speaks_the_calls_languages() -> None:
    """Spanish is the default's; Arabic, and Arabic with English, the row's other, told no one language for two."""
    keys = Keyring(box={acme.ACME: "box-key", ANOTHER: "box-key"})
    spanish = pipeline.build_pipeline(Stages(language="es"), _speaking(), keys).tts
    assert (spanish.model, spanish.language) == (acme.VOICE, "es")
    arabic = pipeline.build_pipeline(Stages(language="ar"), _speaking(), keys).tts
    assert (arabic.model, arabic.language) == (WIDE_VOICE, "ar")
    both = pipeline.build_pipeline(Stages(language="ar, en"), _speaking(), keys).tts
    assert (both.model, both.language) == (WIDE_VOICE, None)


# Production's stand-in for its voice is an English one, and the row keeps it a voice in seven languages:
# a call in Arabic that fell to it would have been read as English letters.
def test_a_voice_that_takes_over_and_does_not_speak_the_language_is_left_out() -> None:
    """The stand-in takes over in English and, on the row's voice for it, in Spanish; never in Arabic."""
    keys = Keyring(box={acme.ACME: "box-key", ANOTHER: "box-key"})
    english = pipeline.build_pipeline(Stages(language="en"), _speaking(), keys).tts
    assert [one.model for one in english.fallbacks] == ["another-voice-en"]
    spanish = pipeline.build_pipeline(Stages(language="es"), _speaking(), keys).tts
    assert [one.voice for one in spanish.fallbacks] == ["another-voice-es"]
    assert pipeline.build_pipeline(Stages(language="ar"), _speaking(), keys).tts.fallbacks == ()
    assert len(pipeline.build_pipeline(Stages(), _speaking(), keys).tts.fallbacks) == 1
