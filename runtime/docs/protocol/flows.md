# Events and flows

What an app does around its calls, kept by the gateway so it outlives the app's process: an
**event** sent to the app is owed to it until its process says it was heard, and a **flow** is a
function of the app whose **run** the gateway keeps as a journal of steps, with the clock, the
event or the call that wakes it, and a **schedule** starts a flow's run on a cron. The function itself runs in the app's process: the gateway never
runs a tenant's code. `{app}` is the app's name, a slug the app chose; every row is the org's and
the environment's of the key.

## An event

`POST /v1/apps/{app}/events` (`app`) takes `{name, data}` and answers `202 {id}`. The event is
kept until the app's process hears it, and it wakes every run of the app waiting for an event of
that name whose `match` it carries (below). `data` is an object of 16384 bytes of JSON at most: an
id and a few facts, never a document.

The gateway sends one event itself: **`mail.received`**, for each email to an address an app reads
([email.md](email.md), "An address an app reads"): `{to, from, from_name, subject, text, message_id,
date}`. An app that starts a flow on it (`app.on("mail.received", flow)`) starts one run an email.

`POST /v1/apps/{app}/events/{id}/heard` (`app`) says the process handled it; `204`, and `404` for
an event that is not owed to that app.

## The work an app is owed

`POST /v1/apps/{app}/work` (`app`) takes `{wait_s}` (0 to 25, 0 when left out) and answers
`{events, runs}`: the events the app has not heard, and the runs that are `ready` to go on, each
with its journal. It answers as soon as there is either, or with both empty once `wait_s` passed.
What it hands out is held for the asker for 60 seconds: another process of the same app is not
handed the same event or run meanwhile, and a process that died gives them back when the hold ends.
At most 50 of each per answer.

## A run

| | |
|---|---|
| `POST /v1/apps/{app}/runs` (`app`) | `{flow, key, input}` starts a run; the same `flow` and `key` answer the run already started, so a start sent twice starts once. `201` with the run |
| `GET /v1/apps/{app}/runs[?flow=&status=]` (`app` · `calls`) | the app's runs, newest first, 200 at most, without their journals |
| `GET /v1/apps/{app}/runs/{run}` (`app` · `calls`) | one run with its journal |
| `POST /v1/apps/{app}/runs/{run}/steps` (`app`) | the run's next step (below) |
| `POST /v1/apps/{app}/runs/{run}/end` (`app`) | `{status: "done" \| "failed", error?, result?}`: the function returned, or threw. `result` is what it returned (a sentence, a few facts; 16 KB of JSON at most), kept on the run and read on the list: what came of each run without opening its journal |
| `POST /v1/apps/{app}/runs/{run}/cancel` (`app`) | stop the run where it stands; one that is over stays as it ended |

A run reads `{id, flow, input, status, wake_at, waits_for, call, error, started_at, moved_at, steps}`.
Its `status`:

| status | it means |
|---|---|
| `ready` | its function may go on: it is handed out as work |
| `sleeping` | it waits for `wake_at` |
| `waiting` | it waits for an event named `waits_for`, until `wake_at` when it has one |
| `calling` | it waits for the call it placed, `call`, to end |
| `done` · `failed` · `cancelled` | it is over; `failed` has what was thrown in `error` |

## A schedule

An app runs a flow on a clock by saying its schedules: `PUT /v1/apps/{app}/schedules` (`app`) takes
`{timezone, schedules: [{flow, cron}]}` and the set replaces the one before, whole: a schedule it names
again keeps its last tick, one it leaves out goes, and `{schedules: []}` drops them all. The app's
process says it as its flow loop starts, so a release without a schedule drops it. `flow` is the flow's
name (lowercase words joined by dashes); `cron` is five fields, minute (0-59), hour (0-23), day of the
month (1-31), month (1-12) and weekday (0-7, 0 and 7 Sunday), each `*`, a number, a range `a-b`, a list
`a,b,c`, or a step `*/n` or `a-b/n`; when both day fields are restricted (neither starts with `*`) a day
matches when either does. `timezone` is an IANA zone the crons are read in, on its wall clock (UTC when
null): a time the clock skips in spring never ticks, and one it passes twice in autumn ticks once. At most
50 schedules, each flow at most once per cron. A rule broken is `400` with a sentence naming it, and the
set before stays. It answers, as `GET /v1/apps/{app}/schedules` (`app` · `calls`) does, `{schedules:
[{flow, cron, timezone, last_tick, next_tick}]}`, by flow and cron.

The gateways tick every schedule every 15 seconds, each row held by one gateway at a time. A schedule
fires the latest tick at or before now that is after its last one (or, for a new schedule, after the
moment it was set: a schedule never fires for a tick before it existed), and starts a run of its flow
with the key `cron:<tick>` and the input `{at: <tick>, cron}`, the tick in UTC to the second
(`2026-12-03T14:30:00Z`); the key starts it once, whichever gateway reached it. Ticks missed while the
box was down are not run one by one: only the latest fires, and the gateway's log says how many it
skipped. A tick whose schedule still has a run `ready` that no process holds (an app nobody runs) is
skipped and counted as dealt with, so such an app keeps one run waiting, never a pile. Removing a hosted
app removes its schedules.

## A step

A step is `{seq, kind, asked, result}`. `seq` counts from 1 and the journal is written in order:
the step after the last one, or `409`. A step sent again with a `seq` already written answers the
run as it is and writes nothing, so a retry is safe; one sent again as another `kind` is `409`,
since the function changed under its run. Only a `ready` run takes a new step.

| kind | `asked` | what the gateway does |
|---|---|---|
| `run` | — | keeps `result`, what the process's own code returned, so it is read back and never run twice |
| `emit` | `{name, data}` | sends the event to the app, as `POST …/events` does |
| `sleep` | `{until}` | the run is `sleeping` until that time, ISO 8601 with its zone |
| `wait` | `{event, match?, until?}` | the run is `waiting` for an event of that name whose data has every key of `match` with the same value; at `until` it gives up, and the step's result is `null` |
| `call` | `{agent, to, from?, state?, metadata?, greeting?, instruction?}` | places the call as `POST /v1/agents/{agent}/dial` does, after the same guards ([numbers.md](numbers.md)); the run is `calling` until the call ends |

| `text` | `{agent, to, text?, from?, subject?, metadata?, instruction?, channel?}` | sends the contact one SMS, or an address the first email of a thread, as `POST /v1/agents/{agent}/text` does, after the same guards ([numbers.md](numbers.md), "SMS"; [email.md](email.md), "The agent writes first"); with `channel: "whatsapp"`, one WhatsApp message to the number from one the agent answers WhatsApp at, only while Meta's 24 hours are open: the contact last wrote to the agent there less than 24 hours ago (read from their conversations), else it is refused `Conflict` ("… last wrote more than 24 hours ago: WhatsApp lets only a template reach them now"; a template does, below). Inside the window it is the contact's own conversation going on, as a reply is, so the cold guards of a dial (hours, pace, consent) are not asked; a contact who stopped the messages is still refused. It goes on their open conversation, or opens one whose first turn is the words. In the sandbox it is answered `simulated` and nothing is asked of Meta, the window included. `channel` is `sms`, `whatsapp` or left out (an address is an email, a number an SMS); a channel to an address is refused. Over as it is written |
| `extract` | `{text, schema, instructions?, model?}` | asks a model to read `text` (12000 characters at most) into the object `schema` says (a JSON Schema of `type: object` with its `properties`), told `instructions` beside it, on `model` (`vendor/model`; unsaid, the platform's own for a written turn) and on the org's own key for its vendor or one the platform lends (`lends`); no agent is involved and no call is opened. The request is one written turn of the org, held to its `messages` before the model is asked, and metered as [`model.spent`](../wire/events-control.md) whether the model answered by the schema or not: a message, its tokens and its cost in the month's totals, and a row of the usage feed that names the app (`GET /v1/usage`); over as it is answered |
| `template` | `{agent, to, template, language, variables?, from?, text?, metadata?}` | sends the contact one WhatsApp template as `POST /v1/agents/{agent}/template` does ([whatsapp.md](whatsapp.md), "The agent writes first"): with `text`, its words open the contact's conversation; in the sandbox it is answered and never sent; over as it is answered |
| `note` | `{to, key, data, for_s}` | leaves a note for whoever writes or calls from `to` (a number, an address, Meta's id of a sender) under `key` (100 characters at most), any JSON as `data` (16 KB at most), standing `for_s` seconds (90 days at most), as `PUT /v1/contacts/{contact}/notes/{key}` does ([gateway-api.md](gateway-api.md), "What an app leaves for a contact"): their next call opens with it in `call.started`, and one going on now is told it as `contact.noted`; the same key written again replaces it; over as it is written |
| `seen` | `{key, within_s?}` | asks whether another run of the app marked `key` (the app's own words: a contact and what it was about, an order's number; 300 characters at most), and marks it for this run when none did, in one statement: of two runs that ask at once, one is told nobody passed. A mark counts for `within_s` seconds (unsaid, for as long as its run is kept), and only while its run did not fail and was not cancelled: what a run marked and then could not do is free for the next; over as it is answered |

Each step reads back as `{seq, kind, asked, over, result}`. A `sleep` ends with `null`, a `wait`
with the event's data, a `call` with `{answered, reason, call}`: `reason` is the call's end reason,
and `answered` is false for `no_answer`, `busy` and `dial_failed`. A dial the guards refused, or an
agent nobody is holding, is the step's result and no error: `{answered: false, refused, message}`,
written at once with the run still `ready`, so the function reads which guard and goes on. A `text`
ends with `{sent: true, call, from}`, the conversation it was said on (on WhatsApp in the sandbox
`{sent: true, simulated: true, call: null, from}`), or `{sent: false, refused, message}` the same way: a
guard, a contact who stopped the messages, a WhatsApp window closed, nobody holding the agent. A
`template` ends with `{sent: true, simulated, message_id, from, call}` (`simulated: true` and no `message_id` in the
sandbox, where Meta is not asked; `call` is the conversation its `text` opened), or `{sent: false, refused, message,
transient}`: `transient` is true when asking again later may send it (nobody held the agent yet, a limit of the moment,
the box short of something, Meta not answering) and false when the message itself was refused (a number that is not on
WhatsApp, a template Meta does not have, a contact who asked for no more). A `seen` ends with `{seen, at}`: whether
another run holds the key, and since when. A `note` ends with `{noted: true, until}`. An
`extract` ends with `{data}`, the object the model gave, or `{data: null, refused, message}`: a model no key may run, the
org's messages used up, or a model that would not answer by the schema. The
call's metadata carries `flow_run`, the run that placed it. Cancelling a run does not end a call it
placed.

## The limits

- An org has 10000 runs sleeping, waiting or calling at most; the next step that would park one is `409`.
- A run sleeps or waits 90 days at most.
- An event's `data`, a run's `input` and a step's `asked` are 16384 bytes of JSON each at most.
- A step's `seq` goes up to 10000.
