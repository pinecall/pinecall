# The gateway API

Every endpoint a tenant's own code may knock at, and what comes back. The `pinecall` package speaks
exactly these endpoints, so an app written against this page in any language is a first-class client.
The operator's half is [operator-api.md](operator-api.md); who a key is, [../multi-tenancy.md](../multi-tenancy.md);
every endpoint in one table, [every-door.md](every-door.md).

## The shape of it

One gateway serves both environments, production and the sandbox, at `/v1`, and beside it the console at
`/` and the widget at `/widget/pinecall-widget.js`, the one answer carrying
`Access-Control-Allow-Origin: *`. The console's page and its assets are framed by nobody
(`frame-ancestors 'none'`, `X-Frame-Options: DENY`), kept on HTTPS (`Strict-Transport-Security`),
read as served (`nosniff`), and tell another site its origin alone (`strict-origin-when-cross-origin`). The API's own description is public too, `GET /v1/docs` and
`/openapi.json`: every endpoint and every body, none of them a secret. Three kinds of connection:

| | what it is | who opens it |
|---|---|---|
| **HTTP** | read a log, mint a token, push knowledge, set a knob | your backend, with the org's key |
| **`WS /v1/apps`** | the app socket: your process **holds an agent** and answers its tool calls | your backend, with the org's key |
| **`WS /v1/chat`** · a LiveKit room · a phone · WhatsApp | one caller, one call | a caller |

The log is the truth: everything that happens to a call is an entry with a `seq`, written before
control returns, and every endpoint that shows a call shows those entries.

```
Authorization: Bearer <key>             every door, HTTP and WebSocket alike
pinecall-env: production | sandbox      the world a person's key acts in (the sandbox when unsaid)
```

**A key opens what its scopes say**, and every tenant endpoint names what it asks for: one scope,
or any one of a few (`app · fleet`), and for a few endpoints two at once (an agent's kill,
`team` and `app`; a verb, `supervise` beside `calls` or `fleet`), each in [every-door.md](every-door.md):
`403 this key does not open knowledge: it opens calls · evals`. A server's key holds `app` ·
`calls` · `talk` · `knowledge` · `evals` and lives in the one environment it was made for; a person's key
holds their role's scopes and names the environment per request, production only with production access,
read from their row on every request ([people.md](people.md)). `pinecall-corner: <member id>` answers an
HTTP endpoint in a colleague's sandbox scope, for a key that opens `team` and `app`.

`fleet` is the platform's own workers', one key per environment, and it acts for one call at a time. A request
that names a call, in its path or as `?call=`, acts in the scope that call's head row keeps, and in
no other: a `?org=&env=&holder=` that disagrees is `404`, and so is a call nobody opened yet. A call
a dial placed is opened by the worker only in the scope the dial wrote. Before its call is opened, a
worker asks in the scope its dispatch named, `?org=&env=&holder=` (the agent's routes, declaration,
stages and hold audio, whether a ring is a developer's). It reads a call's events, state and
recording without naming a scope, a call of its own environment once opened; it reads no agent's log, no
org's floor and no list of calls. The overflow's `POST /v1/callbacks` names the call it answered, and
the agent must be that call's org's.

**The one exception to the header** is `?token=`, because an `EventSource` cannot set one: only a
token of ours for one call (a page's `log_token`), never an API key, since a URL ends up in an access
log. A key there is `401 a log is read with a key, or with a token of that call`.

**Refusals** are `{"detail": "…"}` under the status, and the sentence names the fix: `401` no key, or a key that opens nothing (revoked, mistyped, another deployment's: the sentence says sign in again or mint one, and never which);
`403` a key that does not open the endpoint, or another environment's; `404` a thing that is not there, and
another org's call, whose existence is nobody else's business; `409` a request that disagrees with
what is stored; `400` or `422` a body that is not the shape; `413` a body over 32 MiB, more than
any endpoint takes, refused as it streams in (a webhook, which carries no key, before its
signature is read: LiveKit's over 4 MiB, Meta's over 1 MiB); `429` a quota, the org's dial guards
([numbers.md](numbers.md)), or an endpoint that runs a model past its minute's pace (120 caller
lines and 6 memory extraction runs of 50 cases at most, per org; 30 voice samples and 30 voice
notes or dictations, per key); `502` a vendor or a
carrier that did not answer, in its own words; `503` the request was right and this deployment cannot
honour it, or not now: a database too busy to answer within its timeouts is a `503` to retry, and the
one `503` that says when (`Retry-After: 1`). A
socket closes with **4000 plus the status** it would have answered over HTTP (`4404` for a name nothing answers to, `4403` for a scope the key lacks) and the sentence. A key past its expiry is `401` saying
when it expired, never the silence of a key nobody made.

## 1. Your own app: `WS /v1/apps`

An app is a process that holds an agent: it declares what the agent is, receives every entry of
every call the agent takes, and answers the tool calls the model makes. It binds no port; the
socket is outbound. Commands go up, entries come down, one JSON object each.

| command | what it does |
|---|---|
| `agent.register` | this socket speaks for this agent (`routes`, `sdk`, `host`, `takes_unclaimed`, `answers_dev`); answers `agent.registered` with this socket's `app` id |
| `agent.configure` | what the agent is: tools, language, the prompt's layout, the state fields it declares, and what it runs on (vendors, voice, greeting, hang-up, memory, bases) when the class declares it; a declared setting wins over the environment's, [settings-api.md](settings-api.md) |
| `ping` | `pong` with the gateway's clock |
| `agent.drain` | this process is leaving; [a-deploy-never-cuts-a-call.md](a-deploy-never-cuts-a-call.md) |
| `dev.answer` | the answer to a console's `dev.request`, by its `id`: [dev-verbs.md](dev-verbs.md) |
| `call.dial` | refused here (`no_handler`): a call is placed at `POST /v1/agents/{slug}/dial` |

`takes_unclaimed: false` makes a process a console: it holds the agent but is never handed a call
that named no app. `answers_dev: true` makes it the one the console's directory verbs go to
([dev-verbs.md](dev-verbs.md), "Which process answers"). Several sockets may hold one agent; a call goes to the one it names or to the
newest that takes unclaimed calls. In the sandbox an agent is held per person: two developers each
run the same slug and reach their own. The same slug in production and the sandbox is two agents.

When a call opens the socket receives `call.ringing` or `call.dialing`, `call.started`, then every
entry of the call through `call.score`. The call-scoped commands carry `"call": "<id>"`:

| command | when |
|---|---|
| `session.configure` | a declaration for this call only, before the first turn |
| `state.set` | the app's state changed, and this is all of it; `state.changed` is written and the prompt re-rendered |
| `prompt.set` · `tools.set` | one named block of the prompt, whole; the tools the model may see now |
| `agent.say` · `agent.reply` | say these words; make the model speak now, guided by an instruction the caller never hears |
| `call.event` · `call.log` | a fact from your backend (`event.received`); a line of your own (`custom`) |
| `call.hangup` | end the call |
| `call.transfer` · `call.attention` · `call.hold` · `call.unhold` · `call.mute` · `call.unmute` · `call.dtmf` · `call.callback` | the line: [the-line.md](the-line.md) |
| `call.opt_out` | the caller asked never to be called again: their number joins the org's do-not-call list |
| `room.invite` · `room.send` · `participant.mute` · `participant.remove` | the room: bring somebody in, push a payload to a browser, silence or put out a participant ([../wire/commands.md](../wire/commands.md)) |
| `call.claim` | the caller said a page's code: [codes.md](codes.md) |
| `tool.result` | the answer to a `tool.call`, by its `call_id`: an `output` or an `error`, never both |

**A call's first request waits for its app.** An app answers `call.started` with what the call opens
with: the prompt's blocks, then `tools.set`. Until that first `tools.set` arrives, no request of the
call is sent to its model: a caller's turn, a greeting the model improvises or an `agent.reply` asked
for meanwhile is held, 8 seconds at most, and then goes on with whatever prompt there is. So an app
that writes this protocol itself ends its opening on `tools.set`, as every SDK and Studio do, even
with no tool to name (`{"tools": []}`). A call taken up again in the middle of its conversation waits
for nothing.

A refusal (`error`, with the command's `type` and `id`) and a `pong` land on the agent's log only
when this socket holds that agent; a frame naming any other slug, or no JSON at all, is answered
down the socket alone (`seq: 0`) and the socket stays. A `tool.result` answers a call of an agent
this socket holds, in its own org.

The prompt has three regions, in this order: the static blocks (cached by the provider), the
history, and the dynamic blocks at the end. The default layout is `identity`, `knowledge`, `tools`
before the history and `view` after it. A spoken call runs in a worker; the tool round trip is the
same from your side. The smallest app that works: [the-smallest-app.md](the-smallest-app.md). What
only the process in the agent's directory can do: [dev-verbs.md](dev-verbs.md).

## 2. Callers

| endpoint | the caller |
|---|---|
| `WS /v1/chat?agent=<slug>` | text: send `{"text": "…"}`, receive the call's entries; `{"hangup": true}` ends the call, then closes the socket with `the call ended: caller_hung_up`, and an agent that may hang up ends it the same way after its last reply, `the call ended: agent_hung_up`; `app=`, `contact=`, `caller=`, `persona=` (the call is a simulation, admitted before it opens as `POST /v1/simulations` is: a persona nobody wrote is `404`, past the org's `simulations` is `429` with `credits.exhausted` on the agent's log, a caller on a vendor nobody keyed is `503`, and a refused call is never opened or counted), `played_by=` (a JSON object `{llm?, tts?, voice?}`: who plays the persona this run, over its own, as `POST /v1/simulations` takes it; the model that plays is kept with the call, as its run's `played_by`), `state=` (a JSON object, 16 KB at most: the state the call opens in, carried on its `call.started`), and `call=` to take up a call whose gateway restarted |
| `POST /v1/tokens` | web voice: [tokens.md](tokens.md) |
| a phone number | a route to the agent: [numbers.md](numbers.md) |
| `POST /v1/codes` | a phone call tied to a page: [codes.md](codes.md) |
| `POST /v1/calls/{call}/hangup?token=` | the caller's own hang-up, said with the call's token (`log_token` or `participant_token`) as the page leaves: the call ends at once as `caller_hung_up`, `202`. From any page, with `keepalive`. A key is `403`: it ends a call with the verb `end`; a call nobody runs is `404`, one over `409` ([tokens.md](tokens.md)) |
| WhatsApp | [whatsapp.md](whatsapp.md) |
| SMS | a route to the agent on the channel `sms`: [numbers.md](numbers.md), "SMS" |
| Email | a mailbox of the org's, its address routed on the channel `email`: [email.md](email.md) |
| Messenger · Instagram | a Facebook Page of the org's and its linked Instagram account, routed on `messenger` and `instagram`: [messenger.md](messenger.md) |
| `POST /v1/agents/{slug}/dial` | a call the agent places, past the org's dial guards: [numbers.md](numbers.md) |
| `POST /v1/agents/{slug}/text` | an SMS or an email the agent sends first, past the same guards: [numbers.md](numbers.md), "SMS", and [email.md](email.md), "The agent writes first" |
| `POST /v1/agents/{slug}/template` | a WhatsApp template the agent sends first, which the sandbox answers and never sends: [whatsapp.md](whatsapp.md), "The agent writes first" |

When every worker is full the token endpoint answers `503` and a page offers a call back:
`POST /v1/callbacks {agent, channel, number, call?}` writes `callback.requested` on the
agent's log; `GET /v1/callbacks?agent=&after=` lists them for your app to dial, each in the environment of
the call it names: the sandbox's key lists the sandbox's, production's lists production's.

The worker's endpoints (`POST /v1/calls`, `/events`, `/entries`, `/sealed`, `/tools`,
`/remember`, `/recording/key`, `/commands`, `/judging`, `/done`) belong to whoever opened the call: the fleet's key
for a call the fleet's worker opened, an org's `app` key for one its own worker opened, nobody
for a written call, which the gateway runs itself. `POST /v1/calls` carries the test room's own voice and
models the worker runs the call on (`tuning`, its dispatch's), so the call opens as it runs: the platform's
first words in that language, and the identity the job's agent sits in the call's room under (`seat`):
an open of a call that was opened already is the same call, answered again, unless another agent
sits in its room, which is a second job of a room rung twice and is answered `410`, the call left to
the job that opened it. Another key is answered `404`; so is a
`/reopened` (a call the gateway forgot, served again) outside the call's own scope. `/taken-up` is
asked by the worker sent into the room of a call whose worker went away, before it joins: it answers
`{opening, medium, started_at, history, written, taken_up}`, what the call was opened with, its turns
and its tools' calls and answers, and where its log's count stands; `410` when the room holds an agent
already or no caller, when another worker took the call up at the same moment, or while a gateway is
sealing it; `409` for a call that never started or has ended. That worker sends `taken_up`
with its seal, and the seal of the worker the call was taken from is answered `410`. `/lookup`,
`/carried` and `/extract` are the exceptions: the agent's own process asks them of a call it serves,
whoever opened it, so they take the org's `app` key in the call's environment, and the fleet's.
`/lookup` searches the agent's knowledge (the framework's `knowledge.search`). `GET /carried` answers
`{state}`, the agent's state as the call this one carries on ended (empty for a call of its own, or
one that carries on another agent's), which the SDK opens a written call on before its start hook.
`POST /extract {schema, instructions?, model?}` has a model read the call's conversation, the calls it
carried on included, into the object the JSON Schema says, as a flow's `extract` step does
([flows.md](flows.md)): it answers `{data}`, or `{data: null, refused, message}`, and what the model
spent is metered as one written turn, under the agent as its app, `onEnd` as its flow and the call as
its run; an end hook asks it before the seal, and a sealed call answers `409`. What the
gateway writes on a log itself — `call.ringing`, `call.dialing`, `call.attached`,
`call.claimed`, `call.summary`, `call.score`, `evals.spent`, `memory.ops`, `docs.sources`,
`log.gap`, `log.caught_up` — is refused `403` at
every append endpoint, the fleet's included: the summary and the score are the gateway's own words.
`POST /v1/calls/{call}/done` is a worker's session saying the app held by the call ran its end hook (the
app's `call.done`) and what it wrote was sent: the seal waits for the app, up to `END_HOOK_WAITED_S`
(30 s), and only for an app that said `says_done` when it registered, then reads the log again and
judges it, so the judges read what the hook logged after the call ended, and writes `call.score`.
The two entries the gateway reads back to end a call, `call.started` and `call.ended`, are read where
they are sent, at `/events`, at `/entries` and on its WebSocket: one that does not fit its shape
(a `call.started` with no `caller`, for one: `null` is an answer, absent is not) is refused `400`
naming the field, and a batch is taken whole or refused whole. A call whose log holds one that
predates that refusal is sealed all the same, as one that never wrote it.

## 3. Reading a log

`GET /v1/calls/{call}/events` answers a page of JSON, `{entries, live, next}`, or with
`Accept: text/event-stream` the same entries as a stream that ends where the log does, at
`call.score`. `after` is the cursor (a reconnecting `EventSource` sends `Last-Event-ID`; the higher
wins), `limit` up to 500, `types` a comma list (the entries a stream ends or catches up on —
`call.ended`, `call.score`, `log.caught_up`, `log.gap` — pass it always), `durable=1` drops the
ephemeral entries, `token` a page's log token. `next` is the last seq the page read, so a filtered page still moves you on. The
SSE frames are `id: <seq>`, `event: <type>`, `data: <the entry>`, a `: ping` every 25 s.

A reader may watch before there is anything to read. A call id no worker has opened yet reads as
an empty log to any key, so a backend that minted a token can tail the call it names before the
caller arrives; a call id is random, and nothing is in it until its org's worker opens it, after
which only its org reads it (`404` to anyone else). An agent's own log is read once the org has held
the slug, and resumes from `after` or `Last-Event-ID` as a call's does; a slug the org never held is
`404`, as every endpoint of an agent answers a name typed wrong. In the sandbox its `agent.*` entries
are ephemeral (a laptop registers again on every restart): a reader following it sees them, a page
read later does not.

| endpoint | |
|---|---|
| `GET /v1/agents/{slug}/calls` | an agent's own log: registrations, declarations, errors, and every entry about the agent rather than a call ([../wire/events.md](../wire/events.md), scope `agent`) |
| `GET /v1/calls/{call}/state` | the call reduced |
| `GET /v1/calls/{call}/recording` | the audio, seekable; a written call keeps none. It is kept sealed ([../security/private-values.md](../security/private-values.md)) and answered as recorded |
| `GET /v1/agents/{slug}/sessions` · `GET /v1/sessions` | one line per call, newest first, in the reader's scope: `limit` 1 to 200 (20 unless asked), `agent`, `channel`, `medium` (`voice`: the calls had by voice alone, a phone call or a web call once its room opened; `text`: the written ones alone), `tests` (`false` leaves out a golden's runs and a simulated caller's calls; `true` lists them alone), `q` (words of the call), `before`, the `next` the page before answered, for the page below it, and `holders` (`true`: each line also says whose copy took it, `holder` — a member's id, `""` the org's own — and `holder_name`), and `runs` (`true`: each line also says the test run it is one of, `run`, null for a call no run opened: a golden's call reads as a visitor's without it), and `spoken` (`true`: each line also says whether the call is had by voice, `spoken`: a phone call, or a web visit whose caller joined its room to talk; a website's chat opens a room too, and its caller joins on a `chat` seat, so it stays written), `visitors` (`true`: each line of a web call also says where its visitor was, `visitor {ip, user_agent, country}`, null on any other: [tokens.md](tokens.md), "One visitor, every conversation"); any other parameter is `422`. In the sandbox the reader's scope is their own copy and the org's; a key that opens a colleague's copy (`team` and `app`) lists every copy, or, looking at a colleague's (`pinecall-corner`), that one and the org's, and opens any of those calls |
| `GET /v1/calls/{call}/settings` | the exact settings the call was built on |
| `GET /v1/calls/{call}/prompt` | the exact prompt the call was told: `{call, blocks: [{seq, name, hash, chars, text}]}`, one per `prompt.changed` in order, each block's words as the org kept them under its hash the first time a gateway met them (a call's knowledge when it opened, an app's `prompt.set`), once per distinct text and never per call; `text` is null for a block nobody kept (a call from before they were kept). A key's read, never a page's token |
| `GET /v1/events` | the org's floor as it changes, in the environment the key acts in: agents registered and detached, calls ringing, starting and ending, sealed and judged (`call.summary` · `call.score`, with `data` empty), a person asked for and taken, an eval run changing (`run.changed`), a hosted app's release changing (`release.changed`), a tool of a call answering or failing (`tool.ran` · `tool.failed`) and a judge finding a sealed call broken (`judge.broke`), each with only its ids and names — the run and the release are read at their own doors, and the three of the calls carry no content: no arguments, output, error, reason or evidence, which are read off the call's log. `call.started` and `call.ended` carry their entry's data as the call's log holds it (who called, from where, why it ended), projected for the reader as the log is. `?types=a.b,c.d` keeps those types alone, as a log's stream takes it |

What each reader receives is its projection: [projections.md](projections.md).

### Erasing

The log is append-only: a trigger on `call_log` refuses every `UPDATE`, and every `DELETE` but
the one path below, which sets `pinecall.erasing` in its own transaction. An erasure deletes, in
one transaction, the log's entries and head, the private values sealed beside its entries, the
call's facts and tokens, the memories the call
taught, and the call's recording (its directory on the disk, its object in the recordings
bucket when the platform has one, and the key it is sealed under); then it writes one row of the org's trail, `{id, at,
what, subject, env, asked_by, calls, entries, memories, recordings}`. The dial ledger stays, and a
phone call leaves its detail record in `call_records` — the numbers, the direction, when it
started and ended, how it ended; no name, no words, no outcome — for a carrier's traceback, until
the nightly run forgets it, and every dial, 24 months on. A backup of the database taken before
the erasure still holds what was erased until the backup expires, which an answer to a data
subject says.

A sealed log is the database's word too, not only the gateway's: `call_log` refuses an entry on a
sealed log but its `call.score` (a judge scores a call again after its seal), and `call_log_head`
refuses opening a sealed log again. An erasure deletes, so neither stands in its way.

| endpoint | |
|---|---|
| `DELETE /v1/calls/{call}` | one ended call (`team`); `409` while it runs, `404` for a call the key does not read |
| `DELETE /v1/contacts/{contact}` | a contact in the key's environment (`team`): every call they were on (by `call_facts.contact`: the contact the call opened with, `call.started.caller.id`, else the number or visitor id it came from), every fact kept of them, every note an app left for them (`contact_notes`, by the contact as notes name it), what each reader had read of their thread; `409` while they are on a call |
| `GET /v1/org/erasures` | the trail, newest first (`team`) |

### Who read what

Every read of what a call or a contact left writes one row of the org's access log, once an hour
at most for the same reader, subject and kind; `reader` is the person's member id, or a server's
key id (`k_…`):

| what | subject | the endpoints |
|---|---|---|
| `log` · `recording` | the call | `GET /v1/calls/{call}/events`, `/state`, `/prompt`, `/recording` |
| `listen` · `supervise` | the call | a seat handed out, `POST /v1/calls/{call}/listen`, `/supervise` |
| `export` | the org | `GET /v1/org/export` |
| `memory` | the contact, the agent, or the org | `GET /v1/contacts/{contact}/memory`, `/v1/agents/{slug}/memory`, `/v1/memory` |

A visitor's token reading its own call and the fleet reading the call it serves write none. The
operator's reads off the platform (`pinecall-runtime sessions show|tail|recording`) and its tracebacks
(`pinecall-runtime traceback`, `GET /v1/ops/traceback`, one row in each org the lookup showed,
`what: traceback`, the number as subject) write rows with `reader: "operator"`. A row names what
was read, never what it said. The row is one statement the read waits on; one that cannot be
written is said in the gateway's journal and the read is answered all the same.
`GET /v1/org/reads?subject=` (`team`) answers `{reads: [{subject, what, env, reader, at}]}`,
newest first, of the key's environment alone (a person's `pinecall-env`), of one subject when named.

An org is erased whole by the operator: `DELETE /v1/ops/orgs/{named}`
([operator-api.md](operator-api.md)). The trail row outlives the org.

## 4. Watching and steering a live call

`POST /v1/calls/{call}/listen` and `/supervise` (`supervise`) mint a seat, a LiveKit token for one
call: listening is hidden and silent; supervising publishes a microphone and sends verbs.
`POST /v1/calls/{call}/verbs` takes one verb, `say`, `whisper`, `takeover`, `release`, `transfer`
or `end`, with the `supervise` seat or a key that opens `supervise` and `calls` (or `fleet`) as the bearer, and answers `202`; each lands in the log as
its own `supervisor.*` entry. A call with no room is steered the same way, less `transfer`. An open WhatsApp, SMS, Messenger or
Instagram conversation that no gateway runs at the moment (between two of the contact's messages, or after a deploy) is taken
up from its log by the gateway the verb reaches, as the contact's next message would be, and the verb goes to it; `404` is a
conversation over or no call at all.
`POST /v1/calls/{call}/stages` (`pipeline`; `app` with `{agent}`, for a call passed to a teammate) has one live call take the model and the voice its agent's
settings name now ([pipeline-api.md](pipeline-api.md)); a call nobody asks for keeps what it opened on.
Where a ring lands, a developer's own phone and the agent's line: `PUT`·`DELETE /v1/line/from`
(`{number, agent?}`: a call from the phone reaches the person's copy of that agent, or of the one the org holds,
at the box's test line or at a production number), `GET /v1/line/numbers` (`{calling, agent, test_line, numbers}`),
`GET`·`POST`·`DELETE /v1/agents/{slug}/line`.

## 5. What an agent runs on, knows and remembers

An agent's settings and its lexicon: [settings-api.md](settings-api.md). The pipeline and its hold
melody: [pipeline-api.md](pipeline-api.md). The knowledge bases and a contact's memory, and when a
call looks either up: [../retrieval/spec.md](../retrieval/spec.md). The vendors, the org's own
keys, the voices, and a voice note or a dictation said back as text: [provider-keys.md](provider-keys.md). The widget: [console-api.md](console-api.md).
An agent the platform runs itself, from sources the org uploads, and the org's secrets:
[hosting.md](hosting.md). An agent built in the console, which the gateway holds itself:
[studio.md](studio.md).

**What an app leaves for a contact.** A note is any JSON (16 KB at most) an app keeps for whoever writes or calls
from a number, an address or Meta's id of a sender, under a key of its own, for `for_s` seconds (90 days at most):
`PUT /v1/contacts/{contact}/notes/{key}` `{data, for_s}`, or a flow's step `note` ([flows.md](flows.md)). The
contact is named one way whoever wrote it: a number in E.164, an address lowercased. A call that opens with the
contact (the number or address that called, or the contact's id, phone or email) carries the notes that stand in
its `call.started` (`notes`); a note left or dropped while the contact is on a call reaches it at once as
`contact.noted`, once the note is committed, whichever gateway runs the call. The same key written again replaces
the note; `GET …/notes` lists what stands and `DELETE …/notes/{key}` drops one. Notes are data the agent's code
reads, never words of the operator's, and the public projection drops both. An erasure of the contact
(`DELETE /v1/contacts/{contact}`) takes its notes. The key is an app's (`app`) or one that keeps contacts
(`memory`).

## 6. Evals

The goldens, the replay and the judges, the simulated callers: [evals.md](evals.md).

What an app does around its calls, the events it is owed, its flows' runs and the crons that start them:
[flows.md](flows.md).

## 7. The org

People, keys, sign-in, sign-up, the org's provider and mailbox: [people.md](people.md). Numbers
and carriers: [numbers.md](numbers.md). Usage, insights, limits and judging:
[console-api.md](console-api.md).

The org's compliance settings are one row, replaced whole (`team`): `GET /v1/org/policy` answers
`{policy: {retention_days, calling_hours: {from, until} | null, per_number_day, consent_everywhere, disclosure, recording_notice, sms_stop_reply, sms_help_reply, sms_stop_words}, set_by, set_at}`
and `PUT /v1/org/policy` takes the policy. `retention_days` is how many days a sealed call is kept
before the nightly run erases it through the erasure path (§3); `null` keeps everything, which is
also an org nobody set. `calling_hours` and `per_number_day` are the org's outbound calling rules,
applied by destination at the dial ([numbers.md](numbers.md)): a `+1` number keeps the US hours and
three calls a day whatever the org sets wider, and a consent on file; `consent_everywhere` asks for
one for every country. `disclosure` and `recording_notice` are what a spoken call says before its
greeting, spoken by the agent's voice and logged as its first `turn.agent`: an outbound call opens
with `disclosure` — `null` is the platform's sentence in the agent's language (*"This is an
automated assistant calling on behalf of {org name}."*), `""` is none, anything else is said as
written — and every recorded spoken call, either direction, then says *"This call may be recorded."*
unless `recording_notice` is `false`. The platform's two sentences are said in the agent's main language:
written in the runtime for thirty-eight of them, and for any other written once by the box's own model
(the judge's, on the box's key) the first time a call in it opens, checked for its shape and kept in
the box's settings (`sentences/<code>`) for every call after; a model that does not answer within six
seconds leaves that call the English ones, and the next call asks again. A call nobody records says no notice; a written call says
neither. Both play in the sandbox too, so a test hears what a caller will. `sms_stop_reply`,
`sms_help_reply` and `sms_stop_words` say what a contact who texts STOP or HELP is told, and which
more words stop the messages ([numbers.md](numbers.md), "A contact who stops"). A client that changes
one field reads the row and writes it back whole. The trail is `GET /v1/org/erasures`.

`GET /v1/org/export` (`team`) is the org's calls and everything it wrote or configured, in the
key's environment, as a download of JSON Lines (`application/x-ndjson`): a header `{kind: "export",
org, env, exported_at}`, then one line per call (`{kind: "call", call, agent, holder, started_at,
sealed, facts, entries}`, oldest first, each with its whole log), then one line per row of each
thing the org keeps, every line saying its `kind`, none repeating the org or the environment the
header says. What it wrote: every memory (`memory`, without its embedding), every version of every
agent's settings (`agent_config`), canaries (`canary`) and words (`lexicon`), its knowledge bases
(`knowledge_bases`) and every document of them (`knowledge_file`), every fact about a number
(`consent`), every case of its dataset (`eval_case`, both environments', each with the env its call
ran in) and their groups (`case_groups`), every block of prompt its calls were told, once per text
(`prompt`), its own judges and personas with their switches (`agent_judges`, `agent_personas`,
`judge_switches`, `persona_switches`), the labels people gave a judge (`judge_labels`), its runs of
goldens and its comparisons (`eval_runs`, `comparisons`), each agent's widget, documents and hold
melody (`agent_widgets`, `agent_documents`, `hold_audio`, the melody's hash and not its audio), its
monitors (`monitors`) and its numbers (`routes`). What it configured: the org itself and its members
(`orgs`, `members`), its policy (`org_policy`), its mailbox, sign-in provider and verified domains
(`org_mail`, `org_sso`, `sso_domain_proofs`), where its alerts and its traces go (`org_webhooks`,
`org_telemetry`), which vendors it keyed (`provider_keys`, never a key), the networks it asked the
fence for (`carrier_networks`), and its hosted apps with their releases and the time they served
(`hosted_apps`, `hosted_releases`, `hosted_usage`). And the seal's folds by day: `stage_day`,
`judge_day`, `tool_day` and `slow_turn` ([../wire/metrics.md](../wire/metrics.md)). Nothing sealed
is in it (a key, a secret, a password), nor what the box keeps for itself: the audit of who read
what, the erasures' trail, the ledger of dials, alerts raised, and what an app's flows did.
A recording is not inlined: `GET /v1/calls/{call}/recording`.
