"""The gateway's lifespan: what the process builds once and yields as its state, and what it closes after."""

import asyncio
from collections.abc import AsyncGenerator
from contextlib import AsyncExitStack, asynccontextmanager
from functools import partial
from typing import TypedDict

from fastapi import FastAPI

from runtime import builders
from runtime.accounts import tasks as accounts_tasks
from runtime.accounts.service.key_cache import KeyCache
from runtime.alerts import tasks as alerts_tasks
from runtime.alerts.service.alerts import Alerting
from runtime.calls.log.feeds import Feeds
from runtime.calls.log.logs import Logs
from runtime.calls.log.relay import Relay
from runtime.calls.log.store import Store
from runtime.calls.log.writer import Writer
from runtime.calls.recordings import Recordings
from runtime.calls.service.lists import list_ended_calls
from runtime.calls.service.prompts import Prompts
from runtime.config import load_settings
from runtime.evals import tasks as evals_tasks
from runtime.evals.parts import Harness
from runtime.evals.service.caller_jobs import settle
from runtime.evals.service.placing import take_up_left
from runtime.evals.service.simulations import ChatSimulations
from runtime.fleet import service as fleet
from runtime.fleet.service.offers import Offering
from runtime.fleet.service.roster import Roster
from runtime.flows import service as flows
from runtime.flows import tasks as flows_tasks
from runtime.handles import THE_INTERNET, Handles, Outside
from runtime.hosting import service as hosting
from runtime.hosting import tasks as hosting_tasks
from runtime.kit.loops import Loops
from runtime.knowledge.service.extraction_golden import EXTRACTION_RUNS_A_MINUTE
from runtime.live import service as live_service
from runtime.live import tasks as live_tasks
from runtime.live.holders import Holders
from runtime.live.parts import LiveParts
from runtime.live.service import stranded
from runtime.live.service.codes import Codes
from runtime.live.service.entries import Appends
from runtime.live.service.tokens import Signer
from runtime.live.service.whatsapp import Threads
from runtime.mail.service.outbox import Outbox
from runtime.platform import service as platform
from runtime.platform.service.attempts import AttemptThrottle
from runtime.providers.service.health import VendorHealth
from runtime.providers.service.speech import SAMPLES_A_MINUTE
from runtime.providers.service.transcription import TRANSCRIPTIONS_A_MINUTE
from runtime.signin.service.clients import Clients
from runtime.signin.service.codes import LoginCodes
from runtime.signin.service.connections import Connections
from runtime.signin.service.google import Newcomers
from runtime.signin.service.oidc import Oidc
from runtime.signin.service.pairings import Pairings
from runtime.signin.service.passwords import SIGN_IN_TRIES, PasswordThrottle
from runtime.signin.service.signup import SignUps
from runtime.signin.service.turnstile import Turnstile
from runtime.studio import service as studio
from runtime.studio import tasks as studio_tasks
from runtime.telephony import tasks as telephony_tasks
from runtime.telephony.service.carrier import SipNames
from runtime.telephony.service.rebuild import Owed


# What the lifespan builds, once, and every request reads through a getter: each object has exactly
# one getter, declared beside its type, and nothing else reads this. A domain's long-lived object
# enters here in the commit that builds the domain.
class State(TypedDict):
    """The gateway's process state."""

    handles: Handles
    closing: asyncio.Event
    loops: Loops
    outbox: Outbox
    key_cache: KeyCache
    login_codes: LoginCodes
    pairings: Pairings
    clients: Clients
    connections: Connections
    sign_ups: SignUps
    newcomers: Newcomers
    oidc: Oidc
    password_throttle: PasswordThrottle
    sign_in_attempts: AttemptThrottle
    turnstile: Turnstile
    samples: AttemptThrottle
    transcriptions: AttemptThrottle
    extraction_runs: AttemptThrottle
    roster: Roster
    offering: Offering
    sip_names: SipNames
    writer: Writer
    log_store: Store
    relay: Relay
    feeds: Feeds
    logs: Logs
    # Whose an agent is, is whose its own log is: the store answers agents', judging's and alerts' `Owners`.
    agent_owners: Store
    recordings: Recordings
    prompts: Prompts
    # The live side's parts, and what it counted of the appends.
    live: LiveParts
    appends: Appends
    # What the lower domains declared and are handed: who holds each agent (agents' `holders`, telephony's
    # `agents_held`), the WhatsApp threads (whatsapp's `threads`), what raises an alert, the vendors failing.
    holders: Holders
    agents_held: Holders
    threads: Threads
    whatsapp_threads: Threads
    alerting: Alerting
    vendor_health: VendorHealth
    # What signs a call's tokens is what reads them back: the live side signs with it (`signer`), and the
    # record reads a call's token through it (calls' `visits`). And every agent's caller codes.
    signer: Signer
    visits: Signer
    codes: Codes
    # What places and plays a test call here, and what admits a chat that names a persona (live's `simulations`).
    harness: Harness
    simulations: ChatSimulations
    # The apps' pages this process keeps unpacked.
    pages: hosting.Pages
    # Every Studio agent of the box, held by this gateway on app sockets of its own.
    studio: studio.Holder
    # What each owner says of itself on `/metrics` (platform's `collectors`).
    collectors: tuple[platform.Collector, ...]


# Everything opened goes on the stack: a failed start closes what opened, a stop closes it all.
@asynccontextmanager
async def lifespan(app: FastAPI, outside: Outside = THE_INTERNET) -> AsyncGenerator[State]:
    """Build the process's state once, out by the outside given, run its loops, and close all of it after."""
    async with AsyncExitStack() as stack:
        handles = await builders.open_connections(load_settings(), stack, outside)
        signer = builders.build_signer(handles.settings)
        writer, log_store, relay, feeds, logs = builders.build_log_engine(
            handles.settings, handles.sessions, handles.signal, stack
        )
        loops = Loops()
        stack.push_async_callback(loops.stop)
        outbox = Outbox(handles.sessions, handles.vault, builders.read_box_mailbox(handles.settings))
        stack.push_async_callback(outbox.drain)
        key_cache = KeyCache(handles.sessions, handles.signal)
        loops.start(accounts_tasks.hear_revocations.bind(key_cache, handles.signal))
        roster, offering = await builders.build_fleet(handles, feeds, loops, stack)
        sessions, vault = handles.sessions, handles.vault
        prompts = Prompts()
        alerting = Alerting(logs, outbox, handles.settings.address)
        live = await builders.build_live_side(handles, stack, (log_store, logs, feeds, prompts), offering, alerting)
        threads = await builders.build_threads(live, stack)
        loops.start(live_tasks.reap.bind(live))
        loops.start(live_tasks.adopt.bind(live))
        loops.start(live_tasks.read_inboxes.bind(live, threads, partial(flows.receive_mail, sessions)))
        live.calls.tell_when_gone(stranded.GONE_AFTER_S, partial(stranded.hand_on_cut, live, app.state.closing))
        loops.start(alerts_tasks.sweep_newborns.bind(sessions, alerting, list_ended_calls))
        sip_names = builders.read_sip_names(handles.settings)
        loops.start(telephony_tasks.rebuild_sip.bind(Owed(), sessions, vault, handles.servers, sip_names))
        loops.start(alerts_tasks.post_alerts.bind(sessions, vault, handles.http))
        loops.start(flows_tasks.wake_runs.bind(sessions))
        loops.start(flows_tasks.tick_schedules.bind(sessions))
        harness = await builders.build_harness(handles, live, signer, roster, stack)
        loops.start(evals_tasks.renew_leases.bind(harness.runner))
        loops.start(evals_tasks.take_up_comparisons.bind(partial(take_up_left, harness)))
        # A spoken simulation's caller is a row some process claims. Every gateway settles what a
        # process cannot (a call that never began ended, a caller its process left taken up); and with
        # no callers service, each gateway plays what it can on time itself, cut when it stops.
        loops.start(evals_tasks.settle_callers.bind(partial(settle, harness)))
        if not handles.settings.callers_service:
            callers = builders.build_callers(handles.settings, harness.playing)
            stack.push_async_callback(callers.stop, 0.0)
            loops.start(evals_tasks.claim_callers.bind(callers))
            loops.start(evals_tasks.say_callers.bind(callers))
            loops.start(evals_tasks.watch_the_clock.bind(callers))
        loops.start(hosting_tasks.count_serving.bind(sessions, live.sockets))
        codes = builders.build_codes(handles, logs)
        # The agents built in Studio: held off the lifespan, by the loop's first look, so the gateway answers
        # before a box's worth of them is registered. What one says of itself is asked by the harness.
        app_sockets = live_service.AppSockets(live, threads, codes.claim_heard)
        holder = studio.Holder(app_sockets, sessions, vault, studio.Fetcher(handles.http, handles.resolve))
        stack.push_async_callback(holder.close)
        loops.start(studio_tasks.follow_changes.bind(holder, handles.signal))
        loops.start(studio_tasks.look_at_agents.bind(holder))
        harness.describers.add(studio.StudioAgents())
        appends = Appends()
        yield State(
            handles=handles,
            closing=app.state.closing,
            loops=loops,
            outbox=outbox,
            key_cache=key_cache,
            login_codes=LoginCodes(sessions, vault),
            pairings=Pairings(sessions, vault, handles.signal),
            clients=Clients(handles.http, vault),
            connections=Connections(sessions, vault),
            sign_ups=SignUps(sessions, vault, accepting=handles.settings.signup),
            newcomers=Newcomers(sessions, vault),
            oidc=Oidc(handles.http, sessions, vault),
            password_throttle=PasswordThrottle(sessions),
            sign_in_attempts=AttemptThrottle(sessions, SIGN_IN_TRIES),
            turnstile=builders.build_turnstile(handles),
            samples=AttemptThrottle(sessions, SAMPLES_A_MINUTE),
            transcriptions=AttemptThrottle(sessions, TRANSCRIPTIONS_A_MINUTE),
            extraction_runs=AttemptThrottle(sessions, EXTRACTION_RUNS_A_MINUTE),
            roster=roster,
            offering=offering,
            sip_names=sip_names,
            writer=writer,
            log_store=log_store,
            relay=relay,
            feeds=feeds,
            logs=logs,
            agent_owners=log_store,
            recordings=builders.build_recordings(handles.settings, handles.http),
            prompts=prompts,
            live=live,
            appends=appends,
            holders=live.holders,
            agents_held=live.holders,
            threads=threads,
            whatsapp_threads=threads,
            alerting=alerting,
            vendor_health=live.health,
            signer=signer,
            visits=signer,
            codes=codes,
            harness=harness,
            simulations=ChatSimulations(harness),
            pages=hosting.Pages(),
            studio=holder,
            collectors=(
                platform.ProcessMetrics(handles.engine, sessions, loops),
                live_service.LiveMetrics(live, appends),
                fleet.FleetMetrics(roster, sessions),
            ),
        )
