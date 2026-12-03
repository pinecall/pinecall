"""The enumerations the tables and the API share, each as the database spells it, and the scopes a role presets."""

from collections.abc import Mapping
from enum import StrEnum


class Env(StrEnum):
    """One of an org's two environments. A key, a number and a call belong to one."""

    production = "production"
    sandbox = "sandbox"

    @property
    def other(self) -> "Env":
        """The env that is not this one."""
        return Env.sandbox if self is Env.production else Env.production


class Channel(StrEnum):
    """Where a conversation comes in: SIP into a room, the widget over WebRTC, or text."""

    phone = "phone"
    web = "web"
    whatsapp = "whatsapp"
    sms = "sms"
    email = "email"
    # A Facebook Page's Messenger, and the Instagram account linked to that Page: both Meta's Messenger
    # Platform, each answered at the account's own id (the Page's, the Instagram account's).
    messenger = "messenger"
    instagram = "instagram"

    @property
    def has_a_number(self) -> bool:
        """Whether a route on this channel answers at an address of its own: a phone number, or an email address."""
        return self is not Channel.web

    @property
    def is_a_thread(self) -> bool:
        """Whether a contact writes to an address on it, message by message, and is answered there."""
        return self in (Channel.whatsapp, Channel.sms, Channel.email, Channel.messenger, Channel.instagram)

    # A chat closes soon after its contact goes quiet, so its end hook and its judges run while it is
    # fresh; an email is answered slower. The next message opens a call that carries this one on.
    @property
    def waits_s(self) -> float:
        """How long a thread on it waits for its contact's next message before it is over."""
        return 2 * 60 * 60.0 if self is Channel.email else 5 * 60.0

    @property
    def is_by_meta_id(self) -> bool:
        """Whether its contact is an id Meta gives them on one account (a PSID, an IGSID), never a phone number."""
        return self in (Channel.messenger, Channel.instagram)

    # A conversation written message by message stays open for hours between two of them, with nobody
    # on it: it is open (its status says so), never live. Until 2026-11-19 every call nobody had sealed
    # was said live, and an email waiting for its answer counted as a call going on.
    def is_live(self, *, sealed: bool) -> bool:
        """Whether a call on the channel has somebody on the line now: never one written message by message."""
        return not sealed and not self.is_a_thread

    @property
    def is_by_email(self) -> bool:
        """Whether its address is an email address, where every other channel's is a phone number."""
        return self is Channel.email


class Medium(StrEnum):
    """How a call is had: spoken in a room, or written."""

    voice = "voice"
    text = "text"


class Direction(StrEnum):
    """Who called whom."""

    inbound = "inbound"
    outbound = "outbound"


class Role(StrEnum):
    """A member's role: a preset of key scopes, read when their key is minted."""

    qa = "qa"
    supervisor = "supervisor"
    manager = "manager"
    admin = "admin"
    developer = "developer"


class KeyScope(StrEnum):
    """What a key opens. Endpoints check scopes, never roles."""

    app = "app"
    calls = "calls"
    talk = "talk"
    supervise = "supervise"
    pipeline = "pipeline"
    knowledge = "knowledge"
    memory = "memory"
    evals = "evals"
    numbers = "numbers"
    keys = "keys"
    providers = "providers"
    team = "team"
    usage = "usage"
    words = "words"
    fleet = "fleet"
    runner = "runner"


# Default scopes: every scope except the box's own two.
KEY_SCOPES: frozenset[KeyScope] = frozenset(KeyScope) - {KeyScope.fleet, KeyScope.runner}
# Serving an agent, its calls, room tokens, knowledge pushes and evals; never people or money.
SERVER_SCOPES: frozenset[KeyScope] = frozenset(
    {KeyScope.app, KeyScope.calls, KeyScope.talk, KeyScope.knowledge, KeyScope.evals}
)
# A role is only a preset of key scopes. Endpoints check scopes, never roles.
ROLE_SCOPES: Mapping[Role, frozenset[KeyScope]] = {
    Role.qa: frozenset({KeyScope.calls, KeyScope.evals}),
    Role.supervisor: frozenset(
        {KeyScope.calls, KeyScope.evals, KeyScope.supervise, KeyScope.talk, KeyScope.memory, KeyScope.words}
    ),
    Role.manager: frozenset(
        {
            KeyScope.calls,
            KeyScope.evals,
            KeyScope.supervise,
            KeyScope.talk,
            KeyScope.memory,
            KeyScope.numbers,
            KeyScope.keys,
            KeyScope.providers,
            KeyScope.usage,
            KeyScope.team,
            KeyScope.words,
        }
    ),
    Role.admin: KEY_SCOPES,
    Role.developer: frozenset(
        {
            KeyScope.app,
            KeyScope.calls,
            KeyScope.talk,
            KeyScope.supervise,
            KeyScope.pipeline,
            KeyScope.knowledge,
            KeyScope.memory,
            KeyScope.evals,
            KeyScope.words,
        }
    ),
}


class RouteOrigin(StrEnum):
    """How a number's row was written."""

    bought = "bought"
    imported = "imported"
    hooked = "hooked"
    typed = "typed"


class ConsentKind(StrEnum):
    """A fact about a number: consent given, or an opt-out."""

    express = "express"
    written = "written"
    opt_out = "opt_out"


class ReadKind(StrEnum):
    """What was read: the access log's subject kinds."""

    log = "log"
    recording = "recording"
    traceback = "traceback"
    listen = "listen"
    supervise = "supervise"
    export = "export"
    memory = "memory"


class CaseStatus(StrEnum):
    """A case or a case group waiting for a person."""

    pending = "pending"
    approved = "approved"
    dismissed = "dismissed"


class JudgeAnswer(StrEnum):
    """How an org's judge answers."""

    verdict = "verdict"
    choice = "choice"
    score = "score"


class JudgeRunsWhen(StrEnum):
    """When an org's judge runs."""

    always = "always"
    simulations = "simulations"
    trigger = "trigger"


class Stage(StrEnum):
    """The three stages of a spoken call."""

    stt = "stt"
    llm = "llm"
    tts = "tts"


class HoldPlayed(StrEnum):
    """What an agent plays while a tool runs: the runtime's melody, nothing, or the org's clip."""

    default = "default"
    off = "off"
    custom = "custom"


class MonitorMetric(StrEnum):
    """The numbers of the series a monitor may watch."""

    e2e_median_s = "e2e_median_s"
    llm_median_s = "llm_median_s"
    held_rate = "held_rate"
    escalated_rate = "escalated_rate"
    tool_failure_rate = "tool_failure_rate"
    spend_usd = "spend_usd"
    calls = "calls"


class MemberStatus(StrEnum):
    """Whether a member may sign in; a disabled row is kept because the log names it."""

    invited = "invited"
    active = "active"
    disabled = "disabled"


class ErasureKind(StrEnum):
    """What an erasure erased."""

    call = "call"
    contact = "contact"
    org = "org"
    agent = "agent"


class CaseSource(StrEnum):
    """Where a case came from."""

    call = "call"
    simulation = "simulation"
    # Written by hand, in the console or through the API: no call made it.
    person = "person"


class CodeLog(StrEnum):
    """Which log a caller code's page reads."""

    public = "public"
    tenant = "tenant"


# Until 2026-11 the seven were strings in four files of flows.
class RunStatus(StrEnum):
    """Where a flow's run stands: in its process's hands, waiting for something, or over."""

    ready = "ready"
    sleeping = "sleeping"
    waiting = "waiting"
    calling = "calling"
    done = "done"
    failed = "failed"
    cancelled = "cancelled"


# What a run waits in, each woken by the clock, an event or a call's end; and what a run is over in.
PARKED: frozenset[RunStatus] = frozenset({RunStatus.sleeping, RunStatus.waiting, RunStatus.calling})
OVER: frozenset[RunStatus] = frozenset({RunStatus.done, RunStatus.failed, RunStatus.cancelled})


class StepKind(StrEnum):
    """What a step of a run's journal is: a wait for the clock, a call or an event, or something that ran."""

    sleep = "sleep"
    call = "call"
    wait = "wait"
    run = "run"
    emit = "emit"
    text = "text"
    template = "template"
    extract = "extract"
    seen = "seen"
    note = "note"


class AppKind(StrEnum):
    """What a hosted app is: sources the env's runner starts, or an agent built in the console the gateway holds."""

    code = "code"
    studio = "studio"

    # One with no process of its own serves for as long as it is not stopped and has a release.
    @property
    def has_process(self) -> bool:
        """Whether a process of its own runs it, started by the runner."""
        return self is AppKind.code
