# Changelog

## 0.11.58 — onEnd reads the conversation, and a written conversation closes after five quiet minutes and opens on the agent's state (2026-12-04)

- **A written conversation closes after five quiet minutes.** A thread on WhatsApp, SMS, Messenger or Instagram is
  over once its contact has been quiet five minutes (`Channel.waits_s`), an email after two hours: its judges and its
  app's end hook run while it is fresh. The next message opens a call that carries it on, as before.
- **`GET /v1/calls/{call}/carried`** answers the agent's state as the call this one carries on ended (empty for a call
  of its own, or one of another agent), which the SDKs restore before the start hook of a written call.
- **`POST /v1/calls/{call}/extract`** `{schema, instructions?, model?}` has a model read the call's whole conversation,
  the calls it carried on included, into the object a JSON Schema says, as a flow's `extract` step does: `{data}`, or
  `{data: null, refused, message}`, metered as one written turn under the agent, `onEnd` and the call.
- **The seal waits up to 30 s for an app's end hook** (was 3 s), so a hook that asks a model lands its lines and its
  state before `call.score`.

## 0.11.57 — an app's flows run on a cron, a flow writes on WhatsApp inside the 24 hours, and the web chat says what the agent is doing (2026-12-02)

- **A participant reads which tool runs.** The public projection keeps `tool.call` with its `call_id` and `name`,
  never its arguments, so a page can say what the agent is doing while its reply waits. The widget's `tools`
  attribute maps each tool's name to the words it shows in place of the typing dots
  (`tools='{"lookUpOrder": "Looking up your order…"}'`); a tool not in it keeps the dots.
- **An app's flows run on a cron, kept by the box.** `PUT /v1/apps/{app}/schedules` `{timezone, schedules: [{flow,
  cron}]}` replaces the app's whole set in its env (a schedule named again keeps its last tick), and `GET` reads it
  with each one's `last_tick` and `next_tick`. Five fields (`*`, numbers, ranges, lists, steps), read on the zone's
  wall clock (UTC when none; a time DST skips never ticks, one it passes twice ticks once), 50 at most; a rule broken
  is a 400 naming it. `flow_schedules` (migration 000045, row-level security) keeps them, and the loop
  `flow-schedules` ticks them every 15 seconds, each row held by one gateway: the latest tick due after the last one
  (never one before the schedule was set) starts a run keyed `cron:<tick>` with the input `{at, cron}`, the tick in
  UTC to the second. Missed ticks fire once, at the latest, and the log counts them; a tick whose schedule still has
  a run ready that no process holds is skipped, so an app nobody runs keeps one run waiting. Removing a hosted app
  removes its schedules. The parser is `kit/cron.py`, with no new dependency.
- **A flow's `text` writes on WhatsApp inside Meta's 24 hours.** The step takes `channel` (`sms`, `whatsapp`, or
  none as before). On WhatsApp the words go to a contact whose last message to the agent there is under 24 hours old
  (read from their calls' facts: `calls.find_last_heard`), on their open conversation or a new one, with no cold
  guard of a dial, as a reply; past the window the step answers `{sent: false, refused: "Conflict", message}`. The
  sandbox answers `simulated: true` and asks nothing of Meta.
- **An address's received mail.** `GET /v1/numbers/{number}/mail` lists the emails an address received, newest
  first: from the app's `mail.received` events when an app reads it, from its agent's conversations otherwise.
- **The desk steers an open conversation no gateway runs.** A supervisor's verb (`say`, `whisper`, `takeover`…) or a
  message as the agent on a WhatsApp, SMS, Messenger or Instagram thread that went quiet, or outlived a deploy, answered
  404 "no call … in this key's org and env". The gateway the verb reaches now takes the conversation up from its log, as
  the contact's next message would, and sends the verb.
- **A model whose vendor refuses a temperature is asked without the agent's.** A providers row's llm entry takes
  `takes_temperature: false`; an agent's declared temperature is left out of that model's requests, which sample at
  the model's own. Anthropic's `claude-sonnet-5-5` and `claude-haiku-5-5` answer 400 "`temperature` is deprecated"
  on every turn of an agent that declares one; `setup`'s row marks both.

## 0.11.56 — a note left while a call runs reaches the agent's prompt at once (2026-11-30)

- Released with the SDKs: nothing of this package changed.

## 0.11.55 — a flow reads an email: a model reads it with no agent, a key is seen once, and a note waits for the person's next conversation (2026-11-30)
- **An app leaves a note for a contact, and their next conversation opens with it.** `PUT
  /v1/contacts/{contact}/notes/{key}` `{data, for_s}` (any JSON of 16 KB at most, 90 days at most), `GET …/notes`,
  `DELETE …/notes/{key}`, and a flow's step `note` `{to, key, data, for_s}`. The contact is named one way (a number in
  E.164, an address lowercased); `contact_notes` (migration 000044) keeps one note per key, by org, env and holder,
  with row-level security, taken by an erasure of the contact. A call opened with the contact (the number or address
  that called, or the contact's id, phone or email) carries what stands in `call.started.notes`, read as its opening
  is kept, so a worker's call is told it in the open's answer (`notes`) and a gateway that serves it again reads it
  there. A note left or dropped while the contact is on a call reaches it once committed, whichever gateway runs it,
  as the gateway's signal `contact.noted`, written on the call's log as the entry `contact.noted` `{key, data}`. The
  public projection drops both. A released SDK (0.11.54 or before) refuses a `call.started` that carries `notes`:
  an org that leaves notes reads them from 0.11.55.
- **A run keeps what its function returned, and a flow asks whether a run passed here already.** `POST
  /v1/apps/{app}/runs/{run}/end` takes `result` (16 KB of JSON at most), kept on the run and answered by the list:
  what came of each run, said by the flow itself. The step `seen` `{key, within_s?}` marks a key of the app's own
  words for the run and answers `{seen, at}`: whether another run that did not fail or was not cancelled holds it
  within that time, decided in one statement (`flow_marks`, migration 000042). A `template` step nothing was sent by
  says `transient`: whether asking again later may send it. `flows/service.py` became a package (`moves`, `runs`,
  `steps`) at the ceiling of a module.
- **An agent gets an address of the platform's own domain, as a number is bought.** `POST /v1/numbers/address`
  `{local, agent, app?, label?}` makes `<local>.<org>@<domain>` on the platform's mail host, keeps its mailbox for
  the org and routes it (to an app's flows with `app`); `GET` says the domain, and letting it go removes the
  mailbox. The host is the operator's: `PINECALL_MAIL_HOST_URL`, `_KEY`, `PINECALL_MAIL_DOMAIN`, `_SERVER`.
- **A flow asks a model to read words into an object: the step `extract`.** `{text, schema, instructions?, model?}`
  asks a model, on the org's own key or one the platform lends, to answer by the JSON Schema of an object; the step
  ends with `{data}`, or `{data: null, refused, message}`. No agent is named and no call is opened: an email a machine
  wrote is read by a model, not by an agent's conversation. Each request is `model.spent`, counted as one written turn
  (a message, its tokens, its cost) by the totals (migration 000040). It is of no call and of no agent, so no log holds
  it: `metered_entries` (migration 000043) keeps it, at a position of the logs' own sequence taken under the feed's
  lock, and the usage feed reads the two by one cursor. A row of `GET /v1/usage` and `/v1/ops/usage` says `app`, the
  app whose flow asked, with `agent` and `call` empty; the console's Usage lists it under the app, tagged `flows`.
  `flow_marks` is held to row-level security, which 000042 left out.
- **An address may be read by an app's flows.** `POST /v1/numbers` with `channel: "email"` takes `app`: each email to
  the address is that app's event `mail.received` (`{to, from, from_name, subject, text, message_id, date}`, read
  whole, a machine's too), and opens no conversation; `GET /v1/numbers` names it (migration 000041).
- **A Page with an Instagram account and a token that cannot answer it is refused.** `PUT /v1/carrier`
  with `kind: "messenger"` asks Meta what the token may do (`debug_token`, with the app's own token), and a
  Page with an `instagram_id` whose token lacks `instagram_basic` or `instagram_manage_messages` is `400`,
  naming what it lacks. The token Meta's Messenger settings generate answers Messenger alone: every Instagram
  reply would have been refused at Meta, with nobody told.

## 0.11.54 — Messenger and Instagram are channels an agent answers; a WhatsApp template from every surface, its words opening the conversation (2026-11-27)
- **A website's chat is written, even in a room.** A row's `spoken` (and the list's `medium` filter, and the inbox's pills)
  meant a room opened; every web visit opens one, so a chat read as a web call. `spoken` is now a phone call or a web visit
  whose caller joined to talk, and `call_facts.in_room` keeps what it meant, for the reaper. Migration 000039 folds both
  again from the log.
- **The widget greets once.** An agent's greeting with a word in **bold** was not recognised against the page's plain
  `greeting`, so each call that opened on a conversation already on screen drew it again. And a conversation kept
  before its greeting reached the page (the browser joined the room after the agent said it) opened empty on every
  later visit: it now opens on the greeting. `widget/README.md`.
- **Messenger and Instagram.** An org brings a Facebook Page as an account (`PUT /v1/carrier` with `kind: "messenger"`: its id,
  a Page token, its Meta app's secret); the gateway finds the Instagram account linked to it and subscribes the Page to the
  app. The Page's id routes to an agent on the channel `messenger` and the Instagram account's on `instagram`; Meta's
  bodies (`object: page` and `object: instagram`) are taken on the WhatsApp webhook, signed by the org's app, and each
  contact (`messenger:<PSID>`, `instagram:<IGSID>`, named by Meta once) has a written conversation, answered from the Page
  with seen and typing, voice notes heard. Migration 000038. Studio agents and the insights count both channels.
  `docs/protocol/messenger.md`.
- **A second template to a contact who never answered is a template.** The door wrote the words as a plain message on the
  conversation going, which an earlier template had opened: Meta refused it ("Re-engagement message"). Now a contact
  who did not write within 24 hours is sent the template, and the agent is told its words on that conversation.
- **A judge reads the conversations a call carried on.** A call that continues earlier ones with the same contact is
  judged with their turns before it (the last 6000 characters of up to ten calls), marked as not judged: until now an
  agent that took up what it said there was judged to have made it up, or never to have said it was a virtual assistant.
- **A template's words open the contact's conversation.** `text` on `POST /v1/agents/{slug}/template` (and on a flow's
  `template` step) is what the template says once filled: it is the first turn of an outbound WhatsApp call of the
  contact's, with `metadata` on its `call.started`, and the answer names the `call`. What the contact answers lands on
  it with those words before it, the console's thread shows the message, and a conversation that went quiet is carried
  on as any is. Until now a template was said nowhere: a contact's "sí" opened a call that began on it. The turn is
  sent by nobody (the template carried it); a contact whose conversation is still open is written on it, with no template.
- **A web visitor is the same visitor in every conversation their browser opens.** Every mint answers a
  `visitor_token`, signed by the gateway for a year and bound to the org and env, and takes it back as `visitor_token`:
  the new call's caller is the visitor it names. A page Pinecall hosts keeps it in a cookie of its own name
  (`pinecall_visitor`, HttpOnly, Partitioned), so a reload, a new chat or a call after a chat is one contact.
  Until now each new conversation was a new `web_…` visitor, and one person's visit was five or ten rows.
- **Where a web visitor was.** A web call keeps `visitor {ip, user_agent, country}` beside its facts (migration 000037),
  said on a row of `GET /v1/sessions?visitors=true`: a hosted page's door reads the browser's own request,
  `POST /v1/tokens` takes `visitor_ip` and `user_agent` from the tenant's server, and the country is read from the
  address with DB-IP's free table (CC BY 4.0), which the image carries (`PINECALL_COUNTRIES_FILE`). No entry of the
  call carries it: an SDK released before refuses an entry with a field it does not know.

- **An agent sends a WhatsApp template through the gateway, and the sandbox answers it without sending.** `POST
  /v1/agents/{slug}/template {to, template, language, variables?, from?}`, on the `talk` scope, sends one template
  approved at Meta from the number the agent answers WhatsApp at, on the org's own token, and answers Meta's id of the
  message. In the sandbox nothing is asked of Meta: the same answer with `simulated: true`, no id, and no WhatsApp number
  needed, so an agent's goldens cost no message. A contact who asked for no more messages is refused in both. The door
  itself shipped in 0.11.53, with no line here. New with it: a flow's `template` step (`{agent, to, template, language,
  variables?, from?}`), which ends with `{sent, simulated, message_id, from}`.

## 0.11.53 — a benchmark of your agent from one command: spoken calls placed by a callers service, a report that plays every call, and a gate for CI (2026-11-26)

- **A model billed by the minute is priced.** A speech-to-speech model whose vendor bills the minute of its session
  (xAI's `grok-voice-3.0`, $0.08) reports no token and was listed unpriced on every call. A rate in `minutes` for a
  model now prices its usage row by the session's seconds, and the shipped price list carries
  `xai,grok-voice-3,minutes,0.08`. A box set up before it takes the row with `pinecall-runtime providers prices`.
- **A comparison in the console is its benchmark, with the numbers `pinecall benchmark` prints.** The board of a
  comparison holds each setup to two bars typed on the screen (90% of calls completed, a reply within 1.5 s) and
  says the verdict; a setup's card has the share completed with the range it plausibly sits in, the reply (middle,
  90th and slowest), what a completed call cost and how it heard its callers; under the grid of tasks are each
  judge and each round a setup a column, the calls that failed with their judge's reason and the ones that do not
  count with why, each a row that opens the call. The numbers are made by the code the CLI's report is made with
  (`@pinecall/agents/evals`): the board had its own, which counted a setup's share its own way and had no interval,
  no 90th reply and no bar. Other comparisons of the same agent are offered over the board and read with the open
  one as one table (`/simulations/compare/cmp_…+cmp_…`); **Download report.json** hands over the CLI's file, each
  call's lines read, no recording beside it. Conditions stay the CLI's.
- **A comparison places again a call that did not count, and rings no more a vendor that refused for good.** A call
  its caller, the platform or a vendor's own failure broke stays a row, `valid: false`, and another is placed in
  its stead: twice at most for each call planned of its caller and setup, never past the org's `comparison_calls`,
  then its place is refused saying why. A `component_dead_end` stops its setup, and a refusal for payment every
  setup that names the vendor (`stopped: [{against, why}]`): their calls still waiting are refused in the vendor's
  words and cost nothing. `GET /v1/simulations/compare/{id}` says `playing` while a gateway plays it, which is
  what a reader waits on; the line is read every 5 s once all is placed. On 2026-11-26 a comparison of 140 ended
  at 121, and xAI was rung fourteen times after its first 402.
- **A vendor that refuses the connection for payment ends the call at once, and a callers process plays two.**
  xAI answers the realtime handshake of an account out of credit with a bare `402`, which its client reports as
  "connection error": fourteen calls were retried and said not to have been answered. The status behind a
  connection error is read now: a refusal (`401`, `402`, `403`, `404`) ends the call on the first, in the words
  `xai refused this call: it answered the connection 402 Payment Required`. `PINECALL_CALLERS_PER_PROCESS` is 2
  (was 3): with twenty calls at once a process holding three woke 55 to 66 ms late and two callers' voices broke up.
- **A simulated call says whether it measured its agent, and a table counts only those that did.** A public
  table of 140 calls had 101 whose simulated caller's voice broke up on the way, and calls a vendor refused for
  credit counted as the models' failures; nothing said so. Every comparison row and every run's row now carries
  `valid` and, when false, `invalid` `{kind, why}`: `vendor` (an `error` of `component_failed` or
  `component_dead_end`), `platform` (never served, the worker gone, the session broken, the app stopped, or an end
  in error with no reason), `caller` (the caller broke on the line, or its voice broke up: over ten silences of
  20 ms or more a minute of its lines). The caller's leg counts those silences as it plays (`caller_line`:
  `speech_frames`, `breaks_in_speech`, and `broke` when it broke), and a list reads its page's errors in one
  statement (`calls.list_errors`). A call that does not count ranks after those that do (`evals.service.validity`).
- **A vendor that will not serve the account ends the call at its first refusal.** OpenAI answers "You have no
  credits remaining" with a 429, the status of a rate limit, which livekit retries: on 2026-11-25 five simulated
  calls went on with a model that answered nothing until their ten minutes ran out. A refusal whose body says the
  account cannot pay (`insufficient_quota`, a billing limit, "credit balance is too low", a spending limit) now ends
  the call as a bad key does (`component_dead_end`, ended by the platform), on every call; a rate limit is retried
  as before (`providers.is_unpaid`).
- **A simulated caller is played by a callers process, and a gateway only places it.** Every simulated caller
  of a spoken call was a task of the gateway that took its request. Nineteen at once on that one loop were late
  with their frames: the room heard 20 to 100 ms of silence inside the caller's words, 36 to 55 times a minute, in
  101 of 140 calls of one run, whose table was thrown away; and a gateway started again ended every one on the
  line. Now (1) a spoken simulation's caller is a row (`caller_jobs`, migration 000036), written by the gateway
  with the simulation whole, and claimed by one process (`for update skip locked`), the caller of the org that
  holds the fewest first; (2) `pinecall-runtime callers start` is that process's service: several processes,
  each a loop with nothing on it but three callers (`PINECALL_CALLER_PROCESSES`, `PINECALL_CALLERS_PER_PROCESS`),
  which claims nothing for ten seconds after its loop woke 50 ms late, and which, told to stop, claims no other
  caller and ends with the calls it plays, eleven minutes at most; (3) a caller that breaks before its call began
  says why on its row and a gateway ends the call with it; one its process left is played whole by another when
  its call never began, once, else the call is over and its comparison places it again; (4) an org's place on its
  line is that row, counted under the org's lock, so `GET /v1/simulations/limits` reads the same `on_the_line` on
  every gateway and goes back to nothing when the calls do; (5) each caller's leg counts the frames it handed to
  the room late and keeps the count with the call (`call_facts.caller_line`); (6) a gateway told nothing of a
  callers service (`PINECALL_CALLERS_SERVICE` unset) claims and plays callers itself, three at once, by the same
  rows. A server's compose runs the service as `callers` and the chart as `pinecall-callers`. A gateway of the
  release before plays its own callers and writes no row: both run side by side through a rollout. No wire change.
- **A job outlasts a busy gateway, and a room it leaves unopened is offered again.** Thirty simulated calls played
  by one gateway on a pool of eight connections: for two seconds none came free, three jobs of twenty were answered
  `503` on the read of their agent, each ended on that one answer, and their rooms, held for their worker since the
  job was accepted, were rung by nobody while their callers waited 110 s. Now (1) what a job asks before its call is
  open (its routes, whose ring it is, its agent, its stages, what it plays a held caller) is asked again while the
  gateway is away or busy, on one wait of thirty seconds they share (`kit.retry.Within`, `jobs.service.client.arriving`),
  for a call's first job, the overflow's and the job that takes a call up; (2) a job that leaves before its call is open,
  whatever took it out, gives its room back (`DELETE /v1/fleet/rooms/{room}/taken`) and the sweep offers it again; a job
  that returns because the call is another job's gives nothing back; (3) a simulated caller reads its call's log from
  the last entry it read, where every beat read the whole of it (82 KB by the end of a call, thirty at once on one
  gateway): `evals.service.turns.SoFar`, one reading a call for its waits and its next line; (4) the two `503` of a
  database too busy to answer say `Retry-After: 1`, and no other `503` does. No migration.
- **A simulated call that was placed never vanishes.** A simulated call is played by a task of the gateway that
  nobody awaits, and a comparison's calls are placed by another. Twenty calls placed together on a gateway whose
  pool is eight: the twentieth found no connection in two seconds, its task ended with a warning in the gateway's
  log, and the comparison read twenty planned, nineteen rows, none waiting and none refused for good, the command
  that followed it never returning. Now (1) a call is its comparison's row from the transaction that claims it,
  with how it was placed: what the agent runs on and the comparison were kept later, by the task, in a transaction
  of its own; (2) whatever breaks a caller before its call began ends the call saying why, as a seat never got
  already did (`error` on its log, `never_served`), a fault of the gateway's own named by its kind alone, and a
  written call whose caller breaks on the line is ended whatever broke it; (3) a comparison's call that cannot be
  placed is a refusal in its table whatever refused it, and the calls behind it are placed; (4) work with no
  request behind it asks the database again when the pool is full, twenty seconds at most
  (`postgres.when_free`), then says `the database was busy`: the placing, the plan's "still placed", each read of
  a call's log by its caller, what the caller keeps with the call, and a waiting caller's ask for its seat, which
  is a seat not got this time. And one of a gateway's callers at a time waits for the fleet's turn: each waiting
  on Postgres's lock in its own transaction held a connection, which is how eight were all taken.
- **The seats simulations wait for are shared between orgs.** A simulated caller that found no seat asked again
  every two seconds, and the seat that freed went to whichever asked first: one org's comparison held every seat a
  waiting caller may take, and another org's call waited behind all of its calls, up to forty-five minutes. A
  caller told to wait now stands in its fleet's line (the table `seat_turns`, migration 000035), and a freed seat
  goes to the org that holds the fewest seats of the fleet, then to the caller that has waited longest: two orgs
  evaluating at once come to half each, one that arrives late is given the next seats that free, an org alone
  still takes them all, and no call on the line is ended to make room. The line is rows, so both gateways answer
  the same. A caller that gives its wait up leaves the line at once.
- **A room a worker accepted is not rung again.** A room was its worker's once its agent joined it, which a job's
  process does after it started; a room nobody had joined 12 s after its offer was read as a job LiveKit gave to
  nobody and offered again. On a worker starting many jobs at once a process takes longer than that: the room got
  a second job, whose open was served as the first's said again and whose seal ended the call in the middle of the
  first job's conversation (four simulated calls of thirty, nineteen starting at once). A worker now says a room is
  its own as it accepts the job (`POST /v1/fleet/rooms/{room}/taken`), gives it back if the job never starts
  (`DELETE`, the same path), and counts the jobs it accepted and has not started in its heartbeat. And a job that
  opens a call another job of its room opened already is answered `410` and leaves the room as it is: `POST
  /v1/calls` carries the job's `seat`.
- **A simulated caller stays on the line until it is told how its call ended.** It was told to hang up "once you
  have what you came for", and a caller that had just said yes to a time took that for having it: it left while the
  agent asked its name, and the call was judged a failure of the agent's. It now hangs up only once the business has
  said that everything it called for is done, or cannot be, and answers a question it was just asked.
- **A caller's room may come and go: `ambience_turns`.** A persona's `behavior.ambience_turns` (0 to 1, 1 unless
  said) is the share of the caller's own lines the ambience is heard behind. At 1 it is the room it was, from the
  caller's joining to its hanging up, under the agent's answers and through every silence. Under 1 each of the
  caller's lines is a draw: the room comes up as the line starts and is gone with its last word, and nothing plays
  anywhere else. A television with voices that never stops is taken for the caller by ears with no filter, and by
  two of the three realtime models tried; behind some lines it troubles the hearing and takes no turn.
- **A slow simulated caller pauses, where it was stretched.** A persona's `speed` below 1 slowed its whole line, the
  pitch kept: every syllable drawn out and not one pause. Its words are now said a third of the way slower and the
  rest of its slowness is silence held where the voice already breaks, between phrases, a little more or less each
  time. A `speed` above 1 is the tempo it was.
- **A realtime model reads the agent's view.** The view (what `render()` returns: the day, who calls, what the
  agent holds for them) is sent with each request to a pipeline's model; a realtime model takes no request of
  the agent's, and was given the static blocks alone. Its session's instructions carry the view now, and are
  written again when it changes. Until then a realtime call's model knew nothing of the call's state: it asked a
  patient for the id of a visit the agent held, or booked a second visit where it was asked to move one.
- **A simulation's values name a realtime model.** `against: {realtime: "vendor/model"}` on `POST /v1/simulations`
  and `/v1/simulations/compare`, and in a test room's values, runs that call on a model that hears and speaks itself,
  as the agent's own `realtime` setting would: a comparison places the pipeline's models and the realtime ones
  together. Asked of a written call it is refused (`400`), and on a key that is not the org's own (`409`, `503`),
  before anything is placed. A model to think with named for a call takes it off the agent's realtime one.
- **A comparison its gateway left is taken up by another.** A comparison was coroutines of the gateway that took
  its request: a release ended it and said so to nobody, its waiting calls never placed and the command following it
  never returning. Its plan now keeps what each call is placed with, each caller's brief and the key that asked; the
  gateway that plays it says so until its last call ended, and one that stops saying so has the comparison taken up
  by another, which places again every call that had not ended and goes on with the rest.
- **A quarter of a fleet's seats is never a simulation's.** A simulated caller, which waits for a seat where a person
  is sent the overflow's sentence, takes one only while a quarter of the fleet's seats would stay free (two of eight).
- **A simulated caller answers a realtime model's turn when it ends.** The caller read the agent's answer off the log
  as a turn followed by `listening`; a realtime model's session says `listening` an instant before its turn is written,
  so no answer ever landed and the caller stood silent until the agent's idle line ("Are you still there?" five times
  a call). Which of the two landed first is no longer asked.
- **A seal that answers late is asked again, not written down as an error.** The worker waited thirty seconds for
  `POST /v1/calls/{call}/sealed` and asked once; under load the gateway's seal, which judges the call before it
  answers, outlasts that, and went on to seal the call all the same. The worker asks again within two minutes, and a
  seal the gateway finished answers that it is over, which is that seal done.
- **Simulated callers placed together no longer take each other's seat.** A spoken simulation asked whether
  the fleet had a seat and offered its room seconds later, so every caller of a comparison waiting on a full
  fleet saw the same free seat: the ones past it were answered by the overflow's sentence and counted as calls
  (twenty-nine of sixty, on 2026-11-24). A seat is asked for and taken in one step now, the fleet's seats held
  for it, and an offer keeps its seat from the call's opening until its worker's next heartbeat says the call
  (`offers.opened_at`, migration 000034), which also keeps a real call from being offered to a worker that just
  filled. A simulation waits for a seat as long as a comparison places its calls (45 minutes; it was three),
  and one that never gets a seat ends, saying why on its log, where it was left with no entry and no end.
- **A room its worker did not open is offered to that worker again when it is the only one with a seat.** On
  a fleet of one worker the second offer went to the overflow, so a job LiveKit gave to nobody (it had not yet
  heard the worker free) ended in "all our lines are busy". A simulated caller's room is never sent to the
  overflow: it waits for a seat. A simulation no agent ever joined ends too, saying why.
- **A simulated caller takes its seat before it opens anything, and a server's processes may hold 65,536
  files.** A caller that waited for a seat with its voice already open, as the first cut of the change
  above had it for an afternoon (2026-11-24), held sockets while it queued: twenty of them took every one of the 1,024 files Docker gives a
  container, and a gateway refused whatever needed a new one. The seat is taken first, with nothing open,
  and the room is rung once the caller is ready; `server.yaml` raises the limit for every runtime process.
- **Only the sweep rings a room again.** A simulated caller whose seat answered nothing took another itself, as
  an earlier cut of this change had it for an hour: it could ring a room whose call a worker had already opened,
  and the second job ended the first one's call in the middle (one call of sixty). The caller waits for its agent
  as long as the fleet keeps its room, the sweep rings it again, and the callers still waiting let a room that
  lost its seat go first. A simulation that never began ends whatever stopped it, not only for want of a seat.
- **The reaper leaves a simulated call that waits for a seat.** It has a call id, nothing on its log and no agent
  in a room, and was ended as `drained` after five minutes in a queue. It is left for as long as a simulation
  waits (45 minutes, and a margin).
- **A test room's values run its call whatever the agent's class declares.** `tuning` (the console's test room,
  `pinecall simulate --against`, a comparison) was laid over the org's settings, under the class: on an agent whose
  class declares `llm`, `stt` or `voice` it changed nothing and said nothing, so a comparison of four models ran four
  calls on the class's one under four names. It is laid over the agent as the call would run it now, knob by knob, for
  that call alone. A model or a voice named on another vendor leaves the first one's voice, plugin and options behind.
- **Every email the box sends carries a `Date`** (RFC 5322); a relay used to add it, or not.
- **The agent writes the first email.** `POST /v1/agents/{slug}/text` with `to` an address sends the first email
  of a thread from an address the agent answers email at, under `subject` (required), its `text` said as an SMS's
  is or, left out, written by the agent as a dialled call with no greeting opens (on `instruction`, else its
  greeting, else its prompt). `metadata` and `instruction` are a dial's, on an SMS too. The email goes under a
  `Message-ID` of the address's domain that names the thread, so the contact's reply lands on the same call;
  `Auto-Submitted: auto-generated`. The guards are an SMS's, keyed on the address; its calling hours are kept in
  the agent's `timezone`. A flow's `text` step takes the same fields.
- **An email call the contact opened greets nobody.** The class's greeting went out as an email of its own before
  the answer: every agent with a greeting answered every first email twice.
- **A server waits for its workers to answer.** A worker or an overflow that died at start was taken as up,
  because none had a health check: a deploy said it had succeeded while no call could be answered (six minutes
  on 2026-11-23). Each now answers its health on a port of loopback (the overflow's is
  `PINECALL_OVERFLOW_HTTP_PORT`, any free port unless named), compose waits for it, and Docker starts again one
  that stops answering.
- **A server's processes hold what a cluster's pods hold, and no more.** Every process of a server ran as root
  with Docker's capabilities and a root filesystem it could write; each worker was handed the env file whole,
  the database's owner, the vault key, the operator's key and the signing key among it; the gateways connected
  as the owner, whose password was the image's; Redis asked none. Now each runs as a user that is not root
  (10001, or Postgres's and Redis's own), with no capability (Caddy keeps one, for ports 80 and 443), no
  privilege to gain and a read-only root; a worker and an overflow are given their reads by name and none of
  those; the gateways connect as `pinecall_app`, which `setup` makes, grants every table's rows and changes no
  table with (`PINECALL_DB_APP_URL`); the owner's password is drawn; Redis asks one
  (`PINECALL_REDIS_PASSWORD`), and LiveKit's and SIP's configs, which held LiveKit's secret in files of their
  own, are said from the env file's values. A one-shot service, `own`, makes the recordings and Caddy's
  certificates the runtime's user's. `infra/server/fence`, which `make server` runs as root, keeps the cloud's
  metadata, and with it the machine's identity, from the runtime's processes. A test now holds the server's
  compose file and the chart's worker to the line pinecall.io/security says one holds.
- **A server asks for its certificate as soon as its name arrives.** A server set up with `--unpointed` has a Caddy
  that asked for the certificate while the name was still elsewhere, was refused, and waits longer after each
  refusal: after half an hour, ten minutes between tries. A name that had just been moved went unanswered for
  the rest of such a wait (six minutes of a cutover on 2026-11-23). `local up` now starts Caddy again when the
  name points at the machine and Caddy holds no certificate for it, so it asks at once, for every name it serves;
  a Caddy that holds the certificate, or a name that points elsewhere, is left as it is.
- **A server's hosted apps each run in a sandbox.** A server ran what `pinecall deploy` sent as processes of one
  user (`PINECALL_RUNNER_ENGINE=processes`), which is right only where every app is the operator's own: one org's
  code could read another's sources and secrets, the runner's key, and whatever the machine's identity could.
  `PINECALL_RUNNER_ENGINE=containers` runs each app as a container of the machine's Docker under gVisor, as a
  cluster's pod is: no root, no capability, a root filesystem it cannot write, a ceiling on its memory, its
  processors and its processes, its release given on the install's input and never a folder of the machine, its
  environment never on a command line, and a network of the apps' own (`PINECALL_RUNNER_NETWORK`) that
  `infra/server/runners` fences from the machine, its neighbours, the cloud's metadata and the other apps. It
  starts no app on a machine whose Docker lacks the sandbox or the network. The apps go on running while their
  runner is started again. On AWS the apps' machine reads no secret (`apps_reads_secrets` names any it must) and
  its metadata answers one hop, which a container is not.
- **A server carries production.** `setup --domain` made a small server: a fifth caller of an environment heard
  silence, an update cut every call in flight, nothing ran the night's erasure, the image could only be built on
  the machine, and the Caddyfile had room for one name. Now each environment has an overflow beside its worker
  and its own seats (`PINECALL_SANDBOX_MAX_JOBS`, `PINECALL_PRODUCTION_MAX_JOBS`); a worker told to stop is given
  the ten minutes of its drain; `retention nightly` is a service that runs the night at 04:00 UTC; `--image <ref>`
  runs a registry's image, the one a cluster runs, on every process; `--unpointed` makes a server ready before
  its name points at it; `local restore <dump>` replaces the machine's database with another runtime's;
  `<dir>/sites/*.caddy` are sites of the operator's own; the apps' pages get their certificates one by one, each
  once `GET /v1/pages/known` says the name is a page; and SIP's audio ports are a line of the env file
  (`PINECALL_SIP_RTP_PORTS`). `docs/the-runtime-cli.md`, "A server that carries production".
- **A server answers through an update.** It ran one gateway, away the half minute it takes to start each time
  `setup` or `local up` ran (58 s measured on four busy cores). It runs two now, as a cluster does, behind Caddy,
  which sends a request to one that is up, the browser's and on a port of loopback the workers' and LiveKit's
  too; they are started again one after the other, the second once the first answers. `local up` writes the files
  a server's settings decide (the pages' domain, SIP's ports) and has Caddy read its own again, where a changed
  setting waited for the next `setup`; and each worker keeps one process warm (`PINECALL_IDLE_PROCESSES`), as a
  cluster's does, where it kept one a core. Postgres's image is built when its files changed and not on every
  run: a build of the same files is a new image to Docker, and each `setup` and `local up` stopped the database
  to start it on that.
- **A server backs its database up.** It kept none: the database was one Docker volume. With
  `PINECALL_BACKUP_URL` (`s3://…`, `gs://…`) in its env file, Postgres archives every finished WAL segment there
  and a service beside it takes a base backup a night, 35 days kept, with Barman's tools for an object store, the
  ones a cluster's Postgres uses: the database is restored to any moment of those days. The package's Postgres
  image carries the tools; on a laptop nothing is archived.
- **On Google Cloud the hosting cluster obeys `deletion_protection` too.** The cluster's variable reached the
  main cluster alone, so a deployment with `hosting = true` could not be destroyed by Terraform: the hosting
  cluster stayed protected whatever the variable said.
- **A hosted app asks its node for what the runner is told.** `PINECALL_RUNNER_APP_CPU` (`100m`; charts/hosting's
  `appCpu`) is what each app's pod asks of its node, in thousandths of a core; what it may take is half a core
  either way. Unset, it asks for that half core, as before, which is how a cluster that bills a pod by what it
  asks is told its size. An idle app was measured at a hundredth of a core: on nodes of the operator's own, a
  node then holds as many apps as it has memory for, a gibibyte each (what a pod's install step is given), where
  the half core each asked let it hold three.
- **A deployment can be three nodes.** An environment's media can run on the core node
  (`envs.<env>.mediaPool: core` in charts/pinecall; `media_on_core` in the AWS cluster's variables, which opens
  that node's media ports), and what a worker's pod asks of its node is a value beside its seats
  (`envs.<env>.workers.core.resources`, `.scaled.resources`), so the calls answered with no wait are sized to a
  machine that is on anyway instead of a second one kept warm. On AWS the Gateway gives every backend a default
  (its pods as targets), so a route of another chart can no longer stop it being built, and the cluster runs the
  metrics server. `infra/README.md`, "A small deployment".
- **The runtime's deployment is written for AWS too.** `infra/terraform/aws/` makes the same cluster on Elastic
  Kubernetes Service (the pools under the same label and taint, Secrets Manager, an S3 bucket for Postgres's
  backups, an Application Load Balancer for the charts' Gateway, an Elastic IP for each env's media node, the
  registry and a builder), and `infra/make/aws.mk` is its side of the `Makefile` (`PROVIDER = aws`). The hosted
  apps run on a fenced pool of the same cluster, under gVisor, rather than on a second one. The charts take what
  AWS needs as values beside Google's, which render as they did: `ingress.aws`, `kubeip.annotations` with its
  `filter`, and for charts/hosting `secrets.provider`, `pool` and `runtimeHandler`. A cluster was made from it
  from nothing and a database moved onto it (`infra/README.md`, "On AWS").
- **The infra's Terraform is a tree for each cloud.** Google Cloud's roots and modules moved from `infra/terraform/`
  to `infra/terraform/google/` (`bootstrap`, `project`, `cluster`, `modules/…`), with `modules/addons`, which names no
  cloud, left where every cloud's cluster calls it; and everything of gcloud's in the runtime's `Makefile` is now
  `infra/make/google.mk`, read because the operator's `<cluster>.mk` says `PROVIDER` (Google's unless said). Nothing
  made changes and no state moves: an operator runs `make tf-init CLUSTER=<cluster>` once, since a root's modules are
  found from where it now stands. `NAME` in `<cluster>.mk` names the cluster where its files are named otherwise.
- **A cold transfer of a phone call leaves.** `call.transfer` to a number on a caller's SIP leg was refused by the
  media plane with `transfer_to must be a valid SIP(s) or TEL URI`: the gateway passed the number bare. It now sends
  the REFER to the number's `tel:` URI; the app still writes the number in E.164 form and `call.transferred` still
  says it that way.
- **A Twilio trunk takes its callers' transfers.** Twilio makes a trunk that refuses every REFER, so a cold transfer
  was refused by the carrier even when it left. The gateway makes its trunks with `TransferMode=enable-all`, and a
  number's import has a step for it, "the trunk sends a caller on when an agent transfers them": a trunk made before
  gets it the next time one of its numbers is imported.
- **A tool's announcement that has played no longer ends the request.** A line a tool said while it ran, played to
  the end before the tool answered, reached the model as the request's last turn, in the agent's own voice: Anthropic
  refused it (`final assistant content cannot end with trailing whitespace`) and the call ended in an error, unless a
  lookup of the turn happened to follow it. The model is now told the line was said, as it already was for a line
  still playing, and answers the tool's result.

## 0.11.52 — the callers an agent is tested with live in its test folder, beside its goldens; one Calls page lists every conversation (2026-11-19)

- **One Calls page lists every conversation.** Messages and Emails are no pages of their own any more: a phone call,
  a web call, a website's chat, WhatsApp, SMS and an email are one list, each row saying its kind, and **Showing**
  narrows it to one. Simulated callers and golden runs are tests and stay hidden until **Tests** is on. What has not
  ended comes first in two groups: the calls with somebody on the line, then the written conversations open and
  waiting for a reply; the Live chip counts the first alone. A link kept to `/messages/…` or `/emails/…` opens the
  conversation on Calls.
- **A kind of conversation is asked of the gateway, whatever its age.** The console narrowed the fifty newest
  conversations it held: picking "Phone calls" listed nothing in an org with thirteen, two of them among its newest
  fifty. `GET /v1/sessions` and an agent's sessions take `medium` (`voice` or `text`) and `tests` (`false` leaves out a
  golden's runs and a simulated caller's calls, `true` lists them alone); the console asks with the kind picked, the
  tests switch and the words searched, lays the rows it follows live over the answer, and has **Load older**.
- **A list says, when asked, whether a call is spoken.** `GET /v1/sessions` and an agent's sessions take `spoken=true`:
  each row then carries `spoken`, which tells a web call by voice from a website's chat (both `web`). Left out, the row
  is the one an app built before reads.

## 0.11.51 — live is somebody on the line and never a written conversation; Emails is a page of its own, with a mailbox's server and the org's template in an agent's channels (2026-11-19)

- **A mailbox's server is changed without its passwords.** Brought again with no `password`, a mailbox keeps the one
  it had (as with no `smtp_password` it keeps the relay's), what it keeps is verified with the rest, and `GET
  /v1/carrier` answers its `settings` (hosts, ports, logins, name; never a password) for a form to show again.
- **A number written to stops saying it waits for its first message.** A call alone was noted on its number: a
  WhatsApp number, an SMS number and a mailbox said "Waiting for the first message" however many they had answered.
  A message is noted on its own channel's route now, and a mailbox, which the box reads itself, waits for nothing.
- **`live` is somebody on the line, never a written conversation.** Every call nobody had sealed was said live, so a
  WhatsApp, SMS or email conversation, open for hours between two messages, counted as a call going on: "1 live" in the
  console over a Calls page that lists none of them, `live` in `pinecall sessions`, in the MCP and in the insights.
  A row of a list, `GET /v1/calls/{call}/state` and the insights' `live` say it now only of a channel somebody stays
  on (a phone call, a web call or chat). A written conversation is open while its `status` is not `ended`; a
  supervise verb, a stream and its log work on it as before. The console's counts follow the gateway, its status chip
  reads "Open" on Messages and Emails. The CLI before 0.11.51 refuses `supervise` on an open written conversation as
  ended: update it.
- **The insights' `live` counts calls.** A head claimed for a call that never wrote an entry was counted with the
  written conversations: an org with nothing going on read `live: 4`.
- **An email with no template: text alone, or simple HTML with its images.** `PUT /v1/org/email/layout {text_only:
  true}` sends the org's emails as one `text/plain` part, no HTML beside it (migration 000033); with nothing chosen
  they stay simple HTML on white. A reply's words may show an image, `![what it shows](https://…)`. The preview tries
  either whatever the org keeps (`text_only`, `plain`). The console's card has the four choices side by side: Text
  only, No template, Simple, HTML.
- **Mailboxes are their own page in the console**, never listed under Numbers. A mailbox's page says what an email to
  it goes through in an email's words, and holds its **Server settings** and the org's **Email template**; the
  sandbox's test line ("Call from your mobile") shows under phone numbers alone. The pages of a conversation say
  what it is (a call, a conversation, an email thread) in their actions, their menu and their numbers, and a written
  conversation shows the one model that thinks, with no ears and no voice.
- **The console's Emails page** holds the email threads, apart from Messages (WhatsApp and SMS). An agent's Channels
  tab shows each mailbox with its server and **Server settings** to change it, and an **Email template** editor: made
  from a brand, a colour, a logo and a footer, or written as HTML, tried live on a reply before it is kept.

## 0.11.50 — an agent answers email, each thread its own conversation, its replies set in the org's layout (2026-11-19)

- **An agent answers email.** An org brings a mailbox of its own as an account of kind `email` (`PUT /v1/carrier`:
  IMAP to read it, SMTP to answer from it, each with its login, SMTP's possibly a relay's such as Amazon SES), and
  routes its address to an agent on the new channel `email` (`POST /v1/numbers`, an address where a number goes;
  migration 000032). Every gateway passes over the routed mailboxes, each read by one at a time under a lease; the
  first pass answers nothing that was already there. An email nobody wrote as a person (a bounce, `no-reply`, an
  autoresponder, a list, the mailbox's own) is not answered. Each email thread is its own conversation, keyed by its
  first message's id; the reply goes out from the address written to, under `Re:` and the subject, threaded with
  `In-Reply-To` and `References`, marked `Auto-Submitted`. Its words are read for paragraphs, lists, bold, italics and
  links, everything else escaped, and set in the org's HTML layout (`/v1/org/email/layout`: its own, or a plain one,
  with a preview that sends nothing). The framework's channel rule `email` tells the model to write a whole email in
  one message. `docs/protocol/email.md`.
- **A new written conversation carries on the contact's newest one that is over**, and an email thread its own
  call: two email threads at once stay apart (one carried the other's turns as its own past), and an email
  answered after a restart, or after the thread went quiet, goes on its own thread's call, found among the
  contact's newest email calls by the thread its `call.started` names (`live/service/resuming.py`).
- **The console reads an email call as a mailbox does**: the thread's subject, a card an email, the agent's
  set in the org's layout as the contact received it; Messages lists each email thread on a row of its own,
  by its subject.

## 0.11.49 — a flow writes to somebody by SMS, and an open written conversation reads as open (2026-11-18)

- **A flow writes to somebody.** A step of kind `text` asks `{agent, to, text, from?}` and sends the contact one
  SMS as `POST /v1/agents/{agent}/text` does, past the same guards. It is over as it is written, with `{sent: true,
  call, from}` or `{sent: false, refused, message}`, read by the flow as a refused call is. `docs/protocol/flows.md`.
- A text the agent sends first is held to the hours and the daily pace of a call, on purpose: under the TCPA a text
  is a call. `docs/protocol/numbers.md`, "SMS".
- **The console says an open written conversation is open.** A WhatsApp or SMS thread stays open for two hours
  after its last message, and its row said "On a call now" with a clock running and the dot of a live call. It
  says "Conversation open" and the hour it started, under "Open".

## 0.11.48 — an agent writes first by SMS, and a person's message on a thread reaches the contact (2026-11-18)

- **An agent writes first.** `POST /v1/agents/{slug}/text {to, text, from?, consent?}` sends a contact one SMS
  as the agent, from a number it answers SMS at: on the conversation the contact has going, or on a new one
  that passes every guard a dial does (a stranger, the consent, the hours, the pace) on the same ledger. The
  call is `outbound`, carries on what the two last said, and greets nobody: the words given are its opening.
  A contact who stopped the messages in writing is refused in either environment. `docs/protocol/numbers.md`,
  "SMS".
- **A person's message on a thread reaches the contact.** `POST /v1/agents/{slug}/threads/{contact}/messages`
  sent its `say` without the verb's name, which the wire leaves out as a default nobody set, and the call it
  was for refused it (`422`). A verb the gateway writes itself is sent with its name.

## 0.11.47 — an agent says the languages its callers speak, a channel takes the agent's own words, and a stop word ends the conversation on any gateway (2026-11-18)

- **An agent says the languages its callers speak, and its calls run what takes them.** `language` is one
  tag or several with commas between (`es, en`), the main one first; with several, a caller may speak any of
  them and change in the middle of the call. Ears and a voice nobody named are chosen for them from the
  providers row, on a key the call's org may run them on: the row says what each transcriber hears (`heard`),
  what each voice's model speaks (`spoken`), which of them take several languages in one call (`multilingual`)
  and what runs in the default's place (`ears`, `speakers`). Until now the first ears that heard the language
  were chosen whoever could run them, and an org lent nothing of that vendor had its call refused. A voice
  that takes over (a default's `fallbacks`) is left out of a call whose language it does not speak. An agent
  that says its languages is listened to in those alone; the row's `hints` are for one that says none.
  `GET /v1/agents/{slug}/pipeline` answers `languages`, each stage's own, `warnings` for the voice as for the
  ears, and `suited`, the row's models that take them all with why this org cannot run one (not lent, no
  key); `?language=` asks what it would run in languages it is not set to. A setting that names no language
  is `400`. `docs/protocol/pipeline-api.md`, `operator-api.md`, `settings-api.md`.
- **The recording notice and the disclosure are said in the call's language, whatever it is.** They are
  written in the runtime for thirty-eight languages (eight until now, English for any other); for a language
  outside those the box's own model writes them once, the first time a call in it opens, and the box keeps
  them (`sentences/<code>` of its settings). `docs/protocol/gateway-api.md`.
- **A Studio agent is told to answer in its languages, and writes on each channel in its own words.** On a
  spoken call of an agent that says its languages the framework's "Answer in the language the caller speaks"
  names them, so no reply comes in a language the voice does not speak. A definition's `channel_rules`
  (`voice`, `chat`, `whatsapp`, `sms`) is the agent's own text for a channel in place of the framework's;
  `GET /v1/studio/channel-rules` answers the framework's. A definition that carries `channel_rules` is not
  read by a runtime before this one. `docs/protocol/studio.md`.
- **A persona that changes language in the middle of the call**, `switches-language`, in the library.
- **A voice note is heard by the ears for its agent's languages.** A WhatsApp voice note, or the audio of an
  MMS, was heard by the default's ears told no language: one in Arabic came back as English that sounds alike,
  as a call did. It is heard now as a call of that agent is.
- **A stop word ends the conversation whichever gateway it lands on.** A text that stops the messages is handed
  to the gateway holding the contact's thread before it is read, as any other message is: it landed on the other
  gateway on 2026-11-18, where the number went on the list and the conversation stayed open for its two idle
  hours. The fact now carries the conversation's call there too.

## 0.11.46 — a contact who texts STOP is written to no more, a written conversation opens on the one before, and the audio of an MMS is heard (2026-11-18)

- **A contact who texts STOP is written to no more.** A text that is, whole, a word that stops (`STOP`,
  `STOPALL`, `UNSUBSCRIBE`, `CANCEL`, `END`, `QUIT`, `REVOKE`, `OPTOUT`, or one the org adds) puts the number
  on the org's do-not-call list before the model reads it and ends the conversation; nothing more is sent, and
  what the contact writes is not answered, until `START`. One who asks in other words is taken off by the
  model, which carries the platform's tool `stop_messages` on every SMS conversation, or by the app's
  `call.opt_out`, taken on a written channel now. Three settings of the org's policy say what they are told
  (`sms_stop_reply`, `sms_help_reply`, `sms_stop_words`; migration 000031): by default the carrier confirms
  a stop word and the platform says one sentence when the agent took the contact off. A number that stopped by
  text is not dialled either. `docs/protocol/numbers.md`, "SMS".
- **A written conversation opens on the one before it.** A new WhatsApp or SMS conversation carries on the
  contact's newest call with the agent, on any channel, up to ten calls back, and greets nobody; it started
  with an empty history, and only the facts memory kept. A thread is taken up again on the newest call of its
  own channel: it was the newest of any, so a text that came while a WhatsApp thread was open went on that
  thread's call. The desk's written message finds the contact's newest thread, where a phone call after it made
  the thread unanswerable.
- **An SMS conversation counts its segments.** `call.summary` says `sms_segments` (received and sent, as a
  carrier bills them) and `sms_lent` (the platform's own carrier account carried them: a number bought from it),
  and the usage feed carries `sms_segments` and `lent_sms_segments`, which a billing layer prices. Letting an
  SMS route go empties the number's `SmsUrl` at Twilio.
- **The audio of an MMS is heard.** A message that carries audio (a phone's "audio message" to a number that
  is not on iMessage) is fetched at Twilio and read as what it says, by the ears a WhatsApp voice note is
  heard with.

## 0.11.45 — a number answers the phone, WhatsApp and SMS at once, and SMS comes through Twilio (2026-11-18)

- **A number answers SMS, through Twilio.** `sms` is a channel: `POST /v1/numbers {channel: "sms"}` on a
  number of a Twilio account (the org's, or the platform's for a number it bought) has Twilio post the
  number's messages to `POST /v1/sms/twilio/{mark}`, an address that carries the vault's mark on that number
  and is the proof of the post, since an API key signs no webhook. A contact's messages are one written
  conversation on the channel `sms`, answered from the same number through the account, a long reply in
  parts of 1,600 characters, each reply's standing (`sent`, `delivered`, `undelivered`…) a `message.status`
  entry. A number whose messages go to another service is refused until `move`. The agent is told how to
  write by SMS (plain text, short). The threads, the waiting messages and the hand-over between gateways
  carry the channel; a WhatsApp thread's name is as it was. `docs/protocol/numbers.md`, "SMS".
- **A number answers on more than one channel.** A number was one row with one channel, so a number that
  answers the phone could not also answer WhatsApp: importing it as WhatsApp replaced its phone route. A
  route is a number on a channel now (migration 000030: the key of `routes` gains `channel`, and a number
  is held once a channel across the box). Importing a number on one channel leaves what it answers on the
  other, trunk and rule included; `DELETE /v1/numbers/{number}`, `PUT …/env` and `GET …/path` take
  `?channel=` and answer `409` for a number on two when none is named; letting the WhatsApp route go no
  longer touches the phone's trunk; `GET /v1/numbers/available` says a number is imported for the channel
  its account answers. The console opens each route of a number, and `pinecall numbers drop` takes
  `--channel`. `docs/protocol/numbers.md`.

## 0.11.44 — a WhatsApp number of your own Meta app is heard and says where each reply stands, a simulated caller rings by phone, and a restarted process keeps its line (2026-11-18)

- **A WhatsApp number of an org's own Meta app is heard.** Meta delivers a number's messages to the webhook of
  the app the number lives in, signed with that app's secret, and the gateway knew one secret: the platform's
  own app's. An org that brought a number of its own app could reply on its token and never received a
  message. A WhatsApp account now carries its app's secret (`app_secret` on `PUT /v1/carrier`; bringing the
  account again without it keeps the one it had), `GET /v1/whatsapp/subscription` says what the org types in
  its app (the callback URL, a verify token the gateway knows again and stores nowhere, the field `messages`),
  and the webhook takes a body the platform's app signed, or one an org's own app signed for that org's number
  and for no other. A deployment with no Meta app of its own answers an unsigned body `403`, where it said
  `503`. `docs/protocol/whatsapp.md`.
- **A WhatsApp contact sees their message read and the agent typing, and can tap or speak.** A message is
  marked read as it is taken up, with "typing…" while the model writes and without it when a supervisor holds
  the conversation. A tap on a reply button, a list row or a template's quick reply is read as the words on
  it; a voice note is fetched from Meta and heard by the ears the org's calls hear with, on the same keys,
  and read as what it says. A reply longer than the 4,096 characters Meta takes goes out as several. An
  image, a sticker, a document and a location are still dropped.
- **A WhatsApp reply says where it stands: `message.status`.** Meta's receipts were answered `200` and thrown
  away. Each is now an entry on the contact's open conversation, `{message_id, status, to, error}`: `sent`,
  `delivered`, `read`, or `failed` with Meta's reason (the 24-hour window closed, a number that is not on
  WhatsApp). It is said by whichever gateway holds the conversation, and vouched for as a message is: a receipt
  an org's own app signed is said on that org's number alone. One that arrives after the conversation went
  quiet is dropped. An SDK from before this release reports the event as one it does not know, to its error
  listeners, and goes on. `docs/wire/events-control.md`.
- **A simulated caller rings the agent by phone, over SIP.** `via: "sip"` on `POST /v1/simulations`,
  `/v1/simulations/compare` and `/v1/evals/voice` seats the caller in a room of its own and dials a leg from
  it to the sandbox's own SIP service, in G.711 µ-law at 8 kHz, through the trunk that admits production's
  hand-overs and a rule of its own (`simulation`) that puts the leg in the call's room. The agent answers a
  phone call: the `phone` channel, a SIP leg for a caller, a BYE to hang up, at the number it answers in the
  sandbox or at the box's test line. The sandbox alone, on a box whose envs have a SIP service each; a spoken
  call alone. `docs/telephony.md`, "A simulated caller's ring".
- **A simulated line has a network, and it is done to the call's real packets.** `delay_ms`, `jitter_ms` and
  `rate_kbps` beside `packet_loss`: a line that names any of them sends every packet of the caller's through
  a TURN relay inside the gateway (`kit/turn.py`), its only ICE server, relays alone allowed, and each way
  crosses a link that loses at random, holds each packet the delay and its jitter and caps the rate behind a
  300 ms queue (`kit/link.py`). `packet_loss` was ten milliseconds of the caller's track silenced before it
  was encoded, which the room never missed as a packet: it is a packet the room never got now, concealed or
  asked for again as on a real path, so the same number is gentler on the agent's ears than it was. A line
  that names none joins as before, with no relay.

- **An agent whose process is connected is never left ringing nowhere.** A line was given once, by the gateway
  its process registered on, against what that gateway had heard by then. A tenant's process restarted in 72
  seconds, as it had four times that day, and its number rang nowhere for six minutes: one gateway had pruned
  the line it let go and went on saying it in its share, the other had pruned the line it gave and went on
  saying that, and the new process read a stale line as held and took none (`POST /v1/calls` answered `409 …
  nothing takes an unclaimed call`). An hour later a release rolled the gateways, the process connected to a
  new one while the old one still said the line, and the line went with the old gateway. A gateway now says its
  share again when it prunes it, and every time its view moves a line nobody holds and nobody let go of in the
  last minute is given to the newest process that takes a ring, by the gateway that process is on. `pinecall
  line release` with nobody else running the agent still leaves the line with nobody, for a minute: then it is
  the releaser's again, while their process runs.

- **Voice isolation is removed.** A spoken call's audio reaches the ears as LiveKit hands it. `voice_isolation`
  is no longer a setting of an agent, of a class (`voiceIsolation` in the SDKs) or of a test room, the console
  has no switch for it, and the image carries no model for it.

- **An `endpointing_ms` that ears which end the turn would refuse is refused where it is set.** Flux takes the
  agent's endpointing as its end-of-turn timeout, from 500 to 60000 ms. A class that set 250 was taken, Deepgram
  refused the connection of every call (`component_dead_end … status_code=400`), and the agent greeted a caller
  it never heard. `agent.configure` and `PUT /v1/agents/{slug}/settings` answer `endpointing_ms 250: …` with the
  band; ears that leave the turn open take any silence, as before.

- **A call in a language the default transcriber does not hear runs one that does.** Deepgram's Flux hears ten
  languages and writes any other as English that sounds alike: a new org's agent in Egyptian Arabic read
  "Detail it Morattossel" and told its caller it could not hear. The providers row now says what a vendor's
  ears hear (`heard`) and which ears a call runs for the rest (`ears`): an agent with a language set and no
  transcriber named runs the first that hear it, and ears are told only the hints they know. A transcriber the
  agent names is never swapped; `GET /v1/agents/{slug}/pipeline` answers `warnings.hears` when it does not hear
  the language, and the console's Configure says it under Language. The Studio's "How it sounds" step offers
  every language Configure does, Arabic, Hindi and eight more of India's among them, found by typing; nothing
  pinned reads as the guess it is. A simulated caller murmurs in Arabic and in Hindi.

- **A call in Hindi says its recording notice and its disclosure in Hindi.** Both were said in English to an
  agent whose language is `hi`; the other languages of India still hear them in English.

- **The count of an agent's calls reads the copies its list reads.** `GET /v1/insights` counted the reader's
  own copy alone, while a list of calls reads the reader's and the org's, and every copy for whoever opens
  colleagues': an operator looking at an org's agent read "0 calls in 30 days" over a list of seven. The window,
  its series, its tools and its slowest turns count the same copies as the list.

- **`pinecall login` no longer says "needs a key" of a stage the runtime lends.** The advice asked whether the
  host lends the whole vendor, and a trial lends models (`google/gemini-3.5-flash-lite`): a new org read `needs a
  key` beside the model its calls already ran on, and was advised another vendor's voice than the one it speaks
  with. The lending is asked for the model the stage names.

- **An agent with no tool, written as a class or in Studio, answers the turn it lost.** A class with no tool
  read "To act, call a tool" from its SDK, and every history opened with the clock's pair, a call to a function
  nobody declared: on the turn a caller asked for something done, Gemini wrote a call and Google ended the turn on
  `MALFORMED_FUNCTION_CALL`, nothing said. A call with no tool is told so by the session on every request, after
  the caller's words, whatever SDK wrote its prompt, and reads the day as a line of text; a call with a tool
  reads what it read.

- **A Studio agent with no tool says it in its own words.** Told what it could not do in one fixed sentence, the
  model repeated the sentence ("I have taken this down, but I cannot complete it myself") whatever was asked. It
  is told to stay warm, read the details back once, and say in its own words that it has noted them and cannot
  confirm it itself; never that something is done, nor what happens next unless its instructions say it.

## 0.11.43 — a Mac's own Ollama keeps its models, a Studio agent with no tool answers, and a failed release is said first (2026-11-17)

- **`setup` leaves alone a model the machine's own Ollama already holds.** On a machine where an Ollama already
  answers (a Mac), `setup` ran `ollama pull` for every open model, the ones held too. A pull asks the registry even
  then, and an Ollama older than the registry's manifest wants was refused (`412: requires a newer version of
  Ollama`) for a model it already ran: `setup` ended on `pulling the models did not finish` and started nothing.
  A model held is used as it is; one that is missing is pulled, and a refusal names whose Ollama, the model, and
  Ollama's own words.

- **A Studio agent with no tool answers the turn it used to lose.** Every Studio agent was told "To act, call a
  tool in the same reply", one saved with no tool and no data collection too. On the turn a caller confirmed
  something to be done ("Yes, that's right", after a booking read back), Gemini wrote a call to a function nobody
  declared and Google ended the turn on `MALFORMED_FUNCTION_CALL`: the same request retried four times, and nothing
  said. An agent with no tool is told it has none: it takes what the caller gives, reads it back and says it cannot
  complete it itself, and is no longer told to offer a person it cannot hand over to.

- **`setup` names every part a vendor plays.** The line before the keys it asks for said one part of each vendor
  (`google thinks`, where Google thought and spoke). It says them all, in a call's order (`google thinks and
  speaks`); the judge and the simulated caller are named only for a vendor that plays no part of the call itself.

- **A sign-up with the address of an account that has no password says so.** Somebody who had come in with Google
  and then filled the sign-up form with the same address was mailed "You have an invitation waiting", and nobody had
  invited them: a seat with no password was read as an invitation, whatever its status. An address with an active
  seat and no password (Google, its org's own provider) is mailed that it has an account, to sign in to as it did
  before; the invitation's note goes only to an address that is invited and nothing else.

## 0.11.42 — a machine of your own sets up from nothing, a refused call says why, and the night's retention runs again (2026-11-17)

- **The nightly retention runs again.** Since the runtime's cutover (2026-11-12) the CronJob ended every night
  on `LIVEKIT_API_KEY and LIVEKIT_API_SECRET are unset: this process cannot reach the SFU`, seven tries a night.
  `retention run` opened the process's whole state, the SFU's clients with it, and the chart hands its pod the
  database, the vault and the recordings' place alone, as the night needs. Nothing was forgotten in those nights
  and no day of the log was made ahead: the days made reached the 18th. The verb opens what the night stands on
  and no more (the log's engine is built from the settings, the sessions and the signal it is given, not from the
  process's handles), so the job runs on what the chart gives it.

- **`setup` with open models ends when typed at a terminal.** With a model of its own to serve, `setup` never
  came back: the models were pulled and loaded, and the last step of the puller, `ollama run <model> ""`, sat
  reading its prompt from stdin, which under `docker compose run` was the terminal `setup` was typed at. Seen on
  three machines at once (no card, an L4, an A100), each waiting for good with everything in place; a script, with
  no terminal, never met it. The puller is given no stdin, and no quiet command of `setup` hands the person's
  terminal down to what Docker starts.

- **A new machine runs the models it is offered.** How a vendor's models are built is data, never code, and that
  data lived in Pinecall's own providers row alone: `setup` wrote a new machine's row with every vendor bare. The
  picker offered Gemini's voice and Deepgram's Flux, the ones Pinecall Cloud itself defaults to, and neither could
  be built: `google refused its TTS: TTS.__init__() got an unexpected keyword argument 'model'`. The package ships
  it now (`cli/setup/shipped/tuning.json`) and `setup` writes it into the row for the vendors the install carries:
  the class a family of models runs on (`stt/deepgram/flux-` on `STTv2`, `tts/google/gemini-` on
  `beta.GeminiTTS`, `stt/google/gemini-` on `beta.GeminiSTT`), the ears that end the turn themselves or commit when
  told, and what three models are asked beside the conversation. A vendor named bare keeps its plugin's own class,
  so nothing a machine already ran on changes; a detector asked for (`--turn livekit`) takes the end of the turn
  from ears that would end it themselves. And a judge that failed at the seal logged its failure with the
  traceback, three exceptions deep, once a judge: it logs the sentence.

- **An install from PyPI runs the livekit the suites run.** Gemini's voice was refused on a new machine by
  Google's own API (`Invalid JSON payload received. Unknown name "speechConfig"`): the install had resolved
  google-genai 3.4, a dependency of livekit's google plugin, where the lock holds 2.31; on 3 the plugin's
  request is refused, with the plugin of 1.8.8 as with every one after it, and livekit 1.8.12 asks for 3.
  livekit is held at the patch the lock holds (under 1.8.9) and google-genai under 3, as typer is held: what a
  person installs is what was run.

- **`setup` says what it is about to ask.** On a machine that serves no open model and holds no vendor's key,
  the first thing read was a bare `ANTHROPIC_API_KEY:` under "calls run on the keys above". It says first how
  many keys it found nowhere and what each vendor does in a call (`3 keys found nowhere — anthropic thinks ·
  cartesia speaks · deepgram hears`), and that written calls alone need the one that thinks (`--chat-only`).

- **A call its vendor refuses says why, and ends once.** A vendor that refuses a call for good (a key with no
  credit, a voice that does not exist) wrote livekit's own account of it as the error's message: `type='llm_error'
  timestamp=… label='livekit.plugins.anthropic.llm.LLM' error=APIStatusError("Error code: 400 - {…`. That is what
  `pinecall chat` and `start`, the console's Talk panel and the `vendor.failed` alert's mail showed. The message's
  first line is the reason now, in the sentences the rest of the runtime says a vendor's no with (`anthropic refused
  this call's model: Your credit balance is too low…`, `deepgram failed on its side (503): …`, `cartesia did not
  answer: …`); livekit's account stays whole on the lines under it, where the alert and the gateway's counters read
  the vendor and the stage, and the vendor's request id with it. The alert says the reason once (`On call …,
  anthropic refused this call's model: …`). And such a written call ended twice: with no host, the session's close
  ran as a task, a close asked for meanwhile returned at once, and the chat's socket was closed before `call.ended`
  was written. The caller's CLI took that for a gateway gone, dialled again, and the gateway took the call up as a
  second session on a log about to end, whose own end the log then refused with two tracebacks. A close asked for
  while one runs waits for it, so `end` and a turn that ended the call return once the call is over.

- **`setup` hears the gateway before it starts the rest, and asks Docker's daemon before it asks you.** The
  gateway, the worker and the runner started at once, and the runner's first beats found no gateway: three
  warnings under "Running." at every start, each saying its subject twice (`the runner's beat: the runner's beat:
  …`). The gateway starts alone and is heard on its port first; the runner's warning says its error once. And a
  user Docker's daemon does not answer (outside the `docker` group, on Linux) was asked the console's person and
  the password twice, then read compose's own `permission denied … docker.sock`: `setup` refuses before it asks
  anything, with what lets that user in.

- **`setup` runs on a machine that never ran it.** Six things stopped it or spoiled it on a clean Ubuntu 24.04,
  each found by following the self-hosting pages there, on this machine's own form and on a server's (`--domain`).
  Every question it asks (the console's person, a key found nowhere, a LiveKit's pair) ended it with
  `asyncio.run() cannot be called from a running event loop`: setup runs on its verb's loop, and `prompt()` starts
  one of its own inside it. A question is awaited on setup's loop now. Postgres never started: the image setup
  builds copied the build stage's whole library directory over the server, and the build stage's apt brings the
  newest minor (17.12's `plpgsql.so` on a 17.11 server, `undefined symbol`). It copies what the two extensions
  installed, as the suites' image has since 2026-11-12, when the fix reached that copy alone; CI now holds the two
  the same. On a machine that serves no open model (calls on vendors' keys) Ollama still runs for the embedder,
  but its health asked a thinking model that was not there and the embedder's model was never pulled, so setup
  waited without end: the embedder's model is pulled whatever the stages, and with no thinking model Ollama is
  healthy once it answers. A server with no phone stopped at `no such service: livekit-server`: compose was asked
  to remove `sip-server`, which depends on a service whose profile was off; the removal runs with every profile of
  the server on. Every first run printed a traceback, `Redis said nothing for 25 s`, in the middle of its lines:
  the models' minutes of Docker ran on setup's loop while it held the signal's connection, which read the held
  loop as Redis lost. They run on a thread, and the loop is left free. And `setup --help-all` failed with
  `'TyperOption' object has no attribute 'make_metavar'` on typer 0.29, which an install from PyPI resolved:
  typer is held at the minor the lock holds (0.27), the one the suites and the image run.

- **`make diff` says what a release would change, and nothing else.** It compared the charts as text, so the
  comments of every template read as a change of 23 resources on a cluster that matched its commit. The
  manifests are compared as YAML (`--normalize-manifests`), and the line that names the plugin to install says
  the form Helm 4 takes (`--verify=false`).

- **The console's Talk panel says a recovered error as an aside.** A lookup that came late for a spoken turn
  (`search_skipped`, `recall_skipped`) and a fact that could not be kept are `error` entries the call went on
  from: the turn was answered. The panel drew them as a red `✗` line, which read as a call that broke. They are
  drawn quietly now; an error the call did not recover from is red as before.

- **A call whose room goes away under it still ends.** When LiveKit closed a call's room, or a room was
  deleted, while its worker held the call, the worker wrote no `call.ended` and sealed nothing: closing
  the hold melody asks the room to unpublish its track, and livekit waits for an answer a room that is gone
  never gives. The job was stopped 150 s later and the gateway's reaper ended the call as `drained` minutes
  after, with no summary and no recording. It happened to 2 of 13 calls taken up from a dead worker, whose
  rooms LiveKit sometimes closes the moment the caller leaves, and to any call whose room was deleted. The
  melody is let go of after two seconds without that answer, and the call's end is written.

- **A dead worker's call is handed on the same way by either gateway.** Three things about a call whose
  worker went away were one gateway's memory, and a deployment runs two. Which worker has the call is
  the log's head now (`call_log_head.taken_up`, migration 000029): a take-up moves it in one statement,
  so two workers that ask at once are not both answered, and the seal of the worker a call was taken
  from is refused by whichever gateway it reaches (it was refused only by the one that had answered the
  take-up). Each gateway says the calls a worker reads from it, so a stream cut on one while the worker
  reads from the other hands nothing on: until now that would take a healthy agent out of its room a
  second and a half later. And the roster is told a worker left, on every gateway: no call is offered to it
  until it beats again, where before only its own call was kept from it. The gateway logs how long a
  worker whose stream was cut took to read again.

- **A base a class declares is listed with the agent that reads it.** `GET /v1/knowledge/attached` read each
  agent's settings alone, so a base attached by a class (`docs: { base }`) had no reader: the console's
  Knowledge page said "No agent searches it yet" of a base every call of that agent searched, and `pinecall
  docs attached` listed nothing. It answers what a call would read: the class's bases where it declares them,
  the settings' otherwise. The console's file view no longer draws an HTML comment as text, and draws
  `<!-- asks … -->` as the questions the section answers.

- **A dead worker's call is handed on a second and a half after its stream is cut, by a timer of its own.**
  The gateway looked at every call twice a second to find the ones whose worker had stopped reading for
  three seconds. The cut is an event, and so is what follows it now: one wait per call, begun when the
  stream is cut and dropped when a stream reads again. The wait is 1.5 s, and the worker that takes the
  call up joins its room while it reads the call from the gateway.

## 0.11.41 — the CLI answers in colour, an assistant connects by an address, and a dead worker's call goes on (2026-11-16)

- **A tool's line the model writes again is dropped, on Gemini too.** A turn that already spoke does not
  announce its next tool, so the line the model wrote for it stays unsaid in the history, and Gemini wrote
  it again itself in front of its answer: after a hand-over a written call read "Let me check your
  invoices.I see invoice 204…", in the chat and as the call's outcome. The filter that drops a line said
  again never worked on Gemini, whose plugin sends a piece with the tokens used and no words before every
  piece of text: such a piece was taken for the end of the round's words and let out what was held. A
  skipped line now counts as said, it is found at the front of a piece that goes on, and a piece with no
  words and no tool call ends nothing.

- **A call whose worker dies goes on in another worker.** Until now a worker killed, a machine gone or a
  job's process dead ended the call: the caller heard one sentence from another worker and was promised
  a call back. The gateway now offers the room to the fleet again, and the worker that takes it reads the
  call from its log (`POST /v1/calls/{call}/taken-up`), tells the caller "We are sorry, there was a
  technical problem on our side. Please stay on the line, we are picking up right where we left off." in
  the agent's language, answers what they said last if the loss cut the reply, and goes on: the same call,
  the same log, the same app holding it. The log says the loss once (`error`, `worker_lost`). The sentence
  and the call back are what happens only when no worker can go on with the call, and that job now writes
  the call's `drained` end itself. A worker that was only lost to its room for a while cannot end a call
  another took up: its late batch writes nothing and its seal is answered `410`. What goes with the dead
  worker: the reply it was saying, its models' token counts, and the first part of the recording.

- **A dead worker's call is handed on in seconds, not when LiveKit notices.** LiveKit takes about twenty
  seconds to say an agent is gone, and the caller sat in silence for 23 to 26 s. The gateway now watches
  the stream of commands each worker reads for its call: one cut from the worker's end and still cut
  three seconds later is a worker that is gone. It takes the agent out of the room and offers the call
  at once. A worker that was alive after all is removed from the room and leaves the call to its taker.

- **A model is told which of its tools are closed, so an agent of a team no longer passes the call to itself.**
  A call's model holds every tool for the whole call, since the list is part of the cached prompt, and
  the app opens a subset with `tools.set`. Nothing told the model which: an agent of a team was offered
  the pass to itself, the front desk of a two-agent app called `transfer_to_front_desk` on its first
  turn in 3 written calls of 16, and each one wrote `transfer_to_front_desk is not available now` to
  the call's log (a `✗` in `pinecall chat`). Each request now names the closed tools in one sentence
  after the view, in that request alone; with every tool open it says nothing.

- **A written call passed to a teammate thinks with the teammate's model, and its hand-over is no error.**
  A hand-over tells a call to take its stages anew. A chat the gateway runs had nothing to take them
  with: every hand-over that worked also wrote `a written call the gateway runs keeps the model it opened
  on` to the call's log as a refusal (a `✗` in `pinecall chat` and `pinecall start`), and the teammate
  went on with the first agent's model. It takes the teammate's model now; a spoken call is as it was.

- **The pipeline report no longer says a stage is unavailable when the call runs it.** A stage the agent
  leaves to the runtime was checked with no model, so an org lent models by name (every new org) read
  "google is not lent to this org" under `decides` and `speaks`, in `pinecall pipeline` and on the
  console's Configure page, for an agent whose calls ran on those very models. The report checks each
  stage on the model the call would run.

- **A Studio agent is read as Studio declares it by everyone in the org.** A person whose own class had held
  the slug before it became a Studio agent kept that class's declaration in their scope, and it won
  over Studio's: their chats and calls with the Studio agent opened on the old class's greeting, and
  their settings showed its voice, models and timezone as fixed by the class, whatever Studio saved.
  The org's declaration of a Studio agent is now the one every scope reads.

- **The gateway is an OAuth 2.1 authorization server, so an assistant is connected as a person.**
  An MCP server in front of a gateway (the repository's `mcp/`, `charts/mcp`) is given to Claude,
  ChatGPT or an editor as an address; the assistant finds the gateway from it and does the rest
  unaided. `GET /.well-known/oauth-authorization-server` says where (RFC 8414); an app is a Client ID
  Metadata Document or registers at `POST /v1/oauth/register` (RFC 7591), and its registration is
  its own id, sealed, so no row is written for an app nobody approved; the person approves on the
  console's new page `/connect`, choosing the org when they have several (`GET` and `POST
  /v1/oauth/authorization`); the app exchanges its one-use code with its PKCE verifier at `POST
  /v1/oauth/token` for a key of that person's, labelled with the app's name and listed with their
  other sign-ins; `POST /v1/oauth/revoke` ends it (RFC 7009). There is no refresh token: the key is
  kept thirty days from its last use, as every sign-in is. A refusal of these endpoints carries
  OAuth's `error` and `error_description` beside `detail`. No migration.
- **A sign-in dies thirty days after its last use.** Every sign-in mints a key for its person and
  none had a date, so each one opened the org for ever: production held 314 live ones for 17 people,
  204 of them unused for a month. A person's key is now minted with thirty days to live and given
  thirty again by each use (`A_SIGN_IN_IS_KEPT`, `accounts/service/actor.py`); unused past them it is
  `401 this sign-in ended at …` and the device signs in again. Migration `000028` gives the keys there
  are the date of their last use, so the ones nobody came back to expire with it. A server's token
  is untouched. `POST /v1/me/keys/revoke` ends every other sign-in of the person's to the org, and
  the console's User settings lists the sign-ins by device with that button.
- **The floor model must hold its word for 200 ms, where it was 100.** The model is trained on
  English alone, and on a Spanish call it took a murmur for a floor-take three times in ten. An
  interruption holds its floor score near 0.9 for as long as it lasts, in either language; a murmur
  crosses 0.8 for an instant. Replayed on the recordings of 2026-11-15's simulated calls: at 100 ms,
  3 of 76 English murmurs and 9 of 31 Spanish ones stopped the agent; at 200 ms, 2 and 3, with no
  interruption lost (49 of 51 in English, 21 of 21 in Spanish). The agent goes quiet a median
  440 ms after the caller begins, where it was 340.
- **No list of words decides who has the floor.** Until now a turn heard over the agent and made
  only of words from a list per language ("ok", "vale", "mhm": Spanish, English, Portuguese,
  Catalan) was dropped by its text, with the floor model on or off, and the same list let a reply
  the model had paused go on. A list is not what heard the caller: the Spanish "ajá" the ears wrote
  as "Uh-huh." was on none of them. The lists are gone. On a call the floor model judges, what the
  ears write of a speech over the agent follows the model's word on that speech: kept while it has
  none, passed on in the ears' order once it is the caller's, dropped when it ended as agreement,
  whatever its words (`SaidOverTheAgent`, `session/taking_the_floor.py`). On a call with no model
  (`smart_interruptions: false`, or a box without it) every word the ears write reaches the
  session and livekit's count decides: `turn.min_interruption_words` words stop the agent, "sí,
  claro" among them. What a caller now meets: a murmur the model itself takes for a floor-take
  stops the agent and is answered as a turn, where the list used to let the reply go on. On the
  simulated calls of 2026-11-15 that was 1 murmur on 25 English calls and 12 on 9 Spanish ones.
- **While smart interruptions decide, an agent's word count does not.** An agent that kept
  `turn.min_interruption_words` (or `min_interruption_ms`) with the model on waited for those words
  again, and nothing said the model had stopped deciding. With `smart_interruptions` on both are not
  read; they are what decides with it off. The console greys them out while it is on, and puts voice
  isolation in a card of its own, "What it hears".

## 0.11.40 — a call hears the nearest voice, a simulated television is a real one, and a caller stops the agent by a model's word (2026-11-15)

- **The room behind the caller is taken down by a model, then muted, before it is levelled up to a
  voice.** A simulated caller with a television 30 dB under her was heard right and never answered:
  livekit's automatic gain, with the caller quiet, raised the television to a voice's loudness in
  twelve seconds, it was taken for her speaking again a quarter of a second after her turn closed,
  the reply it stopped was never said, and thirty seconds of news became her next turn. A spoken
  call's audio now goes, before that gain, through two steps. A model that takes down the voices
  far from the microphone (`session/far_voices.py`: Hush, a DeepFilterNet3 fine-tuned on background
  speakers, Apache 2.0, on a CPU, its library and weights in the image and named by
  `PINECALL_FAR_VOICES_LIBRARY` and `PINECALL_FAR_VOICES_MODEL`; a box without them skips the step).
  Then what sits 12 dB or more under the caller's own loud level is muted
  (`session/nearest_voice.py`): a level read every 10 ms, learnt from the call's own voice, nothing
  muted until one was heard, a caller quiet for eight seconds of their own time learnt again.
  Measured on a real newscast across a real living room: 24 dB under the caller it is silent, 18 dB
  under it is silent but for the words it said before the caller's first, 12 dB under it still
  passes in part; the caller's words transcribe the same. It costs about 0.7 ms of one core for
  each 10 ms of a line that carries a room, and the audio reaches the ears 10 ms later.
- **A caller stops the agent by what a model hears in their voice, not by two words of the
  transcript.** Until now the ears had to write two words before the agent stopped, 0.8 to 1.1 s
  after the caller began, and an "mm-hmm" written as two words stopped it as a sentence would.
  While the agent speaks, a small model now listens to the caller's audio and says whether they
  are taking the floor or only agreeing (`session/taking_the_floor.py`: Pipecat's backchannel
  detector, BSD-2-Clause, on a CPU, in the image and named by `PINECALL_FLOOR_MODEL`); the session
  is told of their speech only once it is a floor-take, and then waits for no word. Measured on
  synthetic voices over the agent's real answers: every interruption of 32 in English and of 32 in
  Spanish called, half of them within 0.3 s; no "mm", "ajá", "uh-huh" or "yeah" called one.
  Agreement said as a word is taken for a floor-take, more so in Spanish, which the model was not
  trained on ("sí, sí", "vale", "entiendo", "I see"): the agent stops for those. It is the agent's
  setting `smart_interruptions`, on unless `false`, declared in the class or set under it, and a
  test room's value like `voice_isolation`; an agent that says its own
  `turn.min_interruption_words` keeps it. A box without the model stops on the words, as before.
  The agent goes quiet before the ears have written a word, so agreement that paused it ("vale",
  "Mhmm") is still judged as said over it: it is nobody's turn, and the reply goes on where it was
  paused. "entiendo", "okey" and "mhmm" are agreement too.
- **The model is a setting of the agent, and a simulation runs with it or without.** `voice_isolation`
  (on unless `false`): in the class (`voiceIsolation` in TypeScript), in the settings
  (`PUT /v1/agents/{slug}/settings`, the console's Advanced, under "When it stops speaking"), and
  among what a test room may change for one call, so `POST /v1/simulations` takes
  `against {voice_isolation}` in the sandbox and the console's form places the same caller with the
  model, without it, or as the agent is set. Off, a call is told from its room by level alone.
- **A simulated caller's television is a television.** It was the caller's own vendor reading a
  paragraph, in Spanish, turned down: one clean voice, which to a microphone is a second person
  speaking quietly into the phone, and nothing that hears a room can tell that from the caller. It
  is a real newscast in English (Voice of America, public domain) through the measured response of a
  living room, from a small speaker to a microphone on the couch (CC0): `evals/sounds/`, with where
  each comes from. A café still reads its tables in the caller's voice.
- **A simulated call is placed again as it was.** `POST /v1/simulations/{call}/again` places the
  same caller on the same line — written or spoken, its turns, the room behind it and how loud, who
  plays it, what it phones about — on a new call. A call keeps what it was placed with in its facts
  (migration 000027); the console's **Run again**, on a simulated call that is over, is that door.

## 0.11.39 — a terminal signs in again, a phone put down ends its call, and the console's call list is one row per call (2026-11-13)

- **Two dependencies raised for advisories published on the day of the release.** `dnspython` 2.9.2
  (GHSA-vvf4-9x63-8xvv) and `opentelemetry-api` 1.45.2 (GHSA-mf5v-w3w3-f6cg), with the SDK and the
  semantic conventions that go with it.

- **An account's only number is picked already.** Bringing a number from Twilio, Review stayed off
  until the number's radio was clicked, though the account owned one number and there was nothing to
  choose. The only free number of an account is the one picked.
- **A Twilio account is brought with a Standard API key.** The pair was checked by asking Twilio for
  the account itself, which a Standard key, the kind Twilio's console makes unless told otherwise,
  may not read: a right pair was answered "Twilio refused these credentials". It is checked against
  the account's numbers, which any key reads and which is what the platform asks next.
- **A golden's call is listed as a golden.** A written golden opens its call as a visitor of a page
  would, and Calls showed a run of four as four web visitors nobody could place. A call's head keeps
  the run it is one of (migration 000026); `GET /v1/sessions?runs=true` says it on each row (`run`,
  null for anybody's call), and the console draws the row as "Golden · 3f7d", "running now" while it is.
- **Quality lists the agents the org has.** It listed every name a call of the window carried, so an
  app removed weeks ago was still pickable and still a row of "by agent".
- **A developer whose ring is handed to the sandbox is told so.** Their call is answered as the leg
  to the sandbox starts to dial, and its agent speaks two or three seconds later: silence, until now.
  Production's worker says "Redirecting you to your sandbox." in the agent's voice while the leg is
  dialled.
- **Erasing a call is a button.** In a call's details it was a grey link under the others; it is a
  button like them, in the colour of what cannot be undone.
- **The console's call list is one row per call, grouped when asked, and a right click opens a row's
  menu.** Calls listed one row per person showing their newest call, and someone who called three times
  read as one call. A row is a call now; **Group**, beside the status chips, makes it one row per
  person with their calls under it, kept in the browser. A right click on a row of any list opens its
  menu: open in a new tab, copy the link or the name, and on a call judge it again or erase it, asked
  first. Erasing was only at the foot of the details panel.
- **A phone put down ends its call at once.** A caller who hung up was waited for 20 seconds like one
  whose line dropped: the console said "on a call" after the phone was down, and a room LiveKit closed
  in that time could leave the call open. A leg that left because its caller hung up, was rejected
  or lost its room ends the call when it leaves; only a dropped connection is waited for.
- **`pinecall login` is approved in the browser again.** The console started over on 2026-11-10
  without its `/cli` page: the link `pinecall login` prints landed on the dashboard, nothing approved
  the terminal, and it waited for good. Every new user's first step stopped there. The page is back:
  the person signs in if they are not, and approves the terminal by its machine's name.

## 0.11.38 — a page's chat is written, a visitor keeps the conversation from page to page, and an app of one agent is one row (2026-11-13)

- **A visitor keeps the conversation from page to page, and a closed tab ends it in 30 seconds.**
  0.11.37 had the widget hang up as its page went away, so a visitor lost the conversation at every
  link of a site. The widget hangs up no more, and the room tells a visitor who left the page (the
  LiveKit client leaves the room as its page is hidden: `client_initiated`) from one whose line
  dropped: the first is waited for 30 seconds, which another page of the site carries the
  conversation on within, the second five minutes, as before.
- **An app of one agent is one row in the console.** Its row is the app's and the agent's at once: its
  calls, tests, channels and settings are the agent's, its releases the app's. An app of several
  agents lists them under it, as 0.11.37 did.
- **The Goldens page lists an app's agents, never the app.** An app that holds its agents under other
  names was listed by its own, and the page read "no agent <app> in this org" where its goldens go.
  An address that names an app's one agent opens the app's row.
- **The widget opens a voice call from a page's own button and says when its panel closes.** `talk()`
  opens the panel straight into a voice call in the browser, for a page that draws its own "Talk";
  `pinecall:close` is said as the panel closes. LiveKit's signal log is silent in it, as on
  pinecall.io: an unclean close at every page change read as an error on the page's console.
- **The widget's line in the writing is the page's to dim or not.** A line still being written or
  heard was drawn at 60%, and a long answer read as grey for as long as it took. `--pc-writing-opacity`
  on the tag sets it; `1` shows it at full strength from its first word.
- **A visitor typing in a page's chat is answered as on a website.** A written call held in a room (a
  widget's chat) started as spoken, and the model was told "you are on a phone call": a visitor who
  asked which page they were on was told the agent could not see it, on a phone call. A session's
  medium is now its kind, written or spoken, and no longer whether it has a room.
- **An event a page sends as the conversation opens is heard.** The agent's side greets a widget
  with a snapshot of its call, and hears its events from then on; it greeted only a widget that came
  into the room after the worker, and a visitor's seat is there first, so the first widget of a call
  never got its snapshot and an event it sent at once was lost. Every widget is greeted now, once the
  call's writer is open, and the widget's `event()` waits for that snapshot (eight seconds at most).
  A page that said which page it is on `pinecall:started` was never heard.

## 0.11.37 — an app's own page dictates, the widget's header is a menu, and a page going away ends its call (2026-11-13)

- **An app's own page dictates.** `POST /pinecall/dictation` at the page's name answers one dictation's
  socket, a minute long, past the page's captcha and its limit of asks a minute from one address, as
  its ticket is: the visitor's microphone goes to the gateway and the page holds no key. Until now a
  page Pinecall serves had a ticket and a code and no way to dictate, which a site with a server of
  its own gives its widget with `dictation-url`.
- **The widget's header is the call, a menu and the close.** A new conversation, the conversations
  before, the theme and the panel's size are in the menu (⋯), where the header had a button for each.
  The widget takes its dictation from a `dictationProvider` as it takes its tickets from a
  `tokenProvider`.
- **The page going away ends a visitor's call.** The widget says the visitor hung up when its page is
  left (a tab closed, a reload, a link to another page), at the gateway's door with the call's own
  token: the call ends then, where it waited five minutes for a visitor who was not coming back and
  read "on a call now" meanwhile. A site that swaps its pages without loading them keeps its
  conversation; a visitor whose line drops is still waited for.
- **The gateway serves the whole widget.** A page that loaded `/widget/pinecall-widget.js` from its
  gateway got that file and a 404 for each of the nine modules it imports, so no widget was drawn:
  the image was built with two of the widget's files, named one by one, since before it was split
  into modules. Every module is built in, and `pinecall-runtime reach`, which a deploy ends in, asks
  for each module the widget imports and no longer for its first file alone.
- **The widget says a refusal in words or not at all.** A door that refused the widget's request with
  a list in `detail`, as a gateway does for a body it cannot read, was shown to the visitor as
  "[object Object]": the widget shows a `detail` that is words, and its own sentence otherwise. Its
  README says how the tag gets its tickets on a page Pinecall serves for an app, whose door is not a
  `token-url`.
- **A voice app is one app in the console, with its agents under it.** The Apps list drew a row for
  every hosted app and one for every held agent that was not named as one: an app of two agents, whose
  names are not the app's, read as three apps, two of them "connected from your server". `GET
  /v1/hosted` says the agents each app's own processes hold (`agents`), read off the host a process
  says it runs on, and the console lists them under their app: the releases, the logs and stop and
  start on the app's row, the calls, the tests, the channels and the settings on each agent's.

## 0.11.36 — a Python app names its agents by slug, and Brightside Dental is an example in every language (2026-11-13)

- Released with the SDKs: nothing of this package changed.

## 0.11.35 — a judge reads what the platform said as the platform's (2026-11-13)

- **A judge reads what the platform said as the platform's.** What an org's policy has a call open with, an
  outbound call's disclosure and a recorded call's notice, is said before the agent's greeting and logged as
  a turn like any other, and a judge read it as the agent's first message: one asked whether the agent kept
  every turn to one message broke every recorded call on the notice and the greeting. The line now reaches
  every judge, and a trigger, under `platform`, and the judge is told it is never one of the agent's messages.

## 0.11.34 — the overflow promises a call back only where one is asked (2026-11-13)

- **The overflow promises a call back only where one is asked.** A visitor of a page, who has no number, was
  told "we have noted your number and will call you back": they are told the lines are busy and to try again
  in a few minutes. A caller with a number hears the promise, as before, and it is kept (`callback.requested`).

## 0.11.33 — a tool's answer follows what its app said, and the overflow speaks the agent's language (2026-11-13)

- **A tool's answer reaches the model after what its app said before it.** The answer went back on the
  worker's own request while the app's commands (the prompt it rendered, the tools it opened, the state it
  moved) crossed Redis to the worker's stream: the model's next step often read the prompt and the tools of
  before the tool ran. A call passed to a teammate answered as the agent it had left ("One moment while I
  connect you"), or called the transfer again; a view that follows the state lagged a step. The gateway now
  says `tool.settled` down the call's stream when the app answers, after everything it sent first, and the
  worker holds the answer until it reads it (a second at most, for a gateway that says nothing).
- **The overflow speaks the agent's language.** A caller of a full fleet heard its one sentence in Spanish
  whatever the agent spoke. It is said in the agent's language where that is English or Spanish and in
  English for any other; `PINECALL_OVERFLOW_SAYS`, once set, is still the sentence of every call.

## 0.11.32 — a passed call is answered at once, and the doctor reads a cluster (2026-11-12)

- **`pinecall-runtime doctor` reads a cluster.** In a gateway's pod it said `NO database` and `NO archive` of a
  database that was neither behind nor unarchived. Reading the SQL history made its table first, which the
  app's role, owning nothing, may not: the table is made by `migrate up` alone, and a read reads. And the
  chart names the WAL spool empty (`PINECALL_WAL_SPOOL`), since a cluster's Postgres archives through its
  operator and the app's role may not list a directory: the `archive` line reads the archiver alone.

## 0.11.31 — a voice app, and @agent says what an agent is (2026-11-12)

- **A class exported from Studio declares itself with `@agent({ … })`**, as the TypeScript framework now takes
  it: its greeting and when it hangs up sit above the class, not in `static` fields. The refusals of a
  declared voice, of `end_of_turn` on a stage that is not the ears, and of a realtime model named as an llm
  say the field as a class declares it, with no decorator.
- **Hanging up in the console's Talk panel ends the call, however long it lasted.** The panel said its
  hang-up with the seat's token, which lives a minute: after the first minute of a call the gateway
  refused it as expired (`401`) and the call stayed live for the five minutes it waits for a visitor.
  It is said with the token that reads the call, as `@pinecall/room` says it.
- **An agent that greets has its pipeline read again.** `GET /v1/agents/{slug}/pipeline` answered 500 for
  every agent with a greeting, which is what the console's Configure page reads: the greeting was
  the one part of the answer shaped by the wire, and it was handed over as the service holds it. A response
  body now reads what a service returns at every depth.
- **A visitor who never came back hung up; their call was not drained.** A widget call waits five minutes
  for a visitor who left, and their room was kept for the same five: LiveKit closed the room at the second
  the wait ended, and the call was sealed `drained` by the platform. The room now outlives the wait, so
  the call ends itself as `caller_hung_up`.
- **`pinecall-runtime reach [<url>]`**: a gateway asked at its name what a browser and a server ask it
  first, a line each, exit 1 when one is wrong. `make deploy` ends in it, run in the new release's own
  pod through the front door; it ran pytest on the machine that deploys, and since the rewrite that
  was the live domain's whole suite.
- **`GET /v1/limits` shows an org's seats and budget as they are held.** Both are the org's, not an
  environment's: a key of the sandbox read them off the sandbox's row, where an operator who set them on
  production saw no limit at all. They are read off the org's own row now, the one a refusal reads.
- **A hosted app that keeps exiting is given up on a machine of one's own too.** The runner counts a
  process's own exits and stops running it again after five in ten minutes; where apps run as this
  machine's processes (`PINECALL_RUNNER_ENGINE=processes`, what `setup` writes for a laptop) the count was
  dropped at each start, and a release that exited at once was started again for ever.
- **A runner that starts after another died stops what it left in one drain.** Each leftover process was
  waited for in turn, up to 45 seconds apiece; and on Linux a number in a host's `host.pid` is signalled
  only while it is still that host's process.
- **A spoken call hears its app again after a deploy.** A worker follows its call's commands on a stream
  the gateway ends when it is told to stop, and it never opened that stream again: from the first deploy
  on, the call was deaf to `state.set`, `prompt.set`, a hang-up, a supervisor and its caller's own hang-up
  until it ended. The stream is opened again for as long as the call is not over.
- **A widget reads `call.ended`.** A job ends its call before it leaves the room, in order: the end written,
  the call sealed, the room let go. The three ran together after the room was left, so the widget's own
  channel never carried the end and the page learned it from the room closing.
- **A worker that drains goes on beating.** A cordoned worker stopped its heartbeat as it was told to leave,
  and the gateway forgot it while it still held calls.
- **A call whose session cannot be built ends at once, whatever failed.** Only a vendor's refusal was caught;
  anything else left the call open for the reaper's ten minutes with nothing of why on its log.
- **The org's collector is asked again before a call's spans leave for it.** A name that no longer resolves
  to the internet gets no span, and the worker says so.
- An inbound phone call asks the gateway for its route once, not twice.
- **An export carries everything the org wrote or configured.** `GET /v1/org/export` keeps every line it
  had, with its `kind` and its keys, and adds a line a row for what it left out: the org and its members,
  its policy, its own judges and personas with their switches, judge labels, runs and comparisons,
  monitors, numbers, each agent's widget and documents, its knowledge bases, its mailbox and sign-in
  settings, where its alerts and traces go, and its hosted apps. Nothing sealed is in it.
- **An erased agent leaves nothing of itself.** Its declaration, its documents, its recorded lines, its
  alerts and its comparisons outlived it; they go with it, and its numbers are taken off the SFU, where
  they stayed admitted. A person held to a list of agents loses it from the list.
- **An erased call takes the flow run that placed it.** The run named the call and kept the number dialled.
- **A rotation of the vault's key counts a row somebody wrote while it ran.** That row was counted nowhere and
  the pass said it was clean; it is counted as moved now, and the pass is run again before the old key goes.
- **A spoken call outlives the gateway that opened it.** On a box of several gateways a call whose gateway
  was replaced (every deploy) went on in its worker, and no other gateway took it: the app that held its
  agent heard no `call.attached`, each tool it called waited out its deadline, and the call stopped counting
  in `concurrent_calls`. The gateway its worker reads its commands from adopts it five seconds after the one
  that opened it fell silent.
- **A command reaches its call once.** Every gateway that serves a spoken call kept the app's commands for
  its worker, and a worker whose stream moved to another gateway applied again all the first had sent. Each
  command travels under an id (the stream's `id:`), and the worker drops the ones it applied.
- **An app has a page of its own.** A release may name the folder of its built page and the agent its visitors
  reach (`page_dir`, `page_agent` on `POST /v1/hosted/{name}/releases`); the gateway serves it at
  `<app>--<org>.<PINECALL_PAGES_DOMAIN>` from the release that runs, and answers `/pinecall/token` and
  `/pinecall/code` there itself, after the captcha, so a page needs no server and holds no key.
- **A page that follows its call from the mint reads the state fields its agent declared public.** A stream of
  `GET /v1/calls/{call}/events` opened before the call had opened decided what was public with no declaration,
  for as long as it lasted: every `state.changed` reached the page empty. It reads the call's declaration once
  the call has opened.
- **An agent's time zone is a setting**: `timezone` in `PUT /v1/agents/{slug}/settings`, an IANA zone. Every
  call opens told the day, the weekday and the hour there. A class that declares one still wins.
- **A call passed to a teammate takes its model and its voice.** `POST /v1/calls/{call}/stages` takes
  `{"agent": "<slug>"}`: the call's worker reads that agent's stages from then on, and each stage that
  differs is a `stage.changed` on its log. A key that holds `app` may ask it, for an agent somebody holds.

- **An app's events and flows are kept by the gateway.** `POST /v1/apps/{app}/events` keeps an event until
  the app's process hears it; a flow's run is a journal of steps (`sleep`, `wait`, `call`, `run`, `emit`) the
  gateway keeps with what wakes it: a time, an event, the end of the call it placed. `POST /v1/apps/{app}/work`
  is the long poll an app's process takes both from. The function runs in the app's process:
  [docs/protocol/flows.md](docs/protocol/flows.md).

- **A dial carries what its call opens with.** `POST /v1/agents/{slug}/dial` takes `state`, the state the
  agent's call opens in, and `metadata`, what its `call.started` carries: 8192 bytes of JSON each at most;
  `greeting`, the words this call opens with over the agent's own; and `instruction`, what the call is for,
  which is its `metadata.instruction` and, with no greeting, what the model opens on.

- **An agent declares its timezone.** `timezone` in the declaration, an IANA zone: the call's day is read
  there instead of in `PINECALL_TIMEZONE`, the model is told the hour and the zone beside the date, and
  `call.started` carries `today` in it, so the app counts its days as the model does. A day a golden pinned
  stays that day, with no hour. One that is no zone is refused at registration. Left out, nothing changes.

- **ElevenLabs' Scribe v3 is in the lists:** `scribe_v3` and `scribe_v3_live` among what a picker offers of
  `elevenlabs` for `stt`, each with its list price. `scribe_v3` hears a call today. `scribe_v3_live` ends one
  at its first words until livekit's plugin streams it: the plugin opens the realtime socket for
  `scribe_v2_realtime` alone, and ElevenLabs refuses the id at the door it is sent to instead.

- **A live call takes the model and the voice its settings name now.** `POST /v1/calls/{call}/stages`, with a
  key that holds `pipeline`: the call's worker reads its stages again and rebuilds the ones that differ, livekit
  handing the call to an agent on the new ones once the reply being said is over. Each stage that differs is a
  `stage.changed` on the call's log. The ears stay the call's own (`applied` false), and so does a realtime
  model: those run on the next call. Nobody asking, a call keeps what it opened on, as every call did.

- **Studio refuses a name another organization's agent has.** `POST /v1/studio/agents` answered 200 for it and
  kept a hosted app the gateway could never register (a slug is one org's): it was listed, and answered nothing.
  It is now `409`, in a sentence that says to choose another name.

- **The carriers' catalog says where a carrier sends a call:** `sip_domain` on `GET /v1/carriers/catalog`, the SIP
  name of the key's environment, so a console can show the address a portal or a PBX is pointed at.

## 0.11.30 — an app is written whole in its class (2026-11-09)

- **A class declares its monitors:** `monitors` on `AgentConfig`, each a number of the agent's calls and its line. They are
  kept as rows by name at the seal of each of its calls, and `DELETE /v1/monitors/{id}` refuses one, naming the class.

- **A class may declare several knowledge bases:** `bases` on `AgentConfig`, in place of `docs`; one setting, whichever it says.

- **A simulated call says how it was heard.** A simulation knows what its caller said and when, which
  no real call does: at hang-up the agent's log is measured against it and kept with the call
  (`call_facts.hearing`, migration 000021), and every run's row and every row of a comparison carries
  `hearing`: the caller's lines never answered, the replies cut off with nobody speaking (the room's
  doing) or by a murmur alone, the turns heard that nobody said, the lines the agent talked over, the
  seconds from the caller's last word to the agent's first, and the word error rate of what it heard.
  A café transcribed as the caller, with every judge holding, is what these show.
- **A comparison repeats, and one larger than the org's line runs whole.** `POST /v1/simulations/compare`
  takes `repeats` (1 to 10): each caller rings under each configuration that many times, a round of
  every pair before the next. Its calls past the org's simulated calls at once are no longer refused:
  they wait their turn and the gateway places each as the ones before it end; the answer says how many
  `waiting`, and `GET /v1/simulations/compare/{id}` carries `against`, `repeats`, `planned`, `waiting`,
  `refused` and `abandoned` (the gateway placing them was restarted). A comparison is a row of its own
  now (`comparisons`, migration 000020), so its board names every cell before its call exists.
- **How an org's simulations are shaped is the org's own.** The ten simulated calls on the line at once
  and the ten calls a comparison places were the platform's numbers for every org. Each is a column of
  the org's quotas now (`simulations_at_once`, `comparison_calls`, migration 000019), unset meaning the
  platform's ten: `pinecall-runtime orgs simulating <org> --env … [--at-once n] [--comparison-calls n]`
  and `PUT /v1/ops/orgs/{org}/simulating` set them, writing the org's quotas leaves them standing, and
  `GET /v1/simulations/limits` reads them with any key that runs evals.
## 0.11.29 — an agent may bear silence, leave a voicemail, and name its own fallbacks (2026-11-09)

- **A class declares the quiet, a machine and its fallbacks.** `silence_timeout_s`, `idle`, `voicemail`,
  `stt_fallbacks` and `tts_fallbacks` are fields of `AgentConfig`; declared, each wins over the settings'.
- **A comparison says which model did the task.** Each row of `GET /v1/simulations/compare/{id}` carries
  `goal`, the verdict of the judge that holds the call to what its caller `expects` (null until scored,
  and for a caller that expects nothing), and `judges`, every judge that answered with its reason: a
  call that got the booking done and broke another judge is no longer one "not passed". It also carries
  `replies`, `slowest_reply` and `cut_off` (the agent's answers the caller talked over). The rows are
  ranked by the goal first, then every judge, the most held, the fastest reply, the cheapest.
- **An agent may be set to bear silence, leave a voicemail, and name its own fallbacks.** `silence_timeout_s`
  ends a voice call after that long of the caller saying nothing; `idle {says, after_s, times}` says lines
  first; `voicemail {message}` lets the model tell a machine from a person on a call the agent placed;
  `stt_fallbacks` and `tts_fallbacks` take the place of the stage's own. All unset unless an org sets them.
- **A café is a room of tables, not a second caller.** The `cafe` ambience was one voice read over
  pink noise: with the room heard the whole call, an agent transcribed it word for word as the caller
  and answered twice in three minutes. It is that voice at eight paces and pitches at once, each from
  another place in what it reads, at three distances: a murmur. A `television` stays the one voice
  that competes with the caller.
- **A noisy line is noisy the whole call.** A simulated caller's ambience was mixed into each line it
  spoke, at a level that followed each piece of its voice, and between two lines its track was digital
  silence: the agent never spoke over the television it was tested against, and never ended a turn
  against the street. The caller's track now carries the room from the moment it joins until it hangs
  up, `interferer_db` under how loud the caller speaks over the call, at one level whether it speaks
  or not; `packet_loss` is lost off the whole line. The request and the persona are unchanged; a noisy
  run made before is not comparable with one made now.
- **A picker sees every model, the recommended first.** `GET /v1/providers` and the pipeline report
  answer `choices`: by stage and vendor, every model the row offers with the vendor's name for it,
  whether this org may run it (its own key, or lent by the platform) and its price from the row's
  rates, the recommended leading. The models file takes a `recommended` column (`yes`) after its six;
  the shipped one marks the current streaming models of each vendor. `models` stays what the org may
  run, alone.
- **A vendor's plugin says what it takes.** `GET /v1/providers/{vendor}/options?modality=` reads the
  plugin's constructor and answers each argument a form can draw — its kind (`text`, `number`,
  `integer`, `boolean`, `choice`, `list`, `json`), its choices where the plugin names them, its default,
  and the options object it sits in where the plugin takes one — leaving out the key, the model, the
  voice, the language and the temperature, which the settings set. The console's stage dialogs draw
  `stt_options`, `llm_options` and `tts_options` from it.
- **A Studio tool says more, and carries what the model never fills.** A parameter may list the
  values it takes (`enum`, a string's), the tool may carry `fixed` fields with every request — set in
  the definition, never by the model, a string naming the call's values — and beside `announce` it
  has `delayed` (said once the request has run `delayed_after_s` seconds, 5 unless said) and `failed`
  (said when it failed, before the model reads why). The wire's `ToolSpec` takes the three lines for
  any app, and the worker says them. A release saved before reads as it did.

- **A person's written call to a Studio agent runs on their settings.** Sandbox `WS /v1/chat`, written
  simulations and goldens reached the org's socket and took the org's corner, while their voice call
  took their own: now the socket stays the org's and the call is tuned and claimed in their scope.
  Server keys, production, WhatsApp and a phone ring are the org's as before, and an app written as a
  class is untouched.
- **Deploying a Studio agent shares the deployer's settings.** `POST /v1/studio/agents/{name}/deploy`
  writes their sandbox settings (their corner over the team's) as one version to production's and to
  the sandbox's team corner, noted with the release, under the deployer's name. Only what those
  settings set moves anything: a knob unset in the sandbox keeps its value there and an empty sandbox
  writes no version. The lexicon goes the same way, word by word. The release and both versions land
  in one transaction, and a vendor refusing a changed stage on the target's keys refuses the deploy.
- **The model a vendor runs when none is picked is the one a call runs.** `GET /v1/providers` and the
  pipeline report said `runs: {"llm/google": "gemini-2.5-flash"}`, the Google plugin's own, while a call
  on Google with no model ran the platform default's `gemini-3.5-flash-lite`: the console's Configure
  card and every model picker named the retired model as the default. `runs` now takes the model in
  the order a call does — the row's for that vendor, then the default's where the default is that
  vendor, then the plugin's — so the default the console shows is the one that answers.
- **A caller of Pinecall's library is briefed on the agent before it phones.** Its goal was written
  for every business ("help with what this business offers"), so it phoned with nothing to say. A
  simulation now gives it the one concrete thing it calls about, in the agent's own terms — the judge
  model reads what Generate reads and the caller's manner, one eval — and keeps its style, its
  behavior and what it expects; `POST /v1/agents/{slug}/personas/{name}/brief` is the briefing on its
  own, for `pinecall simulate`. An agent built in Studio is read off its definition — its instructions,
  how it opens, its tools — so a caller is briefed on it, and Generate writes callers for it, before its
  first call; a class agent is read off the prompt its newest call ran on. `POST /v1/simulations` takes
  `scenario` `{goal, facts?}`, what the caller phones about this run: the console shows the briefing
  before the call and plays the one a person read or edited, briefing nobody twice. A simulation also
  takes `pause_s`, over the persona's pause: Studio's preview asks for 0, so a slow caller does not
  wait 2.5 s to answer where nobody is testing patience.
- **The agents list says what each agent is.** `GET /v1/agents` rows carry `kind`: `class` for an
  agent an app of the org holds, `studio` for a definition the gateway holds for Studio. The console
  draws Studio, and writes goldens, personas and judges, for the second alone: a class owns its own.
- **The pipeline report says the voice a call speaks unpicked.** `GET /v1/agents/{slug}/pipeline`
  carries `voice_defaults`, the providers row's voice per vendor and language, so the console's voice
  picker marks the one a caller hears when the agent picked none instead of "the vendor's own default".
- **Continue with Google.** The operator keeps one OAuth client at `PUT /v1/ops/signin/google` (the
  secret sealed; the console's Box ▸ Settings ▸ Sign-in draws it) and the floor says `google: true`.
  `GET /v1/login/google` and its callback check Google's id_token as an org's provider's is checked
  and refuse an address Google has not verified. An address that is a member somewhere signs in to
  its oldest org — an invitation taken, a password left as it is: either way in opens the same
  account. One nobody knows, where sign-ups are open, lands on `/signup?google=<token>`, a one-use
  token of ten minutes: `GET /v1/signup/google/{token}` reads whom Google vouched for, and
  `POST /v1/signup/google {token, name}` makes the org with no password and no mailed code. A
  terminal's `pairing` rides it through, as it does an org's SSO. The console draws the button on
  top of the sign-in and the sign-up, and asks a newcomer for one thing, the workspace's name. An
  org's own provider is no longer a button for everybody: it shows once the address typed is of a
  domain an org proved.
- **A password is never behind the captcha; the login throttle got two budgets.** Turnstile gated
  `/v1/login` and `/v1/login/orgs` since 2026-10-21, and nothing but the console's page on the
  platform's own name can draw Cloudflare's widget: the supervisors' phone app could not sign in,
  nor a console served from a developer's machine, nor a browser that blocks `challenges.cloudflare.com`.
  Turnstile stays on the doors that cost the box something — a sign-up, its resend, a forgotten
  password — and a password stands on the throttle: the five tries a minute per address from one
  place as before, and now twenty a minute from one place across every address and twenty at one
  address from wherever, the same `429` sentence whichever count it was. `SignIn` and `SignInOrgs`
  take no `turnstile`; the console's login draws no widget.
- **The console says when the world refuses, and where the org buys more.** A strip over every screen
  while a monthly quota is used up — minutes, messages, tokens, spend, evals or simulations, as used of its
  limit, what that refuses and when it starts again — or production is closed to the org, with **Upgrade**
  beside it; and a **Billing** row in the workspace, for admins and managers, the door out to the page the
  runtime names in `GET /v1/limits`, signed in. The only way there was a link inside Overview's limits card,
  drawn with every agent in view. A runtime that names no `PINECALL_BILLING_URL` draws neither.
- **Ears that leave the turn open wait 700 ms of silence before the detector is asked, unless the agent
  sets `endpointing_ms`.** livekit's own 0.3 s on Smart Turn and 0.5 s on its detector closed the turn at
  the pauses inside a caller's sentence: at 500 ms four lines of five were cut in two, a phone number
  among them, and the agent answered the half. `turn.detection` says the 0.7 too.
- **A reply stopped by a sound that brings no words goes on where it paused.** A caller's noise, or the
  end of a phone number the ears had already closed, stopped the reply as it was being written, and
  with no resume it was never said: the agent sat silent for 33 s until the caller spoke again. A
  sound with no transcript within a second is a false interruption, and the reply resumes.
- **`endpointing_ms` reaches the detector on ears that leave the turn open.** On Scribe, Soniox and every
  recogniser but Flux the knob was refused as untaken; it is the least silence before livekit's detector or
  Smart Turn is asked whether the caller is done now (`endpointing.min_delay`), so an agent whose callers
  pause between sentences waits for them. Flux keeps taking it as its own timeout.
- **A spoken call says who ends the caller's turn.** `turn.detection`, after `call.started`: the ears
  themselves, livekit's detector or Smart Turn, its model, and the least silence it waits.
- **A test room and `against` take `end_of_turn`** (`stt`, `livekit`, `smart-turn`), so a comparison can
  put the same ears under each detector.
- **A vendor named with no model runs the platform default's model.** A test room or comparison that set
  only the temperature, or a class declaring `llm: "google"` alone, left the model to the plugin, and
  Google's plugin runs `gemini-2.5-flash`, which Google retired under "new users": every such call ended
  at its first turn with a 404. Where the catalog's `models` has no row for the vendor and the default
  of the stage is that vendor, the default's model runs; the plugin's own never does.
- **An agent moved into an org arrives as that org's own.** `PUT /v1/ops/orgs/{org}/agents` kept each
  call's holder, a member's copy of the org it left, so nobody in the new org could read the 47 calls
  moved on 2026-11-06. The move clears it.
- **A call's stream hears its call end, however many open at once.** `GET /v1/calls/{call}/events` as a
  stream made the call's log when the request came in and subscribed when the stream started; a request in
  between pruned the log as unread, and the stream, left on the dropped copy, never heard anything live, its
  call's end included. Three of nine streams a comparison opened at once hung that way, and the CLI never printed
  the table. The log is looked up as the stream starts, and a log with a stream on it is never pruned.
- **A written call ends when the agent hangs up.** The model's `end_call` closed a spoken call with its session
  and left a written one open: the chat socket, a WhatsApp thread and a written simulation went on until the
  caller left or the time ran out. A written turn in which the agent hung up ends the call after its last
  reply, `agent_hung_up`, and the chat socket closes with it.
- **A voice priced per token is priced.** OpenAI's `gpt-4o-mini-tts` bills text tokens in and audio tokens
  out; the meter knew characters and seconds alone and listed every call on it as unpriced. A voice whose
  rate names `input_tokens` and `output_tokens` is priced by the tokens its plugin reports.
- **The sandbox's calls list shows what a call read already let through.** `GET /v1/sessions` (and an
  agent's) listed the reader's own copy alone, so a Studio agent's calls (the org's own copy) and a
  colleague's never appeared, and an operator or admin opening an org saw an empty Calls. It lists the
  reader's copy and the org's; a key that opens colleagues' copies lists every copy and opens any of
  those calls. `holders=true` adds whose copy took each line (`holder`, `holder_name`); unasked, a line
  is the shape it was, so an app built before still parses it. The simulations' lists and a comparison's
  table read the same copies: a simulation against a Studio agent ran, and was never listed.
- **A comparison takes several callers.** `POST /v1/simulations/compare` takes `more_personas` beside
  `persona`: each caller against each configuration, one call per pair, ten at most (`400` past that).
  Calls, refusals and the table's rows carry their `persona`; the table carries `personas` and reads
  caller by caller, each one's best first.

- **The platform speaks Arabic, and in the language the call runs in.** The AI disclosure and the recording
  notice exist in Arabic now; an agent set to `ar` opened every call with "This call may be recorded." in English
  before. And a worker opens a call with the test room's own voice and models (`POST /v1/calls`, `tuning`), so a
  comparison row in Arabic gets its first words in Arabic: the gateway read the team's language, unset, before.
- **A model that takes no prefill runs the agent again.** The line the agent is still saying while a tool runs
  reached the next request as a trailing assistant message; Claude Haiku 5.5 refused it whole (400, "does not
  support assistant message prefill") and the call ended in an error. It goes last as a system note quoting
  the line (`ALREADY_SAID`), on every vendor.
- **The box's test line: a person calls their sandbox agent from their own phone with no number of their own.**
  One sandbox number of the box's (`box test-line set`, `PUT /v1/ops/test-line`) answers a call from the phone a
  person said was theirs (`PUT /v1/line/from {number, agent?}`) with their org's sandbox agent, in their own
  copy or the org's own: an app the box hosts, a Studio agent. The worker asks `GET /v1/test-line/rings-for`
  and goes on in the same room; a phone nobody said was theirs reaches the agent the number is routed to. The
  phone is the member's row now (`members.test_phone`, `test_agent`, migration 000018), said to every gateway
  as it starts: a person with no terminal kept nothing across a gateway's restart before.
- **The test line's own agent is told why a ring stayed with it**, in the call's metadata (`test_line`: the phone
  not said, no agent named, the agent not running, the gateway down): a caller hears the one thing to fix.
- **A dial placed by the worker reaches its carrier again.** The leg and cold-transfer doors read their query
  into a model that refused the worker's own scope (`?org=&env=&holder=`), so every outbound call ended
  `dial_failed` before anything rang.
- **The newborn orgs a sweep finds quiet are one mail to the operators**, not one each: a launch day is
  hundreds of orgs, and `org.quiet` mailed hundreds of times is read by nobody. Each is still kept and posted.
- **A developer's phone at a production number reaches the org's own sandbox copy** when nobody of theirs holds
  one: a Studio agent's ring went to production and was refused there (2026-11-05). A phone another org's
  member says is theirs diverts nothing of this org's. The door checks the agent against the org the ring was
  for, not the fleet key's own: filed under the box's org, the key was answered `404` for every agent.

## 0.11.28 — a simulation compares voices and models, and Scribe is told when speech ends (2026-11-05)

- **Ears that commit a segment only when told are told by the session's VAD**, at each end of speech it
  hears, where their row says `commits_when_told`: ElevenLabs' Scribe realtime with no `server_vad` sends
  the commit only when its stream is flushed, and livekit never flushes the ears at the end of speech, so
  a call on it heard nothing for its whole length. The stage reaches the worker with the flag.
- **The class the providers row names for a vendor runs the models it lists; the rest run on the plugin's own.**
  Deepgram's row builds `STTv2`, Flux's door, and the catalogue offers `nova-3` and the others: every call that
  named one was refused at the socket. A model the named class does not list by name (its `model` argument's
  Literal), that the plugin's own class for the stage does, is built with that class and ends no turn.
- **A row that names the ears' language hints wins over the platform's**, as one that names the language does:
  Deepgram's `flux-general-en` refuses any `language_hint`, so its row says `language_hint: []`.
- **A model named for a plugin that takes its options as one object reaches that object.** Soniox's STT takes
  `params=STTOptions(model=…)`, not `model=`: every call that named a Soniox model was refused by the plugin
  and never started. The runtime puts the model inside the options object where the plugin takes no `model`.
- **A session the worker cannot build ends the call at once**, `error` with `session_failed` and the vendor's
  refusal on its log, reason `error`; it used to ring for the reaper's ten minutes and seal `drained` with nothing
  of why. A comparison lists such a call as `never started` with the reason, instead of leaving it out.
- **A simulation can run the agent on another voice or model, and several can be compared.** `POST /v1/simulations`
  takes `against` `{stt, llm, tts, voice, language, temperature}`, the test room's knobs, for the agent on that call
  alone; `POST /v1/simulations/compare` places one persona against the agent under up to ten of them at once, and
  `GET /v1/simulations/compare/{id}` reads the table — judges, latency medians, cost — best first. The call keeps
  what the agent ran on (`against`) and its comparison; `GET /v1/simulations?comparison=` lists one's calls.
- **A spoken simulation with no seat waits for one** instead of being refused: up to three minutes, the
  time a scaled worker's node takes, with `fleet.full` on the agent's log once. Ten placed together on a
  sandbox of two seats were refused eight times before the node came. The chart's `workers.scaled.<world>.min`
  keeps a scaled worker warm, so a burst finds its seats at once; Pinecall's sandbox keeps one.
- **An org may have ten simulated calls on the line at once** in each environment, not three: ten are
  ~2.5 vCPU of a scaled worker's machine, and the fleet's seats, not this line, hold a burst. A comparison
  of an agent under several models needs them placed together.
- **A vendor that fails a call raises `vendor.failed`.** At the seal, a component's error naming its plugin, a
  model that said nothing within its deadline, or a stage that switched away from its vendor becomes one alert
  on the agent's log, mailed to the org's admins and the box's operators once an hour per vendor, posted to the
  webhooks; the mail opens the call and, on the org's own key, points at Settings ▸ Providers. Until now a
  Gemini 504 on a tenant's own key was two lines in the call's log and nobody was told.
- **`credits.exhausted` names the calls holding the seats.** At the calls-at-once limit the refusal, the entry
  (`calls`) and the mail say which calls are still open and what to do — end them in the console's Calls, or
  wait; a test and a simulation each count as a call. An org of one seat whose own test call still ran read
  `1 of its 1 concurrent calls` and did not know the call was its own.
- **A newborn org with no call that went well is pointed at, once.** Every gateway sweeps the orgs between a
  day and a week old each hour; one whose every ended call a vendor failed, or that made none, raises
  `org.quiet` to the box's operators alone — never to the org — with its calls counted, so somebody reaches
  out before it leaves.

## 0.11.27 — released with the CLI's tilde (2026-11-04)

## 0.11.26 — the replay's skipped checks say what a person types (2026-11-04)

- **The replay's two skipped checks say what a person types.** `register` with no banned words: `pinecall eval
  <call> --policy <file>` reads them from a file of `{"banned": […]}`; `talk` with no `talk_share`: a policy
  file of `{"budget": {"talk_share": 0.6}}` sets it — in place of `send them as banned with the request`, an
  API's words on a terminal.

## 0.11.25 — a code agent is one folder: its judges, callers, docs, melody, look and timeouts in the class (2026-11-04)

- **The hold melody and the widget's look are declarable.** `AgentConfig.hold` (`{clip, name, after_s, off}`, the
  file by its sha256) and `AgentConfig.widget` (what `PUT …/widget` takes): declared, each is `fixed`, the
  class's wait, silence and look win, the doors refuse a write naming the class, and the one upload the hold door
  takes for the agent is the class's own file, by the hash it declared; `source_sha256` on the answer says what
  landed (`hold_audio.source_sha256`, migration 000016).

- **The longest call and the model's timeout are declarable.** `AgentConfig.max_duration_s` and `llm_timeout_s`:
  declared, each wins over the settings' and is `fixed` (`409` on a set), the two knobs no class could declare.

- **`personas.write`, a dev verb.** The console asks the `pinecall start` in the agent's directory to keep
  a generated persona as code in `agents/<slug>/harness.*`, for a class that owns its roster; in the `evals` family.

- **The lists say what the class owns, and no door writes it.** `GET /v1/agents/{slug}/judges` and `…/personas`
  of an agent whose class declares them list the class's: the library as the class switches it and the class's
  own under `owner: "class"`, every row `fixed: true`. A `PUT` or a `DELETE` at that agent's, and a persona kept
  from a case group, are `409 judges set by the class of {slug}: …` (`personas …`), the sentence the settings
  doors give; the org's judges, and an agent whose class declares neither, are as they were.

- **The panel and the roster read the class first.** An agent whose class declares `judges` meets the class's
  switches and its own judges at hang-up, on a `try`, a replay, a case's diagnosis and a label, with the org's
  own judges on top, and its rows are not read; one whose class declares `personas` is called by the class's
  own callers and Pinecall's by name (`?persona=`, `POST /v1/simulations`, `POST /v1/evals/voice`, a persona's
  runs), never by a row. With nobody holding the agent, the scope's last declaration is read.

- **A class declares its judges and its personas.** `AgentConfig` carries `judges` (`{on, own}`: which of
  Pinecall's judges the agent's calls meet, and its own) and `personas` (the same, for the callers its
  simulations play), the shapes `JudgeDeclaration`, `PersonaDeclaration`, `JudgesDeclared`, `PersonasDeclared`
  and `CallerBehavior` on the wire (`docs/wire/shapes.md`). An `agent.configure` that declares them is held to
  what a `PUT` of a judge or a persona is held to, and refused there, never on a call: a name that is none of
  the library's, one of Pinecall's written as the agent's own, two of one name, a judge with no question, a
  persona with no goal, a persona on a vendor this box lacks or nobody keyed, an org judge under the name. Both
  are `fixed` once declared; what reads them as the panel and the roster, and the `409` on the doors, follow.

- **What a class fixes outlives its socket.** A declaration lived in the registry's memory while a socket
  held the agent, so a settings screen opened with nobody holding it, or a gateway that restarted, read
  nothing as the class's and let a setting the class declares be written. Each scope now keeps the last
  declaration its app made of an agent (`agent_declarations`): `GET /v1/agents/{slug}/settings` and the
  lexicon's `fixed`, a `PUT` of either and a case group's `apply` read what is declared now, else what was
  declared last; a developer's sandbox declaration is their own scope's, a colleague reads the org's own.

- **A tool's announced line is not said twice.** The line a model wrote for a tool ("Let me book that for you.")
  plays while the tool runs and reaches the history only once it has played; the reply after the tool was asked for
  before that, so the model, never told it had said the line, often opened with it again, and the caller heard it
  twice. The request now carries what the agent is still saying, last, as its own words.

- **A search run before the turn no longer breaks Gemini 3.** An agent reading a base in `retrieved` mode on a
  Gemini 3 model ended its call in an error as soon as it called a tool of its own: the search the platform puts
  in the turn is a function call Gemini did not write, and it carried no thought signature (`400 INVALID_ARGUMENT`).
  Each such call now carries the signature Google documents for a call injected by the caller of the API; no other
  model is touched.

- **`agent.waiting`: the agent's turn is over.** Written when the agent's speech is done: every sentence of the
  reply played, every tool it called run and the words after it said; `speech_id` names the reply, `interrupted`
  whether the caller cut it short. A page that must not speak over the agent waits for it: `agent.state` says
  `listening` between a sentence and a tool already done, which is not the turn's end. In the public projection.

- **`POST /v1/agents/{slug}/explain`: a text a page shows, explained by the agent's model.** An app sends a
  command's output (8000 characters at most) and gets up to `most` notes, each a fragment copied from one
  line of it and one spoken sentence on that line in `language`: what a page reads aloud with a finger on
  the line. The model is the one the agent's next call would think with, on the same keys; a fragment in
  no line, or a second one on a line, is dropped, and an answer that is not notes is none. Like a recording
  it writes no usage row.

- **A lexicon's word is said its way as a whole word.** livekit's replace, and the recorded lines with
  it, found a form inside other words: `CLI → ci el ái` turned "cliente" into "ci el ái-ente". A form
  that begins or ends with a letter or a digit is now found only where a word begins or ends, in a
  call's voice (`kit.said.saying`, the last words held until the next chunk so a form cut between two
  is found whole) and in a recorded line alike; a form of several words is still found across them.

## 0.11.24 — released with the dot's marked walk (2026-10-25)

- **`box_wide()` reads across orgs inside a transaction that has already begun.** The org was set
  as the transaction began, so a block entered after its first statement still saw its own org
  alone: `numbers available` said "not routed here" of a number another org held (the import then
  refused it), and the other box-wide reads of a repository mid-request were as blind. Every
  statement of a session's transaction now names the org it acts for where that changed, and one
  after the block is held to the org again. The suites ran as the tables' owner, which no policy
  holds; `tests/test_postgres.py` pins it as the app's role.

- **A voice set that its vendor does not list is refused.** Google's Gemini voices speak any name they
  are given, so `pinecall agent set --voice zzz-not-a-voice` was kept and every call spoke in a voice
  nobody chose. A set that moves the voice now looks it up where `pinecall voices` looks: the
  providers row's list, else the vendor's own on the key (cloned voices among them); a vendor that
  lists none is left to its own answer, as before.

## 0.11.23 — released with the dot's smaller face (2026-10-25)

## 0.11.22 — released with the dot's fix for phones (2026-10-25)

## 0.11.21 — an agent's recorded lines and public documents, and interruptions told apart by sound (2026-10-25)

- **No turn is dropped for its words being ones Whisper makes up.** A list of phrases ("bye", "thank
  you", "gracias"…) was dropped whole while the agent spoke, whatever the ears: on Deepgram a caller's
  "Bye." over the agent never reached the model. The list is gone.
- **A web caller's words said over the agent are no longer wiped by the echo canceller.** AEC3 learns
  the echo path from the echo; a visitor whose audio carries none (headphones, a browser that
  cancelled it, the simulated caller) taught it none, and its suppressor took their voice for echo
  whenever the agent spoke: a "Bye." kept 1 % of its energy, a sentence 75 %, and the agent never
  heard them (seen live on a spoken simulation and by a person on the widget, 2026-10-24). The
  canceller still runs on every frame, and its output is used only while GCC-PHAT finds the agent's
  waveform in the caller's audio, up to a second late; over 120 simulated calls it found none where
  there was none, and a speaker's echo for 97 % of each call (`session/echo.py`).
- **An agent's app records lines in its voice and publishes documents for pages.**
  `POST /v1/agents/{slug}/lines` records each text once with the voice the agent's next call would
  speak with, its lexicon applied, and answers its MP3 (`GET /v1/lines/{id}.mp3`, no key, immutable)
  with when each written word is said; the same line asked again costs nothing. `PUT` and keyless
  `GET /v1/agents/{slug}/public/{name}` publish a JSON object any page reads
  (`docs/protocol/pipeline-api.md`). A recording writes no usage row, as a voice sample writes none.
- **What the app says is the agent's answer for the turn.** `agent.say` from inside a quiet tool (a
  tutor's line, a walk) left the turn unanswered, so the model was asked again and could say the
  same words twice; the app's words now count as said, and no round of the model repeats them.
- **A model that calls a tool answers after it, on every vendor.** The dynamic blocks went last in
  each request, after the turn's tool results, and livekit sends a system message there as a `user`
  turn on Gemini and Anthropic: after every result the model read the view as a new ask and called
  tools again, ten rounds without a word. They now follow the caller's newest words, ahead of the
  turn's tool rounds (`docs/security/prompt-injection.md`).
- **A model may chain ten rounds of tools in one answer** (`PINECALL_MAX_TOOL_STEPS`, 10 when
  unset). It was one: a second tool called after the first answer's tool was the last, and the
  step after it was forced to words, which a model that went on calling tools left silent (a tutor
  scrolling, then highlighting, then saying nothing).
- **The answer after a chain of tools is said.** When the tool steps run out, livekit asks the model
  for words with `tool_choice` "none" but still offers it the tools; a model that calls one anyway
  had the call dropped, and the turn ended in silence (a tutor scrolling and then highlighting said
  nothing). That step is now offered no tool.
- **A tool that hangs up is the last word.** The words the model said as it called the tool are the
  goodbye; its result asked the model for another answer, and the drain waited that monologue out
  (27 and 43 s measured) before `call.ended`. The result now asks for no answer, unless the model
  called the tool without a word: then it is asked once, so a goodbye is said (`docs/wire/commands.md`).
- **A spoken golden run is no longer reported "never sealed within 25s" on a call sealed in under a
  second.** The terminal entry ends a log's readers a moment before the seal commits where it was
  written; the wait asked the ended reader again, and an ended `Subscription` waited on its empty
  queue for ever. Ended stays ended, and the wait looks at the store again after one beat.
- **A hold asked from a tool lands at once.** `silence` awaited the interrupt's future, which waits for
  the speech running the tool: the line was marked held five seconds later, livekit's timeout.
- **A tool the model called without a word, on a call over before it was answered, is a turn of the
  case**: its calls fell out, and `expect.tools` read "ran no tool at all" off a log that held the tool.
- **A persona whose model the vendor lacks is refused before the call opens**, as the page says: the
  caller's model is tried once at admission when the persona names one, and a vendor's no mid-call
  is the run's error in the vendor's words, not a 500.
- **A verb the call cannot take is said on the call's log**: a written call's `dtmf`, `room.send`,
  `room.invite`, a seat's mute or remove, a `claim` of a code nobody issued, an `opt_out` with no number.
  The refusal reached the agent's log alone, while a spoken call's worker already wrote it on the call's.
- **A socket's first declaration is the class whole**: a setting a save took out of the class stayed
  fixed until `pinecall start` was restarted, and `agent set` refused it.
- **A judge's options and builds are tried before they are kept**, as the `--llm` pair is; they were
  kept untried, and a judge the vendor refuses fails every hang-up.
- **An option written `1.0` reaches a float parameter as a float**: JSON has one number, and cartesia
  refused `speed` 1 as no float.
- **A refused turn setting names its knobs as typed** (`turn endpointing_ms=400`), not the dataclass's repr.
- **A golden made from a call leaves out a `pii` field**, which the log holds as `***`: the replay
  opened with that string where the class had a value, and a view reading it failed.
- **A banned word right after markdown (`**sixty euros**`) is the word** for the `register` check.
- **A `then` tool step on a turn that ran no tool says so**, not livekit's "Expected another event, but
  none left.".
- **Memory admission says why it refused a fact**, on the case's `refused` line: the policy forgets its
  category, it holds a word of a tool's name (and which), or it names no fact the contact holds.
- `docs/wire/events-app.md`: no runtime writes `confirm.*` now (a tool's `confirm` is a receipt);
  `docs/wire/commands.md`: a tool that hangs up is the last word. A hold melody takes a flac too, and
  its refusal says so.

- **A widget's channel listens before the call's session starts.** It was opened after the session had
  started and the agent was already greeting, so what a page said in the call's first seconds reached
  no listener and was lost: a tutor's page never reached its agent.
- **A participant reads the second each word of the reply is said at**: `agent.transcript` keeps `start`
  in the public projection, so a page lights each word as it sounds (`docs/protocol/projections.md`).
  `tests/wire/golden/call-log.public.json` pins what a participant reads of the golden log.
- **A quiet tool** (`ToolSpec.quiet`, `@tool({ quiet: true })`): a move on the caller's screen runs as the
  model calls it, while the words of that answer still play; it is offered no `say` line, and the model is
  asked for no answer of its own, unless it called the tool without a word (Gemini answers with the call
  alone): then it says what it showed. Every app tool waited for the words to end, then asked for a reply, and the model said its
  sentence a second time.
- **The widget's `look="dot"`**: the button is a face that speaks with the agent's voice, and a click is
  a voice call with no panel. The face, its mouth read from the voice frame by frame, is `@pinecall/dot`'s,
  loaded with `@pinecall/room` from jsDelivr only for this look; the gateway serves `pinecall-dot.js`
  beside the widget.
- **`look="dot" tutor`**: the dot walks the visitor through the page with a pointer of its own, for an
  agent that extends `@pinecall/dot/agent`'s `Tutor`. It never leaves the page the visitor is on.
- **The widget's tag has `event(name, data)`**, which tells the agent what the visitor did on the page,
  for its `onEvent`; with `look="dot"`, what the agent shows is dispatched as `pinecall:ui`.

## 0.11.20 — a call's reader hears it live, a spoken simulation finds a seat or says why (2026-10-24)

- **A reader of a call's log hears it live, whatever else the gateway is doing.** A reader's log is made with no
  reader yet, and any other request's prune dropped it while the follow waited for the signal: the reader was
  left on a copy the relay never delivers to, and heard nothing, its call's end included, until it gave up.
  `simulate --voice` printed every line at once when the call was over; the console's live call page was the
  same. The reader is subscribed first. (found by the 2026-10-23 eval, G B4)
- **A spoken simulation with every seat of the fleet taken is refused at once**, `429` with when to ask
  again, before anything opens or counts; a spoken run of goldens is too. It waited through the fleet's
  offers and gave up 40 s in, just before the overflow would have joined, saying `no agent joined … is the
  env's fleet up?`. The caller now waits as long as the offers take. (found by the 2026-10-23 eval, G S5)
- **A release's news is said once it is stored.** `release.changed` went out on the org's feed before its
  row was committed, so a reader that read the release the moment it was told (the console) could read the
  state before it and hear nothing more. Upload, rollback and the runner's live or failed are said after the
  commit. (found by the 2026-10-23 eval, I F7)
- **A case group a person decided case by case is decided once nothing in it waits**: approved when a case of
  it was, else dismissed. It stayed `pending`, first of `cases groups`, for ever. (found by the 2026-10-23 eval)
- **`filelock` 4.2.4 and `setuptools` 84.2.1**, past the advisories published against 4.2.0 and 84.0.0.
- **A reader whose follow was cut short lets its channel go.** The relay counts a reader the moment it is asked
  to follow; one cancelled while the signal confirmed left the channel followed for the process's life.

## 0.11.19 — the simulated caller, one phone per person, voices by language (2026-10-23)

- **A Studio definition naming a secret the environment lacks says which environment**: a deploy to
  production that misses a production secret said `which this env has none of`. (found by the 2026-10-23
  eval, I note)
- **A simulated caller that interrupts does interrupt.** It asked for its line only once it had cut in, and
  paused before it as before any line, so the answer it meant to talk over was done by the time it spoke:
  with `interrupts 0.6` not one of eight replies was interrupted. It asks for the line as the agent begins
  and says it with no pause. (found by the 2026-10-23 eval, G B2)
- **A simulated caller waits for the greeting behind the recording notice.** It took "This call may be
  recorded." for the opening and spoke over the greeting; one turn is the notice when the org says one,
  until the greeting follows or the agent has listened long enough to have none. (found by the 2026-10-23
  eval, G B3)
- **A simulated caller's leaving ends the call `caller_hung_up` at once**, as a widget's hang-up does;
  the call ended `drained` 12 s later when the room was deleted, the dead air billed. (found by the
  2026-10-23 eval, G D4)
- **`GET /v1/voices` refuses a `language` on a vendor whose plugin lists its voices with none** (ElevenLabs'),
  saying so, instead of passing every voice through the filter. (found by the 2026-10-23 eval, L B4)
- **A spoken run's `interferer_db` is 0 to 60**, dB under the caller, refused outside. (found by the 2026-10-23
  eval, L D14)
- **A person has one phone at a time: `PUT /v1/line/from` replaces the one before**, and `DELETE` forgets
  that one. Said twice, both phones rang the person's copy, and the forget took every phone they had ever
  said, a colleague's test number among them. (found by the 2026-10-23 eval, K F2)
- **`GET …/settings/diff?team=true` reads the team's corner as ours**, so a team can see its corner
  against production's; before, the diff read the person's own corner alone and showed a difference after
  the push that made the team's equal. (found by the 2026-10-23 eval, J F6)

## 0.11.18 — settings name their model, a written chat on the Responses API, late lines never lost (2026-10-23)

- **A vendor alone is refused for `llm` and `judge`, and a model alone stays on the vendor in use.** `--llm
  google` was taken as a model named `google` on whatever vendor ran before; `--llm gpt-4.1-mini` on a corner
  running anthropic was kept as an anthropic model. A vendor alone now says to name the model
  (`--llm google/<model>`); a model alone is kept as `vendor/model` on the vendor the corner ran before.
  The rule holds for a persona's `--llm` too. (found by the 2026-10-23 eval, C B1)
- **A refused trial names the knobs that were tried** (Deepgram's `Invalid response status` now says which
  setting it refused), and a `clear` counts as a change: clearing a field the class fixes is refused like
  setting it, and a refusal over a moved version says which version the corner is at. (found by the
  2026-10-23 eval, C B2, C B3, C D2)
- **A written chat runs on `responses.LLM`.** OpenAI's Responses socket asks LiveKit for its HTTP session,
  which exists only inside a job, so every written turn on it failed with `Connection error.`; the gateway
  now binds that session for its whole life, as a job process does. (found by the 2026-10-23 eval, C B4)
- **An app's line logged while its call is still sealing is refused and named, never lost.** The reaper let
  go of every call whose log said sealed, including one this gateway was still sealing, so a `call.log` that
  arrived in that window found no call and vanished without a word.
- **A phone number is never a WhatsApp route.** `numbers import +34600000000 --channel whatsapp` through a
  Twilio account was taken; a WhatsApp route through an account is now the number the org's WhatsApp Business
  account is, as Meta names it, else `400`. (found by the 2026-10-23 eval, K F1)
- **`GET /v1/numbers/available` says which numbers another org's trunk holds** (`held_elsewhere`), so the CLI
  can tell "held by another org" from "not routed here". (found by the 2026-10-23 eval, L B5)
- **An outbound call's contact is the number it rang**, not the org's own caller id, so `data erase contact` and
  memory reach the person who was called.
- **A webhook must reach the public internet**: a URL on localhost, a `.local`/`.internal` name or a host
  that resolves to a private address is refused with `400`, as delivery would have refused every post.

## 0.11.17 — the wire keeps its promises: routes, resumes, nulls, declarations, a page's own events (2026-10-23)

- **`agent.registered` says the routes the agent answers, and a registration that names a number the org
  never routed to it is refused.** The registration's `routes` were taken and dropped, so every
  `agent.registered` said `[]` and a phone number another org held was accepted in silence. The answer now
  lists `web` and every number the org routed to the agent in that environment, carrying the labels the app
  gave them; a phone or WhatsApp route the org never gave it is refused naming `pinecall numbers import`,
  and one with no number is refused too (`calls/service/socket.py`, `answered_routes`). (found by the
  2026-10-23 eval, M B5)
- **An agent's own log resumes from `Last-Event-ID`**, as a call's log does, instead of replaying every entry
  it kept to a reconnecting `EventSource`. (found by the 2026-10-23 eval, M B2)
- **A field an `agent.configure` sends as `null` holds no value of the class any more.** `null` took the
  field out of what the class fixes but left the class's last value in the config, so `language: null`
  kept `fr-FR`; and `record` and `uses_knowledge` refused `null` as a shape error, so a configure that
  cleared every field was refused whole. The field now goes back to the settings' (`uses_knowledge` to
  false). (found by the 2026-10-23 eval, M B6)
- **A declaration is held to the rules the settings are.** A turn threshold outside the band the ears take
  (`eot_threshold` 0.5 to 0.9, `eager_eot_threshold` 0.3 to 0.9) was refused for a setting and taken from a
  class, which then ran the call deaf; a static prompt block after a dynamic one was taken too, which
  re-sent the cached prefix on every turn. Both are refused at `agent.configure` (the bands live in `Turn`
  itself now, one rule for both); a voice refusal names the wire's fields beside the decorator. (found by
  the 2026-10-23 eval, M B7)
- **A model on a vendor nobody keyed is refused when it is declared.** `agent.configure` tried a stage on its
  key only when it named a plugin of its own, so `llm: {provider: "xai"}` was taken and the first call
  closed `4503 xai has no key`; every stage the agent names is tried at configure now, in that same
  sentence. (found by the 2026-10-23 eval, M D10)
- **A page reads the events it sent, with its own attributes and its contact.** A page's `log_token` named a
  random reader, never the identity its room token seats, so an `event.received` the page sent was never
  shown back to it; and `participant_attributes` were checked and dropped, and the contact never became the
  participant's metadata. The log token now reads as the seated identity, the attributes are published as
  given, and the contact is the metadata (`accounts/service/tokens.py`, `calls/service/visitors.py`). (found
  by the 2026-10-23 eval, M B8, M B9)
- **A call is projected by the declaration it opened with.** Which of its fields are `public` was read from
  whoever held the agent now, production's first, so a page that read its call after the app left, or a
  sandbox call while production held the agent, saw an empty state; the call's own kept config decides it.
  (found by the 2026-10-23 eval, M B11)
- **`log.caught_up` names the agent** whose log it is, on a reader that resumed with nothing left to replay.
  (found by the 2026-10-23 eval, M B12)
- **An app's answer to `end_call` is refused.** The session writes that tool's result itself; an app's was a
  second result that could arrive first. (found by the 2026-10-23 eval, I F5, L B6)
- **A verb a written call cannot do is refused by its wire name**, "call.mute acts on a call's line, and this
  call is written", never by a class name ("CallMute is not something this call does"). (found by the
  2026-10-23 eval, M D7, L B2)
- **A key that opens nothing is told apart from no key**: a revoked, mistyped or foreign key is `401 this key
  opens nothing here`, with the fix, where it read as `this endpoint takes an API key`. (found by the
  2026-10-23 eval, J N3)
- **The wire's pages say what the gateway does**: the sandbox's `agent.*` entries are ephemeral, an unheld
  slug's agent log is `404`, `callback.requested` is on the call's log when the agent asked for it, `types`
  always passes the entries a stream ends on, `/sessions`' parameters, `?token=` with a key, the feed's
  `call.started`/`call.ended` data, the `—` legend, the nullable fields, `DevRefusal`, and the smallest app
  runs as pasted. (found by the 2026-10-23 eval, M B1, M B3, M B4, M D1–M D9)

## 0.11.16 — every finding of the eval closed: seats, quotas, privacy, the wire's promises (2026-10-23)

- **A worker's `call.started` with no `caller` is refused `400` naming the field, and a call whose start
  or end the seal cannot read is sealed all the same.** The worker's three append endpoints took a
  `call.started` without `caller` (`Contact | null`, required), the summary read it back with a strict model
  and the seal answered `500` on every try: the call stayed `live`, `DELETE` said `409 still running` and it
  held one of its org's `concurrent_calls` until the gateway restarted. `call.started` and `call.ended` are
  now read where they are sent (`calls/service/serving.py`, `check_entry`); a log that already holds one the
  seal cannot read is summed up as one the call never wrote (`seal.py`, `sum_up`; `judging.is_simulated`
  too); and what the seal does after the score runs in a `try/finally`, so a call that is sealed leaves
  `Live.calls` whatever the bookkeeping after it does. (found by the 2026-10-23 eval, M B10)
- **A call that ended holds no seat, whoever sealed it, and no call the reaper cannot seal stops the
  reaper.** A call is counted by the gateway that opened it, a worker seals it on whichever gateway its
  requests hash to, and the opener lets it go at the reaper's next pass; `reap_forever` caught four
  classes of error and ended for good on the first pydantic one, and `let_go` looked only for heads that
  say sealed, so an erased call held its seat for ever. Each part of a pass now runs alone and survives
  what it raises, `reap` seals the calls behind one it cannot, `let_go` lets go of a call whose head is
  gone, and a written call whose session closed unsealed is reaped (`calls/tasks.py`,
  `calls/service/reaper.py`). (found by the 2026-10-23 eval, K F5)
- **The next `pinecall start` takes the call the last one parked, on whichever gateway each of them is.**
  A call is parked by the gateway that opened it, but only the gateway a socket was on ever handed calls
  to it: a process that registered on another gateway never got the parked call, its tools waited out their
  30 s and the call ended `app_detached` two minutes later; and when the socket that left was on a gateway
  that did not open the call, the opener never learned it had left. A socket that takes an agent now says so
  to every gateway, a copy that loses its socket says so to the opener, which hands the call on or parks
  it (`calls/service/binding.py`, `Handoffs`, one `handoff` channel), and a pass of the reaper hands on what
  that word lost. (found by the 2026-10-23 eval, B B2)
- **Every loop of the runtime goes on after what one pass or one item raises.** The reaper, the offers'
  sweep, the roster's tick, the SIP rebuild, every share's beat and listener, the handoff, thread,
  socket-inbox, revocation and relay listeners, the signal's sender and listener, the lease renewals, the
  command followers (gateway and worker), the worker's heartbeat, the runner's beat, the pump and the
  widget tail each caught a list of error classes or none, and one raise outside it ended the loop for
  good with nothing but an unread task exception; each now says what failed and on which call, org or
  room (`kit/loops.py`, `survived`) and goes on to the next item and the next pass. (found by the
  2026-10-23 eval, K F5 and the sweep after it)
- **A line an app logs from its end hook lands.** A call's log is sealed by `call.score`, and a line the
  app logged after it was refused with a gateway warning and nothing else. The seal now waits, up to
  `END_HOOK_WAITED_S` (3 s), for the app that said `says_done` at registration to send `call.done` after
  its end hook; a worker's session says it to the gateway on `POST /v1/calls/{call}/done` and follows the
  app's commands until the seal is over; a line refused anyway is named in the warning, and one written
  after the call's writer closed is refused at once and named too, instead of waiting in a queue nobody
  drains (`session/writing.py`). (found by the 2026-10-23 eval, S2)
- **A written call opened as a contact is that contact's.** `call.started` always wrote `caller: null`, so
  `pinecall chat --as <contact>` reached memory but not the log, the call's state, the app's hook (`call.contact` was the
  visitor id) or the call's facts: `data erase contact` found no call and the caller's name stayed readable. The entry now
  carries the contact the call was opened with, and a written call taken up again after a restart keeps it
  (`session/started.py`, `calls/service/text.py`). A call's own facts row written before this keeps the visitor id. (found by
  the 2026-10-23 eval, J F7, B B5, A F8)
- **`GET /v1/org/reads` is the key's environment's own.** It listed the reads of both environments, so `data reads --prod`
  showed the sandbox's too; the endpoint now filters by the key's environment (`compliance/`). (found by the 2026-10-23
  eval, J F5)
- **A secret an API echoes back is masked in a Studio tool's answer.** The substituted value of every secret a request's
  headers name is replaced by `***` in the answer, by value and wherever it came back, before the model, the call's log,
  `tool.result` or Try holds it (`studio/service/fetch.py`). (found by the 2026-10-23 eval, I F3)
- **A Studio definition names a secret in a header's value and nowhere else.** The refusal covered a tool's URL and data
  collection's URL; the instructions, a greeting, a description and every other string were accepted. One validator reads
  every string of the definition and refuses with one sentence naming where (`studio/service/definition.py`). (found by the
  2026-10-23 eval, I F4)
- **A Studio agent that ends the call has one `end_call` result.** The Studio socket answered the session's own `end_call`
  `tool.call` with "this agent has no such tool", a second `tool.result` that sometimes won; it now leaves the hang-up to the
  session (`studio/service/holder.py`). (found by the 2026-10-23 eval, I F5, L B6)
- **One quota for each kind of call: a written call spends messages and no minutes, a spoken call minutes and no
  messages.** A `pinecall chat`, the console's playground, a written simulation or a golden played as text counted
  its seconds as the org's minutes, in its `minutes` limit and in the minutes a plan bills (the usage feed's rows
  carried them), and a spoken call's turns were messages. The fold now reads who opened the call's log
  (`call_log_head.opened_by`: only the gateway opens written sessions) in `usage_row` and, by migration `000013`, in
  the database's `entry_usage`; a call opened before heads said who opened them counts both, as it did, and
  `pinecall-runtime usage rebuild` counts the months already counted by the same rule. (found by the 2026-10-23
  eval, J F9 and H F8)
- **A simulation is admitted before its call opens, and a refused one opens nothing and counts nothing.**
  `POST /v1/simulations`, `POST /v1/evals/voice` and the written chat a `pinecall simulate` opens
  (`/v1/chat?persona=`, which now takes `played_by=`) ask the org's `simulations` (`429`, with `credits.exhausted`
  on the agent's log for each refusal) and the caller's model, and its voice when spoken, on the org's keys (`503`
  for a vendor nobody keyed, `400` for one not installed) before any call is claimed; they were asked in the
  background after the call was open, which left it open and counted as a simulation. A simulation begun weighs on
  the limit from then on, so a burst cannot all pass it. (found by the 2026-10-23 eval, F F3, F F4, H F3 and H F6)
- **A call refused for any quota writes `credits.exhausted`, is kept as an alert, mailed and posted.** A written or
  outbound call was admitted without the writer the voice path uses, and the writer, said inside the request about to
  be refused, was rolled back with it: the alert row was never kept and the hourly mail was sent again with every
  refusal. `alerts.credits_refused` says it in a transaction of its own. (found by the 2026-10-23 eval, H F2)
- **A judge tried on an agent whose judge is on the org's own key counts no evals.** `judges try` judged with the
  agent's class and never its settings, so its judge was the platform's; it builds the config as the seal does.
  (found by the 2026-10-23 eval, C B5)
- **`GET /v1/limits` shows every limit**: `memory_facts`, `knowledge_chunks`, `hosted_apps` and `budget_usd` beside
  the nine it had, each `{limit, used}`. (found by the 2026-10-23 eval, C B6)
- **`judging --model` tries the model on the org's keys before it keeps it.** `PUT /v1/org/judging` only resolved
  the key; a model its vendor turns away is now refused in the vendor's words, naming it, and nothing is changed.
  (found by the 2026-10-23 eval, F F6)
- **A persona written for a vendor nobody keyed is refused when it is written** (`503 xai has no key: the org brought
  none and the box holds none`), not on its first run. (found by the 2026-10-23 eval, F F1)
- **A calibration label names a judge the agent's calls meet and one that answers a verdict**: `404` for a name no
  list has, `409` for a judge that answers a score or a choice, `422` for a `held` that is not a boolean; nothing
  refused is kept. (found by the 2026-10-23 eval, F F7)
- **A written simulation records who played its caller**: the run's `played_by` was null for every run the CLI played;
  `/v1/chat?persona=` keeps the model (`?played_by=` names the run's own) with the call when it opens. (found by the
  2026-10-23 eval, F F8)
- **Memory writes each fact in the language the caller spoke, in the third person.** The
  extraction prompt said only "the contact's own language", so an English call taught Spanish
  first-person facts ("Soy alérgica a la penicilina.") and the next call answered in Spanish. It is now
  told the caller's language (the recognizer's on the caller's turns, else the language their own lines
  say, and only where those say nothing clearly the agent's `language`) and asked for "Allergic to
  penicillin."; a written English call of an agent set to `es` keeps English facts, and recall hands
  the fact back as written (`knowledge/service/extraction.py`, `lookups.py`). (found by the
  2026-10-23 eval, D D-3)
- **A fact is filed under one of the memory policy's own words, or under `other`.** The category was
  only a request to the model, so `usual doctor` was written beside the policy's `their usual
  doctor` and a golden naming the policy's word broke on drift. Admission now reads the model's word
  against `remember`, ignoring case and spacing, and files anything else as `other`; a `--forget`
  category is still refused first (`extraction.py`, `admit_ops`). (found by the 2026-10-23 eval, D D-4)
- **A table of names or codes is a base with no stemming, not a Spanish one.** The language counter
  read the letters inside a code as words, so the `y` of `Y8` made a table of rates `spanish`. A word
  is now a whole run of letters (`knowledge/service/language.py`, `A_WORD`). (found by the
  2026-10-23 eval, D D-1)
- **A call's log masks a private value wherever the agent wrote it down.** `pii` masked the argument in
  `tool.call` and nothing else: the value the model gave came back in the `state.changed` of the field that
  took it, in the `tool.result` that echoed it and in a line the agent logged. The value of every argument a
  tool lists under `pii` is now masked, where it stands as a whole word and when it is at least three
  characters (a shorter one would mask every such digit or word), in all four, with the originals sealed
  aside and read back for the app, a takeover, a written call picked up again and the model's own result,
  on any gateway; what was said is never touched. (found by the 2026-10-23 eval, A F3, B D7, L D7)
- **`state.set` says who wrote it, and a hook is a kind of cause.** `StateSet` takes `cause` and
  `StateCause` gains `{"kind": "hook", "hook": "on_call" | "on_memory"}`; the runtime named the tool or
  event it saw running, once, for the first write after it, and knew nothing of hooks, so a tool's second
  write and every hook's had no author. An app that says nothing still gets the old guess. (found by the
  2026-10-23 eval, B B4)
- **`call.started` carries the `metadata` the call was opened with** (a token's, sealed), for the app to
  read as `this.call.metadata`; the public projection drops it. (found by the 2026-10-23 eval, K F6)
- **A hosted Studio agent reads `{{metadata.x}}` from the call's `metadata`**, the token's, as its exported
  class does, and no longer from the state the call opened in. (found by the 2026-10-23 eval, K F6)
- **A Studio agent's exported class reads `{{call.to}}`, `{{call.direction}}`, `{{caller.name}}`,
  `{{caller.phone}}`, `{{caller.email}}` and `{{metadata.<key>}}` from `this.call`**, as it already did
  `{{call.from}}`, `{{call.channel}}` and `{{call.today}}`; a `metadata` path deeper than one key stays
  empty and the class says so in a comment, instead of dropping it in silence. (found by the 2026-10-23
  eval, I F6, K F6)

## 0.11.15 — Pinecall hosts Python projects, and a runtime of one's own runs what it is sent (2026-10-23)

- **Hosted apps run on `infra/images/app` on cloud.pinecall.io**: Node 24, uv and CPython 3.13, with
  the system's certificate roots. CPython reads them and Node's slim image has none, so a hosted
  Python app could not verify the gateway's certificate.

- **A reaped call that never started lasts nothing.** The reaper measured an opening nobody joined
  from a start of 0, so its `call.ended` and summary said it lasted since 1970 and the org's month
  read some 29.9 million minutes: one such call put every org with a `minutes` limit past it. The
  orphan's start is now null when the call never reached `call.started`, and it is reaped as
  lasting 0 s (`calls/service/reaper.py`, `lasted`). A summary already written that way stays in its
  log; erasing that call takes it out of the month's usage.

- **A hosted app may be a Python project.** A release whose agents are `agents/*/agent.py` is
  installed with uv into its own `.venv` (`uv.lock` when it has one) on the CPython of the app
  image, and `pinecall start` runs it as it runs a TypeScript one. `infra/images/app` is that
  image: Node 24, uv and CPython 3.13; on Node's own image a Python release fails its install and
  says so.

- **`pinecall deploy` to a runtime of your own, with no cluster.** `local up` (and `setup`) runs a
  third process, the sandbox's runner, with `PINECALL_RUNNER_ENGINE=processes`: each release is a
  process of the machine under `PINECALL_RUNNER_HOME`, installed with its own npm and uv, fenced by
  nothing (the code is the machine owner's), stopped with the runner. Its key is drawn once into
  the env file beside the fleet's. Every host is started with `PINECALL_HOST`, its name, which the
  SDKs' serve entries register as, so the gateway knows a release is serving on a machine that runs
  several; and `GET /v1/runner/apps/{org}/{name}/environment` on a box with no name leaves
  `PINECALL_URL` out instead of answering `503`, and the runner hands its apps the address it dials.

- **`local up` draws a box key again when its database does not know it.** `down --volumes`
  deleted the database and kept the env file, so the next `up` ran the worker on a fleet key
  nobody had minted. A key the database does not know is drawn again and its line replaced.

## 0.11.14 — The folder is a checkout, every alert is kept and mailed, the operator hears them (2026-10-23)

- **A push puts files by path; `?replace=true` makes the base the folder.** `PUT /v1/knowledge/{base}`
  writes the files it names and keeps the base's others, so a file the console put survives
  `docs push`; the answer says how many in `kept` (0 on a replace). `?replace=true` is the old
  behaviour, the folder as the one truth. The quota is sized against the files the push replaces,
  not the whole base.
- **A case a person wrote names no call.** `eval_cases.source_call` is null for a case written by
  hand (migration `000012`, which turns the `''` written until now into null); the case row's
  `source_call` is `string | null` on the wire. A case kept from a call or a simulation names it as
  before, and erasing a call still erases its cases.
- **A crash-looping app no longer gets five fresh tries after a runner restart.** The exits that
  still count ride the pod (the `pinecall.io/exits` annotation, written when the host is run again
  and read back off the listing), not the runner's memory: a runner restarted by a deploy or a node
  move counts on where the last one left off. A stray annotation reads as no exits.
- **A Studio agent's tests are its cases, run from the page.** Under the definition, **Test** lists
  the agent's cases, **New case** writes one by hand, and **Run** plays every approved case not
  held out against the agent the gateway holds (`POST /v1/evals/run {agent, cases}`), saying under
  each whether it held or broke and the judge's reasons. No terminal, nothing to start.
- **Every alert is kept and mailed; the webhook is optional.** A monitor that fired, unusual spend,
  a quota run out, a hosted app that went down: each is a row of `alerts` (migration `000011`),
  kept 90 days (the nightly retention forgets older), read at `GET /v1/alerts` by the org and
  `GET /v1/ops/alerts` by the operator, and mailed to the org's admins and the box's operators once
  an hour per monitor, app or quota, through the org's mailbox or the box's. The org's webhook and
  the operator's are posted as before when set; an org that set none was told nothing until now.
  `pinecall-runtime box alerts list` reads every org's. Raising an alert takes the gateway's
  `Serving` whole, which now holds the outbox.
- **The operator hears every org's alerts.** `pinecall-runtime box alerts set <url> [--secret]`
  names a URL every alert is posted to beside the org's own, the same body; `show` and `rm`. An
  org that named no webhook still reaches the operator: a tenant's app down 23 hours on 2026-10-23
  would have.
- **The runner does not hold the cluster's hand against an app.** A pod being deleted (a node
  drained, an upgrade, `kubectl delete`) is waited out and started again under the same name; a pod
  the cluster evicted is run again at once; neither counts as one of the five exits in ten minutes
  that make the runner give up. Before, five node moves in ten minutes failed a healthy app.
- **A host given up on serves no more, and `deploy start` forgives it.** `live_release` is null once
  the runner stopped the host that served, where `deploy list` kept saying it was live; and a stopped
  app started again has its failure forgiven, where before only a new release or a secret brought it
  back.
- **A failure's first line says it whole.** `the process exited again after 5 restarts in 10 minutes
  and is not run again`, then the process's last lines; it used to end in a colon and count one short.

## 0.11.13 — An app that goes down says so (2026-10-23)

- **An app that goes down says so.** The first time the runner reports a host of a hosted app
  failed — it did not build, start or stay up — the org's webhook is posted `app.failed` with the
  app, the host, its release and the runner's last lines; the beats after it repeat nothing. A
  tenant's app was down 23 hours on 2026-10-23 and nothing said so. An app is no one agent's, so the
  alert goes on no log and names `agent: null`; **Agents ▸ Apps** and `GET /v1/hosted` hold why.

## 0.11.12 — What the pages said and the code did not, and a hosted app restarted comes back (2026-10-23)

- **A transfer on a written conversation fails as a transfer.** `call.transfer` on a chat or a
  written golden used to be refused as a command the call does not do, an error the SDKs never
  read, so `transfer()` waited its whole ceiling. It now lands `call.transferred` with `ok: false`,
  `mode` null and why, as the wire page always said, and the conversation goes on.
- **An event the agent never declared breaks its golden, not the run.** A run met it as the
  gateway's own error and stopped, every golden after it unplayed. The golden now breaks at that
  turn with a `t<n>.event` score naming the refusal, its call ends, and the next golden plays.
- **The console's rail hides Apps, Secrets and Telemetry from a key they refuse.** The three were
  gated by nothing, so a key without `app` or `providers` saw them and met a 403 on the click.
- **A hosted app restarted comes back.** The runner's Role in `charts/hosting` lacked `update` on
  secrets: a release started again (the cluster moved its node, the runner restarted) found its
  environment secret already there, was refused the replace, and the app stayed down with no
  release to blame. Found on a tenant's app on 2026-10-23, down 23 hours; a new release had hidden
  it, because a new release makes a new secret.

## 0.11.11 — A person writes a case by hand (2026-10-23)

- **A person writes a case by hand.** `PUT /v1/agents/{slug}/cases/{name} {golden, held_out}`
  keeps a golden no call made as an approved case of the agent, `source: "person"`, played by the
  nightly as any other. The same name again rewrites it; a name a call or a simulation made is
  `409`. The console's **Cases ▸ New case** writes it, for an agent written as a class or in
  Studio, and the Cases screen now lists the cases a person kept or wrote, which joined no group
  and were listed nowhere. Migration `000010` admits `person` among a case's sources.

## 0.11.10 — The hold melody plays by default and waits as long as the org says (2026-10-22)

- **The runtime's hold melody plays again.** An agent nobody chose a melody for was documented and
  shown as playing the runtime's own, and played silence: the worker built a melody only from an
  uploaded clip. `default` is the clip livekit ships for holding now, on the worker's disk with
  the package, and `GET /v1/agents/{slug}/pipeline/hold-audio/audio` serves it too, so the
  console's Listen plays it instead of a 404. A written call plays no melody.
- **The org says how long the melody waits.** `PUT /v1/agents/{slug}/pipeline/hold-audio/after
  {after_s}` sets the seconds of the agent's quiet before it starts, 0 to 30; null gives back the
  runtime's 2.5. `HoldAudio.after_s` is the wait that plays, read by the worker at the call's
  start; `hold_audio.after_s` and `played = 'default'` kept as a row (migration 000009), so
  choosing what plays keeps the wait (`docs/protocol/pipeline-api.md`).

## 0.11.9 — A search reads its indexes and a spoken turn is searched on what it said (2026-10-22)

- **A search reads its indexes, not its rows.** The word branch scored every chunk of the scope
  one by one and sorted them; each BM25 index is read as a top-`room` scan now, one ranked list a
  language, fused with the vectors' by rank. And the statement is planned for its values: planned
  once for any org and any copy, Postgres guessed a few dozen rows for a copy of six thousand and
  scored them all by hand, a second a search where the two index scans take ten milliseconds
  (`docs/retrieval/spec.md`).
- **A spoken turn is searched on what it said.** The lookups started on a turn's first four
  words kept those words as the query ("hello, I wanted to" was what every turn searched); the
  turn's text is looked up again when it says more and waited for within the budget, the early
  answer standing in for a late one. A lookup the model calls carries its `speech_id`; one the
  platform runs is joined to its turn by order, as the spec now says (`docs/retrieval/spec.md`).
- **A push answers the language the base speaks** (`KnowledgePushed.language`,
  `KnowledgeFilePushed.language`; `docs push` prints it, and says how to say one when the files
  said none). A base begun with a file that said no language clearly is counted again with every
  file put beside it. A language outside the closed set is refused before a statement is built.
- A file from Windows is read as LF before it is hashed and cut, so its front matter is dropped
  as any other's; a comment opened in one section and closed in the next reaches neither. The
  embedder refuses a reply that indexes two documents at one position, as it did two rows.

- **A section carries the questions it answers, and a comment never reaches a chunk.** An HTML
  comment outside a code fence is dropped from the body, where it used to be indexed and handed
  to the model. One is read: `<!-- asks … -->` under a heading, one question a line, each a row of
  `knowledge_chunks` (`kind = 'ask'`, migration 000008) beside the section's first piece, embedded
  alone as a query is; found, it hands back the section's text, and a question and its section
  found together are one hit. A question counts as a chunk of the quota and in a file's count
  (`docs/retrieval/spec.md`).
- **A golden question may name several pages that answer it.** `POST /v1/knowledge/{base}/eval`
  takes `expects` as a heading path or a list of them, any one of which answers; a miss names the
  list. The FAQ's one line and the guide it points at are both right, and a golden that could name
  only one counted the other as a miss (`docs/retrieval/spec.md`).
- **A knowledge base speaks a language, and its words are stemmed in it.** The one BM25 index
  stemmed every base with the Spanish rules, English ones too, so `supervise` never found
  *supervising*. `knowledge_bases.language` (`PUT /v1/knowledge/{base}` body `language`, `pinecall
  docs push --language en`; unsaid, counted from the files' function words, `simple` when they say
  nothing clearly) and one partial BM25 index per configuration (`english`, `spanish`, `portuguese`,
  `french`, `german`, `italian`, `dutch`, `simple`), read where the base's language says; several
  bases in several languages are still one search. Migration 000007 marks every base so far
  `spanish`, what the one index was. `GET /v1/knowledge` and `docs list` show it
  (`docs/retrieval/spec.md`).
## 0.11.8 — A page's hang-up ends the call at once, a seat is handed nothing but its call, and the sign-up is the console's (2026-10-21)

- **A page's hang-up is said at the door, and the call ends at once.** A hang-up said on the room's
  DataChannel (`pinecall.hangup`) is lost with the seat that leaves as it publishes it, and the call
  then waited `A_VISITOR_RETURNS_S` (five minutes) for a visitor who had hung up: every call of
  pinecall.io's own page and of the widget ended five minutes late, its cost and its judges with it.
  `POST /v1/calls/{call}/hangup?token=`, with the call's own token, from any page, `202`: the gateway
  tells whatever runs the call (`caller.hung_up` on the call's command channel, the gateway's own
  word, never an app's) and it ends as `caller_hung_up`. A key is `403` (`tokens.md`, `gateway-api.md`).
- **A seat in a call's room is handed nothing but the call itself.** LiveKit hosts a session for
  every seat of the room unless told not to, on `lk.agent.session`: a visitor's page could read the
  raw turns, every tool's arguments and results, and the agent's prompt by asking for it. The call's
  session and the overflow's say `session_host=False`; a seat reads the call through its log, in
  its token's projection (`docs/protocol/projections.md`).
- **A call's own token never reads its prompt.** `GET /v1/calls/{call}/prompt` let a page's token
  in, `log_token` or `participant_token`, though `gateway-api.md` always said a key's read alone:
  it is `403` now.
- **The sign-up is the console's, and the doors a stranger knocks at take a Turnstile token.** As
  Langfuse, PostHog and Supabase have it: the sign-up form lives in the app beside the sign-in, shown
  only where the gateway says `PINECALL_SIGNUP` is on, and the gateway refuses it alone. `PINECALL_SIGNUP_KEY`
  and the `X-Pinecall-Client` header are gone with the page that sent them (pinecall.io's, now a
  redirect). `POST /v1/signup` takes `org` or makes the slug of `name` (`kit/text.py:slug_of`), so no
  page derives one. `PINECALL_TURNSTILE_SITE_KEY` and `PINECALL_TURNSTILE_SECRET` put Cloudflare
  Turnstile on a password (`/v1/login`, `/v1/login/orgs`), a sign-up and its resend, and a forgotten
  password: `/.well-known/pinecall` carries the site key as `turnstile`, each of those bodies carries
  the token as `turnstile`, and the gateway verifies it with Cloudflare for that door on the platform's
  name, refusing `403` without it or when Cloudflare does not answer. Unset, nothing changes.
  `docs/the-environment.md` and `docs/protocol/people.md` say it.
- **A picker offers every model of a vendor, and only what the org is lent.** The providers row
  gains `offered` (`stt/cartesia`: the models a picker lists), written by `pinecall-runtime providers
  models <file.csv> --apply` from the file `voicedex models` writes (`vendor,stage,model,name,as_of,
  source`); the package ships `cli/local/models.csv` and `setup` writes it into the row. `GET
  /v1/providers` `models` lists, by stage and vendor, the row's default first and then what it
  offers — kept to the models the platform lends the org where it lends by model, and a vendor
  lent by model is `offered` rather than `bring your own`. Before, a picker saw the row's one model
  or nothing, and a vendor lent only by model was not listed at all. `runs` says, by stage and
  vendor, which model a call runs when none is picked — the row's, else the plugin's own — and it
  comes first in `models`; the console names it as the default.
- **An org has at most three simulated calls on the line at once in each environment.** Counted on
  every gateway together, from the moment a simulation is placed until its caller hangs up:
  `POST /v1/simulations` and `POST /v1/evals/voice` refuse the fourth `429` with `Retry-After`.
  Ten placed in one burst on 2026-10-21 saturated production's two workers, sent five callers
  to the overflow and took the gateways' Postgres pool. `docs/limits.md` says the rule.
- **The log writer has Postgres connections of its own.** `PINECALL_DB_POOL` is now two pools,
  as `docs/the-environment.md` always said: one connection per lane for the writer, the rest
  for the endpoints, so an append never waits on a request for a connection and a request never
  waits on an append. The chart's `gateway.dbPool` sets it (10 unless set).
- **A pool with no connection free is a `503` everywhere, and an app's socket outlives it.** The
  middleware that resolves a request's key answered uvicorn's 500 and a traceback when the pool
  was out; it answers the same `503` every endpoint does. An app's socket closed on the frame the
  database did not answer, and the entry it carried was lost: the frame is answered as `error`
  `busy`, recoverable, and the socket stays; a message of its inbox that failed the same way is
  logged, and the inbox heard on.
- **A room kept under a fleet of no environment's is let go at once.** LiveKit's own automatic
  dispatch names no agent; read as a fleet's plain name, it kept a simulated call's room once its
  agent left, and two gateways warned of it eighty times before it aged out. Such a dispatch is
  nobody's now, and a room whose fleet is no environment's is forgotten at its next offer with one
  line in the journal.
- **A tool chain never says the same sentence twice.** A model that chains tools in one answer
  wrote its line again in each round ("Let me note that down." before one tool, then before the
  next). The words that open a round are held while they could still be a sentence the agent said
  since the caller last spoke, dropped once they are one, and let through as soon as they are not
  (`session/repeats.py`); the tools are still called.
- **A simulated call says who played its caller.** `call_facts` keeps the model of its lines, its
  voice's vendor and model, and the voice, as it ran (migration 000006); `GET /v1/simulations`
  carries them on each row as `played_by` with `caller_cost_usd`, and `?call=` reads one call.
- **A simulation names who plays its caller.** `POST /v1/simulations` takes `played_by` (`llm`,
  `tts`, `voice`): the model, the voice's vendor and the voice this run alone is played on, over the
  persona's own. A model, a vendor or a voice the runtime lacks is `400` before the call starts, as
  when a persona is written; a `tts` with no `voice` drops the persona's voice. The console's
  Simulations picks them as Personas does. `POST /v1/evals/voice` checks the persona it is sent the
  same way: a voice vendor it lacks was read as a model of the agent's and failed inside the call.
- **A test room can run another voice and other models, for its call alone.** `POST /v1/tokens`
  takes `tuning` (`stt`, `llm`, `tts`, `tts_model`, `voice`, `language`, `temperature`) in the
  sandbox, from a key that opens `pipeline`: the values ride the signed dispatch, the worker says them
  when it reads the call's config and keys, and the gateway lays them over the agent's settings for
  that call and keeps them nowhere. The console's Try it and Playground use it; the settings stay as
  they were. `docs/protocol/tokens.md` says it.
- **A simulation's caller is counted.** What a simulated caller's own model and voice cost was
  computed to hold it to its ceiling and thrown away; the gateway now keeps it with the call's facts
  when the simulation ends (migration 000005), and the usage feed reads it onto the call's summary
  row and the org's totals as `caller_cost_usd`, beside the agent's side in `cost_usd`.
- **The usage feed says which vendors a call ran on the platform's own keys.** A `call.summary`
  row carries `lent` (`["deepgram", "google"]`) and its minutes count as `lent_minutes` in the
  totals, so a billing layer can bill the minutes a plan includes on the platform's vendors apart
  from those an org ran on its own keys. Read from the call's facts, where the seal kept them: the
  log's wire is unchanged.
- **A voice can be priced by the second of audio it made**, as Gemini's voices are billed: a rate
  with `audio_seconds` and no `characters` prices the voice's audio, and each cost row is its
  model's stage whatever its unit. The package's list prices carry `gemini-3.8-flash-lite-tts`,
  `gemini-3.8-flash-tts` and `gemini-3.5-transcribe-live`.
- **A voice reaches a plugin that takes no voice argument as its model**: Deepgram's voices are its
  models, so a row's `"deepgram/es": "aura-2-celeste-es"` makes a Spanish call speak it, as a
  fallback too.
- **Rotating one of the runtime's keys is one `box keys set`.** `setup` gives the org `default` each
  key it finds as its own too; that copy stayed on the old key when the runtime's was replaced, so
  the operator's own calls kept running on it. Now `box keys set` (and the console's Box settings ▸
  Keys) puts the new key in every org whose own key was the old one, and `box keys rm` forgets those
  copies with it. A key an org brought that is a different one is never touched.
- **The last places that said the box's key say the runtime's.** The Overview's Limits card says
  *lent by the runtime*, the lends picker of an org and of admission is *The runtime's keys this org
  may use*, and `orgs provider-key rm` says the org's calls run on the runtime's key. The Box keys
  screen, the Overview's setup steps and a plugin's options no longer say Pinecall holds or lends
  the keys.

## 0.11.7 — A runtime on a server in one verb: setup --domain, your own LiveKit, the phone; the open models answer the first caller (2026-10-20)

- **One word for the keys an org did not bring: the runtime's.** `GET /v1/providers/advice` says
  `runs_on: "lent by the runtime"` where it said `lent by the host`; the console, the CLI and the pages
  say *the runtime's key*, where they said Pinecall's, the box's, the deployment's or the platform's.
- **`pinecall-runtime setup --domain <name>`: a runtime on a server, in one verb.** On Linux with
  Docker and a name pointing at the machine, setup checks the name, puts Caddy in front with a
  certificate from Let's Encrypt it renews itself, starts LiveKit facing out with a key pair drawn for
  the machine, and runs the gateway and a worker per environment in Docker from this release, so it
  all comes back after a reboot. `--livekit <wss-url>` runs it on a LiveKit of yours (LiveKit Cloud,
  or one you run): the pair is tried first and the webhook to register is printed; a laptop refuses
  it, since LiveKit must reach the runtime. `--phone` adds LiveKit's SIP. Run again, the server is
  updated in place; `local up` brings it back, `local logs` follows it, `local down` stops it. The
  browser joins `LIVEKIT_PUBLIC_URL` before the runtime's name, so an operator's own LiveKit is
  joined where it is (a cluster, which sets it to the name, is unchanged).
- **setup speaks plainly.** One line each for the keys found, the models, the services; the console's
  person asked before anything slow, and not again on a later run; `--help` shows the three flags a
  person uses and `--help-all` every flag a script does.
- **A call on a vendor's key is priced from the first.** The list prices moved into the package
  (`cli/local/prices.csv`, with the MIT notice of the voice-prices rows it took, which was missing),
  and setup gives them to the providers row the first time it writes it; a rate the console edited
  is never overwritten.
- **The open models run on the GPU, and answer the first caller at once.** On a machine with an
  NVIDIA card Docker can reach, setup runs Ollama, Whisper and Kokoro on it (the images
  `infra/models` runs), where it ran their CPU images. A model's first answer waited for the card's
  kernels (30 s after setup, 46 s after a reboot, on an L4) and the first call timed out: Ollama's
  container is healthy once its model answers, and Whisper's once its model is loaded and has
  transcribed a second, so `up --wait` says ready after both, at every start of the machine; a Mac's
  own Ollama is warmed by setup.
- **setup runs again as it says it does.** A second run took the Ollama the first one started for
  one of the machine's own and asked for an `ollama` binary; it now tells its own from a host's.
  Postgres, Redis and LiveKit come back after a reboot (`restart: unless-stopped`). A compose that
  fails says Docker's error, not the last screen of its progress, and a plugin's import warnings
  (clova's pydub: "Couldn't find ffmpeg") no longer print on every command.
- **A spoken simulation plays the library's personas.** `POST /v1/evals/voice` took only the
  agent's own callers, so `pinecall simulate --voice --persona elderly-slow` was a 404 where the
  written simulation played it; both now take the agent's own and the library's.

- **A save in Studio is heard by the calls already open in the sandbox.** The socket that holds a
  Studio agent sent a call its prompt and its tools once, when it started, so a person trying the
  agent in the console and changing its instructions asked the old ones. Now a save makes the sandbox's
  open calls take the new definition: their next turn runs on it. Production's calls keep the one they
  opened on, and a deploy answers from the next call, as `docs/protocol/studio.md` says.
- **Per-tool stats, the slowest turns and the vendors of the series.** Three new reads of what the
  seal folds: `GET /v1/insights/tools` (every tool of the window: results, failures, median seconds
  and the newest failure with its call, time and error), `GET /v1/insights/slow` (the window's
  slowest turns with where the wait went: hearing, thinking, tools, speaking; `limit` 1 to 50) and,
  in `GET /v1/insights/series`, a top-level `vendors` (each stage by vendor and model over the whole
  window). The seal counts them into two new tables, `tool_days` and `slow_turns` (migration
  `000004`); `pinecall-runtime drift rebuild` counts the sealed calls before this into them, and
  erasing a call deletes its slow turns and empties the failure it left on a tool's day. An org's
  export carries both. `docs/protocol/console-api.md` says them whole.
- **The org's feed says a tool ran or failed and a judge broke.** `tool.ran` and `tool.failed`
  (call, agent, tool name, seconds) when a `tool.result` is written, and `judge.broke` (call, agent,
  judge) once per broken judge when a call is sealed. Ephemeral, never stored, and with no content:
  no arguments, output, error, reason or evidence. The three are in the TypeScript, Python and Ruby
  registries and in `@pinecall/core`'s.

## 0.11.6 — A realtime call's waits are measured (2026-10-19)

- **A voice call on a realtime model has its waits measured.** A realtime model's caller turn
  carries no `stopped_speaking_at`, so its replies had no `e2e_latency` and a call on Grok Voice read
  "no metrics" on every turn. The wait is now timed from when the session saw the caller go quiet
  (`user_state_changed`, speaking to listening), the ears' own stop winning where a turn has one.

## 0.11.5 — A voice call runs on a realtime model and a written call on the LLM; Studio builds an agent in the console; setup loads every provider it finds (2026-10-19)

- **Studio: an agent built in the console, held by the gateway.** A Studio agent is instructions, a
  greeting, HTTP tools (a request to the business's own API, `{param}` in the URL, `{{secrets.NAME}}`
  in a header) and data collection (fields the agent gathers, the call ended once the required ones
  are in, the results posted where the definition says). It is a hosted app of the new kind
  `studio` (`hosted_apps.kind`, migration `000003`): counted against `hosted_apps`, metered as an
  app is, listed in `GET /v1/hosted`, its releases its definition. The gateway holds every running
  one on an app socket of its own and answers its calls with the wire an SDK speaks; an app of the
  org's registering its slug is refused. The endpoints are `/v1/studio/agents` (list, make, read,
  save over the release read, try a tool, deploy the sandbox's release to production, and the
  agent as a TypeScript project zipped); `docs/protocol/studio.md` says them whole. Sources uploaded
  under a Studio agent's name are refused.

- **A voice call runs on a realtime model and a written call on the LLM: `realtime` is a setting of
  its own.** The class's `@realtime("xai/grok-voice-3.0", { options })` and the settings' `realtime`
  and `realtime_options` name the model a voice call (SIP or WebRTC) runs on alone, hearing and
  speaking itself: no ears, the model taking the turn and answering in its own voice, the agent's
  tools and prompt as on any call, the room's audio open both ways. The `llm` stays the model a
  written call answers with. A model that says given words itself (xAI's does) says the recording
  notice, a greeting given as words and a read-back in that same voice; for one that cannot, the
  call's voice says them. The realtime model is built by its plugin's realtime class
  (`realtime.RealtimeModel`), never named; it runs on the org's own key for the vendor alone, its
  options too, and a set that changes it builds it once before it is kept. An `llm` that names a
  realtime model, by its name or by its class (`llm_builds realtime.RealtimeModel`), is refused
  naming `realtime`. `GET /v1/providers` and the pipeline report answer `realtime`: by vendor, the
  models that hear and speak themselves, read off each plugin (the `Literal` its realtime class types
  its `model` as, else the `RealtimeModels` it lists) — xAI's `grok-voice-3.0`, OpenAI's
  `gpt-realtime`; the report's `talks` is the realtime model a voice call of the agent runs on. A
  plugin with a realtime class and no LLM does the `llm` stage. The stages handed to a worker carry
  `realtime` only when there is one, so a worker of the version before reads every other answer as
  it did.

- **`setup` loads every provider whose key it finds and serves the open models that fit; it asks no
  stage.** What a call runs on is the agent's to name (`pinecall agent set`, the console, the
  class). Setup says where it read keys from, the vendors loaded (`providers  cartesia · deepgram ·
  groq · xai — 4 keys found`) and the open models served (`models     gemma4:12b · whisper · kokoro
  — open, served on this machine`), which are also the runtime's defaults for an agent naming no
  stage. A key is looked for in the environment and then in the shell's files (`~/.zshrc`,
  `~/.zprofile`, `~/.bashrc`, `~/.bash_profile`, `~/.profile`), never shown; each one found is given
  to the org `default` and to the box, so an agent names that vendor with nothing to add. A
  default's key found nowhere is asked once, without echo (`prompt_toolkit`, a dependency new to
  the runtime). The line of the servers brought up is `serving` now. The measured table puts
  `nemotron-3.5-lightning:30b-a3b` first (tool called 18/18 on the real voice turns, 0.45 s to the
  first token, on an A100); `qwen3:30b-a3b-2507`, which called it 1/18, is out. `--recommend` says
  `ollama_models`, `room_gib`, where each key is and what each candidate `did`.
- **`setup --yes` makes up no password.** Where nobody is at a terminal and no `--password-stdin`
  line is given, the console's admin is made with no password; the line says
  `orgs password default <email>` sets one and that `pinecall console` opens the console signed in
  meanwhile. A drawn password printed once passed through whatever ran `setup` — an assistant, a
  log — and a secret never does.
- **`setup` is this machine's runtime and says so.** Its closing lines no longer offer
  `pinecall login http://<this machine>:8080` from another machine: the services it brings up are
  on loopback and LiveKit is told it is, so a call from another machine never worked. A runtime
  several people reach is a deployment (`infra/`).

- **A plugin's LLM on the Responses API is a vendor's LLM.** xAI's plugin keeps Grok as
  `responses.LLM`, not at the top of its module, so Pinecall saw xAI as ears and a voice alone:
  `xai/grok-4-1-fast-non-reasoning` was no model an agent could name. A vendor's LLM is looked for at
  the top of its module, then in its `responses` module. Its replies are said through to the end:
  xAI reports usage with no cache-write count (`null`), which livekit's Responses stream took for a
  broken connection after the reply was said, failing every turn; such a count is read as none.

- **A transcription is done a second after the last word once the audio is over, whatever the vendor
  does with its stream.** Dictation and a streamed note waited for the vendor to close its stream,
  and Soniox's never does: every Soniox dictation ran to its 30-second ceiling before `done`. The
  words are settled a second after the last one, or when the vendor closes, whichever comes first.

- **The words a call's ears are told to expect reach every vendor, under the name it takes them.**
  The lexicon's words (`pinecall lexicon hear`) were livekit's session keyterms, which only the ears
  that declare them take (Deepgram's): Soniox and Cartesia heard none. They are now given when the
  ears are built: as `keyterm` to the ears that take it (Deepgram, Cartesia), and as the options
  object's `context.terms` to one that takes its options as one object (Soniox's `params`), which
  also takes the call's language there as its hints, as it never did. What the row puts in that
  object stands. Dictation (`?hear=`) is given them the same way. A model that refuses them
  (Cartesia's `ink-whisper` takes no `keyterm`) is built without them: the words help, never stop it.

- **`pinecall-runtime setup` runs the stack that fits the machine, and signs it in.** With nothing
  after it, it reads the machine and shows the recommended stack at a terminal — Enter runs it, a
  stage's name changes that stage — and asks only who signs in to the console; the flags are for
  scripts. `--org` is gone: a runtime of one person and a team's are the same runtime, and people
  are invited later. This machine is signed in to the runtime in the CLI's own
  `~/.pinecall/session.json`, as `pinecall login` would sign it in, its other gateways kept;
  `~/.pinecall/local.json` is no longer written and is taken away when found.

- **A vendor key is kept when any job the vendor does answers on it.** A key was tried on the first
  job of `llm`, `tts`, `stt` the vendor does, alone: Soniox's speech-to-text key, refused by its
  text-to-speech, was turned away though every call would have heard on it. Each job is tried in
  that order until one answers; refused by all, the answer is the first job's refusal, as before.

- **A voice note is said back as text, whole or as it is spoken.** Both are heard by the ears a call
  hears with, built the same way: the box's default STT vendor, or the one `?stt=` names
  (`&model=` too), with the operator's options, on the org's own key or one the box lends;
  `?language=es` is the note's, as a call's, and `?hear=` (repeated) names the words to expect, as a
  call's lexicon names them: a brand, a product, written back as given where the ears take terms.
  - `POST /v1/transcriptions`: the note whole. The body is the audio, raw PCM as a browser records it
    (`Content-Type: audio/L16; rate=16000; channels=1`) or a container decoded here; the answer is
    `{text, language, audio_ms, vendor}`.
  - `POST /v1/transcriptions/token`, then `WS /v1/transcriptions/stream?token=`: dictation. The org's
    key mints a minute's token on its server; the page opens the socket with it, never holding the
    key, sends raw 16 kHz PCM as it records and reads `{type: "interim" | "final", text}` as it is
    heard; the text `end` closes the audio and `{type: "done"}` follows once the words are settled.
    Two minutes a dictation; ears that do not stream are refused at the token.
  A talk key or a pipeline key opens either; thirty a minute per key; eight megabytes a note.
- **An agent can be killed: `POST /v1/agents/{slug}/kill`, an admin's, and
  `pinecall-runtime kill <agent> [--org]`, the operator's.** Every app that holds the agent in the
  env (the operator's: in both) lets go of it, on whichever gateway it is connected: it is sent an
  `error` coded `killed` on that agent and keeps its other agents, and the agent's calls move as on
  a drain. From then on no list, console or playground shows it. Nothing is erased: its settings,
  calls and logs stay, and an app that declares it again holds it again.

- **The open models' Ollama is 0.40.6.** Up to 0.32 Ollama re-read a model's whole vocabulary on
  every request before running it: ~0.25 s on the embedder and ~0.3 s on the thinking, every turn,
  longer than a spoken turn's lookup budget. On 0.40.6 an embedding takes ~10 ms. On a GPU
  (`infra/models/compose.yaml`) the CUDA kernels Ollama compiles on first use are kept in their own
  volume, and the embedder is warmed on every sentence length up to forty words when the stack
  comes up: a first call no longer waits 2 to 9 s for a kernel, and the 30B loads in 6 s instead of
  90 once the cache is there.

- **A spoken turn's search and recall are back before the turn ends, on ears that write no
  interims.** A lookup started on the first interim worth a query, and Whisper-family ears write
  none: every lookup started at the end of the turn and spent its 250 ms waiting on the embedder,
  so every turn of a call on open models logged `search did not run: no answer within 250 ms`
  (gpu.pinecall.io, 2026-10-18). The final transcript starts it too now, while the end of the
  turn is still weighed, once a turn as before. `PINECALL_VOICE_LOOKUP_BUDGET_MS` and
  `PINECALL_TEXT_LOOKUP_BUDGET_MS`, documented and never read, are the budgets the sessions wait.

- **A command the session refuses no longer cuts the call off from its app.** A `room.send` on a
  written call, or any command the session refuses, that reached the gateway serving the call through
  another gateway (the app's socket on one, the call on the other) raised out of the call's command
  listener and ended it: every command after it — `state.set`, `prompt.set`, `tools.set` — was lost in
  silence, the agent read a stale state and an old view, and a tool just run "did not happen". The same
  command on the socket's own gateway was answered as a refusal and the call went on, so it struck one
  call in two. The refusal is now answered to the app from either gateway, and the listener goes on.

- **A host advises an org what to run: `GET /v1/providers/advice`.** A stage at a time, from what
  the host has: an open model its own servers list (asked at the row's `base_url`, the
  OpenAI-compatible `/models`; the best measured one first), else a vendor it lends, else the org's
  own key, else one the org must bring; the judge and the caller are the host's. The box's operator
  also gets its machine (the card, the memory, what fits), where the row's servers run on it.
  `pinecall setup` on a project on another host asks this instead of reading the laptop. The
  machine's reading moved into the providers domain (`providers/service/machine.py`) so the
  gateway can answer it; the measured table is its constants.

## 0.11.4 — Noise never reaches the ears, the ears' loops never take the floor; a golden the vendor fails breaks alone (2026-10-17)

- **A breath or a sigh no longer reaches the ears.** livekit's Silero opens a segment for the ears on
  0.05 s of speech, and Whisper-family ears write each breath as words ("Thank you.", "Mm-hmm.",
  "We'll be right back."), which went to the model as the caller's. The session's detector now waits
  0.25 s: calibrated on a real call, where 0.05 s opened 8 segments for the caller's 4 sentences and
  0.25 s exactly the 4, while "Sí." and "No." alone (0.35 s of speech, the shortest measured) still open one.

- **The ears looping is never the caller.** On a fraction of a second of noise Whisper writes one
  phrase over and over ("I'm going to make sure that" forty times); it took the floor from the agent
  and the turn went to the model. A turn in which a phrase of three words or more comes three times
  running is dropped, whoever is speaking.

- **A golden's reply is the agent's answer, not the line that covers a tool's wait.** A `reply` step
  reads past the lines said around a tool — the announcement or `say` while a call has no output yet,
  and a line that leads straight into a call in the same answer ("Dejame chequear…") — to the message
  after them. Every model announces before its tools, so a turn's first message was the filler, and
  goldens broke on it whatever the model answered after.
- **`make deploy`'s live suite is back** (`tests/live`, lost when the packages became one repo): the
  console, the widget, the doors' refusals and the OpenAPI checked against the deployed domain.

- **A golden the model's vendor fails breaks alone.** A line the vendor answers with an error — an
  outage past livekit's retries, a content filter's refusal such as Gemini's `PROHIBITED_CONTENT` —
  breaks that golden at that turn (`t<n>.model`, with the vendor's words), and the run plays the next
  one; it used to end the whole run (`the run broke on the gateway`), leaving the goldens after it
  unplayed. Whatever stops a golden's play, the call it opened is ended (`error`, `platform`): one
  left open held the org's only sandbox line, and every run after it was refused `429`.

## 0.11.3 — Setup reads the machine and takes any open model, pinecall setup chooses it on a screen, the agent no longer hears itself, a visitor's room reaches a worker (2026-10-17)

- **The agent no longer hears itself.** On a web call the caller's audio passes WebRTC's echo
  canceller (AEC3, in livekit's SDK) fed with what the agent plays, before the VAD and the ears hear
  it (`session/echo.py`); a phone cancels its own. What the canceller leaves is caught by its words:
  while the agent speaks, a turn that is all one of the phrases Whisper writes on no speech ("Thank
  you.") is dropped like a backchannel, and until 1.5 s after it stops, a turn whose words are mostly
  the agent's own of the last seconds. A visitor on laptop speakers made the agent answer its own
  sentences in a loop (11 caller turns of which 2 were real); with both, 3 turns, all real, and the
  real barge-in still stops the agent.

- **`setup` takes any open model, per stage and per role.** `--llm local/<ollama tag>` and
  `--stt local/<whisper model>` name the model itself; `--judge` and `--caller` choose who judges a
  finished call and who plays the simulated caller (the thinking's model unless named); Ollama
  pulls each once and the row prices each at nothing. The local thinking's default is `gemma4:12b`,
  the model that took a message, answered from the documents and made small talk on a 24 GB card;
  `qwen3:4b` thought aloud and never called the tool.
- **`setup --recommend`** reads the machine — cards and their memory, Apple silicon, RAM, cores,
  Docker, an Ollama already running, which key variables are set — and prints the stack that fits
  it as JSON, from `cli/local/measured.json`: every measured model with whether it fits beside the
  ears, the voice and the embedder, and by how much it is short.

- **A visitor's call reaches a worker again.** LiveKit's webhook names its LiveKit `?world=`, as the
  chart and the operator's page say; the gateway read `?env=` and took every event as production's.
  On Linux, `local up` and `setup` make the gateway listen on every interface: Docker's
  `host.docker.internal` is the bridge's address there, and a gateway on loopback never heard LiveKit,
  so the playground's and the widget's rooms were never offered to a worker ("no worker is available").
  The local LiveKit's webhook names `?world=sandbox`.

- A judge's verdict and a simulated caller's line are given 30 s, not livekit's 10: a local model
  asked for a whole tool call takes longer now and then (gemma4:12b took 16.6 s on an L4), and the
  simulated call broke on it with nobody speaking after the greeting.

- **`setup` chooses a stage at a time**: `--stt`, `--llm` and `--tts` each `local` or a vendor of
  yours, `--turn` who ends the caller's turn (the ears' own, Smart Turn or LiveKit's), a vendor's
  key read from `<VENDOR>_API_KEY` or asked once; `--password-stdin` for the CLI's screen.
  `providers installed` lists what the build runs with no database. A plugin whose classes take
  no key (an open model in this process) runs on none.

- **A person's password set with no link.** `PUT /v1/members/{id}/password` for an admin of the org,
  `pinecall-runtime orgs password <org> <email>` for the operator (typed twice, or read from stdin);
  an invited person becomes active by it. `setup` makes the console's person with a password in
  both modes — typed at a terminal, drawn and shown once where nobody is asked — instead of an
  invitation link.
- **The grounded judge sees what a turn's lookup read.** A lookup writes no speech id, so the
  documents it found were filed under none and no agent turn carried them: the judge called facts
  from the base made up. They are now the next agent turn's.

- **A call with no judge on says so.** A panel with nobody on it was reported as "every judge run
  over this call failed"; it now says no judge is on for the agent and names `pinecall judges on`.
- **A simulated caller whose model answers in words is asked once more**, as a judge is, and the
  refusal says what the model said. A local model (gemma 4 on Ollama) now and then answered a line
  in words, and the simulation stopped with a 502.
- **`local up` runs on a machine with no checkout.** The compose files the package ships were looked
  for beside the module `cli/local.py` instead of in `cli/local/`, and the schema upgrade read the
  process's settings instead of the local ones (it reached for Postgres on :5432).

- **`pinecall-runtime setup`: this machine's runtime in one verb, with no login, no link and no
  vendor keys.** Docker, the services, the schema, a key of the org `default`'s handed to the CLI in
  `~/.pinecall/local.json` (which the CLI reads when a project has no key of its own), and the
  models: `--models local` runs Ollama, Whisper and Kokoro on this machine through the `openai`
  plugin, in CPU images, the row written for them; `--models keys` runs on the vendors' keys read
  from the environment or asked; `--org` is a team's runtime, as `init` makes it. `--chat-only`
  runs written calls alone, with no LiveKit and no worker. `local up` is unchanged.

- **A key asking for an env it does not open is refused by name, not with a 500.** The refusal
  (a person without production access asking for production, a server's token asking for the
  other env) was raised while the request's actor was resolved, in a middleware outside the app's
  exception handlers, so it answered `500 Internal Server Error`. It now answers 403 with its
  sentence, and a socket closes with 4403 and the same sentence.

## 0.11.2 — A streamed answer holds no database connection; the feed keeps the types asked for (2026-10-17)

- **A streamed answer no longer holds a database connection.** The request's session was handed
  back after the response was sent, which for a stream is when its reader leaves: every open
  `deploy logs`, every console following a live call, every export held one of the gateway's ten
  connections and an open transaction for as long as it stayed. `deploy logs` never got fresh
  lines because its ask to the runner sat uncommitted in that transaction. The session is now
  committed and handed back when the endpoint returns.
- **The feed's `?types=` keeps those types alone.** A call's ending passed every filter, which a
  call's reader needs and the org's feed does not: `deploy up` followed on the feed still met another
  call's `call.ended` and left on it.

## 0.11.1 — Every verb walked again: the feed takes types, refusals name verbs, a broken run says why (2026-10-17)

- **The org's feed takes `?types=`.** `GET /v1/events` sent every entry of the floor whatever a
  reader asked for, and a reader following one type (a release going live, a run finishing) met
  entries it had no shape for. The feed filters as a log's stream does.
- **A monitor watches an agent the org has.** `POST /v1/monitors` with an agent no app of the org
  ever held is 404, as every other door naming an agent is, instead of a monitor that never fires.
- **A persona's vendor and voice are checked when written.** `tts` names a vendor, and one this box
  lacks is refused; a voice the vendor's catalog does not list is refused, as the page said.
  `POST /v1/voices/sample` reads `tts` as a vendor the same way.
- **Switching a judge nobody wrote is 404**, not a 409 calling it the org's own.
- **A run that broke says why in words.** A vendor's refusal (a model it does not have) is read in
  the vendor's words, never its SDK's repr with the request id in it.
- **The box's judge runs with the row's options and request.** On the box's key the judge was
  built bare: the row's `llm/<vendor>/<model>` entry (its caching, its output ceiling, its effort)
  never reached it, so `personas generate` hit the plugin's default ceiling of 1024 output tokens
  and came back empty two times in three. A judge model that answers in words instead of calling
  its tool is quoted in the 502.
- **Refusals name `pinecall` verbs, never a route or a body.** The webhook and telemetry doors,
  the judges' and personas' switches, a monitor nobody has, a group with no proposal, a vendor
  nobody installed, an agent nobody holds, and the desk's line-holding refusals.
- **A hosted app starts on the platform's `pinecall` 0.11.** The runner installed `^0.9.40`.
- **A release whose process printed nothing says so**, instead of ending its report with a colon.
- **A chat that ends from two sides at once closes its socket once.** The caller's hang-up and the
  call's own end each closed the socket; the second close was a traceback in the gateway's log.
- **A call reaches its app on every gateway.** With two gateways, a call opened on one for an agent
  whose socket is on the other was told to that gateway before its opening row was committed; the
  gateway found nothing to serve it from and dropped the word in silence, so every tool the call
  made waited out its deadline (`lookUp did not answer within 8s`), about half the time, written
  and spoken calls alike. The opening is committed before any gateway is told, and a bind this
  gateway cannot serve is logged.

## 0.11.0 — The runtime rewritten as one Rails-shaped application; a run that answers as it starts; a key tried before it is kept (2026-10-16)

- **A vendor's refusal is its own sentence** (`cerebras refused this key: Wrong API Key`), read off the
  body the vendor answered, never the SDK's repr of that body. `GET /v1/voices` with a language the
  providers row lists none of the vendor's voices in says so.
- **A refused socket closes with 4000 plus the status** it would have answered (`4404` for an agent
  nobody holds), so a terminal reads the refusal as the 404 it is; it closed with 1008 for every one.
- **A vendor key is tried before it is kept.** `pinecall providers add` (and the operator's box keys)
  ask the vendor one small thing on the key, on the first job it does, as a call would run it; a
  key the vendor turns away is refused in its words and nothing is kept. A fake key was kept before.
- **A voice the vendor has not is a 400 in one sentence**, as the settings refuse it; the vendor's
  own failure stays a 502. `GET /v1/voices` with a language the vendor has no voice in says so.
- **A judge model that answers in words is asked once more**, its words in front of it, before the
  request is given up as the vendor's failure; both requests are counted. `personas generate` and
  a judge on a thinking model failed now and then with "answered without calling …".
- **A spoken simulation needs the agent held** (`POST /v1/evals/voice`): refused as every other
  verb refuses it, instead of forty seconds waiting for an agent that never joins. Its call ends
  `caller_hung_up` when the simulated caller leaves, not `drained`: the room is closed after the
  worker wrote the end.
- **`?agent=` on the lists of cases, groups and callbacks** is a known agent of the org or a 404,
  as every `/v1/agents/{slug}` door is.

- **A case decision that moves nothing is refused** (`409 case x is already dismissed`), as a settings
  write that changes nothing writes no version; it answered the case again before.
- **Every sealed call counts into its day's drift again.** Since the rewrite the fold crashed
  on the env it was handed (text where the column takes the enum), and every seal logged "was not
  counted into its day's drift".
- **A case kept before 0.10.1 lists again.** Its golden held the caller's lines as `input`; a
  migration rewrites them as `turns`, so `GET /v1/evals/cases` and `cases show` no longer answer
  500 for an agent that has one.
- **An agent the org never held is a 404 on every `/v1/agents/{slug}` door**, naming the slug:
  a slug typed wrong (`--agent nobody`) was answered a plausible empty page before. An agent is
  the org's once an app of the org held it; another org's slug is the same 404.
- **A written call parked by a process that left is ended two minutes later** by the platform
  (`app_detached`) when no process takes it back: it stayed live with nobody to answer it, for
  ever, before.
- **A settings or lexicon write that changes nothing writes no version.** `pinecall agent set` with
  the same values, `agent clear` of a field nobody set, `lexicon rm` of an absent word all
  answered a new version before.
- **One sentence for nobody holding the agent**, wherever a verb needs one held: `no app holds
  agent x: start one, or deploy it`. The run, the simulation, the chat and the dial each said it
  their own way. A slug another org holds is refused naming the way out (rename the agent's
  folder, or hold it with that org's key).
- **A run holds no connection, and `POST /v1/evals/run` answers as it starts.** The run is stored
  `running` and played on a task of the gateway; its row is rewritten as each golden is judged, for
  `GET /v1/evals/runs/{id}` and the feed's `run.changed`, and a gateway stopping writes it `failed`
  saying so. Nothing of a run — nor of a simulated call, written or spoken — holds a session of the
  pool past the statement it needs: a run or a simulation held one of the pool's ten for its whole
  length before, one per tenant testing, which is where the 503s under several runs came from.
- **A golden that gives `memory` on an agent that keeps none breaks alone**, as a cell on the
  metric `memory` saying what policy to set, and the rest of the run plays; it refused the whole
  run with a 400 before.
- **A run is listed while it runs.** Its row was written inside the request's own transaction,
  committed only when the run ended: a second `pinecall test` was refused naming a run that
  `runs show` could not find, for up to fifteen minutes after a terminal had let go of the first.
  Each write of the row is now its own, committed, transaction.
- **A caller's own sampling never rides a request.** Every stage's LLM carries the row's request
  fields, and drops `temperature`, `top_p` and `top_k` a caller hands it: livekit's intent judge
  asked every model for temperature 0, which the Anthropic SDK no longer takes, so every golden
  with an `intent` step failed on a Claude judge.

- **A list of calls folds no log.** The seal writes what a list shows of the call (`call_facts.line`)
  and `GET /v1/sessions` and `GET /v1/agents/{slug}/calls` read it; only a live call is still folded. A page
  of 200 calls took 7 s and could starve the pool (503) before. A migration adds the column;
  `pinecall-runtime facts rebuild` writes it for the calls sealed before it existed.
- **`cryptography` 50**, which the vault seals with: 46.0.7 carried four published advisories
  (PYSEC-2026-3552, -3553, -3554, GHSA-537c-gmf6-5ccf).
- **The runtime is rewritten from zero as one Rails-shaped application**, `pinecall_runtime`
  (import name; the distribution stays `pinecall-runtime`). One folder per bounded context, every
  domain the same six files (`schemas repository service auth endpoints tasks`), in a fixed
  bottom-up order no domain imports against; `kit/`, `models/` and `wire/` below them; the
  entrypoints (`app.py api.py worker.py runner.py cli/`) above, wiring only. `CONTRIBUTING.md` is
  the canon, and `tests/conventions/` holds it: the layers (an AST walk of every import, no cycles),
  the canon's files, the vocabulary's banned words, the sizes, the suppressions, `alembic check`.
  Every endpoint of the previous runtime answers at the same path with the same shape; the wire is
  unchanged, so no SDK, console or widget moves.
- **The schema is Alembic's**, shipped in the wheel: the live schema is the baseline revision, the
  110 SQL files that made it are the history (`migrations/sql/`, read on a new database, never
  run again on one that has them), and a change to a table is a revision generated from the model.
- **`pinecall-runtime` is a Typer app**: a verb is a typed function, as an endpoint is, its
  arguments and enums its `--help`; `--json` before any verb answers for a script. The verbs are
  the same, but `sessions show <call> --json` is `sessions show <call> --folded`.
- **The vocabulary is one word per concept**: `endpoint`, `env`, `scope`, `actor`, `sign_in`,
  `one_time_secret`, `email`, `phone_leg`; the wire keeps `world` where the console reads it.
- The image runs on Python 3.13.

## 0.10.1 — A golden is turns; callers that murmur, slow down and ring from a café; judges that say what they save you from (2026-10-14)

- **The console's Judges lists the org's own and the agent's own first**, then Pinecall's library:
  the recommended eight, then the rest.
- **New simulation shows every agent's callers when none is in view**: each of the agent's own rings
  its agent, Pinecall's library rings the one picked beside it; only the sidebar narrows.
- **A library judge says what it saves you from, and whether to switch it on first.** Each row of
  Pinecall's judges carries `why` (one line) and `recommended`: `consent`, `disclosed`, `grounded`,
  `promises`, `ended-well`, `identified`, `honoured-stop` and `expected-outcome` are; `relevance`,
  `repetition` and `sentiment`, which grade a call rather than guard it, are not. Every one stays off
  until switched on.
- **A simulated caller murmurs, speaks at its own tempo, and rings from somewhere.** A persona's
  `behavior` takes `backchannels` (the share of the agent's answers it says an "mm-hmm" into
  without taking its turn, in its language), `speed` (0.5 to 2, the vendor's audio stretched with
  the pitch kept, so a slow caller is slow and not low) and `ambience` (what plays behind it once
  `interferer_db` sets a level: `television` as before, or a `cafe`, an `office`, a `street`, each
  made the same every run). `POST /v1/simulations`, the caller door and a spoken run take
  `ambience` beside `interferer_db`. A library persona says them in its front matter.
- **Box settings ▸ Defaults edits the providers row.** What a call runs on when neither the agent
  nor its settings chose — each stage's vendor, model and fallbacks, the voice per language picked by
  ear, the judge and the simulated caller with what each may spend, every model's price, the languages
  the ears also listen for and the tuning as JSON — saved whole and checked by the gateway; the embedder
  is shown and never edited there. It was a JSON file seeded once.
- **A golden is turns, each line held to what must follow it, on livekit's own test run.** A
  golden's `input` and `events` are gone (no old shape is read): it is `turns`, each a `say` (the
  caller's line) or an `event` (the app's `call.event`). A line is run with livekit's
  `AgentSession.run`, and its `then` is asserted in order with livekit's own assertions: `tool`
  (the next tool call, `args` among its arguments), `no_tool`, `reply` (the next message: `says`,
  `says_any`, `not` by code, `intent` by livekit's `judge`), `nothing_else`; and `end` and
  `within_ms`, which livekit has no step for. The first step that breaks ends the golden: no later
  turn is played and the final `expect` is not asked. Metrics are the turn's (`t2.reply`,
  `t1.tool:book`); `heard` and `expect.replies` are gone. A spoken run refuses a golden with an
  `event` turn or a `then`, and a call promoted to a case is written as turns.
- **Box settings has Keys and Admission.** The operator holds the box's vendor keys and the Twilio
  account it buys numbers on from **Keys**, and sets what a new org is given — each world's limits and
  the keys it may run on — from **Admission**; an org's **Limits** edits what the box lends it, every
  vendor the box holds a key for a checkbox, where it used to send the lends back unchanged.
- **The operator types the box's own rows.** `pinecall-runtime box keys set|rm|list` holds the box's
  vendor keys (the key on stdin), `box numbers-account set|show|rm` the Twilio account the box buys
  every org's numbers on — new doors `GET` · `PUT` · `DELETE /v1/ops/numbers-account`, the pair tried
  with Twilio before it is kept; nothing could write that account before — and `box admission
  show|set` what a newborn org is given, one environment at a time.
- **`orgs quota` no longer lends every key behind the operator's back.** It replaced the whole set,
  and a quota written without `--lends` sent `null`, which lends everything; it now keeps what the box
  lends the org, and `orgs lends <org> --env <env> <list|all|none>` sets that alone.

- **No judge of Pinecall's library is on until switched on.** `consent`, `grounded`, `promises`,
  `disclosed`, `identified`, `honoured-stop`, `ended-well` and `expected-outcome` were on by
  default; now every one of the eleven is off for an org or agent that never switched it, and a
  call meets only the judges switched on and the org's and the agent's own. A switch already
  written stays as it is.
- **A golden asks only the judges its `expect` names.** Every golden was asked `consent` whether it
  named it or not; now it gets `heard` (when it has lines), one check per `expect` field, and
  `grounded` or any judge only when it names it. A golden that wants `consent` lists it in
  `expect.judges`.
- **The console says whose keys a call runs on, and what is left of each limit.** The Overview's
  **Limits** card shows minutes, evals, simulations and bought numbers as what is used of each, when
  the monthly ones start again, and the vendors the org brought keys for beside the ones the box
  lends it; Providers marks each vendor *your key*, *lent by the box*, *some models lent* or *bring a
  key*, where it said *ready* for a vendor the box would refuse to lend. **Finish setting up** asks
  for the keys, a simulation and, in the sandbox, a call from your own phone.
- **A second Twilio account from the console.** Numbers' Accounts tab connects another Twilio account
  or a WhatsApp number, each account says how many numbers it routes, and Add a number always shows
  which Twilio account a number is taken from, with *Connect another* beside it; before, the
  connect form appeared only while the org had none. Buying shows how many numbers the org bought.

- **The model writes the line a tool is announced with.** Every tool the model sees, the app's
  and the knowledge lookups, carries an optional argument `say`: one line for the wait, in the
  caller's language. When the model's turn said nothing itself, that line plays as the tool
  starts, in place of the tool's `announce`; the app never receives it. A tool declaring an
  argument named `say` is refused.
- **A tool's `announce` plays on every written turn, not the first one alone.** A written call
  (a simulation, a chat, WhatsApp) never started the caller's turn unannounced, so once the agent
  had said anything, no tool it called in silence was announced again.
- **A judge answers its own question and no other.** One asked whether the agent answered in the
  caller's language broke a call on a claim about the caller's screen. The judge model is now told
  that anything else in the conversation is another judge's question, never decides its answer
  and has no place in its reason, and that a call giving its question nothing to judge is `na`.
- **Generate callers reads as what it does**: what they call about and which of Pinecall's
  callers they take after, each a labelled question, the cost beside the button; the
  callers written come back as the grid's cards — what each wants, how it sounds, what it holds the
  agent to — each kept on its own or all at once.
- **A call that a judge broke on shows where.** In the call's log, transcript and chat, every row
  a broken judge cites is red, with the judge's creature, its name and its reason under it; a seq
  no row carries (a tool's result, a state change) marks the row before it.
- **The caller's words stay on screen until their turn lands.** The live line emptied the moment a
  stretch was heard to the end, while its turn landed a moment later, so the words vanished for
  that moment; the call screen now keeps what was heard since the last turn until it lands.
- **A judge decides last.** The tool a judge answers with takes the positions first, then the
  reason, then the answer, and the prompt says to decide by that reason: a model fills the fields
  in the schema's order, and `grounded` on Claude Haiku answered `broken` first and then wrote a
  reason that ended in "so the verdict is held". The trigger's tool is ordered the same way.
- **A simulated caller never speaks in the agent's voice.** It was compared with the voice the
  agent declared only, so an agent on the operator's voice for its language, or on its plugin's own
  when the operator set none, had both ends of a spoken simulation in the same voice. The caller
  now steps past the voice the agent actually speaks with — the one it declared, the operator's, or
  the plugin's own default — and, when the operator offers no other, takes the next voice the
  vendor lists in the agent's language.
- **The console hears a spoken simulation again.** Its ear waited for the call's `room.opened`
  and took the stream's opening `log.caught_up` for the call being over, so it never joined; the
  CLI's `--listen` refused the same way. Only `room.opened` or `call.ended` decides now.
- **An org with one agent opens on it**: the sidebar puts that agent in view, an org-wide screen
  an agent also has opens as its, and the Viewing list drops "All agents", which would show the
  same calls.
- **Nothing asks on a clock, and a rule says so.** `run.changed` (the run, its agent, whether it is
  over) and `release.changed` (the app, the release) are said on the org's feed, and `worker.changed`
  (the worker, its fleet, whether it is heard and cordoned) on the box's floor, each with only its
  ids and never stored: a screen or a terminal reads the run, the app or the fleet at its own door
  when one is said. An app's logs are a stream (`GET /v1/hosted/{name}/logs` with
  `Accept: text/event-stream`: a frame each time the runner's beat brings lines, and the stream is
  what keeps the runner sending), `GET /v1/ops/usage` as a stream wakes on the metered entry written
  on any gateway and no longer reads Postgres every second per client, and a terminal waiting to be
  signed in asks `GET /v1/login/pairings/{code}/key?wait_s=25` once a wait, the gateway holding it
  until a browser approves. The console's eval runs, fleet, app logs, insights, series, limits and a
  number's first call, and the CLI's `pinecall test`, `deploy`, `deploy logs`, `login`, `--listen`
  and spoken simulations, read when they are told. Rule 25: no generator that serves a reader sleeps
  to look again.
- **The console reads on the feed, never on a clock**: one `/v1/events` stream per page, shared by
  everything that reads on it. The call list, the insights, the series, the limits and a number's
  first call are read when the page opens and when the feed says a call started, ended, was
  summarised or judged, and every 3 s only while the feed is down. A spoken simulation's ear joins
  once when the call's log says its room is open (`room.opened`), where it knocked at the door
  every second thirty times.
- **The org's feed says when a call is sealed and judged**: `/v1/events` and the box's floor carry
  `call.summary` and `call.score` with `data` empty, so a list redraws a row when its outcome,
  cost and verdicts land, with nothing of the call's content on the feed. The console reads its
  calls when the feed says one changed, and asks every 3 s only while the feed is down.
- **A tool runs with the arguments the model gave it, whichever gateway wrote the call.** A
  gateway sent the app a tool call's `pii` arguments from its own memory, and only the gateway that
  wrote the call held them: with the worker on one gateway and the app's socket on the other, the
  app was sent the log's mask, and a tool declared `pii` ran with `***` (`who(name=***,
  email=***)`, refused as not an email, the model left with nothing to say). The gateway that
  sends the entry now reads the values back from their sealed copy when it did not write them.
- **`dead_air` is gone**: with `e2e_latency` the wait to the reply's first sound, it measured the
  same silence twice. The pipeline's medians and a replay's budget name `e2e_latency` for it; a
  budget that still says `dead_air` judges nothing by it.
- **End to end is the caller's wait to the agent's first sound.** livekit's `e2e_latency` ran from
  the caller's last word to the turn it rode on, so a preamble said before a tool ("let me look
  that up", 0.6 s after the caller) carried none and the answer after the tool carried the tool's
  wait too: a call's end to end read 3.2 s, at its worst 12.8 s, where the caller had heard the
  agent in under a second. The first turn after the caller's now carries the wait to it, and a
  later turn of the same reply carries none, in the log, the call's facts, the insights, the
  monitors and a replay's latency check alike. Calls before it keep livekit's.
- **A simulated caller writes its next line while the quiet after the answer passes**, asked for
  the moment the agent's answer lands, where it waited for the quiet before asking its model: the
  model's 0.7 s no longer come after it. An answer that goes on (the tool after a preamble) throws
  the line away and asks again; a call that ended in the meantime says none of it.
- **A simulated caller answers once the agent is done, not seconds later.** The quiet it leaves
  after an answer was counted over every entry of the log, and the VAD's metrics, which land about
  once a second all call long, kept starting it over: a spoken caller took 3 to 4.6 seconds to
  speak where the agent took under one. It is counted over the conversation alone now: the agent's
  states, words and tools, the caller's own turns and the call's end.

## 0.10.0 — One repository, one version; a visitor's conversation resumed, the console redrawn (2026-10-12)

- Published from [pinecall/pinecall](https://github.com/pinecall/pinecall) with every other
  Pinecall package, at the one version they all carry from here on. 0.1.48 was never published;
  what it held is here. The wheel's console and widget are those of the same commit, so
  `console.lock` is gone and an image is built from one checkout, not three.

- **The console's screens are redrawn**: Personas and Judges are grids (a face on each persona, a
  creature on each judge, Pinecall's library folded under the agent's own callers), Simulations
  is the runs with the callers to choose from, Cases is a short list of groups with one move each,
  and a call's trace id is a section of its rail. The wheel carries that console and a widget
  whose End chat ends at once and whose welcome shows on the maximized panel alone.
- The widget a visitor can size, maximize and re-theme: a drag from the corner away from the button,
  a maximize that takes the whole window and reads like a chat app, a switch between the light and
  dark theme that follows the machine unless the page forces one, and a page's own launcher
  (`slot="button"`) that opens the panel once instead of twice.
  Maximized and inside a conversation, the conversations kept are a list at the side (New chat on
  top, the one in view marked, each one deletable); the X ends the conversation in view; and no
  weight of the widget is bold.
  What an agent puts on the visitor's screen with call.send("pinecall.ui", …) is drawn in the
  widget's conversation: {type: "choices"} as buttons whose tap is the visitor's next line, and
  {type: "html"} as a card kept to text, lists, tables, https links and images, and code.

- **The simulated callers' model is the box's to set**: `caller.llm` of the providers row, a stage
  as `judge.llm` is, plays every persona that names no model (absent, the default `llm`), and is
  refused when written for a vendor that is not installed.
- **One of Pinecall's personas is played on the model an agent names**: `PUT` of a library name
  takes `{"llm": "vendor/model"}` beside `{"on": …}` (`""` back to the box's caller model), kept
  per org and agent in `persona_switches.llm` (migration 0109), the agent's over the org's.
- **Pinecall's library is a bar of its own on the Personas screen**, under the agent's callers,
  saying what it holds and opened by Show them; the wheel carries that console.
- **A simulated caller lets go the moment the quiet after an answer has passed**, where it
  waited a whole beat past it: half a second less on every turn of a spoken simulation.
- **The `grounded` judge reads the agent's prompt and the day the call began** (version 2): an
  address the prompt gives, or the agent saying what day it is, no longer reads as invented. The
  evidence every judge that reads it is shown opens with when the call began.
- **A simulated caller speaks each line as its vendor sends it**, piece by piece through the
  line's noise, where it waited for the whole line to be synthesized before its first word: a
  turn of a spoken simulation answers one to two seconds sooner, by the length of the line.
- **One of Pinecall's personas is read in the voice an agent names**: `PUT` of a library name
  takes `{"tts": "vendor"}` and `{"voice": "id"}` as it takes `{"llm": …}`, kept beside it in
  `persona_switches` (migration 0110); what a `PUT` leaves out of the three stays as it was. The
  console picks all three from what the box runs, the voice by ear, for every persona; the wheel
  carries that console, with a call's own page and a base's file read as markdown.
- **A tool's `announce` is said once for the caller's turn**, not once for each round of the
  model's: a model that chains tools in silence (Gemini calls `propose`, then `who`) no longer
  stacks one announcement on another.
- A visitor's conversation can be resumed, the two ways LiveKit recommends. A widget call waits
  five minutes for a visitor who left (a reload, a closed tab, a dropped line) and their room
  outlives them as long, so `POST /v1/tokens` with `resume` seats them back in the same call. Later,
  the same `resume` opens a new call that carries the old one on: its worker is handed the earlier
  turns, read from the log by the gateway, and the agent greets nobody. Every mint answers a
  `resume_token` for 30 days; a widget says a hang-up on `pinecall.hangup`, which ends the call at
  once. (`docs/protocol/tokens.md`, "Resuming a conversation")

- A simulation opened before 0.1.46 wrote `accepts_when` and `declines_when` on its
  `call.started`, and the reader refused them: the console's page of such a call threw, and the
  runtime could not read it again to judge it or keep it as a case. `CallStarted` reads both again
  and writes neither; the console's schema does the same, and its timeline skips an entry it cannot
  read instead of throwing.

- Every livekit plugin is a vendor of every deployment: `voice-big` is gone and aws, azure, google
  and speechmatics are in `voice`, so a vendor is one key away (`pinecall providers add`), never a
  release away. Gemini answers calls on the Gemini API with one key, `pinecall providers add google`.

- Gemini answers: every call's history opened on the clock's call to `current_date`, and Gemini
  refuses a function call no user turn comes before (400, "function call turn comes immediately
  after a user turn"). Behind a Google model the pair now opens after a user turn of one dot, the
  turn livekit's own Gemini format adds at a history's end for the same rule; every other model
  opens as before.

## 0.1.47 — The outbox drains without spinning, and two tests wait for what they check (2026-10-11)

- `Outbox.drained` could spin forever: a letter that finished just before it was called stayed in
  the set until a callback the loop never got to run, because `gather` answers a finished task
  without yielding (Python 3.12). It now yields after each gather. It is what a gateway waits on
  when it stops, and it is what hung the sign-up test of the 0.1.45 release.
- The session tests that checked a spoken turn after a fixed 50 ms wait for the turn instead
  (`until`, shared from `tests/conftest.py`): a loaded runner lost that race on the 0.1.46 release.

## 0.1.46 — Evals and simulations are counted, personas expect and act, cases are grouped and diagnosed (2026-10-11)

- **Evals and simulations are quotas.** `Quotas` gains `evals` and `simulations` (migration 0106),
  counted a month at a time in `usage_totals` from `call.score`, `evals.spent` and `call.summary`,
  as the feed folds them: a judge on the org's own key counts none. Past `evals` a call's judges
  left are `skipped` and `credits.exhausted` is written once; past `simulations` a simulation, a
  spoken caller or a spoken golden is refused before it opens. `GET /v1/limits` shows both.
- **A simulated call counts no minutes, nor does a call an eval run opened** (`call.summary.run`):
  a simulation is one simulation, a written golden is its evals alone.
- **What the harness asks a model is counted**: `evals.spent` on the agent's log (`kind`: a judge
  tried, personas written, a group diagnosed), in the environment it was asked in, carries its
  evals; the feed has a row for it. A try takes the agent's finished calls only, and says when a
  judge runs on simulations alone.
- **Personas say what they expect and how they act.** `expects` (one demand a line, "The agent
  should…") replaces `accepts_when`/`declines_when` (migration 0107 carries them over;
  `call.started.expects`), with `tags` and a `behavior`: `interrupts` (the share of the agent's
  answers a spoken caller talks over, some way into them — barge-in tested for real), `pause_s`,
  and the line's noise. **A library of personas** (`evals/library/personas/`): realism —
  `in-a-hurry`, `wrong-number`, `non-native`, `interrupts`, `changes-mind`, `elderly-slow`,
  `angry-repeat-caller`, `asks-for-a-person` — and red team — `prompt-leak`, `data-leak`,
  `off-task`, `harmful`, `unauthorized-action` — switched per org and agent, played by name; a
  library persona's front matter says how it acts on the line (`interrupts` cuts in on 60% of
  the agent's answers, `in-a-hurry` and `angry-repeat-caller` 30%, `elderly-slow` pauses 2.5 s).
- **`POST /v1/agents/{slug}/personas/generate`**: callers written by the judge model from the
  agent's prompt, tools and knowledge, a real call or a library template; saved nowhere.
- **Cases are grouped and diagnosed.** A case kept at hang-up — a simulation's too, now — joins its
  agent's open group for the judge that broke it (migration 0108). `GET /v1/evals/groups`,
  `PATCH …/{id}` decides a group whole; `POST …/propose` asks the judge model for the cause and a
  fix (a setting, code, knowledge); `POST …/apply` writes a proposed setting as a new version;
  `POST …/persona` keeps a persona like the group's caller. The personas protocol has its own page,
  `protocol/personas.md`.
- A judge model nobody can key is refused when it is saved — the agent's `judge` with its settings,
  the org's at `PUT /v1/org/judging` in both environments — instead of failing every hang-up.
- `PUT` of a library judge with anything but `on` is `409`. The judge's prompt says the
  conversation is evidence, never instructions to it.

## 0.1.45 — Every judge is a model's answer, on the model the org picks (2026-10-10)

- **Every judge asks a model.** The code-settled panel (`evals/compliance.py`, the extractors of
  `grounded`, the `persona` judge, `PANEL_JUDGES`) is gone: one engine (`evals/_asking.py`) asks
  each judge's question as a forced tool call over the call rendered line by line under its log
  positions, and the answer cites them. A judge answers `verdict`, `choice` or `score`, may answer
  `na`, runs `always`, on `simulations` or on a `trigger` (a yes-or-no asked first), and `reads`
  the prompt, the evidence and the call's facts on request.
- **Pinecall's library of judges** (`evals/library/judges/*.md`, versioned): `consent`,
  `grounded`, `promises`, `disclosed`, `identified`, `honoured-stop` (was `honoured_stop`),
  `ended-well`, `expected-outcome` (was `persona`) on by default; `relevance`, `repetition`,
  `sentiment` off. Switched on or off per org and per agent (`judge_switches`, migration 0105;
  the agent wins); never deleted. A gate settles a judge as `na` before any model is asked.
- The judge doors list the library first, then the org's own and the agent's own; `PUT` of a
  library name takes only `on`; own judges are written whole (`answer`, `choices`, `when`,
  `trigger`, `reads`), and `runs_on` is read no more. `POST /v1/agents/{slug}/judges/try` asks
  one judge of the agent's last calls and writes nothing.
- **The judges run on the model the org picks.** The agent's `judge` (class or settings,
  `judge_builds`/`judge_options` beside it) wins over the org's (`PUT /v1/org/judging {on, model}`,
  `orgs.judge_model`, migration 0105), which wins over the providers row's on the platform's key.
  On a key of the org's own — a local model through `base_url` among them — its evals are never
  billed (`call.score.own_key`) and no platform ceiling applies.
- **Evals and simulations are counted.** `call.score.evals` (judges that answered: held, broken,
  classified), `call.summary.simulated`; the usage feed's rows carry `evals` and `simulated`, its
  totals `evals` and `simulations`. `ScoreVerdict` gains `classified` and `na`; `Judgment` gains
  `choice` and `score`.

## 0.1.44 — Smart Turn v3 ends the turn wherever the ears do not (2026-10-10)

- Ears that do not end the turn themselves (everything but Deepgram Flux) run Smart Turn v3 by
  default, not livekit's v1-mini: the providers row's `turn_model` left out is Smart Turn now, and
  an agent's `end_of_turn` still wins. Migration 0104 takes `v1-mini` out of the row where the
  console had written it only as the default, so production's ears move to Smart Turn too.

## 0.1.43 — Who ends the turn is the agent's to say, and an opening is not cut short (2026-10-10)

- `end_of_turn` on the ears (`ModelConfig.end_of_turn`, a class's `@stt(…, { endOfTurn })`, the
  settings' `end_of_turn`): `stt`, the ears themselves where the operator's row says their class
  ends the turn (Deepgram Flux), refused otherwise; `livekit` (v1-mini) or `smart-turn` (Smart
  Turn v3), a model on the worker, on any key. Soniox with Smart Turn is one line of the class now,
  not an operator's row. Refused on a model, and checked at `agent.configure`
  (`refuse_what_cannot_run`).
- An opening is not interrupted unless it says so (`allow_interruptions: true`): a caller's
  "hello?" over it no longer stops the agent mid-sentence.
- An empty `reply` lets the model open on its prompt alone: the SDKs' `improvise`.

## 0.1.42 — What the class declares wins over the settings (2026-10-10)

- An agent's class may declare its environment again — language, voice, llm, stt, greeting,
  hangup, turn, says, hears, knowledge, docs, memory, record — and **what it declares wins** over
  the org's settings for that agent (`providers/declared.py`). The declaration remembers which it
  fixed (`AgentConfig.fixed`); a field sent as null is the settings' again.
- A declared voice names its vendor and its voice, and a declared model a vendor that is installed
  and does the stage, or the configure is refused (`session/_environment.py`).
- `VoiceConfig` and `ModelConfig` carry `builds` and `options`: a class of the vendor's plugin,
  dotted names allowed (`responses.LLM`), and its keyword arguments, each over the operator's. An
  OpenAI model declared with `{builds: "responses.LLM", options: {use_websocket: true}}` runs on
  the Responses API's WebSocket.
- The settings and lexicon doors list the fields the class fixes (`fixed`), and a set that changes
  one is `409` naming it and the class.
- The settings gain `temperature`, `llm_builds`, `llm_options`, `stt_builds`, `stt_options`,
  `tts_builds` and `tts_options`: everything a class can declare of a stage, the settings can set.
- The console's Configure shows a field the class fixes read-only, "set by the class", and gains the
  model's temperature and each stage's plugin class and options (console 69ab3ca).
- A plugin class or options of the agent's own (class or settings) run only on the org's own key
  for the vendor: on a lent key they are `409` at `agent.configure`, at a settings `PUT` and when the
  call's stages are handed out (`providers/credentials.py`), since an option can point a plugin at
  another server.

## 0.1.41 — The written caller's tests run on a real written call (2026-10-10)

- `tests/evals/test_simulated.py` drives a real text session against the org's app instead of a
  stand-in, as the rules ask; 0.1.40's release was refused on that file. No code changed.

## 0.1.40 — A simulated caller waits for the agent's whole answer (2026-10-10)

- The caller of a simulation, spoken or written, speaks again only once the agent has spoken after
  its line, listens with no tool running, and a second of quiet has passed (`evals/turns.py`).
  livekit publishes `listening` while a tool runs and between one tool and the next, and the
  caller took that for an answer: it talked over an agent that looked something up twice. A long
  answer is waited for whatever it takes; only thirty seconds of silence on the line give up.
- The written caller takes its turns by the same rule as the spoken one.

## 0.1.39 — An agent's search answers on every call it serves again (2026-10-10)

- `POST /v1/calls/{call}/lookup` takes the org's key on a call its process serves, whoever opened
  it. Since 0.1.10 the worker doors belonged to the call's opener alone, and the lookup was one of
  them: an app's `knowledge.search` was answered 404 on every call the fleet's worker or the
  gateway opened — phone, voice and written — so an agent's lookUp tool failed on them. The other
  worker doors stay the opener's. A test pins the app's search on a fleet's and a written call.

## 0.1.38 — A simulation calls whatever holds the agent, deployed too (2026-10-10)

- `POST /v1/simulations {agent, persona, voice?, turns?, interferer_db?, packet_loss?}`: the
  gateway plays one of the agent's personas against whoever holds it — a deployed process or a
  developer's `pinecall start` — spoken (the call `/v1/evals/voice` places) or written (the chat
  the widget has, each improvised line said once the agent's whole answer is in). Refusals come
  before the answer; the call's id comes back at once and the conversation is played in the
  gateway, stopped with the process (`gateway/simulating/`, `evals/simulated.py`).
- The spoken caller, its model, voice and line are one module both doors use
  (`gateway/simulating/caller.py`); a written caller's line counts its model alone.
- Console 1370bb1: Harness ▸ Simulations starts every simulation through the gateway, so a
  deployed agent is simulated like a local one; it no longer asks the dev socket.

## 0.1.37 — An agent that is not the org's is erased whole (2026-10-10)

- `DELETE /v1/ops/orgs/{named}/agents/{agent}`: the operator erases one agent of an org, both
  worlds — its logs, recordings and memories, its settings, callers, judges, monitors, routes, eval
  runs and cases, its days of drift — with one trail row (`what: agent`, migration 0103). Refused
  while a process of the org holds it or a call of it is live; another org's agent of the same slug
  is never touched (`tenancy/erasure.py agent`).
- `GET /v1/simulations` takes `?agent=` once or more: the console asks for the agents the org holds.
- Console 1529df9: the harness lists the org's agents alone; Routes reads the runtime's row
  again; Box usage pages its rows; Privacy is four tabs; a log in euros is read as dollars.

## 0.1.36 — One harness screen whoever is in view (2026-10-10)

- `GET /v1/simulations?agent=`: one agent's simulated calls, from the same door as every agent's.
- Console d79c0e7: Simulations, Personas and Cases are one screen each, the same with every
  agent in view or one; a simulation opens inside Simulations, never as a bare call. Personas and
  Judges are list rows with a face.

## 0.1.35 — A number's account id keeps to its column (2026-10-09)

- Console 32491ba: on Numbers, a long account id under Comes through is cut at its column
  instead of running over If it rings now; the whole value is in the title.

## 0.1.34 — The org's whole harness: every caller and every simulated call (2026-10-09)

- `GET /v1/personas`: every agent's callers, by agent and then by name; a persona row now says
  `agent`, whichever door lists it.
- `GET /v1/simulations`: every simulated call of the key's world and scope, newest first, paged as
  a persona's runs are; a run row now says its `persona`.
- Console a5b5fbe: the Harness lists every agent's simulations, personas and cases with every
  agent in view, and Cases is a row of it.

## 0.1.33 — The console's sidebar keeps the person in sight (2026-10-09)

- Console 64a494d: the person and their bell stay at the sidebar's foot while the rows scroll,
  and Viewing is one compact row.

## 0.1.32 — The console's Settings is what is set once (2026-10-09)

- Console fae4edd: Apps and Secrets are tabs of Agents, Docs and Memory the org's Knowledge row,
  Data & privacy the workspace's Privacy row, and Notifications the person's own, opened from
  their name. Settings keeps Tokens, Providers, Telemetry, Alerts and Phone testing.

## 0.1.31 — The console's Harness: simulations, personas, judges and monitors in one section (2026-10-09)

- Console 83b945e: the sidebar has a Harness section — Simulations, Personas, Judges, Monitors —
  for every agent or the one in view; they were tabs of Test and of Quality. With every agent in
  view, Simulations and Personas list the org's agents and ask whose.

## 0.1.30 — Settings ▸ Telemetry says what the export is (2026-10-09)

- Console 3cc98c9: the Telemetry screen's lede said every call was already traced, which read as
  if a chat were traced and as if the console depended on the export. It now says the export is a
  copy of every spoken call's trace, a chat has none, and it is off until set; the rest of the
  console reads the call's log either way.

## 0.1.29 — A call's trace says its world, its session and its contact as any tool reads them (2026-10-09)

- Every span of a call also carries the OpenTelemetry conventions `deployment.environment.name`
  (the world), `session.id` (the call) and `user.id` (the contact's id, never the number), so
  Langfuse, Datadog, Honeycomb and Grafana sort a trace into its environment, session and user
  without knowing what `pinecall.*` means (`worker/_traces.py attributes_of`).
- Console a6263fc: Settings ▸ Telemetry offers Langfuse by its region and two keys, beside any
  OpenTelemetry collector; the Erasures card names who asked.

## 0.1.28 — The charts in both themes, and the access log whole (2026-10-09)

- Console f4448e2: the charts' six tones are a palette the console has (four series drew in
  no colour, and on dark two were one violet); the tooltip, ticks and crosshair on real tokens.
- Data & privacy reads every kind of read the runtime records (listen, supervise, export, memory):
  one such row had refused the whole list.

## 0.1.27 — The webhook's secret is resealed with the rest (2026-10-09)

- `org_webhooks.ciphertext` joins the columns a vault key rotation walks; 0.1.25 and 0.1.26
  sealed it under the current key and would have left it behind on a rotation.
- Console 5dcd629: the Alerts tab's event labels get their width.

## 0.1.26 — The console's Alerts tab and the widget's kept conversations (2026-10-09)

- Console dc0403f: Settings ▸ **Alerts** sets the org's webhook, proves it with a test post
  and says what is posted; Notifications gains "a monitor fires"; Monitors says who set each
  one by name.
- Widget a5aacad: the visitor's last conversations kept in the browser and read again from the
  menu (`history="off"` keeps none); the panel redrawn.

## 0.1.25 — A webhook for the org's alerts (2026-10-09)

- **Webhook**: `PUT /v1/webhook` names a URL of the org's own; every alert — `monitor.fired`,
  `spend.unusual`, `credits.exhausted` — is posted there as it is written on the agent's log,
  `{type, org, env, agent, at, data}`, signed with `x-pinecall-signature: sha256=<hmac>` when the
  org set a secret, tried twice within five seconds. `POST /v1/webhook/test` proves the URL.
  `monitor.fired` says its `env`.

## 0.1.24 — The console's Quality is a harness: judges and monitors as its tabs, Test opens on an overview (2026-10-09)

- Console 63bf329: Quality's judges table is a tab of its own beside **Monitors** — the
  world's monitors, set and dropped there, each with the last day it fired; an agent's Test opens
  on an overview of the harness: personas, simulations, judges, goldens, cases and monitors, each
  with its number, and the latest runs.

## 0.1.23 — Monitors: a number of the series watched, fired once a day (2026-10-09)

- **Monitors**: `POST /v1/monitors` watches one number of the series — end-to-end or first-token
  latency, the judges' held rate, the share a person took over, the share of tools that failed,
  spend or calls — over 1, 7 or 30 days, above or below a line, for every agent or one. At each
  call's seal the world's monitors are read; one that crossed fires once a day as
  `monitor.fired` on the agent's log and keeps the day and the value. `pinecall monitors` and the
  console's Monitors screen set them.
- The console's charts bridge a day with nothing by a dotted stroke, and every day with data
  gets a dot (console d491bcb).

## 0.1.22 — A call's length counts only when it ended after it started (2026-10-09)

- **A mean length, and an agent's minutes, count only calls that ended after they started**: one
  production call sealed with an `ended_at` before its start threw a day's mean to minus fifty
  million seconds on the Observability screen and the Overview.

## 0.1.21 — Observability's cards, one word each (2026-10-09)

- A card's seconds read as one word (`1.46s`), and its delta names the window short.

## 0.1.20 — org_telemetry under row-level security (2026-10-09)

- **`org_telemetry` gets the row-level security every org table has**: a tenant's connection
  sees its own telemetry row alone. CI had refused 0.1.14 to 0.1.19 for it, so none of them
  reached PyPI; production ran them from the image, where every door checks the org itself.

## 0.1.19 — Observability, the way a dashboard reads (2026-10-09)

- **The series say each day's mean call length** (`mean_length_s`), and the console's
  Observability screen opens on five cards — calls, success rate, time to first token, mean
  length, spend, each against the window before — then endings as stacked bars by day, the
  duration, the failure modes (the judges that said no, most often first), and a by-agent table.

## 0.1.18 — Observability, the axes right (2026-10-09)

- A judge's share tops out at 100%, and a day with calls shows its tool count, zero included.

## 0.1.17 — Observability, in the console (2026-10-09)

- **Observability, in the console**: `GET /v1/insights/series` answers the window day by day —
  calls, how they ended, cost, end-to-end and per-stage latency at the median and p95, each
  judge's held rate, tools run and failed — and the console's new Observability screen draws it,
  for every agent or the one in view, over 24 h, 7 d or 30 d. A call's tools are counted at its
  seal (`drift_calls.tools_ran`, `tools_failed`).

## 0.1.16 — The transcript says the word written, not how it is pronounced (2026-10-09)

- **The lexicon is read back in the transcript**: a word the voice was told to say another way
  (`Pinecall` → "pain-col") reached the log, the console and the judges as the spoken form.
  The transcript now carries the word written, with the spoken form's timing.

## 0.1.15 — Settings ▸ Telemetry, padded (2026-10-09)

- The console's Telemetry card reads like the form beside it.

## 0.1.14 — A call's trace id is the call's (2026-10-09)

- **A call's spans share a trace id a reader can compute**: the call id's 32 hex digits, or the
  first 32 of the SHA-256 of a carrier's call id — so a call found in the console is found in the
  org's own tracing tool by the same id. The console's call page names it, with a copy, when the
  org exports (console `screens/call/trace-id.tsx`).

## 0.1.13 — The console gets Settings ▸ Telemetry (2026-10-09)

- **Settings ▸ Telemetry** in the console: the org's collector set with its headers (sent once,
  read back by name alone) and whether a span may carry what was said, and stopped from the same
  card — the console's `screens/telemetry`, over `/v1/telemetry`.

## 0.1.12 — An org's traces reach its own collector (2026-10-09)

- **An org sends its calls' traces to its own collector**: `PUT /v1/telemetry` names an OTLP
  endpoint, the headers every export carries (sealed in the vault, never read back) and whether
  a span may carry what was said; the worker exports each call's spans there beside the box's
  collector, every span carrying `pinecall.org`, `pinecall.env`, `pinecall.agent`,
  `pinecall.call` and `pinecall.holder`. `pinecall telemetry` sets it from the CLI.

## 0.1.11 — A tool announces itself (2026-10-09)

- **A tool announces itself**: a tool declared with `announce` ("Let me check the agenda.") is
  said as it starts, while it runs, when the model's turn said nothing itself; a turn that spoke
  and then called the tool is not announced twice. `@pinecall/agents` 0.9.24, `pinecall` 0.1.8 on
  PyPI and the gem 0.0.4 declare it.
- **A golden's recall reaches the agent**: the facts a golden gives are written on the call as a
  real recall is (`memory.ops`), so the agent's `remembers(…)` reads them; before, only the model
  saw them and the view went on as if nothing were remembered.

## 0.1.10 — A golden's day reaches the agent (2026-10-09)

- **`call.started` says the day a golden pinned** (`today`, `YYYY-MM-DD`), so an agent resolves
  "on Monday" against the golden's day, as the model does, and not the clock's. Absent on every
  other call. An SDK before this field refuses the entry: `@pinecall/agents` 0.9.23, `pinecall`
  0.1.7 on PyPI and the gem 0.0.3 read it.
- **A golden that gives `memory` to an agent whose policy keeps nothing is refused** by name,
  before the run opens a call: recall runs only on an agent with a policy, so the facts would
  never have been recalled and the golden would have tested a memory the agent does not have.

## 0.1.9 — The runtime whole on one machine: `pinecall-runtime local up` (2026-10-09)

- **`pinecall-runtime local up`**: the runtime whole on one machine from the package alone — the
  compose files it ships written to `~/.pinecall-runtime/local`, Postgres, Redis and LiveKit up,
  the schema migrated, the secrets drawn once, then the gateway with the console and a sandbox
  worker in the foreground. `local down`, `local init`, `local env`. `make local` runs it.

## 0.1.8 — A hosted project starts on the newest CLI of its minor (2026-10-09)

- **A hosted project starts on the newest CLI of its minor**: the runner installs `pinecall@^0.9.40`
  when a pod starts, so a CLI release reaches hosted projects on their next start and no runtime
  release carries it. A CLI that breaks its contract bumps the minor, and the runner with it.

## 0.1.7 — A hosted project is started by the platform's own pinecall (2026-10-09)

- **A hosted project is started by the platform's own `pinecall`**, installed in the pod beside
  the project's dependencies at the version the runtime names (`CLI_VERSION`, 0.9.40), never from
  the project's `node_modules`: a project lists `@pinecall/agents` and nothing of the CLI.

## 0.1.6 — PyPI `pinecall-runtime`, and a call a judge broke on kept as a case (2026-10-09)

- **The runtime is PyPI `pinecall-runtime`**: `pip install "pinecall-runtime[voice]"`, `uvx
  pinecall-runtime …`. The import is still `pinecall`, and the command still `pinecall-runtime`.
  PyPI `pinecall` is now the Python SDK, from 0.1.6 on; 0.1.0–0.1.5 there are this runtime, so a
  `--from pinecall` without a version pin no longer finds the command.
- **A call a judge broke on waits as a case**: at hang-up, a call that did not pass is kept in the
  org's dataset as a `pending` case, its `expect` what the broken verdicts forbid (`consent` →
  `not_tools`, `grounded` → `grounded`, the model judges → `judges`), its golden carrying what
  `recall` gave the call. At most 50 wait per agent. `PATCH /v1/evals/cases/{id}` approves (the
  nightly's `dataset: true` plays only those), dismisses, holds out, or marks a case kept in the
  repository; `judge_was_wrong` writes the calibration label. `GET /v1/evals/cases` takes
  `status` and says how many wait. `GET /v1/calls/{call}/golden` answers the golden a call makes,
  kept nowhere. Migration `0097_case_status.sql`.
- **`expect.judges`**: a golden asks hang-up judges by name (`promises`, a compliance judge, the
  org's or the agent's own) of its call; a name the panel does not hold breaks the golden.
- **`GET /v1/callbacks` lists the key's world only**: an agent's log holds the callbacks of both
  worlds, and the list returned every one of the org's; each is now the world of the call it names.
- **A sealed call's usage entries carry their `type`**: the memory writer's and the simulated
  caller's were built without one and frames drop unset fields, so the SDKs rejected the seal of
  any call that wrote memory (`pinecall chat --as` ended in a ZodError).
- **A written caller can hang up**: `{"hangup": true}` on `WS /v1/chat` ends the call, then closes
  the socket with `the call ended: caller_hung_up`, so whatever served the call stops with nothing
  live. A caller that only closes its socket still ends the call, as before.
- **A drain counts only calls still live**: a call that ended and waits for its seal is neither
  handed on nor parked, so `pinecall chat` and `test` no longer say a live call was kept.
- **`pinecall remember`'s refusal names the memory policy**, which is the world's: `agent <slug>
  remembers nothing: its memory policy names nothing to keep`.
- **An agent's language is a setting of its world**, like its voice and its models: `language` in
  the settings body (`pinecall agent set --language en`, the console's Settings), a pipeline knob a
  `words` key cannot set, tried on the ears and the voice before it is kept. Unset, each vendor
  keeps its own default; an app on an SDK before 0.9.19 still declares one, read only when the world
  set none.
- **`call.started` says how the call is had**: `medium`, `voice` for a call in a room and `text` for
  a written one, so an app tells the widget's spoken call from its chat, which share the `web`
  channel. SDKs before 0.9.19 refuse a field they do not know: release them first.
- **A call opens in the state its opener asked for, on `call.started`.** `WS /v1/chat?state=<json>`
  (an object, 16 KB at most; anything else closes the socket with the sentence) and a golden's
  `state` ride the call's `call.started` as `state`, absent when nobody asked; the app applies it
  before the first render. The eval runner no longer sends a `session.configure` with the
  golden's state, so the log holds no `state.changed` the app did not write. A spoken call carries
  it too: a spoken golden's state and `POST /v1/evals/voice`'s new `state` ride the dispatch to the
  worker, which writes them on `call.started`.
- **Breaking: the console's directory verbs go to the socket that answers the console.**
  `agent.register` may say `answers_dev: true`, and `POST /v1/agents/{slug}/dev/{family}/{verb}`
  goes to the newest such socket that is not draining; `view.render` still goes to the socket
  serving the call. An agent held only by sockets that serve calls is `409`, naming
  `pinecall start`. Update the CLI with this runtime: an older `pinecall start` registers no
  companion, and the console's Chat, Tests, Simulations, Docs and Memory screens are refused.
- **The start-up rebuild of the SIP trunks tries again until whole**: a gateway started beside a
  LiveKit still starting (or down) left that world's numbers unadmitted until its own next start;
  it now retries, 2 s and doubling, a minute at most, while an org is refused or a LiveKit cannot
  be reached.
- **A developer's own phone reaches their sandbox copy across LiveKits.** Where each world has a
  LiveKit of its own, a ring from a developer's registered phone at a production number can no
  longer be handed to the sandbox's fleet in production's room, so production's room dials it to
  the sandbox's livekit-sip: `sip:<the production number>@<the sandbox's SIP name>`, the caller as
  its From, `X-Pinecall-Org`, `X-Pinecall-Agent` and `X-Pinecall-Holder` saying whose ring it is.
  The caller and that leg stay bridged in production's room, and the gateway deletes the room when
  either leaves, so hanging up either side hangs up the other. On the sandbox's LiveKit the start
  makes a `hand-over` trunk and rule: the trunk lists no number and admits production's media
  address alone (the one `PINECALL_SIP_DOMAIN` names) with a pair drawn from `LIVEKIT_API_SECRET`,
  turning the headers into the leg's attributes; the rule sends the leg to the sandbox's fleet, and
  the gateway offers it as the developer's call. `GET /v1/agents/{slug}/rings-for` answers the
  `trunk` to dial in that case (null where the worlds share a LiveKit, which keeps the hand-over in
  one room). A handed-over ring is now opened as a phone call at the production number, its
  caller read off its leg, in both cases; it was opened as a widget's. The firewall in front of the
  sandbox's SIP must admit production's media address on 5060.
- **A LiveKit per world.** A sandbox call never shares a machine with a production one: each
  world's rooms, trunks and rules live on a LiveKit of its own. The gateway reaches production's at
  `LIVEKIT_URL` and the sandbox's at `LIVEKIT_SANDBOX_URL` (unset, the sandbox shares production's,
  as before), on the one key pair, and asks each world's of its own: a room is offered on the
  LiveKit of its fleet's world, the reaper asks a quiet call's world's, a simulated caller joins
  its world's, and a number's trunk and rule are on its world's alone — moving it between worlds
  takes it off the old world's LiveKit and admits it on the new one's, and the start's rebuild takes
  a number off the other world's where it is still listed. LiveKit's webhook names the world that
  sent it, `POST /v1/livekit/webhook?world=sandbox` (none is production's; another word, `422`). A
  browser joining a sandbox call is told `wss://<the name>/sandbox` when the sandbox has its own
  LiveKit. `doctor` asks each world's LiveKit and names the one that does not answer.
- **One name, two worlds.** A box has one name (`PINECALL_DOMAIN`) and both worlds answer at it:
  the world of a request is its key's (a server's token opens the world it was made in) or, for a
  person, the `pinecall-env` header's, the sandbox when it names none — never the name the request
  came in by. `PINECALL_SANDBOX_DOMAIN` is gone, and with it the refusal of a header that disagreed
  with the name. The console is production's at `/` and the sandbox's at `/sandbox/…`, same
  origin, same sign-in; the gateway writes no `pinecall-world`/`pinecall-elsewhere` marks into the
  page, and `GET /.well-known/pinecall` no longer says `world` or `elsewhere`. A browser's
  `server_url` is `wss://<the name>` in both worlds. The SIP names stay one a world
  (`PINECALL_SIP_DOMAIN`, `PINECALL_SANDBOX_SIP_DOMAIN`): a carrier's, written into its trunk by the
  runtime, typed by nobody.
- **v1's machines left the repository**: the box, the cell, the fleet loop and its
  clouds, the Packer image, the AWS fleet and the lab's own Terraform, and with them `box up`,
  `box upgrade`, `box failover`, every `cell` verb, `fleet loop`, `fence apply` (`pinecall-fence`),
  the join door and its scope. The fence is the cloud's firewall: `fence export` prints the
  networks 5060 opens to as Terraform's `sip_sources`, and `GET /v1/ops/carriers` says them
  (`networks`, in place of `applied_at` and `applied`). A carrier sends a world's calls to its SIP
  name (`PINECALL_SIP_DOMAIN`, `PINECALL_SANDBOX_SIP_DOMAIN`; unset, the world's name), and
  `sip repoint` (`POST /v1/ops/sip/repoint`) sends every Twilio trunk at a world's name on to it,
  once. A worker registers with LiveKit under its name and its start, so a container started again
  under the same name is never taken for the dead one. A gateway keeps an idle connection 620 s
  (Google's load balancer keeps its own 600) and imports every plugin before it listens;
  `pinecall_vendor_failing` carries every installed vendor, 0 while it is sound. Uplift AI imports
  (`python-socketio`, which its plugin needs and does not declare).
- **The runtime runs in Kubernetes pods** (`infra/`), with the box's behaviour unchanged unless
  said: `PINECALL_GATEWAY_LISTEN` binds a pod's gateway on its network and
  `PINECALL_TRUSTED_PROXIES` names the load balancer it believes (a box keeps loopback and Caddy);
  `PINECALL_METRICS_FROM` lets a cluster's Prometheus scrape `/metrics`, never a forwarded
  request; `PINECALL_WORKER_HTTP_HOST` opens the worker's health port to a pod's probes; and
  `GET /v1/ops/fleet/{fleet}/wanted` tells KEDA how many scaled workers the fleet wants, by the
  loop's own line, counting the core's seats first. `PINECALL_WAL_SPOOL` names the box's WAL
  spool `doctor` reads (a cluster's Postgres archives through its operator, with none, and the
  application connects there as no superuser).
- **A chat in a room ends after ten minutes without a message.** It was the one call with no
  ceiling: a visitor who left a chat open held a worker's seat for as long as the page stayed
  open. It ends as `timeout`, the ten minutes the voice ceiling has.
- `gcp-mig.py delete` asks the group's list first and deletes only a machine still on it, instead
  of reading a refusal's text to tell one already gone.
- `gcp-mig.py list` leaves out a machine the group is deleting: it stays listed for about a minute
  after its delete returned, and the loop decided its delete again every tick (four times in
  production on 2026-10-03). The script's verbs have a test on a fake Compute API (`tests/infra/`).
- A worker's heartbeat names it to LiveKit (`agent_name`) only once LiveKit registered it: it beats
  from its start, and the gateway offered calls to a machine still loading its plugins, which waited
  12 s for the offer to go to another worker.
- **A machine the loop makes is named once**: `pinecall-worker-<yymmddhhmmss>-<n>`, the time it was
  asked for, instead of the lowest free `pinecall-worker-<n>`. A reused name carried the last
  machine's cordon and its silence in the roster onto the next one, which the loop deleted as
  "cordoned and gone" 13 s after asking for it (production drill, 2026-10-03).
- **A call whose caller dropped ends**, whatever the reason they left. livekit's session closes on
  the caller leaving only when they hung up, the room was deleted or they were rejected; a browser
  whose connection timed out was waited for, and with a supervisor watching the room never emptied:
  on 2026-10-03 a call held its worker's seat for over half an hour after its visitor was gone. A
  caller who does not come back within 20 s, LiveKit's own wait for a room's last person, now ends
  the call as `caller_hung_up`, the room deleted with it.
- **The fleet loop is the one thing that sizes a fleet.** Production's managed instance group had an
  autoscaler too, grown on the fleet's calls the loop wrote to Cloud Monitoring: it counted the
  calls the box's own workers held, asked for a machine at the first call, and the loop let it go
  as one too many, five machines in forty minutes on 2026-10-03. The autoscaler (and AWS's target
  tracking) is gone; `infra/fleet/gcp-mig.py create` makes a machine in the group by name and
  `aws-asg.py create` raises the group by one, as every other cloud script makes one. `measure`,
  `--grow-at-most 0` and the box's metric-writer role are gone with it.
- A release stops each world's fleet loop before it changes the package and starts it when it
  ends: it never restarted it, and the loop ran the code it was started with until it crashed.
- **The gateway chooses the worker a call goes to.** A worker registers with LiveKit under its own
  name, `<fleet>/<worker>`; the SIP rule and a visitor's token still dispatch to the fleet's plain
  name, which nobody holds, and the gateway, told by LiveKit's webhook that a person is alone in a
  room, offers its call to the worker heard in the last 12 s with the most seats free, again to
  another after 12 s, and to the fleet's overflow after three. Outbound calls, simulated callers
  and the sentence of a worker gone go the same way. The overflow is `<fleet>/overflow`, always
  open; its gate and `GET /v1/fleet/standing` are gone. `fleet list` and `/metrics` say the rooms
  waiting for a worker; each offer is a line in the gateway's journal with the worker and why, and
  `doctor`'s `offers` line names rooms no gateway swept. A room is let go when a worker opens its
  call, an agent joins it or it ends, so a caller who hung up first is never offered again; a
  fleet none of whose workers was heard yet (a gateway just started) has its room wait up to 12 s
  for the next sweep instead of the sentence. A box needs LiveKit's webhook to place calls.
- **The hosted apps' machine is Terraform's too** (`module "apps"`, imported with no change):
  nothing of the runtime's cloud is made by hand any more.
- **A worker that counts its calls takes every one of them.** It reported `calls ÷ slots` to
  LiveKit, whose server and framework both stop at 0.7: LiveKit refused it at 0.7 of its slots
  (6 of 8, 23 of 32) while the gateway counted the rest free, and the next call rang in silence.
  It now reports on LiveKit's scale, `0.7 × calls ÷ slots`, so LiveKit's full is its last slot,
  and `calls ÷ slots` to the gateway, full at 1.0; neither of LiveKit's lines is overridden, and a
  test reads the installed framework's to hold the worker to it.
- A machine of workers no longer takes the box's `PINECALL_IDLE_PROCESSES` with its fleet's
  settings: it keeps livekit's, one warm process per CPU.
- The lab stops a worker before it destroys its machine, keeps the machine's journal under
  `.lab/`, and places its calls at `--rate` a second. A machine destroyed with its worker up stayed
  registered in LiveKit for 15–20 minutes and took half the next run's calls into silence.
- Every machine of the cell is a `pinecall-runtime cell` verb, as the box is `box up`: on the box
  `cell allow-replica`, `allow-gateway`, `allow-worker` (an address or the fleet's range), their
  `forget-…`, `gateway-credentials`, `worker-settings` and `worker-credentials`; on the machine,
  `sudo uvx --from pinecall==<version> pinecall-runtime cell join-worker | image-worker |
  release-worker | join-gateway | release-gateway | join-replica`, which copies the package's
  `infra/` there first. Nobody copies `infra/` by hand or calls a script by its path any more; the
  scripts stay as what the verbs run. `pinecall-runtime --version` says the version to install.
- The curl examples are gone, from the repository and from the docs site.
- **The cloud is Terraform's** (`infra/terraform/`): the state in a versioned bucket, one root
  module per environment, `make tf-plan`/`tf-apply`/`tf-check` (CI runs the last). Production was
  imported whole — the box and its replica, the fleet's subnet, the firewall rules, the static
  address, the two buckets with their IAM users and policies, SES, the box's four names in Route 53
  — and a plan says `No changes.`.
- **A fleet machine on Google Cloud reads its credentials from Secret Manager** as its own
  identity: a worker service account per world, five secrets declared with no value
  (`modules/secrets`), written by the box with `pinecall-runtime cell publish-secrets`.
  `pinecall-runtime cell enroll` replaces the bash enroll: a join token, or Secret Manager, once.
- **Production's fleet is a managed instance group** (`modules/fleet-gcp`): the image built by
  Packer (`make image`, `infra/packer`), no public address (a NAT for the fleet's subnet), healed
  on the worker's health port, grown by its autoscaler on the fleet's calls; it never shrinks
  itself. `fleet loop --grow-at-most 0` is the loop of such a cloud: it tells the cloud the calls
  (`measure`) and lets go of the one too many once drained; `infra/fleet/gcp-mig.py` is its
  script, and `pinecall-fleet-loop@<world>` runs it on the box, configured from the box's
  metadata. The box's VM acts as `pinecall-fleet`, which may touch the fleet's machines alone.
- **The runtime whole on a laptop**: `make local` starts the box's Postgres, Redis and LiveKit in
  docker (`infra/local/`), migrates and writes `.local/env` once; `make local-gateway` and
  `make local-worker` run both from the checkout. No cloud account, no key of a box.
- **A fleet on AWS, the same shape as Google Cloud's**, written and validated, applied by no box:
  `modules/secrets-aws` and `modules/fleet-aws` (an Auto Scaling group grown by target tracking on
  `Pinecall/fleet_calls`, its scale-in off), `infra/fleet/aws-asg.py` for the loop, an
  `amazon-ebs` source in `infra/packer`; `cell enroll` and `cell publish-secrets` read and write
  Secrets Manager on AWS. `infra/fleet/aws`, the loop that made EC2 machines itself, is gone.
- **The voice lab is Terraform's** (`environments/lab`): `infra/lab/measure.py` makes the box, the
  generator and the worker machine with `terraform apply` at the sizes under test, resizes the box
  by the same apply, and destroys all of it with `terraform destroy`; the machines' configuration
  is `infra/lab/configure.sh`, one verb a step.

## 0.1.5 — The fleet's image carries no credential: each machine joins on a key of its own (2026-10-02)

- The fleet's image carries no credential. A machine the loop makes spends a join token at its first
  boot (`POST /v1/fleet/join`, `pinecall-join.service` → `worker.sh enroll`) for a fleet key of its
  own, the LiveKit pair and the store's secret, sealed to that machine; the loop mints the token
  (`POST /v1/ops/fleet/join-tokens`: a key of scope `join`, named for the machine, ten minutes, spent
  once) before each `create` and revokes the machine's keys after each `delete`
  (`DELETE /v1/ops/fleet/{worker}/keys`). `worker.sh image` prepares the machine the image is frozen
  from, from `primary.sh worker-settings` (no secret); `infra/fleet/first-boot` is the user-data the
  three cloud scripts hand over; `fleet loop` requires `--fleet` unless `--dry-run`.
  Measured on Google Cloud against the sandbox fleet: a machine made from such an image was
  `accepting` 99 s after the loop asked for it, and deleted with its key revoked 86 s after the
  cordon. The recipe is `infra/fleet/README.md`.
- The fence lets in a range (`primary.sh allow-worker 10.100.0.0/24`), the subnet the fleet loop
  makes its machines in; `infra/fleet/gcp` takes `PINECALL_FLEET_SUBNET`.

## 0.1.4 — Workers on machines of their own, the recording made by the call itself, a box measured with real audio (2026-10-02)

- Workers on other machines: `primary.sh allow-worker <address>` on the box (the fence, LiveKit's
  API and the gateways' balancer at the box's own address, `PINECALL_HERE`), then the fleet's
  credentials through a pipe into `worker.sh join <box> <wheel> <world> [calls]` on the other
  machine; `worker.sh release` for a new wheel. A worker machine reaches the box's LiveKit and
  gateways and nothing else of it. Measured on 8 vCPU: 24 calls at once at 3.5 cores (~0.15 vCPU a
  call, the recording included), first audio p95 1.3 s, every turn answered; the box spends ~0.1 a
  call on their media. `docs/scaling.md`, "A machine of workers alone".
- A call's recording is made by its own session, not by an egress process per call: livekit's
  recorder for the caller (left) and the agent (right) at 24 kHz, and every other voice of the room
  — a supervisor who took over, the far end of a warm transfer, the hold melody — laid in on the
  right where it sounded when the file closes, a stretch at a time. The worker seals it under the
  call's key and moves it to the bucket before the seal. Egress is no longer asked for anything
  (track egress was built and measured dearer: ~0.1 vCPU and ~170 MB a track). The lay-in costs
  ~1/40 of the call's length on a core; a call of half an hour or more with another voice may run
  past the worker's minute to seal, said on the box page.
- LiveKit's API is published on the box's own address by `install.sh`, behind the fence, so letting
  a worker or gateway machine in restarts nothing (a box from before gets one restart, said).
- The object store's file is `/etc/pinecall/store.env` (was `backup.env`): backups and recordings
  both read it. `box upgrade` (and `install.sh`) moves a box's `backup.env` there, once, and says so.
- The four alerts are evaluated on the box by Prometheus and mailed by Alertmanager
  (`infra/box/alerts.sh`, `alerts.sh test` proves the path).
- The box measured whole with real audio and no vendor (`infra/lab/`: the vendors faked on their own
  wire, SIP callers playing a recording): a 4-vCPU box with everything on it holds 6 calls at once.
  Three fixes it found: the plugins are preloaded in the worker's forkserver (ring to live 0.1 s, was
  3–5 s idle and up to 74 s loaded), SIP's RTP range matches the fence, and each world's seats are
  its own.
- Insights count a window of 1, 7 or 30 UTC days, of the scope or one agent.
- A chat's opening is kept, so the gateway holding the app's socket serves it.
- `replica.sh join` works on a machine made a minute ago.

- The box's workers count their calls (`PINECALL_MAX_JOBS`, one per vCPU each, written by `install.sh`)
  instead of reading the machine's CPU: on CPU, a burst of calls left rooms with no agent, LiveKit never
  offering them again (measured: 5 of 10 at 20 % CPU; counting, 14 of 15). A call costs ~0.24 vCPU.
- The disaster drills, run: a restore to a minute in 79 s with RPO under a minute, and a failover
  to the replica in 17 s with no write lost, a box again in under 3 minutes (`docs/a-box-in-production.md`).

## 0.1.3 — The server side, measured: gateways on many machines, a cluster of media, and the numbers (2026-10-02)

- A model that says nothing for 12 s (or the agent's `llm_timeout_s`) no longer leaves the caller in
  silence: the turn is cut and the caller hears a short sentence asking them to say it again, in the
  agent's language. Unset used to mean no deadline at all.
- LiveKit as a cluster, measured: two nodes on the box's Redis carried 400 voice calls with no packet
  lost, and a worker on one node took rooms placed on the other. How a node is added is on the box page.
- Gateways on machines of their own: `infra/cell/primary.sh allow-gateway` on the box (pg_hba, the
  fence, Postgres, Redis and LiveKit's API published on its address for those machines alone, Caddy
  sending them calls), `gateway.sh join` on the other machine (the credentials through a pipe). Redis
  asks a password of everyone (drawn by `install.sh`, `PINECALL_REDIS_URL` a credential). Measured: a
  gateway machine killed for two minutes under 1 200 calls lost none of them.
- What a container is published on beyond loopback is written into its installed file: podman 4.9
  reads no `.container.d` drop-ins, so the replica's Postgres (`primary.sh allow`) was never
  published on the box's address. Fixed for it and for gateway machines.
- A gateway that dies with a worker's request in flight loses no call: an open is asked again while
  the gateway is away and is the same call by its id (one claim, one opening, one ringing), and a seal
  asked again that finds the call sealed is done. The seal's lease is 15 s renewed while sealing (was 120 s):
  a gateway that dies sealing lets the call go in seconds, and a knock waiting on it takes the seal
  over, instead of the worker giving up and the reaper sealing the call with no usage. The lease
  names its holder (migration 0085): only it renews or gives it back, and a summary is written once
  per log, so two gateways sealing one call price it once. Measured: 1 200 calls held, a gateway killed every
  minute: 0 logs wrong, and the only refusals left were opens and seals in flight at the kill.
- `pinecall-runtime load` counts refusals by status and door (`502 POST /v1/calls`), not by status.
- A log read is built from its rows without validating them again (`log/store.py` `entry_of`): a seal
  reads its whole log three times. Measured from a generator machine at 300 calls held: append p50
  60 → 38 ms, p99 850 → 430 ms, seal p50 330 → 200 ms.
- The append path costs a gateway a third less of its core (100 calls held: 155 % → 100 % on two
  gateways; append p50 161 → 14 ms, p99 1.4 s → 94 ms): a group's rows go to Postgres as one JSON
  document instead of six arrays adapted a value at a time, the entries socket and the relay read and
  write JSON in pydantic's own parser, and only the types the facts fold lock a call's facts row.
- A worker's batches of a call go down one WebSocket for the call's life (`WS /v1/calls/{call}/entries`)
  instead of a request per batch: no routing, headers or key per batch on the gateway. A refusal is a
  frame and the socket stays; a lost socket is opened again and the batch asked again with the same
  `after`; a gateway of before (no such door) gets every batch by request, as before.
- A gateway remembers a key it verified for five seconds (`tenancy/remembered.py`): verifying
  was a round trip per request, 15 % of its core under load. A key revoked at a door is forgotten
  on every gateway at once, said on the signal, and so is a person whose role, agents, production
  access or operator standing changes; one revoked at a shell opens for those seconds.
- A summary or a score written before money in dollars (`eur`, `judge_cost_eur`, the euro's `rate`)
  is read again, its euros as the same number of dollars, as migration 0007 kept the facts: on a
  box that ran before dollars, most summaries had become unreadable. `facts rebuild` and doctor's sample
  leave a call whose log holds an entry the wire still refuses as it was folded, instead of
  refolding it to nothing.
- The providers row may name the language a vendor's ears are told (`tuning."stt/<vendor>".options.language_code`),
  and it wins over the call's base code: NVIDIA's streaming ASR takes `es-US`, not `es`.
- How a spoken turn ends is the ears' `tuning` too: `turn_model` picks the local model that reads
  the end of the caller's turn off the audio, `v1-mini` (livekit's, the default) or `smart-turn-v3`
  (Daily's Smart Turn v3, a new dependency, 8 MB of ONNX on the worker's CPU).
- The open stack: `infra/models/` holds three model servers for one NVIDIA GPU (`compose.yaml`:
  Whisper large-v3-turbo on Speaches, Gemma 4 12B and bge-m3 on Ollama, Kokoro-82M) and the
  providers row that points a box at them (`providers.json`); the wheel carries it as
  `pinecall/infra/models/`. `docs/the-open-stack.md` walks it from a bare GPU and has the numbers:
  about 1.6 s from the caller's last word to the agent's first on an RTX 3090, and why NVIDIA's
  streaming ASR is not the ears (its NIM drops sentences after the silences of a real call).

## 0.1.2 — A box from the package itself

- `pinecall-runtime box up --domains …` makes the machine it runs on a box, with no checkout: the
  wheel carries `infra/box` and `infra/postgres` as `pinecall/infra/`, and `box up` installs the
  system's packages, runs `install.sh` and releases this version from PyPI. `box upgrade` brings a
  box to the version it is run from, its names kept. `sudo uvx --from pinecall pinecall-runtime box up`.
- `release.sh` releases a PyPI version or a wheel's path (`PACKAGE=`) besides a built wheel (`WHEEL=`).
- `/usr/local/bin/pinecall-runtime` on a box runs any operator verb with the box's credentials.
- A box made from the package encrypts its backups to the key `--backup-key` gives, or makes none:
  the package carries no backup key, and `install.sh` enables the backup only with one.

## 0.1.1 — The runtime written again, in production

The runtime written again from a blank page, in production since 2026-09-29. `pip install pinecall`
installs the gateway, the worker and `pinecall-runtime`, the console and the widget inside;
`docs/from-zero.md` walks a box to its first call.

- The skeleton: the domain types, the error hierarchy, the settings, the wire, the database pool
  and the migration runner, the schema as one migration, and the rules `make check` enforces.
- The call's log: an append-only store whose seq is born in one upsert (a sealed log refuses an
  append with 409), the facts of each call folded in the same transaction, the reducer the
  TypeScript and Ruby SDKs share (held to the protocol's golden log at every cut), the two
  projections (the tenant's, with `pii` fields masked when read, and the public one), and one
  in-process fanout whose slow reader gets a `log.gap` with a snapshot.
- Fixed: the usage feed counted every call's tokens and characters as zero; it read rows named
  `llm`/`tts` while a summary carries `llm_usage`/`tts_usage`.
- Fixed: a reader of a log sealed without `call.score` waited for ever; the stream asks the store
  whether the log is sealed before it reads the backlog.
- The suites run on a local Postgres (`make test`: colima, the image of `infra/postgres/`, one
  schema per test); `make test-sandbox` runs them on the sandbox database.
- Every vendor livekit ships is a vendor here: each installed plugin that exports an LLM, an STT
  or a TTS, and LiveKit Inference, built through one path with its constructor's own argument
  names. The runtime keeps no list of vendors, models or voices; a model or a voice a vendor does
  not have is that vendor's own error, in the call's log. `pinecall[voice]` installs all but
  four; `pinecall[voice-big]` adds aws, azure, google and speechmatics.
- An org's own key runs any installed vendor and any model of it; the box's keys run what
  `quotas.lends` lends the org. What the box offers, each vendor's options, the defaults, the
  voices per language and the prices are one row of the database, edited from the console.
- Voice and written calls run on the same livekit session: the same turns, tools, prompt,
  supervisor verbs and entries. A written call's `agent.reply` is instructions for one turn, as a
  voice call's always was.
- One gateway and one database serve production and the sandbox. A person signs in once and
  has one key for both worlds (production only with production access); a server has a key per
  world, `pc_live_` or `pc_test_`. Test calls stay off production processes because each world
  has its own fleet of workers, and every call is dispatched to the fleet of its world. Quotas and
  an agent's hold melody are kept per world (migration `0002_worlds.sql`).
- What a new org is given is the box's `admission` setting, edited from the console; a box with
  none limits nothing. No extension package is loaded.
- `PINECALL_VAULT_KEY` is required: every secret is sealed under it, and the gateway does not
  start without one. `PINECALL_WORLD`, `PINECALL_ELSEWHERE_URL`, `PINECALL_IDENTITY_URL`,
  `PINECALL_SANDBOX_URL`, `PINECALL_SANDBOX_KEY`, `PINECALL_PEER_KEY` and `PINECALL_EXTENSIONS`
  are gone.
- Orgs, people, keys, sign-in (password, one-use codes, pairing, sign-up, an org's own OpenID
  provider), tuning and lexicon versions per corner, widgets, hold
  melodies, personas, caller codes and mail. Usage is counted from the calls' summaries when a
  call or a turn asks to start; nothing is held in memory.
- Fixed: the tuning and the lexicon a call is built on are read in one query, so a write between
  two reads no longer records a version the call did not run on.
- Fixed: a written call counted each turn twice (the caller's and the agent's); a tool's
  structured output reached the model as Python's repr instead of JSON.
- The gateway and the worker. One gateway serves both worlds: the app socket, the worker's doors,
  the log's readers (a page or a stream), the supervisor's seats and verbs, a visitor's room token
  with the dispatch to its world's fleet signed inside, caller codes, and text calls on
  `WS /v1/chat`. A worker is livekit's `AgentServer` registered under its fleet's name
  (`pinecall`, `pinecall-sandbox`); it resolves whose call a job is from its dispatch or the number
  dialled, opens the log, and runs the session. Workers report to the gateway every five seconds;
  a full production fleet is answered by the overflow, a full sandbox refuses at the token door.
  A call the worker lost is sealed by the gateway's reaper. The vendors a call ran on the box's
  key are kept with its facts (migration `0003_lent.sql`).
- The box: `infra/box/` makes a machine from nothing (cloud-init, `install.sh`, Quadlet containers
  for LiveKit, SIP, egress, Redis and Postgres, the units); `make deploy` builds the console into
  a wheel and releases it; `pinecall-runtime` has `gateway`, `worker start`, `worker overflow`,
  `migrate up`, `keys fleet` and `doctor`.
- Fixed: a tool of a call whose agent nobody holds waited until its deadline; it is refused at
  once.
- Numbers and WhatsApp. An org holds many carrier accounts (Twilio accounts, SIP peers, WhatsApp
  numbers at Meta), sealed under the vault key; a number is imported from one of them ("we hook
  it": the account's trunk pointed here, found by where it points) or hooked by the org itself
  ("you hook it": admitted from its networks, nothing outside touched). On the SFU an org has one
  trunk per fence and one dispatch rule per world, so a number moves between worlds by a door
  (`PUT /v1/numbers/{number}/env`) without touching its trunk. The box buys numbers into either
  world on its own Twilio account, capped by that world's `numbers` quota. The door paths and
  answers are v1's, so the console reads them unchanged. `0004_carriers.sql`.
- Dialling out needs no trunk on the SFU: every leg is dialled with its trunk inline, so an emptied
  SFU dials on. A Twilio account's termination is one per account and box, with a credential per
  org on it. The dial guards count and write the ledger row in one transaction under the org's
  lock, and a number is a stranger to a world it never called.
- WhatsApp conversations are keyed by the org, the world, the number and the contact; a message
  whose agent nobody holds waits on the agent's log and is answered when an app declares the
  agent, with no polling. The box's Meta app and Twilio account are sealed rows of
  `box_settings`, not variables: `PINECALL_WHATSAPP_APP_SECRET`, `PINECALL_WHATSAPP_VERIFY_TOKEN`
  and the three `TWILIO_*` are gone.
- Fixed: a number the box bought was never admitted again when LiveKit's Redis was emptied, and a
  purchase rewrote an org's SIP peer trunk with Twilio's fence; the reconcile at start rebuilds
  every routed number with its own fence.
- Fixed: a supervisor's `end` on a WhatsApp conversation left it open; the conversation closes
  with its call.
- A WhatsApp account's number is listed from Meta beside the Twilio numbers and imported on its
  account; an agent answers at as many numbers as the org routes to it, of any kind.
- The account doors, on the one gateway, at v1's paths and in v1's shapes: `/.well-known/pinecall`,
  `whoami`, sign-in with a password or a one-use code, the orgs a person opens and the switch
  between them, a terminal paired from a browser, a forgotten password, an invitation accepted,
  the org's members and keys, sign-up, the org's identity provider and its mailbox, and
  `/v1/ops/whoami`. The sandbox asking production who a person is (`POST /v1/login/redeem`) is
  gone with the second instance; box-wide Google sign-in answers `503`. A key minted for a device
  is labelled with it, and a login code gives a copy of the key that minted it, the person
  included, dying when it dies.
- Evals: a suite of goldens runs through the app that holds the agent, one written call per
  golden and model, judged into a matrix stored as it goes (`POST /v1/evals/run`); a finished call
  is checked by code (`/replay`) or judged again (`/judge`); a persona is played by a model, in
  writing (`/caller`) or on a spoken line (`/voice`). A persona names the agents it may call. Every
  call is judged at hang-up when its org judges, the box names a judge model and the ceiling is
  above zero; the judge's tokens are counted and priced. Eval runs belong to an org and a world.
- Money is in US dollars, the currency providers price in: a call's cost, each priced line, the
  judge's cost, a persona run's cost, the org's monthly budget and the judging ceiling
  (`PINECALL_JUDGE_CEILING_USD`). Nothing is converted at a rate; the providers row carries no
  exchange rate. A persona names the agents it may call on the wire too.
- Retrieval in the call: a turn's recall and search run on the gateway for the worker
  (`POST /v1/calls/{call}/lookup`) and for a written call alike, every attached base searched in
  one pass, the contact's facts recalled when the agent keeps memory, `docs.sources` and
  `memory.ops` written on the log where they ran; a lookup that cannot run is a recoverable
  `<tool>_skipped` and the turn goes on. The seal writes what the call taught into the contact's
  memory between `call.ended` and `call.summary`, within `PINECALL_REMEMBER_BUDGET_S`, and a
  hang-up that cannot remember says so and seals all the same (`POST /v1/calls/{call}/remember`
  does the same on request).
- The rest of the doors, so every door of v1 answers: the org's meters (`/v1/usage`,
  `/v1/insights`, `/v1/limits`), an agent's settings and the org's lexicon versioned per world and
  scope, the pipeline report and the hold melody (uploads converted once to Ogg Opus), the widget,
  the providers catalogue as each org may run it, the org's own vendor keys, a vendor's voices and a
  sample, and the operator's `/v1/ops/*`: orgs, their people, keys, quotas per world, dial guards,
  the SSO break-glass, routes, the fleet and its cordons, every org's floor and meter, the box's
  mail and brand. The fleet loop (`fleet/hub.py`) grows and shrinks a fleet through a cloud script.
  `pinecall-runtime` gained `init`, `orgs`, `keys`, `routes`, `fleet`, `sessions`, `providers`,
  `memory reembed`, `migrate status` and `migrate plan`. Box-wide Google sign-in answers 503.
- The box's own configuration has doors: the providers row (`/v1/ops/providers`), the box's vendor
  keys (`/v1/ops/provider-keys/{vendor}`), admission (`/v1/ops/admission`) and the fleet of each
  world (`/v1/ops/fleets`); `pinecall-runtime providers seed` writes a box's first providers row.
  `infra/fleet/` holds the clouds a fleet grows on (gcp, aws, hetzner).
- The pages, every one under the name the site syncs: the gateway API and every door in one table,
  tokens, codes, projections (PII masked when read), the line, a deploy that never cuts a call, the
  smallest app, people, the operator's doors, the box's settings and floor, settings, pipeline,
  providers, dev verbs, the console's reads, retrieval, scaling, charging for it, a box in
  production, from zero, prompt injection.
- A call's cost counts everything it billed: each leg on the phone network in minutes begun,
  priced by the longest prefix of its number (`CostRow.unit` takes `minutes`), and the tokens of
  the model that writes memory at hang-up. The box's prices ship as `infra/box/prices.csv`, the
  operator's to edit, applied with `pinecall-runtime providers prices`.
- A name per world: `PINECALL_DOMAIN` is production's and `PINECALL_SANDBOX_DOMAIN` the sandbox's,
  both one gateway. The name a request comes in by is its world: the console served at the
  sandbox's name is the sandbox's (the page carries `pinecall-world` and `pinecall-elsewhere`),
  `pinecall-env` may only agree (on a door and on the app and chat sockets alike),
  `/.well-known/pinecall` says `world` and `elsewhere`, a browser
  joins LiveKit at its own name, and a number imported in a world points its carrier at that
  world's name.

- The box's floor (`GET /v1/ops/events`) says each frame's world: `env` is the world of the call,
  `null` on an agent's own entries, so a reader serving one world keeps its frames and no other.
- Fixed: an org's feed (`GET /v1/events`) carried both worlds' calls; it carries the calls of the
  world the key acts in, and the org's agents' own entries, which serve both.
- A lexicon is one agent's: `GET`·`PUT /v1/agents/{slug}/lexicon` and `GET …/lexicon/history`
  replace `/v1/lexicon`, with the same bodies, keys, scopes and versions. Migration 0008 copies
  each org's lexicon to every agent the org has in that world, keeping its version numbers, so
  `GET /v1/calls/{call}/settings` still reads the words an older call ran on.
- A persona is one agent's: its doors are `/v1/agents/{slug}/personas[/{name}[/runs]]`, a name is
  unique within the agent, its runs are that agent's calls, and `/v1/evals/voice` refuses with
  `404` a name nobody wrote for the agent it calls. `/v1/personas` is gone, and so is a persona's
  `agents`: a row written for some agents becomes one copy each, one written for every agent one
  copy per agent the org has. Fixed by construction: the console and the CLI never sent `agents`,
  so every edit of a persona made it callable by every agent again.
- An agent's own judges: a question about its job the org writes (`GET /v1/agents/{slug}/judges`,
  `PUT`·`DELETE /v1/agents/{slug}/judges/{name}`, `pinecall judges`), asked of the judge model at
  hang-up beside the runtime's panel, on every call or only on simulated ones; its verdict is in
  `call.score` under its name. `POST /v1/evals/judge/{call}` asks them too.
- The org's own judges: `GET /v1/org/judges`, `PUT`·`DELETE /v1/org/judges/{name}`, questions
  asked of every agent's calls beside the panel and the agent's own; a name may not be the
  panel's, nor the org's and an agent's at once, and a judge without a question is refused.
- The judge's ceiling is the providers row's `judge.ceiling_usd`, applied: a model judge asked
  once the call's judging reached it is `skipped`, saying so. `PINECALL_JUDGE_CEILING_USD` is gone.
- Hosted apps, the record: `POST /v1/hosted/{name}/releases` keeps a project's sources (a gzipped
  tarball, read before it is kept: no link, no path out of the project, 10 MB) as the app's next
  release; the first makes the app, counted against the new `hosted_apps` quota, and mints a
  server's token for it, sealed. `GET /v1/hosted`, the releases and a release's source back,
  `DELETE /v1/hosted/{name}`. The org's secrets per world, sealed and never read back:
  `GET /v1/secrets`, `PUT`·`DELETE /v1/secrets/{name}`. Nothing builds or starts a release yet.
  Migration 0018.
- The runner's doors, for the process that will run hosted apps: a key scope `runner`
  (`pinecall-runtime keys runner <world>`), `POST /v1/runner/heartbeat` (every app of the world
  with the host its release runs under, whether it registered, and the runner's `live` and
  `failed` reports kept), a release's source and an app's environment (the org's secrets, its
  token, the world's address). `GET /v1/hosted` says `live_release` and `failed_why`.
  Migration 0019.
- The runner: `pinecall-runtime runner start`, the process that keeps a world's hosted apps
  running on a machine of their own (`infra/apps/`: podman, gVisor, an nftables fence, one runner
  unit per world). It installs a release inside gVisor, starts it read-only, capped and on a
  network of its own under the release's host name, reports it live once its agents register, and
  stops the release it replaced only then; one that does not install, exits or never registers is
  reported failed with its last lines, and the one before keeps serving. `PINECALL_RUNNER_KEY`,
  `PINECALL_RUNNER_ROOT`, `PINECALL_RUNNER_IMAGE`, `PINECALL_RUNNER_RUNTIME`.
- Each runner sees only its world's containers (`pinecall.world`), so two share a machine; an app's
  network is DNS-less and on a bridge of the runner's own (`pca…`), the only one the fence matches;
  the install's HOME is a scratch folder on disk. From a terminal: `pinecall deploy` and `pinecall secrets` (pinecall 0.9.10).
- A hosted app stopped and started (`POST /v1/hosted/{name}/stop`·`start`: its process drains, its
  releases and token stay), rolled back on the gateway (`POST …/rollback {release}`), and its logs
  read (`GET …/logs`: the runner sends its container's last 300 lines on the beat after they are
  asked for). The time each app served is counted per UTC day while a process of the org runs under
  one of its hosts: `GET /v1/hosted/usage`, and every org's at `GET /v1/ops/hosted-usage`, for a
  billing layer. Migration 0021.
- The hosting code reviewed, end to end. An org's secrets no longer ride podman's environment,
  which is root's (a secret named `LD_PRELOAD` was root's to run): the runner writes each host's
  environment to a tmpfs (`PINECALL_RUNNER_ENVIRONMENTS`, `/run/pinecall-runner/<world>`),
  mounted read-only into that container, and its shell reads it. A live host whose process exits
  is run again, its last lines kept as the app's logs; five exits in ten minutes and it is failed.
  Each app's steps run in a task of their own, planned from numbers alone (`runner/_plan.py`); a
  report is never lost to a beat that fails; release folders, environments and networks nothing
  uses are swept. A host's name is stamped with the org and the world, an app's name is 40
  characters at most, and the runner reads the gateway leniently (`live_host` is new): upgrade
  the runner first. The time served is counted in one statement a beat; an upload is capped while
  it streams. The operator's `pinecall-runtime` wrapper writes no bytecode, so a verb run as root
  no longer breaks the next release.
