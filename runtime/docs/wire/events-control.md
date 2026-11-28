# Events: supervision, replay and the agent's own log

What a supervisor did, the replay markers a reader gets, errors, and the entries of an agent's own log (registration, configuration, pong). The index is `events.md`.

### `agent.configured`

The gateway applied an agent.configure. Live calls keep their session; the next call starts with the new config.

| field | type | required | meaning |
|---|---|---|---|
| `changed` | `string[]` | yes | The config fields that changed. |

### `agent.detached`

A socket that held the agent is gone — the process exited, the connection dropped — and the agent's endpoints are whoever is left holding it. Written to the agent's own log by the gateway, so a console reading the floor sees a process leave as it saw it arrive.

| field | type | required | meaning |
|---|---|---|---|
| `app` | `string` | yes | The socket that left, as agent.registered named it. |
| `env` | `Env` | yes | The environment it held the agent in. |
| `left` | `boolean` | yes | True when nobody holds the agent in that environment any more; false when another socket still does. |

### `agent.draining`

The answer to agent.drain, written to the agent's own log once the socket's live calls have moved: it takes no new call, and each call it held went to another socket holding the agent or waits, parked, for the next one that registers.

| field | type | required | meaning |
|---|---|---|---|
| `app` | `string` | yes | The socket that is leaving, as agent.registered named it. |
| `env` | `Env` | yes | The environment it held the agent in. |
| `handed` | `integer` | yes | Live calls attached to another socket holding the agent. |
| `parked` | `integer` | yes | Live calls waiting for the next socket that registers the agent. |

### `agent.registered`

The gateway accepted an agent.register: this socket now speaks for the agent and answers its routes. Many sockets may hold one agent at once — a new call takes the newest of them, unless the caller names one by its `app` id.

| field | type | required | meaning |
|---|---|---|---|
| `routes` | `Route[]` | yes | The endpoints the agent now answers in this environment: `web` always, and each number the org routed to it (`pinecall numbers import`). A registration that names a number the org never routed to the agent is refused, naming the verb that routes it. |
| `app` | `string` | yes | This socket, opaque and minted by the gateway: `?app=<id>` on the chat endpoint asks to be served by it. |
| `sdk` | `string` | no | The SDK and version the app runs, as it reported them. |
| `env` | `Env` | no | The environment the key that registered it opens: production, or sandbox. Absent on entries written before keys knew where they were, which read as production. |

### `app.failed`

A hosted app did not build, start or stay up: the runner reported its host failed, and this is the first report of that host. The org's alert, posted to its webhook with `agent` null, said once per host that fails; written on no log, since an app is no one agent's: `GET /v1/hosted` holds `failed_why` until a release or a secret makes the next host.

| field | type | required | meaning |
|---|---|---|---|
| `app` | `string` | yes | The hosted app's name. |
| `host` | `string` | yes | The host that failed: the app, its release and a stamp. |
| `release` | `integer | null` | no | The release the host ran, when its name says one. |
| `why` | `string` | yes | What the runner saw: the install's or the start's last lines, or the refusal it met; 2 000 characters at most. |

### `attention.answered`

An ask for a person settled: a supervisor took the line, or the wait ran out and the agent has the caller back.

| field | type | required | meaning |
|---|---|---|---|
| `ok` | `boolean` | yes | True when a supervisor took the line. |
| `by` | `Supervisor | null` | yes | Who took it, or null when nobody did. |
| `error` | `string` | no | Why nobody did, when nobody did. |

### `attention.requested`

The agent asked for a person: the caller is on hold and waits for a supervisor to take the line. What a supervisor's console and phone are notified by.

| field | type | required | meaning |
|---|---|---|---|
| `reason` | `string` | yes | Why a person is wanted, in the app's words. |
| `wait_s` | `number` | yes | How long the caller will wait before the agent has the line back. |

### `callback.requested`

Somebody asked to be called back: a phone caller the overflow agent answered, a web visitor who left a number at the widget, or a caller who asked the agent for one (call.callback). The overflow's and the widget's are written into the agent's own log, since no call holds them; one the agent asked for is written into that call's log, beside what the caller said. `GET /v1/callbacks` lists both, once each; the tenant's app reads them there and places the call.

| field | type | required | meaning |
|---|---|---|---|
| `channel` | `Channel` | yes | The endpoint the public came through: a phone call over SIP, the browser widget over WebRTC, or WhatsApp text. |
| `number` | `string` | yes | The number to call back, E.164. |
| `via` | `"overflow" | "widget" | "agent"` | yes | Who took the request: the overflow agent that answered a phone call the fleet could not, the widget, before any room was made, or the agent itself, on a call. |
| `call` | `string | null` | yes | The call the request was made on, when there was one. Null for a widget visitor who never had a room. |
| `when` | `string` | no | When the caller asked to be called, when the agent said. |
| `note` | `string` | no | What the call back is about, when the agent said. |
| `contact` | `Contact | null` | yes | Who asked, when the app said. |

### `code.claimed`

A code is off the table: a call claimed it, or it expired with none. On the agent's own log, beside the code.issued it closes.

| field | type | required | meaning |
|---|---|---|---|
| `code` | `string` | yes | The code, as code.issued named it. |
| `call` | `string | null` | yes | The call that claimed it; null when it expired unclaimed. |

### `code.issued`

A page asked for a code to show beside the agent's phone number (POST /v1/codes): the four digits a caller keys to bind their call to that page. On the agent's own log, which is the table of codes: a gateway that starts reads back the ones still waiting.

| field | type | required | meaning |
|---|---|---|---|
| `code` | `string` | yes | The four digits. |
| `env` | `Env` | yes | The environment the agent answers the phone in. |
| `expires_at` | `number` | yes | When the code stops being one, unix seconds. |
| `log` | `Projection` | yes | The projection the page reads the claimed call through. |

### `credits.exhausted`

The gateway refused a call, a simulation, a written turn or a register because one of the org's quotas ran out. Written into the agent's own log, which is the org's, before the endpoint says no, once for each refusal whichever quota it was (`concurrent_calls` and `simulations` too); the org's admins are mailed once an hour for each quota. At the calls-at-once limit the entry, the refusal and the mail name the calls still open, so the person knows what to end: an org of one seat whose own test call still ran read `1 of its 1 concurrent calls` and did not know the call was its own.

| field | type | required | meaning |
|---|---|---|---|
| `org` | `string` | yes | The org whose quota ran out. |
| `quota` | `"minutes" | "messages" | "agents" | "concurrent_calls" | "memory_facts" | "knowledge_chunks" | "numbers" | "seats" | "llm_tokens" | "hosted_apps" | "evals" | "simulations" | "budget_usd"` | yes | Which quota: minutes of call, messages, agents held, calls at once, facts memory keeps, chunks the knowledge bases keep, numbers the platform bought for the org, people it seats, tokens its models read and wrote, apps the platform hosts for it, judges that answered on the platform's key this month, calls a simulated caller played this month, dollars its calls in both environments cost this month. Every quota a gateway can refuse for is a word here, whether or not that refusal is one an entry is written for: a push and an invitation name no agent, so they are answered at the endpoint and never logged. |
| `used` | `number` | yes | How much the org had consumed when the endpoint refused. |
| `limit` | `integer` | yes | The quota the operator set. |
| `calls` | `string[]` | yes | The calls open when `concurrent_calls` refused — what holds the org's seats, on every gateway — so the refusal and the mail can name what to end. Empty for any other quota. |

### `evals.spent`

The harness asked a model outside a call's score: a judge tried on finished calls (`POST /v1/agents/{slug}/judges/try`), personas written for the agent (`…/personas/generate`), a case group diagnosed (`POST /v1/evals/groups/{id}/propose`). Nothing is written on any call, and its evals count as a call's score's do. Written into the agent's own log, which is the org's.

| field | type | required | meaning |
|---|---|---|---|
| `kind` | `"try" | "generate" | "propose"` | yes | What the model was asked for. |
| `name` | `string` | yes | The judge tried, `personas`, or the case group diagnosed. |
| `env` | `Env` | yes | The environment it was tried in, where its evals count: the agent's log is both environments'. |
| `calls` | `string[]` | yes | The calls it read; empty when it read none. |
| `evals` | `integer` | yes | How many it counts: a judge's answers (held, broken or classified), a persona written, a diagnosis. |
| `judge_calls` | `integer` | yes | How many requests went to the judge model, a trigger's among them. |
| `judge_cost_usd` | `number` | no | What those requests cost at the platform's list prices; absent when nothing was priced. |
| `own_key` | `boolean` | no | The judge model ran on a key of the org's own: its evals are never billed. |

### `model.spent`

A flow asked a model outside a call: an `extract` step read words into the object a JSON Schema says ([flows.md](../protocol/flows.md)). No call is opened and nothing is listed among the calls; the request is metered as one written turn of a chat is — its `turns` as messages, its LLM rows as tokens, its cost as the month's spend — whether the model answered by the schema or not. It is of no call and of no agent, so no log holds it: it is a metered entry of the org's own, counted in the month's totals as it is written and read as a row of the usage feed, which names its `app` (`GET /v1/usage`; [charging-for-it.md](../charging-for-it.md)). Until 2026-11-28 it was written on the log of an agent the step named, and those entries stay there.

| field | type | required | meaning |
|---|---|---|---|
| `kind` | `"extract"` | yes | What the model was asked for. |
| `app` | `string` | yes | The app whose flow asked. |
| `flow` | `string` | yes | The flow. |
| `run` | `string` | yes | The run whose step it was. |
| `env` | `Env` | yes | The environment it was asked in, where it counts. |
| `turns` | `integer` | yes | The written turns it counts as, one. |
| `usage` | `LLMModelUsage[]` | no | What the model's requests used. |
| `cost` | `Cost` | yes | What they cost at the platform's rates. |
| `own_key` | `boolean` | no | The model ran on a key of the org's own. |

### `dev.request`

The gateway asks the app process holding the agent to do something only that process can — read a file of the agent's directory, mount its class, run its goldens — on a console's behalf. Sent down the one socket the gateway chose, never stored: a request is a fact about two processes talking, not about the environment. The app answers with dev.answer naming the same id.

| field | type | required | meaning |
|---|---|---|---|
| `id` | `string` | yes | The gateway's id for this ask; the dev.answer repeats it. |
| `verb` | `DevVerb` | yes | What a console may ask of the process standing in the agent's directory, relayed by the gateway: a written call to the class mounted there (chat), a simulated caller put on the class it holds, its goldens and a suite of them, its knowledge folder pushed or its golden asked, its memory goldens, the panel it draws beside a conversation (view), a call promoted to a candidate file, the drift of the last two windows, and the reproductions a broken run left on that disk. |
| `data` | `object` | yes | What the console asked, as the verb's own body: the persona and the turns, the goldens ticked, the base name, the call to promote. |

### `error`

Something went wrong. Inside a call it says what failed; outside a call it says which command the gateway refused.

| field | type | required | meaning |
|---|---|---|---|
| `code` | `string` | yes | A stable code a program can match: unknown_command, bad_shape, no_route, tool_timeout, provider_error; llm_timeout — the model said nothing within the agent's llm_timeout_s, so the turn ended unanswered and the call goes on; session_failed — the worker could not build the call's session (a vendor refused its stage: a model it does not take, a key it does not accept), unrecoverable, the call ended at once with reason `error` and the refusal as its outcome; and stopped — a member of the org stopped this app (POST /v1/apps/{app}/stop), the socket closes next, and the app exits rather than reconnect. And killed — on one agent: an admin killed it (POST /v1/agents/{slug}/kill), the gateway let go of it and the app keeps its other agents, and declares it no more when it reconnects. |
| `message` | `string` | yes | What happened, for a person. A component of the call that failed (`component_failed`, `component_dead_end`) says the reason on its first line, the vendor's own words after the colon (`anthropic refused this call's model: Your credit balance is too low…`), and keeps the vendor SDK's whole account on the lines under it: a view of the call shows the first line. |
| `command` | `string` | no | The type of the command that failed, when one did. |
| `id` | `string` | no | The app's id for that command, when it sent one. |
| `recoverable` | `boolean` | yes | True when the call goes on; false when this is why it ended. |

### `fleet.full`

The gateway refused to open a call because every worker of the fleet was full. Written into the agent's own log, which is the org's, before the endpoint says no — the caller was offered a call back instead of a room.

| field | type | required | meaning |
|---|---|---|---|
| `channel` | `Channel` | yes | The endpoint the public came through: a phone call over SIP, the browser widget over WebRTC, or WhatsApp text. |
| `workers` | `integer` | yes | How many workers the fleet had at that moment, every one of them full. |
| `active` | `integer` | yes | How many calls those workers were holding between them. |

### `judge.broke`

A judge found a sealed call broken. Said on the org's feed once per broken judge when the call is sealed with its `call.score`, with nothing else and never stored: the reason and the evidence are the call's content, read at `GET /v1/calls/{call}/events`.

| field | type | required | meaning |
|---|---|---|---|
| `call` | `string` | yes | The call that was sealed. |
| `agent` | `string` | yes | The agent that took it. |
| `judge` | `string` | yes | The judge's name. |

### `release.changed`

A hosted app's release changed where it stands: uploaded, live, failed or replaced. Said on the org's feed with nothing else and never stored: the app and its releases are read at `GET /v1/hosted`.

| field | type | required | meaning |
|---|---|---|---|
| `app` | `string` | yes | The hosted app's name. |
| `release` | `integer` | yes | The release that changed. |

### `run.changed`

A run of goldens and cases opened a call, judged one, or finished. Said on the org's feed with nothing else and never stored: the run is read at `GET /v1/evals/runs/{id}`.

| field | type | required | meaning |
|---|---|---|---|
| `run` | `string` | yes | The run's id. |
| `agent` | `string` | yes | The agent the run is of. |
| `finished` | `boolean` | yes | True once the run is done or failed. |

### `tool.failed`

A tool of a call failed or timed out. Said on the org's feed when the `tool.result` is written, with nothing of the call's content and never stored: the error, the arguments and the output stay in the call's log, read at `GET /v1/calls/{call}/events`. A gateway timeout has no seconds.

| field | type | required | meaning |
|---|---|---|---|
| `call` | `string` | yes | The call the tool ran in. |
| `agent` | `string` | yes | The agent that took it. |
| `name` | `string` | yes | The tool's name. |
| `duration_s` | `number | null` | yes | Seconds the tool took, null when the result carried none. |

### `tool.ran`

A tool of a call answered. Said on the org's feed when the `tool.result` is written, with nothing of the call's content and never stored: the arguments and the output stay in the call's log, read at `GET /v1/calls/{call}/events`.

| field | type | required | meaning |
|---|---|---|---|
| `call` | `string` | yes | The call the tool ran in. |
| `agent` | `string` | yes | The agent that took it. |
| `name` | `string` | yes | The tool's name. |
| `duration_s` | `number | null` | yes | Seconds the tool took, null when the result carried none. |

### `worker.changed`

A worker of a fleet was first heard, cordoned, uncordoned, or stopped being heard. Said on the box's floor with nothing else and never stored: the fleet is read at `GET /v1/ops/fleet`.

| field | type | required | meaning |
|---|---|---|---|
| `worker` | `string` | yes | The worker's id. |
| `fleet` | `string` | yes | The fleet it belongs to. |
| `up` | `boolean` | yes | True while the gateway hears it. |
| `cordoned` | `boolean` | yes | True while it takes no new call. |

### `log.caught_up`

The replay is done: everything up to seq has been sent and what follows is live. Never stored; sent to the reader.

| field | type | required | meaning |
|---|---|---|---|
| `seq` | `integer` | yes | The last seq the store held when the reader caught up. |

### `log.gap`

This reader missed a stretch: it reconnected too late for the store, or fell behind and the fanout dropped ephemeral entries. When the platform has a snapshot, it is here so the reader can catch up in one step. Never stored; sent to the reader.

| field | type | required | meaning |
|---|---|---|---|
| `from_seq` | `integer` | yes | The first seq the reader did not get. |
| `to_seq` | `integer` | yes | The last seq the reader did not get. |
| `snapshot` | `State | null` | yes | The state at to_seq, when the platform could compute it. Null when only ephemeral entries were dropped. |

### `message.status`

A message the agent wrote on a written channel moved at its provider: WhatsApp says each reply was sent, then delivered to the contact's phone, then read. Written on the conversation's call while it is open; a status that arrives after the conversation went quiet is dropped.

| field | type | required | meaning |
|---|---|---|---|
| `message_id` | `string` | yes | The provider's id for the message the agent wrote. |
| `status` | `string` | yes | Where it stands, in the provider's word: `sent`, `delivered`, `read` or `failed`. |
| `to` | `string` | yes | The contact it was written to, E.164. |
| `error` | `string | null` | yes | Why it failed, in the provider's words; null for any other status. |

### `message.taken`

A message that was waiting (message.waiting) was answered, on this call — or will never be: `call` is null when it outlived WhatsApp's customer-service window and nothing may be said to it any more.

| field | type | required | meaning |
|---|---|---|---|
| `message_id` | `string` | yes | The message, as message.waiting named it. |
| `call` | `string | null` | yes | The call it was answered on; null when it expired unanswered. |

### `message.waiting`

A message reached one of the org's numbers while no app held the agent it routes to — the process between two deploys, a gateway just restarted. It is kept here, on the agent's own log, and answered the moment a socket holds the agent again; message.taken says when. One older than WhatsApp's customer-service window is never answered.

| field | type | required | meaning |
|---|---|---|---|
| `channel` | `Channel` | yes | Where it was written. |
| `env` | `Env` | yes | The environment the number answers in. |
| `number` | `string` | yes | The org's number it was written to, E.164. |
| `phone_number_id` | `string` | yes | The provider's id for that number: what the answer is sent from. |
| `from` | `string` | yes | Who wrote it: the provider's id for the person. |
| `name` | `string | null` | yes | The name the provider shows for them, when it shows one. |
| `message_id` | `string` | yes | The provider's id for the message: what message.taken names. |
| `text` | `string` | yes | What they wrote. |
| `received_at` | `number` | yes | When it arrived, unix seconds. |

### `pong`

The answer to ping. Ephemeral: it proves the socket is alive and says nothing else.

| field | type | required | meaning |
|---|---|---|---|
| `ts` | `number` | yes | The gateway's clock when it answered, unix seconds. |

### `monitor.fired`

A monitor's number crossed its line over its window (`pinecall monitors`, the console's Monitors). Written at the seal of the call that crossed it, on that call's agent's log, once a day per monitor; the monitor keeps the day and the value, so the screen says when it last fired.

| field | type | required | meaning |
|---|---|---|---|
| `monitor` | `string` | yes | The monitor's id. |
| `name` | `string` | yes | The monitor's name, as the org wrote it. |
| `metric` | `string` | yes | What it watches: `e2e_median_s`, `llm_median_s`, `held_rate`, `escalated_rate`, `tool_failure_rate`, `spend_usd` or `calls`. |
| `above` | `boolean` | yes | Whether the line is a ceiling (true) or a floor (false). |
| `threshold` | `number` | yes | The line. |
| `value` | `number` | yes | The metric over the window, which crossed it. |
| `window_days` | `integer` | yes | The window: 1, 7 or 30 whole UTC days ending today. |
| `agent` | `string | null` | yes | The agent watched, or null for every agent of the world. |
| `env` | `Env` | yes | The world whose calls crossed it, `sandbox` or `production`: an agent's log is both worlds', so the alert says which. |
| `day` | `string` | yes | The UTC day it fired, `YYYY-MM-DD`. |

### `spend.unusual`

The org's calls cost more today than its own days usually do. Written at the seal of the call that crossed the line, on that call's agent's log, once a day for the org; `/metrics` holds the same up as `pinecall_spend_unusual{org}` while it lasts, for the alert. Today is unusual once it costs three times the org's usual day, the mean of its trailing four weeks (both environments, every holder, off the calls' summaries); a usual day under a dollar is never judged, so a new org is never flagged.

| field | type | required | meaning |
|---|---|---|---|
| `org` | `string` | yes | The org whose calls cost it. |
| `day` | `string` | yes | The UTC day, `YYYY-MM-DD`. |
| `today_usd` | `number` | yes | What the org's calls that started today cost so far. |
| `usual_usd` | `number` | yes | What one of its days usually costs: the trailing four weeks' mean. |
| `multiple` | `number` | yes | How many times the usual day today is. |

### `vendor.failed`

A vendor failed the call: a component's error named its plugin (`error` with `component_failed` or `component_dead_end`), the model said nothing within its deadline (`llm_timeout`), or a stage switched away from its vendor (`vendor.switched` with `available` false). Written at the seal, on the call's agent's log, once per call whatever the count of errors on it: the org's alert, mailed to its admins and the box's operators once an hour per vendor, posted to the webhooks, and the mail's button opens the call. On the org's own key the mail points at Settings ▸ Providers; on a lent key it says the operators were told.

| field | type | required | meaning |
|---|---|---|---|
| `call` | `string` | yes | The call the vendor failed. |
| `stage` | `"llm" | "stt" | "tts"` | yes | The stage that failed: the model, the transcription or the voice. |
| `vendor` | `string` | yes | The vendor as the error named its plugin, or as `vendor.switched` named it; `""` when nothing named one (a model that said nothing). |
| `model` | `string | null` | yes | Its model, when `vendor.switched` said it; null off an error. |
| `code` | `string` | yes | The error's code, or `vendor.switched`. |
| `message` | `string` | yes | The error's first line, 300 characters at most. |
| `own_key` | `boolean` | yes | Whether the call ran the vendor on the org's own key, where the failure is the org's to look at. |
| `errors` | `integer` | yes | How many vendor errors the log holds, every stage together. |

### `org.quiet`

A newborn org has had no call that went well: a day after it signed up, every call it made ended with a vendor's failure (`vendor.failed`), or it made none. The box's operators' alert, said once per org, on no agent's log — the org is never mailed that nobody has called it. Swept once an hour by every gateway, over the orgs between a day and a week old; the lock on the org keeps two gateways from saying it twice. Posted to the operator's webhook with `agent` null.

| field | type | required | meaning |
|---|---|---|---|
| `org` | `string` | yes | The org's id. |
| `name` | `string` | yes | Its name. |
| `created_at` | `number` | yes | When it signed up, unix seconds. |
| `calls` | `integer` | yes | How many of its calls ended, both environments. |
| `failed` | `integer` | yes | How many of those a vendor failed. |

### `supervisor.ended`

A supervisor hung up the call. call.ended follows with reason supervisor_ended.

| field | type | required | meaning |
|---|---|---|---|
| `by` | `Supervisor` | yes | The human who sent a supervise verb, as the token that let them in names them. |
| `reason` | `string` | no | Why, in their words. |

### `supervisor.released`

The supervisor gave the line back; the agent resumes with the history intact.

| field | type | required | meaning |
|---|---|---|---|
| `by` | `Supervisor` | yes | The human who sent a supervise verb, as the token that let them in names them. |

### `supervisor.said`

A supervisor made the agent say this to the caller.

| field | type | required | meaning |
|---|---|---|---|
| `by` | `Supervisor` | yes | The human who sent a supervise verb, as the token that let them in names them. |
| `text` | `string` | yes | What was said, word for word. |

### `supervisor.took_over`

A supervisor took the line; the agent is quiet until supervisor.released.

| field | type | required | meaning |
|---|---|---|---|
| `by` | `Supervisor` | yes | The human who sent a supervise verb, as the token that let them in names them. |

### `supervisor.transferred`

A supervisor asked for a transfer. call.transferred says how it went.

| field | type | required | meaning |
|---|---|---|---|
| `by` | `Supervisor` | yes | The human who sent a supervise verb, as the token that let them in names them. |
| `to` | `string` | yes | The destination. |
| `mode` | `TransferMode | null` | no | Which of the two the runtime will run, once it has looked at the room. |

### `supervisor.whispered`

A supervisor told the agent something the caller never heard.

| field | type | required | meaning |
|---|---|---|---|
| `by` | `Supervisor` | yes | The human who sent a supervise verb, as the token that let them in names them. |
| `text` | `string` | yes | The instruction the agent received. |

