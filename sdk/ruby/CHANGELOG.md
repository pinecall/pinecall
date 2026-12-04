# Changelog

Every change a person using this gem would notice. The format is
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); version numbers and tags are the
maintainer's call.

## [0.11.58] — onEnd reads the conversation, and a written conversation closes after five quiet minutes and opens on the agent's state (2026-12-04)
- **`on_end(conversation)` reads the conversation.** `conversation.extract(schema, instructions:, model:)` has a model
  read the whole conversation, the earlier ones it carried on included, into the JSON Schema of an object
  (`POST /v1/calls/{call}/extract`), as a flow's `step.extract` reads words, and raises `Pinecall::ExtractRefused` when
  nothing could read it (`Flow::ExtractRefused` names the same class). The conversation answers everything the call
  did. What `on_end` writes to the state is sent before `call.done`, so it lands on the call's last state; the gateway
  now waits up to 30 s for it.
- **A written call opens where the contact's last conversation with the agent left it.** The bridge asks
  `GET /v1/calls/{call}/carried` as a written call opens and restores that state before `on_call`, which writes over
  it; a state the opener asked for still wins over both. A chat (WhatsApp, SMS, Messenger, Instagram) now closes after
  five quiet minutes, an email after two hours. `Testing::Gateway` takes `call_started(medium:)`, `carries` and
  `reads`. Needs a gateway at this release.

## [0.11.57] — an app's flows run on a cron, a flow writes on WhatsApp inside the 24 hours, and the web chat says what the agent is doing (2026-12-02)
- **`app.cron("*/15 * * * *", flow)`: a flow on a schedule.** Five fields read in the app's `timezone` (UTC without
  one); each run's input is `{ at:, cron: }`. The process declares the app's whole set when its flow loop starts and
  again after an outage (`PUT /v1/apps/{app}/schedules`), so a release that dropped a cron drops it; an expression
  that is not five fields of digits, `*`, `,`, `-` and `/`, or one flow on one cron twice, raises
  `DeclarationRefused`. Needs a gateway at this release.
- **`step.text(to, Agent, words, channel: "whatsapp")` sends the words on WhatsApp**, only within Meta's 24 hours
  since the contact last wrote: past them nothing is sent and the step answers `sent: false`. In the sandbox it is
  answered `simulated: true` (`Texted#simulated`) and nothing leaves.

## [0.11.56] — a note left while a call runs reaches the agent's prompt at once (2026-11-30)
- **A note left while the call runs reaches the prompt at once**, and a view reads the notes as `call[:notes]`.

## [0.11.55] — a flow reads an email: a model reads it with no agent, a key is seen once, and a note waits for the person's next conversation (2026-11-30)
- **`step.note(phone, "aviso", notice, for: "30d")` leaves a note for whoever writes or calls from a number.** Their
  next conversation opens with it as `call.notes[:aviso]`, and one going on now is told it at once (`contact.noted`).
  The same key written again replaces it; 90 days at most. Needs a gateway at this release; a `call.started` that
  carries notes is read by an SDK at this release.
- **`step.seen(key, within: "30d")`: whether another run passed here already**, marked as it is asked of; a mark of
  a run that failed does not count. **What a flow's block comes to is kept on its run** when it is a sentence or a
  few facts. **`step.template(…, tries: [3, "10m"])`** tries again while what refused the send may pass
  (`Templated#transient`).
- **`app.agent(Agent)`: an agent the app holds with no line**, for its flows: one they call, text or send a template
  with.
- **`step.extract(text, schema, instructions:, model:)`: a model reads words into an object, with no agent.** It counts
  as one written turn of the org, listed in its usage under the app; no call is opened; `Flow::ExtractRefused`
  says what refused it.

## [0.11.54] — Messenger and Instagram are channels an agent answers; a WhatsApp template from every surface, its words opening the conversation (2026-11-27)
- **Two channels: `messenger` and `instagram`.** A call's `channel` may be a Facebook Page's Messenger or the Instagram account
  linked to it; both are written (`medium` text), and each has the framework's own rules (`channelRules.messenger`,
  `channelRules.instagram`), which an agent may replace with its own.
- **`step.template` takes `text:` and `metadata:`.** `text:`, what the template says once filled, opens the contact's conversation as its first turn, so their answer reaches the agent with those words before it; `Templated#call` is that conversation.

- **`step.template` sends a WhatsApp template from a flow.** `step.template(visit[:phone], Reminder, "visit_reminder", language: "en_US", variables: ["Ana", "9:30"])` sends the template approved at Meta as the agent and answers a `Templated` (`sent`, `simulated`, `message_id`, `from`, `refused`, `message`). In the sandbox it is answered `simulated` and never sent. Needs a gateway at this release.

## [0.11.53] — a benchmark of your agent from one command: spoken calls placed by a callers service, a report that plays every call, and a gate for CI (2026-11-26)

- **The state a call opens in is the call's: every agent that takes it starts from it.** A golden's, a persona's or `?state=`'s state was set on the instance that answered and no other. A call passed to a teammate now sets it on the instance that takes it too, after its `on_call`, in the fields that class declares; so does a call that comes back to the agent that answered it, which found a new instance with none of it. What an instance changed before it passed the call on is still gone with it: `call.shared` is what outlives a pass.
- **`step.text` writes the first email of a thread** to an address: `step.text("ana@example.org", Reminder, subject: "Your visit", instruction: "Remind Ana of her cleaning.")`, its words given or left to the agent; `metadata:` and `instruction:` are `step.call`'s, for an SMS too. Its signature is in `sig/pinecall.rbs`.

## [0.11.52] — the callers an agent is tested with live in its test folder, beside its goldens; one Calls page lists every conversation (2026-11-19)

- **An agent's test callers are held in `agents/<slug>/test/personas.rb`, beside its goldens, and no longer in the class.**
  Every constant there made by `Pinecall.own_persona` is the agent's own and `ON` names Pinecall's; the file is read in
  a module of its own as the class loads. `personas on:, own:` in the class still works for an agent with no such file,
  and `pinecall start` says once where their place is; a class that names them beside the file is refused.

## [0.11.51] — live is somebody on the line and never a written conversation; Emails is a page of its own, with a mailbox's server and the org's template in an agent's channels (2026-11-19)

- Released with the runtime: nothing of this package changed.

## [0.11.50] — an agent answers email, each thread its own conversation, its replies set in the org's layout (2026-11-19)

- **The channel `email`**: a call's `channel` may say it, it is written (`medium: text`), and the built-in rules tell
  the model to write a whole email in one message; `channelRules` (`channel_rules`) takes `email` for the agent's own.

## [0.11.49] — a flow writes to somebody by SMS, and an open written conversation reads as open (2026-11-18)

- **`step.text(to, Agent, words)`**: a flow has an agent send a contact one SMS first, from a number it answers SMS
  at (`from:`), and reads what it came to as a `Texted`: `sent`, the `call` it was said on, or what `refused` it.

## [0.11.48] — an agent writes first by SMS, and a person's message on a thread reaches the contact (2026-11-18)

- Released with the runtime: nothing of this package changed.

## [0.11.47] — an agent says the languages its callers speak, a channel takes the agent's own words, and a stop word ends the conversation on any gateway (2026-11-18)

- **`channel_rules` takes the agent's own words for a channel.** `channel_rules whatsapp: "…"` says how the
  agent writes there in place of the framework's own way, and every channel it leaves out keeps the
  framework's (`voice`, `chat`, `whatsapp`, `sms`); `channel_rules false` still leaves the block out on every
  channel. `Pinecall::Rules::CHANNEL_RULES` is the framework's own text by those names.

## [0.11.46] — a contact who texts STOP is written to no more, a written conversation opens on the one before, and the audio of an MMS is heard (2026-11-18)

- **`optOut` on a WhatsApp or SMS conversation**, and `call.summary` says an SMS conversation's `sms_segments`.

## [0.11.45] — a number answers the phone, WhatsApp and SMS at once, and SMS comes through Twilio (2026-11-18)

- **`sms` is a channel.** A call by SMS is written (`medium: text`), and the built-in rule tells the model to write plain, short text.

## [0.11.44] — a WhatsApp number of your own Meta app is heard and says where each reply stands, a simulated caller rings by phone, and a restarted process keeps its line (2026-11-18)

- **`message.status` says where a WhatsApp reply stands.** A reply the agent wrote is sent, then delivered to
  the contact's phone, then read, or it failed with Meta's reason: each is an event on the conversation's call,
  `{message_id, status, to, error}`, for ``on "message.status"``. An older package reports the event as one it
  does not know and goes on.

## [0.11.43] — a Mac's own Ollama keeps its models, a Studio agent with no tool answers, and a failed release is said first (2026-11-17)

- Released with the runtime: nothing of this package changed.

## [0.11.42] — a machine of your own sets up from nothing, a refused call says why, and the night's retention runs again (2026-11-17)

- **A rule's judge reads what the call carried.** `app.rule "…"` adds a judge to every agent of the app; it read the
  call's words alone, so an amount the agent read out of a document broke a rule about where amounts come from. The
  judge now reads the call's evidence too (`reads: ["evidence"]`: the documents searched, the tools' answers, the state).

## [0.11.41] — the CLI answers in colour, an assistant connects by an address, and a dead worker's call goes on (2026-11-16)

- Released with the runtime: nothing of this package changed.

## [0.11.40] — a call hears the nearest voice, a simulated television is a real one, and a caller stops the agent by a model's word (2026-11-15)

- A class may declare `voice_isolation` (on unless `false`): whether a spoken call goes through the runtime's model that takes down the voices far from the caller.
- A class may declare `smart_interruptions` (on unless `false`): whether a caller speaking over the agent stops it by the runtime's model or by two words of the transcript.

## [0.11.39] — a terminal signs in again, a phone put down ends its call, and the console's call list is one row per call (2026-11-13)

- Released with the runtime: nothing of this package changed.

## [0.11.38] — a page's chat is written, a visitor keeps the conversation from page to page, and an app of one agent is one row (2026-11-13)

- **A page may be one environment's alone.** `APP.page("site", only: "sandbox")` keeps a guide or a
  demo to the sandbox: a deploy to production sends the app alone. `pinecall start` follows the same
  rule, and anything but `sandbox` or `production` is refused as the app is declared.

## [0.11.37] — an app's own page dictates, the widget's header is a menu, and a page going away ends its call (2026-11-13)

- **An app's page dictates on this machine too.** `pinecall start` answers `POST /pinecall/dictation` beside the
  page's ticket and its code, with your key and no captcha: the gateway's socket whole, as the deployed
  page's door answers it.

## [0.11.36] — a Python app names its agents by slug, and Brightside Dental is an example in every language (2026-11-13)

- **A class is served as its folder's slug, whatever it is called.** `pinecall start` served a class
  under its folder's name while the class went on naming itself by its own: `class FrontDesk` in
  `agents/clinic-front-desk/` looked for `views/front-desk.erb`, found none, and answered every call
  with no view and no word of it. The loader gives the class its folder's slug, as the Python one
  does, so its view is `views/<slug>.erb` beside it.
- **Brightside Dental, the voice app on pinecall.io's editor, is an example**
  (`examples/ruby/brightside_dental`): two agents, a team, a rule, a flow, and the clinic they
  share, the same app as the TypeScript and Python ones.

## [0.11.35] — a judge reads what the platform said as the platform's (2026-11-13)

- Released with the runtime: nothing of this package changed.

## [0.11.34] — the overflow promises a call back only where one is asked (2026-11-13)

- Released with the runtime: nothing of this package changed.

## [0.11.33] — a tool's answer follows what its app said, and the overflow speaks the agent's language (2026-11-13)

- **A file at the project's root that is no voice app says the way out.** `app.rb` there is read as the
  project's voice app; one that is something else (a Sinatra app) is refused by a sentence that says so, and
  that another name frees it.

## [0.11.32] — a passed call is answered at once, and the doctor reads a cluster (2026-11-12)

- **A call passed to a teammate is answered by the teammate, at once**, as in TypeScript: what the transfer
  tool answers says the call is the teammate's, that nobody is left to connect the caller to, and to reply to
  what they last said. Under the words before, a small model said "one moment while I connect you" and waited.

## [0.11.31] — a voice app, and @agent says what an agent is (2026-11-12)

- **A voice app, as in TypeScript and Python:** `app.rb` makes `Pinecall.voice_app(…)`: lines with a
  greeting, a team (`takes`) the call passes between, a line that chooses who answers, rules, `silence`,
  `on` for what the app hears, and a page of its own.
- **Flows:** `Pinecall.flow("…") { |input, step| … }`, its runs kept by the gateway.
- **Tasks:** a tool asks the caller with `ask(Pinecall::GetEmail)`; `Pinecall.task(…)` makes one.
- **The caller's screen:** `screen`, `Pinecall.part`, `scenes`, `tool shows:`, `call.show`.
- **A class declares its `timezone`.**

- **The wire reads `stage.changed`**: the agent's settings name another vendor, model or voice for a stage of a
  live call. The model and the voice run from its next turn; the ears wait for the next call (`applied` false).

## [0.11.30] — an app is written whole in its class (2026-11-09)

- **A class declares its monitors:** `monitors`, each a number of its calls and the line it fires across.

- **A tool may be `quiet`:** a move on the caller's screen that runs as the model calls it and asks for no answer, as in TypeScript.

- **A class may declare several knowledge bases:** `bases`, in place of `docs`.

- **A tool says more:** `tool` says `delayed:` (with `delayed_after:`) and `failed:`, as a Studio tool does.

## [0.11.29] — an agent may bear silence, leave a voicemail, and name its own fallbacks (2026-11-09)

- **A class declares the quiet, a machine and its fallbacks:** `silence_timeout`, `idle`, `voicemail`,
  `stt_fallbacks` and `tts_fallbacks`, each over the agent's settings.
- **Docs: an app is set by its code.** The CLI and the console no longer write a code agent's settings, so the guides declare the voice, the knowledge, the base it searches and the memory policy on the class.

- **The wire reads `turn.detection`**: who ends the caller's turn on a spoken call (the ears, livekit's detector or
  Smart Turn), its model, and the least silence it waits. Written once after `call.started`; the gateway's, not folded.

## [0.11.28] — the wire reads vendor.failed and org.quiet (2026-11-05)

- **The wire reads `vendor.failed` and `org.quiet`, and `credits.exhausted` carries `calls`.** A vendor that
  failed a call, a newborn org with no call that went well, and the calls holding an org's seats when the
  calls-at-once limit refused: the gateway's, read off the log, nothing for an app to fold.

## [0.11.27] — released with the CLI's tilde (2026-11-04)

## [0.11.26] — released with the CLI's output review (2026-11-04)

## [0.11.25] — the class owns its judges and callers as code, its docs, its melody, its look and its timeouts (2026-11-04)

- **`hold` and `widget`** macros: the hold melody — a file beside the class, shipped once the agent registers
  unless the gateway holds it already, the wait before it, or `:off` — and how the widget presents the agent,
  fixed over the console.

- **A class that declares `docs` pushes its folder.** Once the agent registers, every Markdown file under
  `agents/<slug>/docs/` is written into the declared base by path, the base's other files kept, once per
  process: `pinecall start` and a deploy need no `pinecall docs push`.

- **`max_duration` and `llm_timeout`** macros: the longest a voice call runs (minutes, or `:off`) and how long a
  turn waits for the model's first word (seconds), fixed over the settings.

- **A class owns its judges and its personas, as code.** `judges on: %w[consent …], own: [OFFERS_NEXT_SLOT]`
  names which of Pinecall's judges the agent's calls meet and the agent's own, each a
  `Pinecall.own_judge(name:, asks:, answer:, choices:, when:, trigger:, reads:)`; `personas on:, own:`
  the same for the callers `pinecall simulate` plays, each of its own a `Pinecall.own_persona(name:,
  goal:, style:, …)`. `pinecall new` writes both in `agents/<slug>/harness.rb`. Both reach the gateway
  on `agent.configure` (`judges`, `personas` on `AgentConfig`), the console shows them locked, and a
  wrong one, or two of one name, is refused when the agent registers, by a sentence that names it.

- **`agent.waiting` is read.** The runtime writes it when the agent's turn is over: every sentence of the
  reply played, every tool it called run. An app on an earlier version logged `unknown event type: agent.waiting`
  on every turn; this one parses it and leaves it to `call.on`.

## [0.11.24] — released with the dot's marked walk (2026-10-25)

## [0.11.23] — released with the dot's smaller face (2026-10-25)

## [0.11.22] — released with the dot's fix for phones (2026-10-25)

## [0.11.21] — released with the tutor's walks (2026-10-25)

- **`call.participant(id).mute` works**: it sent a `muted:` field `participant.mute` does not have, and
  the gateway refused every one. The wire has no unmute. (2026-10-24 tools eval, R F5)
- **A view that names what nothing answers says the name**, in the log and on the terminal, instead of
  Ruby's NameError with the view's context inspected — the state's private values among it. (R F6)
- **A class refused as it loads is one sentence through `pinecall start` and `prompt`**, exit 2, never a
  backtrace; an option `tool` does not take is refused as `tool takes no …`. (R F19 · R F1)
- **The view's `resumed` is true on a call handed over mid-conversation**, and `remembers?` matches case
  aside, as in every SDK.
- `docs/writing-an-agent.md`: every refusal at load, the ones past the table's seven included. (R F1)

## [0.11.20] — released with the runtime's live readers (2026-10-24)

- Nothing of the gem changed: published at 0.11.20 with every other package.

## [0.11.19] — released with the CLI's reload on save (2026-10-23)

- Nothing of the gem changed: published at 0.11.19 with every other package.

## [0.11.18] — released with the runtime's settings fixes (2026-10-23)

- Nothing of the gem changed: published at 0.11.18 with every other package.

## [0.11.17] — released with the runtime's wire fixes (2026-10-23)

- Nothing of the gem changed: published at 0.11.17 with every other package.

## [0.11.16] — no object prints the API key, a failing view or hook fails its call, values reach the wire as fields (2026-10-23)

- **SECURITY: no object of the gem prints the API key any more.** `Client` and its connection held the key
  in an instance variable and Ruby's default `inspect` printed it (and the websocket driver's
  `Authorization` header), as did every object holding a client (`Serve::Held`, `Client::Agent`, a `p`, an
  exception that interpolated one, a log line); both now say their door and their agents, never the key.
  (found by the 2026-10-23 eval, J F8 side note)
- **The serve entry no longer prints the values an agent declared private.** `--events` printed every entry
  as the gateway wrote it, so a tool's `pii` arguments, the state fields declared `pii` and a private value
  echoed in a tool's answer or a logged line reached the terminal; they are masked as the call's log masks
  them (by name, and by value as a whole word once a tool call carried it, never a value shorter than three
  characters). (found by the 2026-10-23 eval, A F3, B D7, L D7)
- **A `Data` or a `Struct` reaches the wire as its fields, wherever a Ruby value becomes JSON.** A tool's
  return, a state field, a logged line or a payload holding one was sent as its `inspect` string
  (`knowledge.search(…)` handed the model `"#<data Pinecall::CallWorld::Found …>"`); every command's data
  now passes through one `Wire::Codec.plain` before it is validated, and `call.log` of a `Data` or a
  `Struct` is its fields. (found by the 2026-10-23 eval, D D-2)
- **A view that raises fails its own call and nothing else.** The call's log gets a `render.failed` entry
  with the exception's class and message, the model keeps the view it had and the process goes on; before,
  the first render's failure left the call without a prompt and without a trace in its log. (found by the
  2026-10-23 eval, B B8)
- **A hook that raises fails its own call and nothing else.** `on_call`, `on_event`, `on_memory` and `on_end`
  raised through the call's job thread, which only printed a line: the call was left without a prompt, an
  `on_event`'s cause stayed on the next write and an `on_end` never said `call.done`. The call's log now
  gets a `hook.failed` entry naming the hook (and the event) and the error, and the call goes on with what
  the hook wrote. (found by the 2026-10-23 eval, B B8)
- **Every state write names its author on the wire.** Each `state.set` carries `cause`: the tool and the
  model's id for its call, the outside fact (name and the entry's seq), or the hook (`on_call`,
  `on_memory`); only the first write of a tool had one, from the runtime, and a hook's none. The
  `state.cause` log line is gone, `on_event`'s `meta[:seq]` is the entry's seq, and the wire knows
  `StateCauseHook`, `StateSet.cause` and `CallStarted.metadata`. A client tool's `run` takes the model's
  call id as a third argument. (found by the 2026-10-23 eval, B B4)
- **A line logged in `on_call` lands in the call's log.** The log was forwarded only after the hook had run.
  (found by the 2026-10-23 eval, B B3)
- **The gem sends `call.done` after the end hook, and registers `says_done`**, so the gateway's seal waits
  for what the hook logs before it seals the log. (found by the 2026-10-23 eval, S2)
- **`call.to`, `call.direction`, `call.caller` and `call.metadata`** are on the call a tool or a hook reads,
  as in the TypeScript package; the testing gateway's `call_started` takes `direction:` and `metadata:`.
  (found by the 2026-10-23 eval, K F6)
- **A stop from the org leaves no `IOError: closed stream` behind.** The driver's answer to the gateway's
  close frame was written to a socket this side had already closed and reported as an error; a write after
  this side closed on purpose is not one. (found by the 2026-10-23 eval, J F2)
- **`Pinecall.serve`'s `held.stop` says where the calls went**, one line on stderr as the serve entry does
  (`draining · no live calls`); `Serve::Held.new` takes `err:`. (found by the 2026-10-23 eval, J F8)
- **The serve entry says when an admin kills one of its agents**: one line on stderr, `<slug>  ✗ <slug> was
  killed by <name>`, and `Client#on_killed` hands over the slug and the sentence. (found by the 2026-10-23
  eval, J F3)
- **The app no longer answers `end_call`.** The platform writes that call and its result itself; an error
  result from the app was a second one. (found by the 2026-10-23 eval, R2)
- **The testing page shows what `call.tool` returns when the tool succeeds**: `{ call_id:, name:, output:,
  duration_s: }`, the tool's value under `[:output]`. (found by the 2026-10-23 eval, D R0-1)

## [0.11.15] — the serve entry registers as its host (2026-10-23)

- **The serve entry registers as `PINECALL_HOST` when it is set**, else as this machine's
  hostname (`Client#host`). A hosted app's runner names each host, and the gateway knows a release
  is serving by it, on a machine that runs several.

## [0.11.14] — the wire knows `KnowledgePushed.kept` (2026-10-23)

- **`KnowledgePushed.kept`**: the files of the base a push did not name and kept.

## [0.11.13] — the wire knows `app.failed` (2026-10-23)

- **The wire knows `app.failed`, a feed event.** A hosted app that did not build, start or stay up: the org's alert, read by
  the console; an app acts on none of it.

## [0.11.12] — `on_memory` runs (2026-10-23)

- **`on_memory` runs.** Declared, never called: `memory.ops` now reaches it with the wire's ops,
  after the view re-rendered with what was recalled.

## [0.11.11] — released with every other package (2026-10-23)

- Nothing of the gem changed: published at 0.11.11 with every other package.

## [0.11.10] — released with every other package (2026-10-22)

- Nothing of the gem changed: published at 0.11.10 with every other package.

## [0.11.9] — the wire knows a base's language and a golden's alternatives (2026-10-22)

- **The wire knows a base's language and a golden's alternatives.** `KnowledgeBase.language` and
  `KnowledgePushed.language`; `GoldenQuestion.expects` is a heading path or a list of them, and
  `GoldenMiss.expects` a list.

## [0.11.8] — released with every other package (2026-10-21)

- Nothing of the gem changed: published at 0.11.8 with every other package.

## [0.11.7] — The wire knows the feed's tool.ran, tool.failed and judge.broke (2026-10-20)

- **The wire knows the feed's `tool.ran`, `tool.failed` and `judge.broke`.** Each with only its
  call, agent and name (and seconds): the org's feed says a tool answered or failed and a judge
  found a call broken, never what it said.

## [0.11.6] — Released with every other package (2026-10-19)

- Nothing of the gem changed: published at 0.11.6 with every other package.

## [0.11.5] — realtime: a voice call's model that hears and speaks itself, beside the llm (2026-10-19)

- **A voice call runs on a realtime model while a written call keeps the LLM.** `realtime "xai/grok-voice-3.0", options: { voice: "eve" }` names the
  model the agent's voice calls (phone and web) run on alone, one that hears and speaks itself — no
  ears, its own voice — while the `llm` keeps answering its written calls. Its options run on the
  org's own key for the vendor; an `llm` that names such a model is refused at registration.

- **An agent an admin killed is declared no more.** An `error` coded `killed` on one agent
  (`POST /v1/agents/{slug}/kill`) drops it from the agents the client declares: the socket stays,
  the other agents go on, and a reconnect leaves the killed one out.

- **An agent no longer says it will check and then stops.** The first protocol every agent is given now
  says to call the tool in the same reply, that saying it is about to act does not act, and never to ask
  the caller to wait: once it stops talking nothing happens until the caller speaks. Open models said
  "Let me check the details of your order. Please wait." and ended the turn (2026-10-18).

## [0.11.4] — Released with every other package (2026-10-17)

- Nothing of the Ruby SDK changed: published at 0.11.4 with every other package.

## [0.11.3] — Released with every other package (2026-10-17)

- Nothing of the Ruby SDK changed: published at 0.11.3 with every other package.

## [0.11.2] — Released with every other package (2026-10-17)

- Nothing of the Ruby SDK changed: published at 0.11.2 with every other package.

## [0.11.1] — Released with every other package (2026-10-17)

- Nothing of the Ruby SDK changed: published at 0.11.1 with every other package.

## [0.11.0] — Released with every other package (2026-10-16)

- Nothing of the Ruby SDK changed: published at 0.11.0 with every other package.

## [0.10.1] — Released with every other package (2026-10-14)

- Nothing of the Ruby SDK changed: published at 0.10.1 with every other package.

## [0.10.0] — One repository, one version (2026-10-12)

- Published from [pinecall/pinecall](https://github.com/pinecall/pinecall) with every other
  Pinecall package, at the one version they all carry from here on. Nothing an app
  requires changes.

## [0.0.8] — The wire reads evals.spent, call.started.expects and call.summary.run (2026-10-11)

- The wire reads `evals.spent` (what the harness asked a model — a judge tried, personas
  written, a case group diagnosed — its evals counted), `call.started.expects` (what a simulated
  caller expects, replacing `accepts_when`/`declines_when`), a
  `call.summary`'s `run`, and `credits.exhausted` for every quota the runtime refuses for —
  `hosted_apps`, `evals`, `simulations` and `budget_usd` were missing. Needs runtime 0.1.46.

## [0.0.7] — Every judge is a model's answer, and the class names the judge's model (2026-10-10)

- `judge "<vendor>/<model>", builds:, options:`: the model the agent's calls are judged on, over
  the org's choice and Pinecall's. On a key of the org's own — a local model through
  `options: { base_url: "…" }` among them — its evals are never billed.
- The wire reads what the runtime now writes: a judge's `na` and `classified` answers with their
  `choice` or `score`, `call.score`'s `evals` and `own_key`, and `call.summary`'s `simulated`.

## [0.0.6] — A greeting is words or :improvise, a hangup is words or true, and the ears choose who ends the turn (2026-10-10)

- `greeting "…"` (said as written), `greeting :improvise` (the model opens on its prompt) and
  `greeting improvise("…")` (with an instruction); `interruptible: true` for an opening the caller
  may cut short, which by default they cannot. The `say:` / `reply:` keywords are gone.
- `hangup "…"` (when, in your words) or `hangup true` (whenever the model judges); `when:` is gone.
- `stt "…", end_of_turn: :stt | :livekit | :smart_turn`: who says the caller's turn is over, as
  @pinecall/agents 0.9.26 says it. Needs runtime 0.1.43.

## [0.0.5] — The class declares its voice, its models and the rest, and wins (2026-10-10)

- **A class declares its environment again, and it wins over the settings.** Class macros `voice
  "<vendor>", "<id>", model:`, `llm "<vendor>/<model>", temperature:`, `stt "<vendor>/<model>"`,
  `language`, `greeting`, `hangup`, `turn`, `says`, `hears`, `knowledge`, `docs`, `memory` and
  `record`, sent on `agent.configure`. A field the class declares is not read from the settings,
  the console shows it "set by the class", and `pinecall agent set` of it is refused. Needs runtime
  0.1.42.
- `builds:` and `options:` on `voice`, `llm` and `stt`: a class of the vendor's plugin and its
  keyword arguments (`llm "openai/gpt-5.4-mini", builds: "responses.LLM", options: { use_websocket:
  true }`), only on the org's own key for the vendor. The refusal that named a CLI verb is gone.

## [0.0.4] — A tool announces itself (2026-10-09)

### Added
- **`tool announce: "Let me check the agenda."`**: what the agent says as the tool starts, when the
  model's turn said nothing itself; a turn that spoke and then called the tool is not announced
  twice. Needs runtime 0.1.11.

## [0.0.3] — A call runs on the day a golden pinned (2026-10-09)

### Added
- **`call.today` is the day `call.started` names when a golden pinned one** (`today`), so an agent
  resolves "on Monday" against the golden's day, as the model does; the day the call opened
  otherwise, as before. Needs runtime 0.1.10. `Pinecall::Testing`'s `call_started` takes `today:`.

## [0.0.2] — A refused registration is a sentence (2026-10-09)

### Fixed
- **A registration the gateway refuses is one sentence and exit 2** from the serve entry — a slug that
  belongs to another org, a key it does not take — instead of a stack trace and exit 1.

## [0.0.1] — The first release: an agent as a Ruby class (2026-10-09)

### Fixed
- **The tutorial prints the prompt the gem sends**: the framework's rules and the channel's words
  are in English, and the `<channel>` block was missing. Its `Pinecall::Client` example no longer
  needs `PINECALL_URL`, which `pinecall link` writes only for a gateway other than Pinecall's.
- **`pinecall start` drains a Ruby agent whole on Ctrl-C or a SIGTERM.** The CLI passes the signal on
  and closes the child's stdin together, and the serve entry took the second as "leave now": it
  closed the socket mid-drain, with tools still running. Only a second signal cuts a drain short,
  as in TypeScript; the drain line is printed. The serve entry no longer prints its own
  `answering on` line, which the CLI already says.
- **Leaving after the socket closed is quiet.** When the gateway's socket closed just before the
  drain was asked, `pinecall test` and `chat` ended with `Pinecall::NotConnected: agent.drain: the
  gateway is not connected`; a drain with no socket has nothing to hand over, and says so.
- **A judged call's score reaches the agent.** The runtime's `call.score` says which judge model
  gave it (`judged_by`), and the gem refused the field: `pinecall simulate --judge` and every
  judged call printed `CallScore has no field called judged_by` and dropped the score.
- **`pinecall start`, `chat` and `test` see a Ruby agent register.** The serve entry's lines went
  to a pipe's buffered `$stdout` and reached the CLI only when the process left, so every verb
  that waits for `agent.registered` gave up after 30 seconds. Each line is flushed now.
- **A voice call whose vendor fails over no longer stops the agent.** The runtime writes
  `vendor.switched` when a stage's fallback switches vendor, and the gem did not know the type: the
  socket raised `unknown event type` mid-call. `vendor.switched` and `spend.unusual` are in the
  wire now, both left to `call.on` and `client.on_any`.

### Changed
- **Breaking: the language is the world's, and the prompt says how to write for the channel** — as
  the TypeScript package's 0.9.19. `language :es` is refused at load (`pinecall agent set
  --language es`); the rules and protocols are English for every agent and tell the model to answer
  in the caller's language; the `identity` block gains `<channel>`: speech, a website's Markdown, or
  WhatsApp's formatting, by the call's channel and `medium`. `channel_rules false` leaves it out.
  `call.started.medium` is in the wire (the runtime sends it from this release on, and a gem without
  it refuses every call), on `CallWorld#medium` and `Client::Call#medium`; serve's `prompt` takes
  `--medium`. `language` is no longer in `agent.configure`.
- **Breaking: no CLI, no console, no executable.** The verbs are the one `pinecall` CLI's (npm),
  the same for a Ruby project as for a TypeScript one, in the same layout
  (`agents/<slug>/agent.rb`): for `prompt`, `chat`, `test` and `start` it runs `Pinecall::Serve`.
  `exe/pinecall`, `bin/pinecall`, the vendored console and `pinecall ui`, `run`, `whoami`,
  `knowledge`, `memory`, `remember` and `keys` are gone, and so are `Client#knowledge`,
  `#memory_of`, `#memory` and `#provider_keys`: those doors are the CLI's verbs.
- **Breaking: `Pinecall::Client.new` reads nothing from the environment.** It takes `url:`,
  `api_key:` and `env:` (`"production"` names production for a person's key); the serve entry
  reads `PINECALL_KEY`, and no other key variable is read anywhere.
- **Breaking: a call opens in the state its `call.started` carries.** `Pinecall.mount` takes no
  `opening:`: the state a golden, a persona or a chat's `?state=` asked for rides the call, and the
  bridge applies it after `on_call` and before the first render. `Testing::Gateway#call_started`
  takes `state:`.
- **The wire is the gem's own.** The gem keeps the runtime's wire it speaks in
  `lib/pinecall/wire/` (`Pinecall::Wire`: the shapes, the validator, the codec, the reducer), held
  to the runtime's golden call log; `Pinecall::Protocol` is `Pinecall::Wire` and `ProtocolError` is
  `WireError`.
- **Breaking: the class is code, the world is environment.** A class declares the contract — its
  `language`, `state` and `stage`, its `tool`s, `accepts`, its view — and nothing it runs on.
  `voice`, `llm`, `stt`, `greeting`, `hangup`, `says`, `hears`, `memory`, `record`, `knowledge`
  and `docs` in a class body now raise `DeclarationRefused` when the class loads, before a prompt
  is printed or a gateway is knocked at, naming the verb that sets each instead:
  `` `voice` is the world's now, not the class's: pinecall agent set --voice <name> — remove it
  from the class``. What to run instead, per world, with the Node CLI or the console's Settings:
  `pinecall agent set --voice | --llm | --stt | --greeting '…' (or --reply '…') | --hangup '…' |
  --record on|off`, `pinecall lexicon add <word> --say '…'` and `pinecall lexicon hear <word>`,
  `pinecall memory policy --remember '…' --forget '…'`, `pinecall agent knowledge edit` for what
  the agent knows by heart, and `pinecall docs attach <base>` for the base it searches. None of
  them travels on `agent.configure` any more, and the `knowledge` block is the gateway's to fill:
  the class sends nothing for it, so `pinecall prompt` prints it empty.
- **A class declares no doors.** `phone`, `whatsapp` and `web` still load and are read by nobody:
  `agent.register` carries no routes from the class, and nothing counts them. A
  number is pointed at an agent with `pinecall numbers import <+34…> --agent <slug>`, and every
  agent can be talked to from a page.

### Added
- **The console's panel: `panel "Cliente" do |who| … end`**, as the TypeScript package's `@view`.
  The block draws with the console's catalogue — `panel`, `rows`, `row`, `stat`, `table`, `badge`,
  `text` — and the nodes are the same JSON, drawn by the console's own parts. The gateway is told the
  panel's name; serve's `start` answers `view.render` with it, and refuses every other console verb
  as the TypeScript entry does. A class without one is the 404 the console falls back from.
- **`agent.on_dev { |verb, data| … }`** answers a console's ask (raise `DevRefused` to refuse with a
  status); without one an ask is a 501 saying this process answers none. It replaces the fixed "a
  Ruby agent draws no panel".
- **`client.on_connected`**, each time the socket is up and every agent on it registered.
- **`call.opt_out(note)`**: the caller's number joins the org's do-not-call list (`call.opt_out`).
- **`Pinecall::Serve`, the entry the one `pinecall` CLI starts a Ruby agent with**:
  `start --file --slug [--console] [--events] [--prod]` holds the agents (its door from
  `PINECALL_URL`, `PINECALL_KEY`, `PINECALL_ENV` alone; the wire entry by entry on stdout with
  `--events`; leaves draining on a signal or the end of its stdin) and `prompt --file --slug
  [--state field=json]… [--show-machine]` prints a prompt. `Pinecall.serve(klass, url:, api_key:,
  env:)` holds one inside your own Ruby process. The client gains `drain`, `on_entries`,
  `on_stopped` and the `pinecall-env` header, registers its machine as `host`, and answers a
  console's ask with `a Ruby agent draws no panel`. `docs/production.md` says how a server runs it.
- **A call handed over mid-conversation is served.** On `call.attached` (another process drained
  or died) the agent opens in the state the gateway kept, with no `on_call`; one this process
  already serves sends its whole prompt again. A call knows the code it claimed (`call.claimed`)
  and the eval run that opened it. `Testing::Gateway#call_attached(state:)`.
- **`examples/clinica_norte` is the TypeScript example's agent, in Ruby**, in the one CLI's layout
  (`agents/clinica-norte/`, `docs/clinica-norte/`, `test/clinica-norte/`): the same agenda —
  specialties, slots booked by id, a day resolved to a date — the same documents, the same three
  extraction cases and the same eleven goldens. `rake ring1` runs them through the CLI.
- A stage restored from JSON — a golden's, `call.started.state` — is the declared stage it names.
- **The whole call.** `call.transfer(to, mode:)` and `call.attention(reason, wait_s:)` block until
  the log answers (a `Transferred`, an `Attended`); `call.hold`, `unhold`, `dtmf(digits)`,
  `claim(code)` (then `call.claimed`) and `callback(number, at:, note:)` are one command each.
  `knowledge.search(query, k:)` — or `call.search` — searches the bases attached to the agent
  through the gateway, and a class that searches registers `uses_knowledge`. The view is rendered
  again on the caller's turn, on a claim and on recall, and reads `call[:claimed]`. The call ending
  answers every verb still waiting. `Testing::Gateway#finds` and `#searched` for ring 0.
- The wire reads `call.started`'s `worker`, which the runtime writes on every spoken call: until
  now a Ruby app refused a phone call's first entry.
- The wire reads `call.started`'s `state`, the state a call opens in when its opener asked for
  one, and `agent.register` may carry `answers_dev`. Nothing sends or reads either yet.
- **`pinecall remember [PATHS]`**, and `client.memory.extraction(slug, cases)` — the goldens
  the memory policy is held to, which is the write side and the half that persists. A case is one
  call already held (both speakers, in `said`), the facts memory already holds (`holds`), and what
  must come of the hang-up's one model call: which categories got a fact (`writes`), which never
  did (`never`), which values must not survive in any fact's text (`never_says`), and which held
  facts the call contradicted (`invalidates`) — its mirror included, so a model that supersedes
  whatever it touches is caught too. A case may `plants` sentences somebody tried to get into
  memory, and planting one IS the assertion that admission refuses it. Nothing asks a model whether
  two sentences mean the same thing: a category is your own word, a value is a literal, a
  supersession is an id. The class is mounted in this terminal, because the tool names admission
  refuses a fact for are the class's own declaration; the one
  model call per case runs in the gateway on the org's keys. Exits 1 when a case did not hold.
  `test/memory` beside the `agent.rb` by default; Clínica Norte ships three.
- `pinecall memory eval [GOLDEN] [--k N]`, and `client.memory.eval`: the other table's golden.
  A list of `{ "holds", "asks", "expects" }` — what memory holds about a question's contact, what
  the caller said, and the fact or facts that should come back — asked of `recall`, and `recall@k`
  and `nDCG@10` printed, computed by code with no model. No contact of the org is read or written:
  each question's facts go to a scratch contact and are deleted again, which is what makes the
  figures the real ranking. A fact answers when what came back CONTAINS what was expected, folded
  for case, accents and whitespace, because a fact is a sentence a model wrote. Names every
  question memory did not answer whole with what came back instead and exits 1 when anything did.
  Clínica Norte ships one of seven questions, eight or nine facts each.
- `pinecall knowledge eval [GOLDEN] [--base NAME] [--k N]`, and `client.knowledge.eval`: every
  question of a golden asked of the base, and `recall@k` and `nDCG@10` printed — computed by code
  with no model, so two runs answer the same numbers. Names every question it missed with what came
  back instead and exits 1 when anything did, so a base can be held to its golden in CI. Clínica
  Norte ships one. A base listing now names the embedder that wrote its vectors.

- The package itself: `Pinecall::Agent` (config on the class, state on the instance, `tool` above
  the method, the comment as the docstring), the ERB view resolved as `views/<slug>.erb`,
  `Pinecall.mount`, `Pinecall::Client`, and `pinecall/testing` — the gateway that is not there,
  which is what a ring-0 suite mounts against.
- The prompt as four named blocks in two regions: `identity` · `knowledge` · `tools` (static,
  cached), the history, `view` (dynamic). The bridge sends each block by name and only when its
  text changed. `Pinecall.render` returns `Blocks` (`[:name]`, `static`, `dynamic`,
  `instructions`); `pinecall prompt` prints one section per block. In a test,
  `call.block("knowledge")`.
- The wire: Ruby's side of it, generated from the same JSON Schema as the Python
  and TypeScript packages, with the log reducer proved against the same golden fixture.
- `sig/`: the public surface as RBS, checked by `rake rbs`.
- `examples/clinica_norte`: a whole agent, its view, and its own ring-0 suite.
- **A lookup is a tool result, never a piece of the prompt.** What memory kept from an earlier
  call and what the knowledge base returned no longer travel through the view: the platform runs
  its own `recall` and `search` tools and their answers reach the model as `tool_result` blocks,
  JSON, in the history — which is where both vendors say content from outside the conversation
  belongs (`runtime/docs/security/prompt-injection.md`). So a view is now the tenant's own prose
  and conditions and nothing else: the `memory`, `retrieved` and `knowledge` template tags are
  gone, and so are the tenant-declared blocks (`prompt static:`/`dynamic:`) and the render props
  that came with them. What a view may still do with memory is ask it a question —
  `remembers?("médico habitual")`, answered by the runtime — and say a sentence of its own about
  the answer.
