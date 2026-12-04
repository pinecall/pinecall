# Changelog

All notable changes to `@pinecall/room`. The format is
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); version numbers and tags are the
maintainer's call.

## 0.11.58 — onEnd reads the conversation, and a written conversation closes after five quiet minutes and opens on the agent's state (2026-12-04)

- Released with the SDKs: nothing of this package changed.

## 0.11.57 — an app's flows run on a cron, a flow writes on WhatsApp inside the 24 hours, and the web chat says what the agent is doing (2026-12-02)

- A `tool.call` read with a call's own token names the tool alone: it reads with `arguments` empty, in place of
  being unreadable.

## 0.11.56 — a note left while a call runs reaches the agent's prompt at once (2026-11-30)

- Released with the SDKs: nothing of this package changed.

## 0.11.55 — a flow reads an email: a model reads it with no agent, a key is seen once, and a note waits for the person's next conversation (2026-11-30)

- Released with the runtime: nothing of this package changed.

## 0.11.54 — Messenger and Instagram are channels an agent answers; a WhatsApp template from every surface, its words opening the conversation (2026-11-27)
- A call's `channel` may be `messenger` or `instagram`.

- **One visitor, every conversation.** `mint` answers `visitor_token`, the visitor a browser is for a year, and takes it
  back as `visitor`: every conversation that browser opens is filed under one contact. `browser` (read with the new
  `browserOf(headers, socketAddress)`) tells the gateway the visitor's address and User-Agent, and the console shows
  their country and browser. A page Pinecall hosts gets both by itself, from a cookie of its own name.

## 0.11.53 — a benchmark of your agent from one command: spoken calls placed by a callers service, a report that plays every call, and a gate for CI (2026-11-26)

- Released with the runtime: nothing of this package changed.

## 0.11.52 — the callers an agent is tested with live in its test folder, beside its goldens; one Calls page lists every conversation (2026-11-19)

- Released with the runtime: nothing of this package changed.

## 0.11.51 — live is somebody on the line and never a written conversation; Emails is a page of its own, with a mailbox's server and the org's template in an agent's channels (2026-11-19)

- Released with the runtime: nothing of this package changed.

## 0.11.50 — an agent answers email, each thread its own conversation, its replies set in the org's layout (2026-11-19)

- **The wire knows the channel `email`**: a call's `channel` may say it.

## 0.11.49 — a flow writes to somebody by SMS, and an open written conversation reads as open (2026-11-18)

- Released with the runtime: nothing of this package changed.

## 0.11.48 — an agent writes first by SMS, and a person's message on a thread reaches the contact (2026-11-18)

- Released with the runtime: nothing of this package changed.

## 0.11.47 — an agent says the languages its callers speak, a channel takes the agent's own words, and a stop word ends the conversation on any gateway (2026-11-18)

- Released with the runtime: nothing of this package changed.

## 0.11.46 — a contact who texts STOP is written to no more, a written conversation opens on the one before, and the audio of an MMS is heard (2026-11-18)

- **`call.summary` says an SMS conversation's segments**: `sms_segments` and `sms_lent`.

## 0.11.45 — a number answers the phone, WhatsApp and SMS at once, and SMS comes through Twilio (2026-11-18)

- **The wire knows the channel `sms`**: a call's `channel` may say it.

## 0.11.44 — a WhatsApp number of your own Meta app is heard and says where each reply stands, a simulated caller rings by phone, and a restarted process keeps its line (2026-11-18)

- **The wire knows `message.status`**: where a WhatsApp reply stands (`sent`, `delivered`, `read`, `failed`), an
  event of the call's log a room may be handed.

## 0.11.43 — a Mac's own Ollama keeps its models, a Studio agent with no tool answers, and a failed release is said first (2026-11-17)

- Released with the runtime: nothing of this package changed.

## 0.11.42 — a machine of your own sets up from nothing, a refused call says why, and the night's retention runs again (2026-11-17)

- Released with the runtime: nothing of this package changed.

## 0.11.41 — the CLI answers in colour, an assistant connects by an address, and a dead worker's call goes on (2026-11-16)

- Released with the runtime: nothing of this package changed.

## 0.11.40 — a call hears the nearest voice, a simulated television is a real one, and a caller stops the agent by a model's word (2026-11-15)

- Released with the runtime: nothing of this package changed.

## 0.11.39 — a terminal signs in again, a phone put down ends its call, and the console's call list is one row per call (2026-11-13)

- Released with the runtime: nothing of this package changed.

## 0.11.38 — a page's chat is written, a visitor keeps the conversation from page to page, and an app of one agent is one row (2026-11-13)

- Released with the runtime: nothing of this package changed.

## 0.11.37 — an app's own page dictates, the widget's header is a menu, and a page going away ends its call (2026-11-13)

- **`hosted().dictation(language)`**: one dictation into a field of a page Pinecall serves for an app,
  asked of the page's own `POST /pinecall/dictation` past its captcha. `<pinecall-widget>` takes it as its
  `dictationProvider`.

## 0.11.36 — a Python app names its agents by slug, and Brightside Dental is an example in every language (2026-11-13)

- Released with the SDKs: nothing of this package changed.

## 0.11.35 — a judge reads what the platform said as the platform's (2026-11-13)

- Released with the runtime: nothing of this package changed.

## 0.11.34 — the overflow promises a call back only where one is asked (2026-11-13)

- Released with the runtime: nothing of this package changed.

## 0.11.33 — a tool's answer follows what its app said, and the overflow speaks the agent's language (2026-11-13)

- Released with the runtime, the CLI and the SDKs.

## 0.11.32 — a passed call is answered at once, and the doctor reads a cluster (2026-11-12)

- Released with the runtime, the CLI and the SDKs.

## 0.11.31 — a voice app, and @agent says what an agent is (2026-11-12)

- **`hosted()`**: the `tokens` and `expect` of a page Pinecall serves for an app, asked of the page's own name
  (`/pinecall/token`, `/pinecall/code`), the captcha solved first where the gateway asks for one.
- **The screen an agent draws**: `screenOf(state.log)` reads it, `<Screen screen parts>` (`@pinecall/room/react`)
  draws it with a component of the page's per part, and `TASK_GIVE` names the event a page answers a task with.
  `useRoom()` hands out `event`.
- **`dial()` takes what the call opens with**: `state`, `metadata`, `greeting` and `instruction`.

## 0.11.30 — an app is written whole in its class (2026-11-09)

- Released with the runtime, the CLI and the SDKs.

## 0.11.29 — an agent may bear silence, leave a voicemail, and name its own fallbacks (2026-11-09)

- Released with the runtime, the CLI and the SDKs.

## 0.11.28 — credits.exhausted carries the calls holding the seats (2026-11-05)

- **`credits.exhausted` carries `calls`**: the calls holding the org's seats when the calls-at-once limit refused;
  and its `quota` reads every quota the runtime refuses for (`hosted_apps`, `evals`, `simulations`, `budget_usd` were
  missing, so an entry for one of them did not parse on the page).

## 0.11.27 — released with the CLI's tilde (2026-11-04)

## 0.11.26 — released with the CLI's output review (2026-11-04)

## 0.11.25 — agent.waiting read, and a voice of the page's own (2026-11-04)

- **`agent.waiting` is read.** The runtime writes it, in the public projection, when the agent's turn is over:
  every sentence of the reply played, every tool it called run. The wire parses it; a page that must not speak
  over the agent reads it from the log.

- **A voice of the page's own**: `room({ voice })` publishes the track the page hands back as the microphone in a
  spoken call, and never asks for the microphone; the page plays into it what the agent is to hear.

## 0.11.24 — released with the dot's marked walk (2026-10-25)

## 0.11.23 — released with the dot's smaller face (2026-10-25)

## 0.11.22 — released with the dot's fix for phones (2026-10-25)

## 0.11.21 — released with the tutor's walks (2026-10-25)

- **`event(name, data)` tells the agent what the visitor did on the page**: `{name, data}` on
  `pinecall.event`, for the agent's `onEvent`. It rejects outside a live room, as `send()` does.
- **`onUi(data)`**: what the agent puts on the screen with `call.send("pinecall.ui", data)` reaches
  the page.
- **`state.voice`** is the element the agent's voice plays in during a spoken call: its microphone track,
  never the hold melody published beside it, which plays too.
- **A log read with the call's own token folds whole.** The gateway answers that reader with the public
  projection, which leaves the envelope's `agent` and `call` out, and several fields of the call's entries;
  the wire refused every entry, so `log` stayed empty and the karaoke had no words. The fields the projection
  leaves out are optional, the state keeps what it knew, and `test/fixtures/golden-call-log.public.json`, the
  runtime's own projection of its golden log, folds with nothing unreadable.
- The room's types moved to `src/surface.ts`. The surface is unchanged.

## 0.11.20 — released with the runtime's live readers (2026-10-24)

- Nothing of `@pinecall/room` changed: published at 0.11.20 with every other package.

## 0.11.19 — released with the CLI's reload on save (2026-10-23)

- Nothing of `@pinecall/room` changed: published at 0.11.19 with every other package.

## 0.11.18 — released with the runtime's settings fixes (2026-10-23)

- Nothing of `@pinecall/room` changed: published at 0.11.18 with every other package.

## 0.11.17 — the ticket's real ceiling (2026-10-23)

- **`MintOptions.ttl_s` says the gateway's real ceiling**: past a day it is cut to a day, where the comment
  said 600 s. (found by the 2026-10-23 eval, K note)

## 0.11.16 — the wire knows a hook's cause and the call's metadata (2026-10-23)

- **The wire's `StateCause` knows a `hook` kind**, as the runtime writes it for `onCall` and `onMemory`, and
  `call.started` carries `metadata`. (found by the 2026-10-23 eval, B B4, K F6)

## 0.11.15 — released with every other package (2026-10-23)

- Nothing of `@pinecall/room` changed: published at 0.11.15 with every other package.

## 0.11.14 — released with every other package (2026-10-23)

- Nothing of `@pinecall/room` changed: published at 0.11.14 with every other package.

## 0.11.13 — released with every other package (2026-10-23)

- Nothing of `@pinecall/room` changed: published at 0.11.13 with every other package.

## 0.11.12 — released with every other package (2026-10-23)

- Nothing of `@pinecall/room` changed: published at 0.11.12 with every other package.

## 0.11.11 — released with every other package (2026-10-23)

- Nothing of `@pinecall/room` changed: published at 0.11.11 with every other package.

## 0.11.10 — released with every other package (2026-10-22)

- Nothing of `@pinecall/room` changed: published at 0.11.10 with every other package.

## 0.11.9 — released with every other package (2026-10-22)

- Nothing of `@pinecall/room` changed: published at 0.11.9 with every other package.

## 0.11.8 — `leave()` says the hang-up at the gateway's door

- **`leave()` says the hang-up at the gateway's door.** The hang-up published on the room's data
  channel was lost with the seat that left the same instant, and the call waited five minutes for a
  visitor who had hung up: its cost and its score came five minutes late. `leave()` now posts
  `/v1/calls/{call}/hangup` with the call's own token first, `keepalive`, and the call ends at once;
  the data channel still says it after, for a gateway of the version before.

## 0.11.7 — released with every other package

- Nothing of the room changed: published at 0.11.7 with every other package.

## 0.11.6 — released with every other package

- Nothing of the room changed: published at 0.11.6 with every other package.

## 0.11.5 — released with every other package

- Nothing of the room changed: published at 0.11.5 with every other package.

## 0.11.4 — released with every other package

- Nothing of the room changed: published at 0.11.4 with every other package.

## 0.11.3 — released with every other package

- Nothing of the room changed: published at 0.11.3 with every other package.

## 0.11.2 — released with every other package

- Nothing of the room changed: published at 0.11.2 with every other package.

## 0.11.1 — released with every other package

- Nothing of the room changed: published at 0.11.1 with every other package.

## 0.11.0 — released with every other package

- Nothing of the room changed: published at 0.11.0 with every other package.

## 0.10.1 — released with every other package

- Nothing of the room changed: published at 0.10.1 with every other package.

## 0.10.0 — one repository, one version

### Changed
- Published from [pinecall/pinecall](https://github.com/pinecall/pinecall) with every other
  Pinecall package, at the one version they all carry from here on. Nothing a page
  imports changes.

## 0.1.5 — a conversation resumed, and a hang-up said

### Added
- **A conversation is resumed.** `mint(key, {…, resume})` sends a kept `resume_token` to
  `POST /v1/tokens`, and `Minted.resume_token` is the one to keep next; `room({tokens})` hands the
  kept token to `tokens(scope, resume)`, `start(mode, resume)` opens it, and `state.resume` holds the
  token of the conversation open. While the call still waits for the visitor it is the same call;
  later it is a new one whose agent opens on what was said. Needs runtime 0.1.49.

### Changed
- **`leave()` hangs up.** The seat says so on `pinecall.hangup` before it leaves, and the call ends
  at once. A page closed or reloaded says nothing, and its call waits five minutes for it.

## 0.1.4 — the wire of its own, in dollars

### Changed
- **The wire is the package's own.** The package keeps the runtime's wire it speaks in
  `src/wire/` (the shapes, the reducer), held to the runtime's golden log; `zod` is a dependency
  of its own. Nothing a page imports changes.

## 0.1.3 — the visitor calls, and the page follows

### Added
- **The visitor calls the agent, and the page follows that call.** `expect(key, {url, agent,
  ttl_s?, log?})` in `@pinecall/room/server` asks `POST /v1/codes` for a four-digit code, the
  agent's number and a token that reads that code. `room({expect})` and `byPhone()` show them
  (`phase: "expecting"`, `state.code: {code, number, expiresAt}`), ask the gateway until a call
  claims the code, and follow the claimed call live from its log. An expired code fails with
  "the code expired: ask for another"; a `5xx` is asked again; `leave()` stops the asking.
  `useRoom` hands back `byPhone`.
- Needs a gateway that answers `/v1/codes`.

## 0.1.2 — the log without a relay

### Added
- **The page reads its call straight from the gateway.** `mint()` and `dial()` answer a
  `log_token` — one call's log, state and recording, for four hours, opening nothing else — and
  take `log: "public" | "tenant"`, the projection it reads through. `room()` follows
  `GET /v1/calls/{call}/events` with it (`gateway`, `https://box.pinecall.io` unless said), and
  `state.recording` is where the recording plays from. Your server keeps no list of the calls it
  opened, so restarting it touches no call.

### Changed
- **A `5xx` is asked again, not the end.** A proxy answering 502 while the gateway behind it
  restarts was read as a refusal and the page stopped following the call — every deploy froze
  the transcript while the call went on. A `5xx` now backs off and resumes from the last entry
  read, like a dropped stream; a `4xx` still ends it.
- **`log` is optional**: the relay is for a page that must not reach the gateway itself.
- Needs a gateway that answers `log_token` (the runtime of 2026-09-24).

## 0.1.1 — karaoke

### Added
- **What is being said right now.** `useKaraoke(state.entries)` in `@pinecall/room/react` splits
  the agent's reply in progress into what has sounded and what is still to come, by the second each
  word is spoken at; `sayingOf`, `soundedBy`, `litAt` and `joined` do the same without React. The
  visitor's words as they are heard were already `state.log.live.user`; the README now says so.

## 0.1.0 — the room (2026-09-23)

### Added
- **`room(options)`**: one store for one conversation — talk, chat, or "call me" — with the seat
  and the call's log joined. The log is followed from its first entry, before the seat is joined;
  a dropped stream resumes from the last entry read; the log is read after the seat closes until
  the score, or `linger`.
- **`@pinecall/room/react`**: `useRoom` (one room per mount, the latest options, closed on
  unmount, StrictMode included) and `useStore`.
- **`@pinecall/room/server`**: `mint`, `dial` and `GatewayRefused`, for the tenant's server.
- **`rowsOf`, `knownBy`, `brief`**, moved from bc-v3; a tool row carries `raw`, its arguments and
  output as they are.

### Fixed, against the hook this replaces
- A room that closes from the other side ends the call and no longer leaves the log open forever.
- A mint that fails no longer leaves an earlier call's log open.
- `start` reads the phase the store has now, not the one it closed over.
