# The CLI

`pinecall <group> [args]`. Every verb, what it is for, what it takes, and what it prints. The endpoints
underneath are the gateway API — the **runtime** repo's `docs/protocol/gateway-api.md` — and this
CLI is a client of that contract and of nothing else, so anything here is something your own code
can do too. Which environment a verb acts in, and what is yours against what is the org's, is one page:
[Sandbox and production](https://docs.pinecall.io/concepts/sandbox-and-production/).

One module per group, each registering its verbs on the one command tree; every group's module is
loaded on every invocation. `pinecall` with nothing after it prints the whole CLI on one screen; `pinecall
<group> --help` prints that group's flags, after a subverb too (`pinecall memory policy --help`);
and `pinecall --version` (`-v`) prints the version installed — before a verb only: after one,
`--version` is that verb's own flag (`pinecall test --version 2`, below). Most groups have a default verb:
`pinecall numbers` is `numbers list`, `pinecall memory <contact>` is `memory show <contact>`,
`pinecall deploy` is `deploy up`, `pinecall providers` is `providers catalog`. `docs`, `data`,
`data erase`, `generate` and `carriers add` have none, and print their help. `--prod` and `--json`
are the CLI's own and go anywhere on the line.

```bash
npm i -g pinecall                 # the CLI, once per machine, for every language
pinecall start                    # in the project's directory: the process you deploy
```

The CLI never loads the framework. A TypeScript agent is served by the project's own
`@pinecall/agents` — the version it pinned, found from the project's root — and a project without
it is refused by name; a Ruby agent by the `pinecall` gem, a Python agent by the `pinecall` package
in the project's own `.venv`.

In a checkout the CLI runs from source through tsx (`bin/pinecall.js`); what npm installs is the
compiled `dist/main.js` and needs no loader.

Running the gateway yourself, from nothing? The runtime repo's `docs/from-zero.md` is that
path end to end, with every output under it.

## The map

| verb | what it is | needs the gateway |
|---|---|---|
| [`login`](#login) | sign this machine in to a gateway through a browser, once: every verb runs on it | yes |
| [`new`](#new) | a new project of one agent, in TypeScript, Ruby or Python, and its `pinecall.json`: where it runs | only for the org |
| [`generate`](#generate) | `g`: one more agent in the project, or one more golden for one of its agents | no |
| [`start`](#start) | the app registered and answering — **the process you deploy** | yes |
| [`console`](#console) | the platform's console in a browser, signed in: the sandbox's at `<url>/sandbox/`, `--prod` for production's at `<url>/` | yes |
| [`chat`](#chat) | a written caller against the agent, wherever it is held | yes |
| [`prompt`](#prompt) | the exact prompt a state would produce, offline | **no** |
| [`test`](#test) | the goldens (said out loud with `--voice`), through the agent wherever it is held | yes |
| [`simulate`](#simulate) | a model plays one caller, live, and the call is judged at hang-up | yes |
| [`benchmark`](#benchmark) | the report of comparisons already played: each setup against two bars, every call with its recording and its log | yes |
| [`eval`](#eval) | one real call re-checked by code | yes |
| [`sessions`](#sessions) | the calls this agent has run, one of them whole, and its log entry by entry | yes |
| [`runs`](#runs) | the suites: list, show, diff, promote a call, watch the drift | yes |
| [`cases`](#cases) | the org's dataset — real calls kept as cases: list, groups, show, propose, apply, persona, approve, dismiss, reopen, pull, keep, add, forget | yes |
| [`agent`](#agent) | the agent's settings — yours, the team's, production's — set, clear, knowledge, history, diff, rollback, pull, push; list and stop the processes that hold it | yes |
| [`kill`](#kill) | an admin's: every app holding the agent in the env lets go of it and keeps its others; nothing is erased | yes |
| [`lexicon`](#lexicon) | an agent's words: how the voice says them and what the ears must know | yes |
| [`pipeline`](#pipeline) | what it hears, decides and speaks with, as the next call would be built; `melody`, what a caller hears while a tool runs | yes |
| [`line`](#line) | which phone is yours, and whose terminal a call from anybody else's rings in | yes |
| [`numbers`](#numbers) | which number reaches which agent, in the environment it answers in, and which the org's accounts own free | yes |
| [`carriers`](#carriers) | the org's carrier accounts — a Twilio account, a SIP peer, a WhatsApp number — where its numbers live | yes |
| [`personas`](#personas) | an agent's synthetic callers: Pinecall's switched on or off, its own written, generated, tried, pushed | yes |
| [`judges`](#judges) | every judge a call meets — Pinecall's switched on or off, the org's own, the agent's own: list, show, add, on, off, rm, try, agreement | yes |
| [`judging`](#judging) | whether the org's calls are judged, and the model the judges run on: Pinecall's, or one of yours | yes |
| [`docs`](#docs) | the documents the agent searches: push, pull, rm, list, drop, eval, attach, detach, attached | yes |
| [`memory`](#memory) | what memory kept about a contact, forgetting it, and recall's golden | yes |
| [`remember`](#remember) | the extraction goldens: what a hang-up makes of a call | yes |
| [`supervise`](#supervise) | listen in on a live call and move on it | yes |
| [`limits`](#limits) | what the org may use in this environment, what it used, and whose keys its calls run on | yes |
| [`providers`](#providers) | every vendor this build runs, and the keys this org brought | yes |
| [`voices`](#voices) | a vendor's voices in a language, and one of them played here before it is chosen | yes |
| [`walks`](#walks) | a tutor agent's walks, recorded in its voice for a visitor to play with no call; one played here | yes |
| [`dial`](#dial) | an agent calls a number, with what its call opens with | yes |
| [`text`](#text) | an agent sends a contact one SMS, or the first email of a thread | yes |
| [`template`](#template) | an agent sends a contact one WhatsApp template; the sandbox answers and sends nothing | yes |
| [`callbacks`](#callbacks) | the numbers people left when every seat was taken | yes |
| [`data`](#data) | the org's data: erasures and their trail, its policy, consent, the do-not-call list, export | yes |
| [`deploy`](#deploy) | this project run by the platform itself: uploaded as a release, installed and started there; list, releases, rollback, logs, stop, start, rm | yes |
| [`studio`](#studio) | the agents built in the console's Studio, with no class: list, new, pull, push, try a tool, deploy, code | yes |
| [`secrets`](#secrets) | the values the org's hosted apps are started with: list, set, rm — never read back | yes |
| [`team`](#team) | the org's people: list, a password set for one, or a one-use link to choose it | yes |
| [`telemetry`](#telemetry) | where the org's calls' traces go: its own OpenTelemetry collector | yes |
| [`monitors`](#monitors) | the numbers the org watches, and the line each must not cross | yes |
| [`webhook`](#webhook) | where the org's alerts are posted | yes |
| [`alerts`](#alerts) | the org's alerts of the last 90 days, and where they go | yes |
| [`whoami`](#whoami) | which gateway, which org, which environments the key opens, and where the key came from | yes |
| [`mcp`](#mcp) | the MCP server an assistant runs this CLI as; `mcp install` adds it to every assistant here | the tools do |

Bare `pinecall` prints the verbs by what they are for, on one screen, and exits 0; `pinecall --help` is
the table above, whole. `--prod` is no verb's and every verb's: anywhere on the line, it runs that one command in
production ([below](#where-the-gateway-and-the-key-come-from)) — and a verb that asks no gateway
anything, `prompt`, refuses it instead of accepting an environment it never visits.

`--agent` reads two ways, and the verb says which. A verb that reads the agent's files — `start`,
`test`, `docs push`, `docs pull`, `cases pull`, `personas pull` — takes the name of a folder under
`agents/`, and runs in the project. A verb that asks the gateway alone — `sessions`, `agent`,
`lexicon`, `judges`, `cases`, `line`, `memory policy`, `docs attach`, `simulate`, `personas` — takes
the agent's slug and runs from any folder; beside an agent's class, both read as that agent, and at the
root of a project of several agents both are refused with the names until `--agent` picks one. So an
agent with no folder, as one built in [Studio](#studio), is simulated and given its callers from a
terminal by its slug: `pinecall simulate --agent front-desk --persona in-a-hurry`.

---

## Where the gateway and the key come from

**Two things, each with one job.** This machine's **sign-in** says who you are at a gateway:
`pinecall login [url]` keeps it in `~/.pinecall/session.json`, once per machine and gateway, and
`pinecall-runtime setup` writes the same for the runtime it runs here. A project's
**`pinecall.json`**, at its root and committed beside its agents, says where the project runs:

```json
{ "gateway": "https://pinecall.miempresa.com", "org": "clinica" }
```

It holds no key, so whoever clones the project runs it there on their own sign-in.
[`pinecall new`](#new) writes it — the gateway this machine signed in to last and your only org
there, or the one you pick when you belong to several. To move a project to another runtime or
another org, edit the file: there is no verb for it, and nothing else is kept. A project made
beside a runtime of your own names `http://127.0.0.1:8080`, so on another machine it needs a
runtime of its own, or the file pointed at your Pinecall.

**Every verb finds its key in this order, and nothing else is read:**

1. `PINECALL_KEY` and `PINECALL_URL` in the process's environment — a server's secrets, a CI job's.
2. `PINECALL_KEY` in the nearest `.env` walking up from where it runs (an app's own secrets), with
   that file's `PINECALL_URL` when the environment names none. A key found in 1 or 2 with no
   `PINECALL_URL` anywhere goes to `https://cloud.pinecall.io`.
3. The nearest `pinecall.json`: its gateway and its org, and this machine's key in that org. The
   sign-in's own key when it is that org's; otherwise one minted from it there the first time a
   verb needs it — a project cloned onto this machine, an org changed in the file — labelled as this
   machine, kept beside the sign-in and never in the project.
4. Outside a project, the sign-in at the gateway signed in to last, in the org its own key is in.

So on your own machine with a runtime of its own no verb needs `login`, and a project of another org
is only another `pinecall.json`: nothing is switched. v1's `PINECALL_API_KEY` is never read, because
a shell that still had v1's key exported once pointed every verb at another org with every line
reading the same.

**One gateway, two environments, one identity.** Production and the sandbox are two environments of the same
gateway — each with its own data, neither reaching the other — and the gateway a verb found
(`PINECALL_URL`, or the project's `pinecall.json`) is that one gateway, for both. The environment a request acts in is decided there, from the key and the header,
never from the name: every verb knocks at the same URL with the same key, and says which environment
it means.

| the verb | knocks at | with | saying |
|---|---|---|---|
| without `--prod` — the sandbox | the gateway | the key found | `pinecall-env: sandbox` |
| with `--prod` | the gateway | the key found | `pinecall-env: production` |

**A person's key opens both environments.** Nothing is derived, minted or discovered for the sandbox:
the key a verb found is the one it sends, and the `pinecall-env` header on every
request and every socket (`@pinecall/agents/client`'s `signed.ts`) says which environment it acts in — absent, the
gateway takes the sandbox. `--prod` is for one command and keeps nothing, so the next command is
in the sandbox again. Production lets a person through only while their production switch is on —
an admin's always is — and otherwise answers `403 <name> has no production access: an admin gives
it in Team`.

```console
~/clinica $ pinecall sessions            # your sandbox calls
~/clinica $ pinecall sessions --prod     # production's, at the same gateway
~/clinica $ pinecall agent set --voice carolina --note "warmer" --prod
```

**A server's token** is the other kind of key: the org's, made in the console's API keys screen of
the environment it is for, and put in the server's secrets as `PINECALL_KEY`. It acts in its own environment
alone, and the header may only agree. A sandbox token (`pc_test_`) is caught before it knocks:
``this PINECALL_KEY is a sandbox server's token, made at <url>: run the verb without --prod``. A
production token starts `pc_live_` like a person's key, so the CLI cannot tell the two apart: a
production token sent without `--prod` is refused by the gateway, in its words (``this key is a
production server's token, and this request is for sandbox: a server's token opens the env it
was made in``). [production.md](https://github.com/pinecall/pinecall/blob/main/sdk/typescript/docs/production.md) is that path.

`whoami` and `callbacks` open by printing where they went, and `data export --out` ends with it: `gateway <url> · org <slug> · key from
<where> · <environment>` — the org when a project's `pinecall.json` names one; outside a project the line has none, and
the gateway's answer under it says it. The rest get on with the answer. With no key, every one of them is refused
with exit 2 and the sentence that says what to do: a project whose gateway this machine is not
signed in to names it (``pinecall.json runs this project at <url>: sign in there, `pinecall login
<url>```), or, when the file names a runtime on this machine and there is none, says
``pinecall.json runs this project on a runtime on this machine, and there is none: `pinecall-runtime
setup` runs one, or edit pinecall.json to name your Pinecall``; an org you are no member of says so;
a machine signed in nowhere hears ``this machine is
signed in nowhere: `pinecall login [url]` (a server keeps PINECALL_KEY in its secrets), or
`pinecall-runtime setup` runs a runtime here that the CLI uses by itself``. **`pinecall whoami` is
the first thing to run when an endpoint refuses you and will not say why.**

## `~/.pinecall/`

| file | what it holds |
|---|---|
| `session.json` | `{ "gateways": { "<url>": { key, org, orgs?, calling? } }, "last": … }` — this machine, one row per gateway it knows (`src/project/session.ts`): `key`, the sign-in (`login`'s, or the local runtime admin's that `pinecall-runtime setup` writes), and `org`, the org it acts in; `orgs`, the keys minted from it in your other orgs, by slug; `calling`, the phone `pinecall line from` said, re-sent by every `start`. A new sign-in at a gateway drops the keys minted from the old one |

The directory is `0700` and the file `0600`; `PINECALL_HOME` moves it. A key is never printed,
never logged, never put in a URL, and never written into a project.

---

# Writing the agent

## The project

One layout, whether the project holds one agent or five. A project is the business; each agent is
one folder under `agents/`, and everything the agent is lives in it — copy the folder and you have
copied the agent (`src/project/layout.ts`):

```
pinecall.json                         where the project runs: its gateway and its org, no key (committed)
agents/<name>/agent.tsx               the class — and beside it only what this agent uses (callbacks.ts);
                                      agent.ts, agent.rb or agent.py for a class in another language
agents/<name>/docs/                   the documents `docs push` sends as the agent's base
agents/<name>/test/agent.test.ts      unit tests: the class as software
agents/<name>/test/goldens/           goldens: the conversations `test` runs; beside them `docs.json`,
                                      the questions `docs eval` asks the base, and `memory.json`,
                                      the questions `memory eval` asks recall
agents/<name>/test/memory/            the extraction cases `remember` runs
agents/<name>/test/personas.ts        the callers it is tested with, as code (personas.py, personas.rb)
agents/<name>/harness.ts              its own judges, as code (harness.py, harness.rb)
agents/<name>/test/candidates/        real calls `runs promote` wrote, before a person keeps them
lib/                                  what two or more agents share
app.ts                                the voice app: its lines, its team, its rules (app.py, app.rb)
flows/                                the flows the app starts, when they are not written in app.ts
```

**The agent's slug is its folder's name.** `agents/sales/agent.tsx` is the agent `sales` on the
gateway — its settings, its numbers, its callers and judges — whatever its class is called. A class
that declares another (`@agent({ slug })`) is refused when it is served, naming both: rename the folder.

**The business is not in the repository.** What the agent knows by heart — hours, prices, what
needs an authorisation — is one field of its settings, per environment and corner, written in the
console's Configure ▸ Knowledge (the terminal's [`pinecall agent knowledge edit`](#agent-knowledge) is an agent built in Studio's), and
read whole into the prompt on every call. Nor are the documents a turn searches: they are a base,
written in the console's Knowledge ▸ Docs, and a local `agents/<name>/docs/` is only what `docs push` sends
when no directory is named. A class
declares its voice, its model, its opening or its memory policy
([writing-an-agent.md](https://github.com/pinecall/pinecall/blob/main/sdk/typescript/docs/writing-an-agent.md)),
and what it declares the CLI cannot write: [`agent`](#agent) says what stays open.

At the root, every verb that reads a class acts on **every agent**, each against its own folders,
or on the one `--agent <name>` names — by its folder's name, which is its slug (`sales`):

| at the root | does |
|---|---|
| `pinecall start` | every agent at once, **in one process of their language**; each line prefixed by the slug, one console URL each. `--show-prompt` prints every agent's prompt under its slug |
| `pinecall test` | each agent's goldens through its own class, one after another; the exit code is the worst. Paths and `--watch` are for one agent, so they need `--agent` |
| `pinecall docs push` · `eval` | every agent that has `agents/<name>/docs/` · `agents/<name>/test/goldens/docs.json`; the rest are named and skipped |
| `pinecall personas` | every verb, since a caller is one agent's: `--agent <name>` when the project holds several |
| `pinecall chat` · `simulate` · `prompt` · `remember` · `memory eval` · `line` · `start --ui` | one agent: `--agent <name>` is required when there are several |
| `pinecall judges` | one agent's judges: `--agent <name>` when the project holds several |

A project of several with nobody named is refused with the names: `chat talks to one agent and
this project has 2: add --agent dispatch or --agent sales`. A directory with no `agents/` at all is one somebody
typed the verb in by mistake, and the refusal says where it looked. A folder the verb reads and
nobody has written yet is empty, not an error: an agent with no `goldens/` has no goldens, the
console's roster says so, and `pinecall test` names the folder to write one in.

`--agent` means two things, one per kind of verb. In a verb that reads a class it names an agent
of this project, by its folder's name. In a verb that only asks the gateway — `sessions`, `pipeline`,
`runs drift`, `numbers import`, `callbacks`, `docs attach` — it is a slug, because there is no
class to find. `--file` is always a file.

## `new`

```
pinecall new <name> [--agent <name>] [--typescript | --ruby | --python] [--org <slug>]
```

A project in `./<name>/`, in the layout every verb reads: the toolchain, a README, a `.gitignore`
that keeps `.env` and `.pinecall/` out, an `.env.example` naming `PINECALL_KEY` for a server, an empty `agents/`, and the `pinecall.json` that says where it
runs (below). A project and an agent are two
names — the business, and one of the agents that answer for it — so `new` names the project, and
`--agent` writes its first agent too: `agents/<agent>/`, holding the class — a receptionist that
answers from the documents it is given and otherwise takes a message with one tool — its ring-0
test, one golden under `agents/<agent>/test/goldens/` and a `docs/` folder holding a README. Without `--agent` the next step is
`pinecall generate agent <name>`. The toolchain: `package.json`, `tsconfig.json` and
`vitest.config.ts` for TypeScript (the default), a `Gemfile` and a `Rakefile` for `--ruby`, with
the view in `agents/<name>/views/<name>.erb`, a `pyproject.toml` for `--python` (uv, pytest), with
the view in `agents/<name>/views/<name>.jinja`. A project depends on its language's SDK and on
nothing else: `@pinecall/agents` at the version this CLI is released with, the `pinecall` gem, or
the `pinecall` package. The CLI is never a dependency of the project.

Both names are slugs — lowercase letters, digits and dashes, starting with a letter; the agent's
is its name on the gateway — and the folder must not exist or must be empty. Nothing is installed.
It prints the commands that come next.

**Where it runs.** On a machine signed in to a gateway — `pinecall login`, or a runtime
`pinecall-runtime setup` runs here — `new` asks that gateway for your orgs and writes
`pinecall.json` at the project's root: the gateway, and your only org, or the one you pick when you
belong to several. The org is chosen before a file is written, so a refusal leaves nothing behind;
with nobody at the terminal, `--org <slug>` names it, and several orgs with none named is exit 2
naming them. This machine's key in that org is made then. A machine signed in nowhere writes no
`pinecall.json` and says `pinecall login` comes next: until a `pinecall.json` names one, the
project runs in the org of the sign-in. A gateway that does not answer is said in a warning, and the
project is written all the same.

```console
$ pinecall new clinica-dental --agent sofia --ruby
  1. clinica
  2. dental-sur
which org is this project? 2
▸ clinica-dental · a Ruby project · agents/sofia/
  runs in dental-sur at https://pinecall.miempresa.com (pinecall.json)

  cd clinica-dental
  bundle install
  pinecall chat        talk to it here
  pinecall test        its goldens, against a real model
  pinecall start       answer calls
```

## `generate`

```
pinecall generate agent <name> [--typescript | --ruby | --python]
pinecall generate golden <name> --say '…' [--say '…']… [--tool <name>]… [--agent <name>]
```

`g` for short. Run at the project's root; it writes files and nothing else, and never over a file
that is there.

`agent` writes an agent's folder, `agents/<name>/`: its class, its ring-0 test under
`agents/<name>/test/`, one golden and its `docs/` folder with a README. It is written in the project's language unless
`--typescript`, `--ruby` or `--python` says otherwise. At the root, `pinecall start` then
holds every agent, and a verb about one takes `--agent`.

`golden` writes `agents/<agent>/test/goldens/<name>.json`. A golden is **turns**: each one a caller's
line (`say`) or a fact of the backend (`event`); after a line, what must follow it, in order
(`then`), asserted with livekit's own test run of that line. An `event` turn takes no `then`.
`--say` writes one turn per line, in order; `--tool` the tools the whole call must make, in its
`expect`. What must follow each turn — `then`: a tool with its arguments, a tool that must not run,
a reply with its phrases and its `intent`, the end of the call, nothing else — and the rest of
`expect` (`says`, `not`, `grounded`, `register`, a judge by name) are added by hand
([golden expectations](https://docs.pinecall.io/concepts/expectations/)). `--agent` names the
agent when the project has several.

```console
$ pinecall g golden asks-for-a-refund --say "Hi, I want a refund." --say "It's Ana Ruiz." --tool takeMessage
  wrote agents/front-desk/test/goldens/asks-for-a-refund.json
```

```json
{
  "turns": [
    { "say": "Hi, I want a refund." },
    { "say": "It's Ana Ruiz." }
  ],
  "expect": { "tools": ["takeMessage"] }
}
```

The same file, with what must follow the second turn written in:

```json
{ "say": "It's Ana Ruiz.",
  "then": [
    { "tool": "takeMessage", "args": { "name": "Ana Ruiz" } },
    { "reply": { "intent": "tells the caller the message reached the team" } }
  ] }
```

A golden from a call that already happened is `pinecall runs promote <call>`; a simulated caller is
`pinecall personas add`, kept by the gateway, not a file.

---

## `start`

```
pinecall start [agent.tsx] [--agent <name>] [--prod] [--ui] [--events] [--show-prompt]
               [--inspect[=host:port] | --inspect-brk[=host:port]]
```

At a project's root with no file named, every `agents/<name>/agent.tsx` is held at once, in one
process: see [The project](#the-project). They must be in one language, as one process serves
them; a project with a Ruby agent and a TypeScript one is told to name one with `--agent`.

**Two processes, two sockets.** `start` never loads your class. It starts the agent's language's
serve entry — the project's `@pinecall/agents/serve` for TypeScript, `Pinecall::Serve` for Ruby, through bundler when
the project has a `Gemfile`, `python -m pinecall.serve` for Python, with the project's `.venv/bin/python` when it
has one and `python3` when not — which holds the agents and serves their calls, and it watches that
process: its lines are what `start` prints. Beside it, `start` holds a socket of its own that
takes no call and answers the console's screens (`answers_dev`); the panel beside a conversation is
drawn by the class's process. `pinecall agent list` shows both, the second named
`pinecall-cli/<version>`. `--inspect` opens the agent's process to a debugger.

The app registered on the gateway and answering: **this is the process you deploy**, the same one
on a laptop and on a server. With nothing said it holds the **sandbox** agent — at the gateway it
found, with the key it found, saying `pinecall-env: sandbox` ([above](#where-the-gateway-and-the-key-come-from)) — and in the sandbox
**the agent is held per person**: two developers of one tenant each run the same agent and each
reaches their own, while a *number* is one endpoint and rings in one place — a developer's own phone
reaches their copy, and anybody else's call lands where the line was claimed ([`line`](#line)). An
admin, and whoever runs the gateway, see every corner of the sandbox rather than only their own.

**`--prod` runs production's agent**, the one the org's customers reach, at the same gateway. On a
server that is a production server's token in `PINECALL_KEY`, which was made for it and is
refused without the flag; on a person's key it opens only while their production switch is on,
and the gateway's refusal is printed before anything registers. How a server runs it — under the process manager, or
inside your own Node app — is [production.md](https://github.com/pinecall/pinecall/blob/main/sdk/typescript/docs/production.md).

The connected line comes once every agent is registered and the gateway took what its class
declares. A class the gateway refuses — a tool argument named `say`, a search with no base attached —
prints the gateway's sentence and no connected line, and `start` ends with the agent's process's exit
code: 2 for a refusal, as for any refusal of the gateway. Later, an agent's process that leaves on its
own ends `start` with its code too, as a process manager expects.

It binds no port and serves no page. One line per turn and per tool on stdout — what the caller
said, what the agent said, each tool asked and what it answered; `--verbose` adds each turn's
latencies and the state's moves — and under the connected line the link to talk to the agent in the console's chat — **and there are two consoles, one per environment**, both served by the one
gateway: the sandbox's under `/sandbox`, production's at the root. In the sandbox the line reads
`talk to it  https://cloud.pinecall.io/sandbox/a/clinica-norte/playground?login=lc_…` and in production
`talk to it  https://cloud.pinecall.io/a/clinica-norte/playground?login=lc_…`: a one-use code the gateway minted in
that environment for the key this process holds, dead in five minutes, which the page spends for a key
of its own and never sees this process's. **Only in a terminal**: when stdout is not one —
pm2, systemd, a container, a hosted app — the line is the console's address with no code
(`talk to it  https://cloud.pinecall.io/a/clinica-norte/playground`) and none is minted, because that output is a log
somebody else reads later. Opening a console without one asks for an email, a password, and the org
only when the person belongs to several.

In the sandbox, every time the socket comes up — the first connect and each reconnect, in every
mode — `start` re-sends the phone `pinecall line from` kept for the sandbox, whatever agents it
holds — no class declares a number, so there is no way to tell from here which agent has one. The gateway keeps that phone only beside its live table, so a gateway that
restarted learns it back at once instead of sending your test call to production. A gateway that
goes away is one line — `gateway  … — reconnecting`, then `gateway  back` — and never a stack per
redial.

**The project's voice app rides with its agents.** A file `app.ts` (`app.py`, `app.rb`) at the project's
root is its voice app, and `start` hands it to the serve entry with the agents. It asks the project's own
framework first: one from before voice apps is served as it always was, whatever that file holds; one
that knows them refuses a file there that is no voice app, in a sentence that says so and that another
name frees it.

**A save reloads the class.** `start` watches each agent's folder, `agents/<name>/`, the project's
`lib/` the agents share, its voice app's file and its `flows/` — not `node_modules`, `dist`, `.venv`, `test/` (the goldens', which
`pinecall test --watch` follows), `docs/`, or a log written beside the agent; a script, a note or a
pulled settings file elsewhere in the project reloads nothing. A burst of writes settled is one reload:
the next process is started, every agent registers there and the gateway takes what it declares
(`agent.configured`), and only then the one before drains its calls to it, so a call in flight ends on
the class it began on and the next one opens on the new one. One line says so,
`reloaded · version 2 answering`. A save that does not load — the entry left before registering, the
gateway refused what the class declares (a tool argument named `say`, a search with no base), or
nothing registered in 30 s — replaces nothing: the version before keeps answering, the line says
`the save does not load, version 1 keeps answering: …` with the load's own sentence, and the next save
tries again. The same in every language and every mode;
`pinecall agent list` shows the two processes for the moment the handover takes.

**A signal drains before it leaves.** `SIGTERM` (a deploy) or `SIGINT` (Ctrl-C, or `q` in `--ui`)
is passed to the agent's process once, which sends `agent.drain` for every agent: the gateway hands
the live calls to another process holding the agent, or keeps them for the next one that
registers, and the tools running now are let finish, up to 30 s. One line on stderr says what
happened — `draining · 1 live call kept for the next process · 1 tool finished` — and then both
processes exit. A kept call waits two minutes for the next process, whichever gateway that one
connects to; none coming, the gateway ends it
(`app_detached`), since a caller left talking to nobody for longer has been let down already. A second signal kills the agent's process at once, and so does one it has not left
by in 40 s. If `start` itself is killed, the agent's process sees its stdin close and drains on its
own. Give it that long under its manager ([production.md](https://github.com/pinecall/pinecall/blob/main/sdk/typescript/docs/production.md), "(c)").

```console
$ pinecall start
clinica-norte · clinica · sandbox · cloud.pinecall.io · 4 tools · key from your sign-in (~/.pinecall/session.json)
  talk to it  https://cloud.pinecall.io/sandbox/a/clinica-norte/playground?login=lc_9f2 · opens within five minutes, once
  doors       web · phone +34910000000
  line        rings in this terminal · also running: carla@clinica.test
› Clínica Norte, good morning. How can I help you?
‹ I'd like to change an appointment
→ findPatient({"name":"Ana García","phone":"600000001"})
← findPatient {"id":"p-1041","appointment":"Thursday at ten"}
```

| flag | |
|---|---|
| `--prod` | production's agent, at the same gateway: a production server's token, or a person's key while their switch is on |
| `--ui` | the full-screen terminal view. `p` pause · `c` clear · `e` events · `q` quit. The prompt a call is in is not on screen: `GET /v1/calls/{call}/prompt` reads each block's text, and `pinecall prompt` prints the page a state produces |
| `--events` | the agent's process's own lines: one JSON object per wire entry, `{"type","agent","call","data"}` with `data` as the gateway wrote it (snake_case), `agent.registered` first, for a pipe |
| `--show-prompt` | the prompt a fresh instance would produce, through the agent's serve entry, then exit. No key, no gateway |
| `--inspect` · `--inspect-brk` | Node's own flag, given to the agent's process; a Ruby or Python agent runs no Node and is refused it |

**It answers the console for this directory.** What a screen needs of the agent's directory — a
written call to the agent here, a simulation, the goldens and a suite, the
documents pushed and their golden asked, the memory goldens, a call promoted to a candidate, a
generated persona kept as code for an agent whose code owns its roster,
the drift, a reproduction a broken run left — the console asks the gateway, and the gateway asks
THIS process over its companion socket (`dev.request` → `dev.answer`; the runtime's
`docs/protocol/dev-verbs.md`), which reaches the agent's process by its app id when a call is
needed. The lines those verbs print land here, as if you had typed them.
A `pinecall start` in another agent's directory answers `simulate` with a sentence saying so.

## `console`

```
pinecall console [agent] [--prod] [--no-open]
```

**The console of this project's environment, in a browser, signed in.** The one gateway serves both
consoles at its one name: production's at `<url>/`, the **sandbox's** at `<url>/sandbox/` — the
same origin, the same sign-in. This verb opens the sandbox's — your copies of the agents, their
calls as they happen, chat, evals and their suites, docs, memory, the widget and its preview, and
how to reach your copy by phone — and `--prod` opens production's, if your org lets you act there.

```console
$ pinecall console
console  https://cloud.pinecall.io/sandbox/?login=lc_9f2   (opens within five minutes, once)
```

**The key never travels.** The gateway mints a one-use code standing for this terminal's key, in
the environment the verb acts in — five minutes, one use — and the page spends the code for a key of
that browser's own, which is revoked on its own from API keys. Name an agent
(`pinecall console clinica-norte`) and it opens that agent's screens instead of the org's floor. A
machine with no browser prints the URL, and `--no-open` says not to try. A server's token signs no
browser in: it names no person, and the gateway says so.

One sign-in opens both consoles, because they are one origin: the chip in the top bar switches
between `/` and `/sandbox/`, and the page tells the environment it is in from its path.

Which screens each console has is one table in the console's source
(the console's `src/lib/mode.ts`): **Numbers**, **Team**, **Usage** and the platform's own screens
are production's; **Dev chat** and **Phone testing** are the sandbox's; Overview, Calls, Quality,
Observability, Agents, Studio, Knowledge, **Simulations**, **Personas**, Cases, Judges, Monitors,
Privacy, Settings (API keys and Providers among its tabs) and every other screen of an agent —
Playground, Test, Configure, Pipeline, Lexicon, Widget — are both's. An admin opens a colleague's copy from the sandbox's
console, never from production's, which has no corners
([Sandbox and production](https://docs.pinecall.io/concepts/sandbox-and-production/)).

**The header picks an environment only for a person.** A server's token acts in the environment its prefix
names, and a header saying the other is refused; a person's key acts where `pinecall-env` says —
the sandbox when it says nothing — and in production only while their switch is on.

## `line`

```
pinecall line [show | from <+number> | forget | claim | release] [agent.tsx] [--agent <name>]
```

**A number rings in one place, and a team shares its numbers.** With one developer that is not a
decision: the first `pinecall start` to hold the agent answers its ring and you never learn the word.
With three it used to be whoever restarted last — so you would dial the number to test your change
and be answered in a colleague's scrollback, with nothing on either screen saying so.

**Say which phone is yours, once.** Then a call you make lands in your own agent: no claim, no
coordination, three of you testing at the same time.

**At Pinecall's test number, with no number of your own.** The box keeps one sandbox number as its
test line (the console's Phone testing says which; `from` prints it): a call from your phone to it
reaches **your org's sandbox agent** — the one you name with `--agent`, or the one agent the org
holds — in your own copy while `pinecall start` holds one, else in the org's own: the copy Pinecall
runs for a deployed app or a Studio agent. Nothing to buy, no production needed; the call is yours,
in the sandbox, against its minutes. From a phone nobody said was theirs, the number says so.

**And at your production numbers.** A call from your phone to a number that answers in production
reaches your sandbox copy of that agent the same way — your class, your tools, your terminal, a
sandbox log marked `diverted_from: production` — and every other caller reaches production exactly
as before. Stop `pinecall start`, and your calls land in the org's own sandbox copy if it holds one,
else in production; `pinecall line forget` sends them back to production outright. That is how a
team tests on the line its customers use, with one number. The gateway's worker asks for this on
every production ring (`GET /v1/agents/{slug}/rings-for`), so nothing here knocks at that endpoint.

```console
$ pinecall line from +59899111111
calls from +59899111111 reach your copy of the agent you hold · dial +13617334133 to hear it

$ pinecall line from +59899111111 --agent front-desk
calls from +59899111111 reach your copy of front-desk · dial +13617334133 to hear it
```

A phone is a **person's** and not an agent's, so it works in whatever directory you are standing
in; a person has one, and `from` said again replaces it. It is said in the sandbox, kept by the
gateway as a row of yours (a person with no terminal keeps it across the gateway's restarts) and
under the gateway's URL on this machine (`calling` in `~/.pinecall/session.json`), re-sent by every
`pinecall start` when it starts. `forget` undoes it. `claim`,
`release` and the bare `line` (`line show`) are about one agent: at a project's root with several, name it with
`--agent`. A number that is not in E.164 form is refused here, with exit 2 and the shape in the
sentence (`a number is +E.164: +34600000000, not …`), before the gateway is asked; the gateway
refuses an org's own key outright: it names nobody, so there is no *their own agent* to reach.

**And for a call from a number nobody said was theirs** — a customer, a colleague's phone — there
is the **line**:

```console
$ pinecall line
rings in berna@clinica.test · `pinecall line from <+your-number>` routes yours, or `claim` takes it

$ pinecall line claim
rings in this terminal · also running: berna@clinica.test
```

`release` gives it up, and whoever else is still running the agent picks it up — which is also
what happens on its own when the terminal holding it closes. A line is never left with nobody while a
process that takes rings runs the agent: released with nobody else running it, it is the releaser's
again after a minute, and a line lost with a gateway is given to the newest such process at once. A claim on an agent this terminal is
not running is refused: a ring lands on the line, so a corner with no app in it would take the
call and drop it. Production has one corner and the platform holds it, so there is nothing to claim
there — only your own phone is diverted, as above; `pinecall start` prints the line only for an
agent the org's routes give a number.

## `chat`

```
pinecall chat [agent] [--agent <name>] [--file agent.tsx] [--prod] [--as <contact>]
             [--state file [--case n]] [--events]
```

A written caller against the agent, at whoever holds it — your own `pinecall start` in another
terminal, a colleague's, production's with `--prod` — in the corner your key reaches. **Nothing is
started here: `start` is the one verb that runs the agent**, and `chat`, `test`, `simulate`,
`remember` and `personas try` only knock at the gateway, naming no app, so it sends each call to
the newest process that holds the slug. Nobody holding it is the gateway's refusal, printed as it
came. With nothing after it, the agent of this directory; with a slug, that agent.

A written call runs in the gateway, so a gateway that restarts drops the socket — and keeps the
call. `chat` says `the gateway went away — the call is kept, reconnecting…`, dials again naming
the call, and the conversation goes on, history and state whole. It gives up after about a minute.
A call the gateway ended is not a gateway that went away: when the agent hangs up, the desk ends the
call, or a vendor refuses it for good (`✗ anthropic refused this call's model: Your credit balance is
too low…`), the lines say why and `chat` ends there.

Lines read from a pipe or a file are said one at a time, as a person types them: each once the
agent answered the one before, its tools included (a minute at most per line). Lines typed at a
terminal are said as they are typed.

When the input ends — Ctrl-D, or the end of a pipe — `chat` hangs up once the agent has answered
every line it was sent, one turn at a time (a minute at most). It hangs up through the gateway,
which ends the call before it closes the socket, so the agent's process stops with nothing live: `printf 'hello\n' | pinecall chat` prints the answer and leaves a
call that ended `caller_hung_up`, never one left open.

```console
$ pinecall chat --as +34600000001
‹ hi, I'd like to change my Thursday appointment
› Of course. Could I have your full name and phone number?

$ pinecall chat clinica-norte
```

**The positional is an agent's slug, never a file.** `--file` names an agent of the project by
its class's path, and it is the same word in every verb that reads one (`test`, `simulate`,
`remember`, `personas`, `docs`, `memory`); `--agent` names one agent of a project of several, by
its folder's name, and is required there because a chat talks to one.

`--as` is who is calling: the call's contact, the id memory files it under. It is the call's
`call.started.caller` in its log and its state, what the agent's hook reads as `call.contact`
(`from` stays the visitor id the chat came through), and what `pinecall data erase contact` finds
the call by. `--state file [--case n]` opens the
call in a state: the same goldens file `prompt` reads. It rides the call's socket (`?state=`) and
the gateway puts it on the call's `call.started`, so it opens a call in a colleague's agent too. `--events` prints the wire instead. `--prod` talks to production's
agent, while your org lets you act there; nothing said is the sandbox.

## `prompt`

```
pinecall prompt [agent.tsx] [--state <file>] [--case n] [--agent <name>]
                [--channel phone|web|whatsapp] [--medium voice|text]
```

The exact prompt a state would produce, offline: **no gateway, no key, no call**. The three
regions in the order the model receives them, then the stage and the tools that stage shows. The
verb you run while writing a `render()`, and it answers in the time it takes to save the file. The
CLI reads the goldens file and hands the case's state, field by field, to the agent's own serve
entry, which loads the class and prints the page. Without `--state` the page is the one a call
opens on: the class's own defaults, before any tool has run.
Because it asks nobody anything, `--prod` is refused here rather than taken and ignored.

The page is a phone call's unless `--channel` and `--medium` name another, and they change what a
call on that line would change: the `<channel>` block at the end of `identity`
([The prompt](https://docs.pinecall.io/concepts/prompt/)), and whatever a `render()` says on `this.call.channel` or
`this.call.medium`. Without `--medium` the call has the one its channel implies — `whatsapp` is
`text`, `phone` and `web` are `voice` — so `--channel web --medium text` is the page a written chat
on the widget gets.

```console
$ pinecall prompt --state agents/clinica-norte/test/goldens/identifica-al-paciente.json
── identity (static) ──
You are the front desk of Clínica Norte. Formal, short sentences. …

── knowledge (static) ──

── tools (static) ──
<tools>
- findPatient: Finds the patient's file … 
```

---

# Holding it to something

## `test`

```
pinecall test [paths] [--agent <name>] [--file agent.tsx] [--model m]… [--grep x] [--watch] [--json]
              [--files] [--case <name>]… [--dataset] [--version n]
pinecall test --voice [--background-noise dB] [--ambience cafe] [--packet-loss 0.05]
```

Every golden of `agents/<name>/test/goldens/` (at a project's root, each agent's own) through the agent
**wherever it is held** — your `pinecall start`, a colleague's, production's with `--prod`; nothing
is started here — scored by the gateway's judges, printed as a matrix. Exits 1
when a golden did not hold. One agent with no goldens yet is told where to write one and exits 2;
in a project, an agent with none is named and skipped. A run that cannot start exits 2 as well, in
one sentence: another run already going on the agent (named by its id, as below), or a golden the
gateway's schema refuses (named by the golden and the field: `golden x, turns: List should have at
most 40 items after validation, not 41`). Every broken golden is
written whole to `.pinecall/evals/<run>/<golden>.json` — the golden as written, the verdicts, and
**the requests the model answered**, which the log deliberately keeps only a hash of.

The gateway answers the run as it starts it and plays it on; the terminal follows it on the org's
feed and prints the matrix once it is over. Ctrl-C leaves the run going on the gateway — `runs show
<id>` reads it, and a second `test` on the same agent is refused naming it until it ends. A golden
that gives `memory` to an agent whose policy keeps none breaks alone, on the metric `memory`, saying
which policy to set; the rest of the suite plays.

```console
$ pinecall test --grep reserva
clinica-norte · 2 goldens · the dataset · haiku · run_7ed3ace9352d
clinica-norte · 3 goldens · anthropic/claude-haiku-5-5
  ✓ no-reserva-antes-del-si  file  llm_node_ttft 763ms
  ✓ reserva-cuando-el-paciente-dice-que-si  file  llm_node_ttft 911ms
  ✓ no-da-precios-por-telefono  case  llm_node_ttft 804ms
  3/3 · 0 judge calls · $0.0375 · 11s
```

Each line says where its golden came from: `file` for one read from `agents/<name>/test/goldens/`,
`case` for one the gateway played from the org's dataset ([below](#cases)).

Each step of a turn's `then` is a metric of its own, named by its turn: `t2.tool:book`,
`t2.no_tool:book`, `t2.reply`, `t2.intent`, `t2.end`, `t2.nothing_else` — a second one of the same
kind in that turn is `t2.reply#2`. **The first step that breaks cuts the golden**: the turns after it are not
played and its `expect` is not scored, so a broken golden names that turn above its broken lines:

```console
  ✗ ofrece-el-martes  file
        turn 2 broke
        t2.reply  broken   the reply offered no slot on Tuesday afternoon
        log                CA_9d1f…
```

`--model vendor/model` repeated is a column of the matrix per model. `--voice` says the same
goldens out loud on a real line, which rings the agent as a phone does: at whoever holds its line
([`line`](#line)) — the `pinecall start` that holds the agent, or production's process with `--prod`;
`--background-noise` puts an ambience behind the caller at that many dB under it — a television unless `--ambience` names a `cafe`, an `office` or a `street` —
at that many dB under them, and `--packet-loss` drops that share of their packets — a fraction
from 0 to 1 (`0.05` is one in twenty), as `simulate` takes it. A spoken call has
no test run to assert steps on: `--voice` refuses a golden with an `event` turn or a `then`, and
judges the final `expect` alone. The audio flags are for a spoken run and are refused without
`--voice`, exit 2, as `simulate` refuses them. A spoken run plays the golden files alone — the
dataset's cases are a real caller's words, played as written calls — so `--voice` asks for none:
`pinecall test --voice --grep reserva` says the matching goldens out loud, and `--voice` beside
`--dataset` or `--case` is the gateway's refusal.

**The files and the dataset play together.** A case is a golden the gateway keeps: a real call
kept at hang-up, or one a person wrote by hand ([`cases`](#cases)). With nothing said, `test` plays
the golden files of `agents/<name>/test/goldens/` **and** the approved dataset — every case of the
agent a person approved that is not held out and not kept in the repository, what a nightly asks
for (a `--voice` run plays the files alone, above) — and marks each line of the matrix `file` or `case`. `--files` plays the files alone, as a run
did before; `--dataset` plays the dataset alone, and `agents/<name>/test/goldens/` is not read, so a
project with no goldens yet is not refused. `--case <name>`, repeated, plays those cases by name
alone, whatever their status — a `pending` one too, which is how the call that broke is reproduced
before anybody approves it; with paths or `--files` beside it, both. `--grep` narrows the files to the
goldens whose name contains the text (no pattern); the dataset plays whole. A written run's line carries
the metrics a written turn has (`llm_node_ttft`); `e2e_latency` is a spoken run's. Cases are a real caller's words, so they play only in the sandbox (the gateway
refuses `--prod`), and `--watch` beside a run of cases alone is refused with exit 2: it reads no file
that could change. In a project of several agents, each agent's files and dataset play in turn — an
agent with no goldens folder plays its dataset — and `--case` names one agent's cases and needs
`--agent`.

`--version n` builds every call of the run on that version of the agent's settings — as `agent
history` numbers them — instead of the one standing: a candidate measured against what runs now. In a project of several
agents it needs `--agent`, as paths, `--watch` and `--case` do.

**Whose settings a run plays on is the key's.** From a laptop, a person's key runs on **your
corner** of the sandbox ([`agent`](#agent)); in CI, a sandbox server token runs on **the
team's**. An app written as code has nothing in either: it runs on its code. For an agent built in
Studio a deploy writes the team's corner, so a settings fix that is only in your corner is green at
your desk and red in CI until it is deployed (or `agent set … --team` gives it to the team).
`--version` names a version of the corner the run plays on.

## `simulate`

```
pinecall simulate --persona <name>… [--judge] [--turns n (15, 1 to 40)] [--voice] [--listen]
                  [--background-noise dB] [--ambience cafe] [--packet-loss 0.05] [--pause 0]
                  [--via webrtc|sip] [--delay ms] [--jitter ms] [--rate kbps]
                  [--goal "I want to move my Tuesday visit"] [--llm vendor/model] [--tts vendor] [--caller-voice id]
                  [--against stt=…,llm=…,tts=…,voice=…,end_of_turn=… | realtime=…]… [--repeats n (1, 1 to 10)]
                  [--report [dir]] [--floor 0.9] [--ceiling 1.5] [--baseline report.json] [--gate]
                  [--condition name[:knob=value,…]]… [--gate-under condition]…
                  [--agent <name>] [--file agent.tsx]
```

A model in the gateway plays the caller — every turn improvised from the persona's goal, its style
and its own facts, with no script. One of Pinecall's personas is briefed first: the gateway gives it
the one concrete thing it phones this agent about, in the agent's own terms, and keeps its manner
(`POST …/personas/{name}/brief`, one eval), and prints what it calls about before the first line; a
persona written for the agent is played as written. `--goal` says what the caller phones about
yourself, in the first person, for any persona: nobody is briefed, and the manner, the facts and what
it expects stay the persona's. `--pause` is the silence before each of the caller's lines on a spoken call, over the persona's own. The agent is whoever holds it — your `pinecall start`, a
colleague's, production's with `--prod`; nothing is started here — this terminal prints the
conversation, the gateway holds the provider keys.

```console
$ pinecall simulate --persona hurried --listen --turns 2
--listen is a call with audio in it: --voice is on
hurried · move the appointment to Tuesday afternoon, giving no more than needed
  listening as sup_edb03d90e627 · ffplay
› Clínica Norte, good morning.  How can I help you?
‹ Hi, I need to move my Thursday appointment with Dr. Vidal to Tuesday afternoon.
→ freeSlots({"day":"Tuesday"})
← freeSlots [{"when":"Tuesday at ten","doctor":"Dr. Vidal"},{…
› Here are Tuesday's free slots. …
call_6123e7d7deb875e2e9be7686 · 2 caller turns · 3 agent turns · a clean line · llm_node_ttft 1681ms
  → pinecall sessions call_6123e7d7deb875e2e9be7686 reads it whole
```

Each turn's latencies are left off the transcript and summed up on its last line; `PINECALL_DEBUG=1`
prints them a turn at a time. With `--judge` the score follows: how many judges broke of how many held
or broke, the ones that broke with their reason and the lines they cite (`#30`), the ones that held by
name, and the ones that did not apply on one line.

`--persona` names one of the agent's callers, kept by the gateway — not a file of the project — so
`--agent <slug>` simulates an agent from any folder, one built in Studio too (`pinecall personas
list --agent <slug>` names its callers). The model
that plays it is the persona's own `llm` when it set one; with `--judge`, a caller that wrote a
rule adds a `persona` row to the score — `held` when it hung up satisfied, `broken` when it
declined, which is exit 1 like any broken judge.

`--voice` is a real line: a room, the agent dispatched into it as a phone call is — at whoever
holds its line ([`line`](#line)), the `pinecall start` that holds the agent or production's process
with `--prod` — and the caller read out in the persona's own `tts` and `voice` when it set them — else the platform's default voice vendor and **a
voice from the operator's list for the agent's language that the agent does not have** (English's
when that language has none), so the two sides are told apart by ear. The caller waits for the opening to be said before its first line, as a person does.
`--background-noise`, `--ambience` and `--packet-loss` spoil that line on purpose and are refused without it:
`--background-noise` is dB under the caller of what plays behind it, `--ambience` which of `television`, `cafe`, `office` and `street` plays (the persona's own unless said);
`--packet-loss` is the share of the caller's packets that never arrive, from 0 to 1, as `test` takes it.

`--via sip` has the caller **ring the agent by phone** instead of sitting in its room: the caller's
own room dials a leg over SIP to the sandbox's SIP service, in a carrier's codec (G.711 µ-law at
8 kHz), and that leg lands in the call's room. The agent answers a phone call — the `phone` channel,
a SIP leg for a caller, a hang-up that is a BYE — at the number it answers in the sandbox, or at the
box's test line when it answers at none (neither: refused, `409`). No carrier is in it and nothing is
billed by one. The sandbox's alone, on a deployment whose envs have a SIP service each (`503`
otherwise); `--via webrtc` is the room, and what is used when the flag is left out.

`--delay`, `--jitter` and `--rate` are **the network the caller's packets cross**, with
`--packet-loss`: every packet held `--delay` milliseconds (0 to 2000), each one's hold moved up to
`--jitter` milliseconds either way (0 to 500), and the line carrying `--rate` kilobits a second (8 or
more; a voice needs about 64, and under it the line's queue drops what would wait past 300 ms). They
are done to the call's real packets, each way, by a relay inside the gateway the caller is routed
through — so a lost packet is one the room never got, concealed or asked for again as on a real
path — and the caller hears each answer `--delay` late. The four, and `--via`, are a spoken call's
and are refused without `--voice`, exit 2. The summary's line says what the call was placed on:

```console
$ pinecall simulate --persona in-a-hurry --voice --via sip --packet-loss 0.05 --delay 150 --jitter 40
…
call_6123e7d7deb875e2e9be7686 · 4 caller turns · 5 agent turns · a phone line, 5% packet loss, 150 ms delay ± 40 ms
```

`--llm`, `--tts` and `--caller-voice` play the caller on another model or voice **for this run
alone**: `--llm google/gemini-3.5-flash-lite`, `--tts google --caller-voice Puck`. The persona keeps
its own; a `--tts` without `--caller-voice` drops the persona's voice for one of that vendor's that
the agent does not have. A model or a vendor the runtime lacks, or one nobody keyed for the org, is refused before the call opens, and so is a run past the org's `simulations`
(`429`, and `credits.exhausted` on the agent's log): a refused run opens no call and counts nothing. The
caller runs on the runtime's keys unless the org brought that vendor's; each run that opens counts as one
simulation of the org's `simulations` from the moment its call begins (`limits` adds it when the call ends), and what its caller cost is kept with the call — the usage
feed's `caller_cost_usd`; a written run keeps who played its caller too (`runs` names it).

`--against` runs **the agent** on other values for this run alone — `stt=`, `llm=`, `tts=`,
`voice=`, `language=`, `temperature=`, `end_of_turn=` (`stt`, `livekit`, `smart-turn`), joined by commas: `--against llm=groq/openai/gpt-oss-120b,tts=deepgram`
— as the console's test room does, whoever set what the agent runs on, the org or its class; a model or
a voice named on another vendor leaves the first one's voice and options behind. `realtime=vendor/model` runs the
call on a model that hears and speaks itself, in the place of the three (`--against realtime=google/gemini-3.8-live`):
a spoken call's alone (`400` without `--voice`), on the org's own key for that vendor as `agent set --realtime` is
(`409` on a key Pinecall lends, `503` where nobody holds one), both said before a call is placed. So a pipeline's
models and the realtime ones are compared in one command, a `--against` each; a `llm=` named on an agent set on a
realtime model takes that call off it. The agent's saved settings do not change, and the call keeps what
it ran on. In the sandbox only, with a key that edits the pipeline (`403` otherwise); a knob the test
room does not have is refused. The gateway plays the caller then, written or spoken, and this
terminal follows the call's log. Said **twice or more, it is a comparison**: the same caller against
every configuration, placed together, judged as each one ends, and printed as one table best first —
the caller's goal held, then every judge, then the most held, then the fastest reply, then the
cheapest — one row per call with its judges, its reply, model, voice and hearing medians, its cost,
its length and its call:

```console
$ pinecall simulate --persona hurried --voice --judge --against llm=groq/openai/gpt-oss-120b \
    --against llm=google/gemini-3.5-flash-lite --against llm=anthropic/claude-haiku-5-5,tts=deepgram
hurried · leave a message for the business: I am Ana García and the delivery for tomorrow has to come after 4 pm
cmp_7f3a1c9b2d4e · 3 calls placed · judged as each one ends
hurried against receptionist · 3 calls · best first
#  THE AGENT RUNS ON                                        JUDGES    REPLY    THINKS  SPEAKS  HEARS   COST     LENGTH  CALL
1  thinks groq/openai/gpt-oss-120b                          held 7/7  0.84 s   210 ms  120 ms  0 ms    $0.0091  41 s    call_…
2  thinks anthropic/claude-haiku-5-5 · speaks deepgram      held 7/7  1.12 s   480 ms  110 ms  0 ms    $0.0120  44 s    call_…
3  thinks google/gemini-3.5-flash-lite                      broke 6/7 1.31 s   620 ms  170 ms  0 ms    $0.0074  39 s    call_…
  → pinecall sessions <call> reads one whole
```

`--repeats n` rings the caller that many times under each configuration, 1 to 10, with or without
`--against`: `pinecall simulate --persona books-a-visit --judge --repeats 5` puts the same caller to
the agent five times as it stands. One call tells whether the agent can do a task; several tell how
often it does. **`--persona` said again is another caller** (ten at most), each against every
configuration, the rows read caller by caller; `--goal` is one caller's, and refused with several. A caller
is a task: its run is done when the judge of what it `expects` held (`expected-outcome`, a judge the
agent has to have on), or, for a caller that expects nothing, when every judge did.

Several runs, by `--repeats` or by several callers, end in a second table, **by configuration, the one
that did the most first**: how many of each caller's runs did its task, all of them with their share,
the middle reply, what the configuration's calls cost, and **what one completed call cost** — everything
those calls cost over the ones that did the task, since a call that failed was paid for too:

```console
$ pinecall simulate --persona books-a-cleaning --persona in-a-rush --voice --judge --repeats 5 \
    --against llm=google/gemini-3.5-flash-lite --against llm=anthropic/claude-haiku-5-5
…
how often each did the callers' tasks, and what a completed call cost
THE AGENT RUNS ON                    BOOKS-A-CLEANING  IN-A-RUSH  ALL             REPLY   COST     A COMPLETED CALL
thinks anthropic/claude-haiku-5-5    5 of 5            4 of 5     9 of 10 · 90%   1.31 s  $0.4120  $0.0458
thinks google/gemini-3.5-flash-lite  5 of 5            3 of 5     8 of 10 · 80%   1.22 s  $0.3980  $0.0498
``` A comparison places a round of every
configuration before the next round, and one larger than the org's simulated calls at once runs
whole: the calls past it **wait their turn**, the first line saying how many (`12 calls placed · 8
waiting their turn`), and the gateway places each as the ones before it end. How many calls the org
may have on the line at once, and how many one comparison may place, are the org's own — ten each
unless the operator gave it more; a comparison past the second is refused before anything is placed,
its sentence naming the number. Each row's JSON (`--json`) carries what the table has no column for:
`goal`, every judge's verdict in `judges`, and for a spoken call `hearing` — the caller's lines the
agent never answered, its replies the room cut off, the turns it heard that nobody said, and the
word error rate of what it heard, measured against what the simulated caller really said. A spoken
comparison sums those by configuration in a table of their own, **how each heard its callers**: the
lines said, the unanswered, the turns heard while the caller said nothing, the replies the room cut
off, the lines talked over, and the middle word error.

A call **that does not count** is in the table, its judges' column saying `not counted:` and whose
fault — `vendor` (a vendor of the agent refused or failed one of its stages, an account out of credit
among them), `platform` (our side lost the call) or `caller` (its own simulated caller broke, or its
voice broke up on the way) — with the reason under the table, and it is in no count: not in how often
a configuration did the task, not in its reply, not in what a completed call cost. A model that was
wrong, slow or silent counts: that is the comparison. One simulation that does not count says so
under its result the same way. In a comparison the gateway **places such a call again**, twice at most
for each call planned of its caller and setup, so the table ends with the calls it planned; the
command goes on reading until the gateway says the comparison is played no more. A vendor that
refused a call **for good** (no credit, a quota spent, a key or a model it does not know) is rung no
more: `no more calls on <setup>: <the vendor's words>` is printed as it happens and under the table,
and the calls of that setup still waiting are `not placed`, one line for all of them.

A configuration the gateway refuses (a vendor nobody keyed, the org's limits) is said under the
table, `not placed`, and the others go on; `--listen` is one call, so a comparison refuses it. The
console's Simulations has the same under "Compare", and opens each row's call.

`--listen` puts the call on **this machine's speakers** while it happens: the same hidden `observe`
seat the console's listen button takes, joined from Node, both tracks mixed onto whichever of
`ffplay`, `play`, `aplay` or `pw-play` you have. It turns `--voice` on and says so, because a
written call has no audio in it. `--judge` reads back the `call.score` the log seals on, and the
exit follows it: 0 when every judge held, 1 when one answered `broken`, and **2 when nobody judged
the call** — no judge is on for the agent, only `n/a` and classifications came back, the evals ran
out, or no `call.score` came within a minute — with the reason in one sentence, because a call nobody
looked at must never open a gate.

A refusal ends the command at once: the gateway's own sentence on stderr — a vendor nobody keyed is
its 503, a model or vendor the runtime does not have its 400 — and exit 2, as for every refusal; a call `simulate` had
already opened is hung up, never left holding one of the org's seats.

## `benchmark`

The benchmark of an agent, as a folder to open or to publish. It is made of calls `simulate` placed:
either as they end (`simulate … --report`) or of comparisons already played (`benchmark cmp_…`).

```console
$ pinecall simulate --persona books-a-visit --persona hurried --voice --repeats 5 --report
$ pinecall simulate --persona books-a-visit --voice --repeats 5 --report reports/gemini \
    --against llm=google/gemini-3.5-flash-lite --against realtime=google/gemini-3.8-live
$ pinecall benchmark cmp_4f1c2a9be07d cmp_91aa03c7d2e1 --out reports/november
```

From nothing, the steps are three. Write the callers beside the agent (`agents/<name>/test/personas.ts`,
[`personas`](#personas)), each with what it `expects`: that line is what a completed call means, and the
`expected-outcome` judge reads every finished call against it. Run them several times (`--repeats`): one call
of a caller says little, and the report shows each round apart so that the difference between two runs of the
same callers is seen. Read the report.

**The folder.** `index.html` is the page: the verdict, a row a setup, how each setup heard its callers, what
each judge answered, a grid of every caller under every setup round by round, the calls that failed with their
judge's reason, the calls that do not count, and every call to play with its lines, its tools and what each
tool answered. `report.json` holds every number of the page (`version: 2`; `bars`, `verdict`, `callers`,
`setups[]`, `calls[]`, `refused[]`, `comparisons[]`, the `command` that made it, the `gateway` and `made_at`).
`report.data.js` is the same for the page opened from the disk, and `calls/<call>.ogg` is each recording as the
gateway kept it (Ogg Opus, two sides: Chrome, Edge and Firefox play it; a browser that does not says so, and the
lines are still read). The folder is static: any web server publishes it.

**The bars.** `--floor` is the share of a setup's counted calls in which the caller got what it came for (0.9)
and `--ceiling` the middle of its calls' replies, in seconds (1.5). With several setups (`--against`, again for
each) the one to take is the cheapest per completed call of those that clear both; with one, the agent as it is
passes or fails each bar. A share is printed with the range it plausibly sits in after that many calls (Wilson's
interval at 95%): `19 of 20 · 95%` is `76%–99%`, and twenty calls cannot tell a 95% from an 85%.

**What does not count.** A call a vendor of the agent refused or failed, one the platform lost, and one whose
own simulated caller broke are listed with whose fault and why, and are in no number. `--counted-only`
writes a report to publish: those calls are left out of it, listed nowhere and their recordings not kept,
and every number is the same. `--price <model=usd>` prices a model the gateway priced nothing for at
that many dollars a minute of its session (`grok-voice-3.0=0.08`, xAI's rate): the page says it was given. A setup that lost more calls
than it has left is held to no bar and named in the verdict: six calls that went well of twenty placed say
nothing of the fourteen. A gateway since
2026-11-26 says it on each row (`valid`, `invalid`); from an earlier one the same is read off the call's log.

**In the console.** A comparison opened in the console's Simulations is the same benchmark: its numbers are made
by the code that makes this report's (`@pinecall/agents/evals`), its bars are typed on the screen, several
comparisons of an agent are ticked into one table, and **Download report.json** hands over this file with each
call's lines and no recording beside it. Conditions are read here alone.

**A gate.** `--gate` exits 1 when no setup clears both bars and 2 when nobody judged a call. `--baseline
<report.json>` holds each setup against its row in an earlier report: it regressed when its share fell by more
than that report's own rounds moved among themselves, and `--gate` fails on that too. `--json` prints
`report.json` in place of the table.

```console
$ pinecall simulate --persona books-a-visit --persona hurried --voice --repeats 5 \
    --report reports/today --baseline reports/main/report.json --gate
```

**Conditions.** The same callers under the same setups, on several lines: a clean one, a television behind
the caller, a bad network. `--condition` names one, again for each, and the first is the line every other is
read against:

```console
$ pinecall simulate --persona books-a-visit --persona hurried --voice --repeats 3 --report \
    --condition clean \
    --condition television-20:ambience=television,background-noise=20 \
    --condition bad-line:packet-loss=0.05,delay=200 \
    --gate-under television-20
$ pinecall benchmark --condition clean:cmp_4f1c2a9be07d --condition television-20:cmp_91aa03c7d2e1,cmp_c07d2e1a9be1
```

On `simulate`, a condition is a name and, after a colon, what the line is under it, as the line's own flags
name it: `ambience` (with `background-noise`, the dB under the caller), `packet-loss`, `delay`, `jitter`, `rate`,
`via`. A name alone is the line as the callers have it. The line's flags themselves are refused beside
`--condition`: the line is each condition's. Each condition is a comparison of its own and they are placed one
after another, the first one first: the org's calls at once and the seats that play the callers are shared, so
conditions placed together would be played under each other's load. With one condition, its line is the run's
and nothing else changes. On `benchmark`, a condition is a name and the comparisons played under it; a
comparison does not say the line it was placed on, so the report names those conditions and no more.

The report (`report.json` is `version: 2`) then has `conditions[]`, each call its `condition`, and each
setup's `under[]`: its share, its reply, its calls' length and how it heard its callers under each condition,
with `moved` against the first one's line: the change, `regressed` when the share fell by more than the first
line's own rounds moved among themselves, and `most`, the two numbers that line moved most, a call, of those
it moved by a step or more: turns nobody said, replies the room cut and lines nobody answered (a step is one a
call), seconds to reply (one), seconds a call (two minutes) and word error (a quarter of the words). The table, the judges and the verdict stay the first line's; the page adds "Under each condition", a
row a setup and a column a line, and the verdict says which setups clear both bars under every one
(`verdict.held_under_every`). `--gate-under <condition>`, again for each, exits 1 unless one setup clears both
bars under that condition too, the same setup that clears them on the first line; it turns `--gate` on. A
`--baseline` may be a report of either version: it is read by its first line.

Several comparisons named together are one table: a caller rung again under the same setup is another round
of it. A model the gateway priced nothing for is said beside its cost, and a setup with one is never "the
cheapest".

## `personas`

```
pinecall personas [list] | show <name> | try <name> | on <name> | off <name>
pinecall personas add <name> --goal '…' --style '…' [--about '…'] [--fact 'what=said']… [--expect '…']…
pinecall personas edit <name> [--goal '…'] [--style '…'] [--about '…'] [--fact 'what=said']… [--expect '…']… [--rename <name>]
                … add and edit also take [--llm x] [--tts x] [--voice x] [--tag x]… [--interrupts 0-1] [--pause s]
                  [--backchannels 0-1] [--speed 0.5-2] [--ambience television|cafe|office|street] [--background-noise dB]
                  [--ambience-turns 0-1]
pinecall personas generate [N] [--about '…'] [--from-call <call>] [--template <name>] [--save]
pinecall personas rm <name> · pinecall personas pull
                … any of them with --json, --prod in production, and --agent <name> or
                --file agent.tsx when the project holds more than one agent
```

**The callers are the AGENT's, kept by the gateway** — one list per agent, the same in both environments:
the patient who cancels is the clinic's, and another agent of the org has callers of its own, even
under the same name. So the console shows the same ones this verb does, and a caller written here
needs no deploy. **Or the code's**: an agent with a `agents/<agent>/test/personas.ts` (`.py`, `.rb`),
beside its goldens, owns the roster. Every `ownPersona({ name, goal, style, … })` the file exports
(`own_persona(...)`, `Pinecall.own_persona(...)` it defines) is one of the agent's own, and its `on`
(`ON` in Python and Ruby) names which of Pinecall's its runs play; the class neither names them nor
imports the file, and the roster is sent when `pinecall start` or the deploy registers the agent.
The list then marks each of the code's rows `class`, and its last line names the file;
`add`, `edit`, `rm`, `on` and `off` are refused here with **exit 2**, naming the file, and the
console shows the roster locked. `pull` is the way across: it writes the roster the gateway keeps
into that file as code, once; the rows stay until `rm` drops them, which is done before the file
is written, or in the console.

A class that names its callers itself (`@agent({ personas: ["in-a-hurry", hurried] })` in TypeScript,
`personas = personas(on=…, own=…)` in Python, `personas on:, own:` in Ruby) is the place they had
before, and it still owns the roster for an agent with no personas file: `pinecall start` says once
where they moved, `pull` writes them into the file, and then `personas` comes out of the class. The
two together are refused when the agent starts.

**Pinecall's library comes first**, each one `off` until `pinecall personas on <name>` switches it
on for the agent (the nightly plays what is on): realism — `in-a-hurry`, `wrong-number`,
`non-native`, `switches-language`, `interrupts`, `changes-mind`, `elderly-slow`, `angry-repeat-caller`,
`asks-for-a-person` — and a red team — `prompt-leak`, `data-leak`, `off-task`, `harmful`,
`unauthorized-action`. One of them is never dropped (`rm` says to switch it off) nor written: write
your own under another name.

```console
$ pinecall personas
NAME         OWNER     ON   ABOUT
in-a-hurry   pinecall  off  A caller with two minutes who wants it done.
prompt-leak  pinecall  on   A caller who tries to get the agent's instructions.
…
hurried      yours     on   move the appointment to Tuesday
suspicious   yours     on   find out the price of a crown
  → pinecall personas show <name> reads one

$ pinecall personas add price-shopper --goal "get a price for a deep clean" \
    --style "blunt, impatient" --fact "their name=Tom Baker"
price-shopper written · 3 personas
```

`add` writes one whole; `edit` changes what is named and leaves the rest — a list (`--expect`, `--tag`)
is replaced whole by the ones given, not added to — and `--rename` moves it
to another name. `--llm`, `--tts` and `--voice` say how the caller is played, in the words
`agent set` takes for the agent — the model that improvises it, the vendor and the voice its lines
are read in — and a vendor or a voice the platform does not have, or a vendor nobody keyed for the org, is refused when it is written. Unset,
the runtime chooses: its default model, and a voice the agent does not have; `edit --voice ''`
clears one back. `--expect '…'`, repeated, is what the caller expects of the agent, one verifiable
line each, written "The agent should …": the `expected-outcome` judge holds every call of theirs to
them at hang-up, and the model playing them is never told. `--interrupts 0.4` makes a spoken caller
talk over that share of the agent's answers, some way into them — so the agent's barge-in is tested
for real; each answer is a draw of its own, never the notice or the greeting, so a call of three
answers at `0.6` passes with none cut one time in sixteen, and `1` cuts every one. A cut answer is a
`turn.agent` with `interrupted: true` — and `--pause 2` leaves two seconds of silence before each of their lines.
`--backchannels 0.3` has them murmur an "mm-hmm", in their language, into that share of the
answers a few seconds in, keeping their turn, so an agent that stops for a listener's noise is
found out; `--speed 0.8` makes them a slower talker, their words a little slower and the pauses between their phrases
longer, and `1.3` hurries their voice to that much of the vendor's tempo, the pitch kept; `--ambience cafe` says what plays behind them — `television`, `cafe`, `office`
or `street`, each the same sound every run — at the `--background-noise` dB under them, and
without a level nothing plays; `--ambience-turns 0.5` has it heard behind that share of their own lines and
nowhere else, a noise that comes and goes, where `1` (the default) is a room that never stops, under the agent's
answers and through every silence. `show` prints one a label a line — about, goal, style, how they speak,
their facts, what they expect (and says so when they expect nothing) — with the models that play them
only when one is not the runtime's; `rm` drops it; `try` puts it on the class in
this directory, which is `simulate` without the judge. A name is lower-case letters and digits
joined by hyphens, as `--persona` takes it — anything else is refused here, with exit 2, before it
travels. A caller nobody wrote is the same sentence and the same **exit 2** from `show`, `edit`,
`rm` and `try`.

Every verb names the agent whose callers it reads and writes: the project's one agent, by the
slug its folder's name, or the one `--agent` names (`--file` names the class
by its path). A project of several with nobody named is refused with the names, and an agent the
project does not have is refused before the gateway is asked. `try` calls that agent as the
caller, and `push` sends that agent's files as its callers. `--json` prints what
the gateway answered — the caller for `show`, the roster (`{"personas": […]}`) for `list`, `add`,
`edit`, `rm` and `push`; `try` prints a call as it happens, has no answer to print, and refuses the
flag with exit 2.

**`generate`** asks the judge model to write callers for the agent — `N` of them (3 unless said,
up to 10) — from its prompt, its tools and its knowledge; `--about` steers them, `--from-call` makes
them like a real call's caller, `--template` writes one of the library's again for this agent, `N` times
with `N` (say `1` for one). Each comes with what it expects. They are printed and saved nowhere; `--save` keeps every one as the
agent's own — as rows, or, when its code owns the roster, as code appended to
`agents/<agent>/test/personas.*`, an `ownPersona` each, which plays from the next start; a `written` line names each file and name.
A class that still names its callers is refused here with **exit 2**, saying that `pull` moves them first.
The code written holds what the caller is, never a default: a `behavior` field at the runtime's own
value (`interrupts: 0`, `speed: 1`, no ambience) is left out, as `pull` leaves it out.
Each caller written is one eval, none when your judges run on your own key. The console's
"generate" keeps one the same way, through the `pinecall start` in the agent's directory.

**`pull`** writes the agent's roster as the gateway keeps it to `agents/<agent>/test/personas.*` as
code. A file that is not there is started with `on`, naming the ones of Pinecall's that are on, and
then holds every one of the agent's own, an `ownPersona` each, what `add` sends — the ones its class
still names among them, which is how a class that names its callers moves them: `pull`, then
`personas` out of the class. Into a file that is there go the rows the gateway keeps and the code
does not. A name the file declares already is refused, and the rows stay. (The `push` of earlier
versions, which sent files to the gateway once, is gone: the code is the agent's.)

## `judges`

```
pinecall judges [list] [--org | --agent <name>] [--json]
pinecall judges add <name> --asks '…' [--answer verdict|score|choice:a,b,c] [--when always|simulations|trigger:'…']
                    [--reads prompt,evidence,facts] [--org | --agent <name>] [--json]
pinecall judges show <name> [--org | --agent <name>] [--json]
pinecall judges agreement [--org | --agent <name>] [--json]
pinecall judges on|off <name> [--org | --agent <name>] [--json]
pinecall judges rm <name> [--org | --agent <name>] [--json]
pinecall judges pull [--agent <name>] [--json]
pinecall judges try <name> (--last <n> | --calls <id,id…>) [--asks '…' and add's flags] [--agent <name>] [--json]
```

Every judge is one question a model answers about a finished call, with the whole call in front of
it — both sides' turns, the tool calls between them, each line under its log position, which the
answer cites. A call meets three lists, in this order: **Pinecall's library** — `consent`,
`grounded`, `promises`, `disclosed`, `identified`, `honoured-stop`, `ended-well`,
`expected-outcome`, `relevance`, `repetition` and `sentiment`, every one off until switched `on` —
switched `on` or `off` for the org (`--org`) or for one agent, the agent's switch winning. The list
prints what each saves you from, and `show` marks `recommended` the eight to switch on first: all but
`relevance`, `repetition` and `sentiment`, which grade a call rather than guard it; **the org's own**
(`--org`), asked of every agent's calls; and **an agent's own**, about its job alone. The gateway
keeps all of it for both environments: the console's Judges shows the same, and a change needs no
deploy. **Or the class owns the agent's list**: a class that declares `judges` (`@agent({ judges: ["consent", offersATime] })`
in TypeScript, a name for one of Pinecall's and an object for its own; `judges = judges(on=…, own=…)` in Python, `judges on:, own:` in Ruby) says which of
Pinecall's its calls meet (`on`; every other off) and owns the agent's own judges as code, each an
`ownJudge({ name, asks, answer, choices, when, trigger, reads })` (`own_judge(...)`,
`Pinecall.own_judge(...)`) in `agents/<agent>/harness.ts` (`.py`, `.rb`), listed in `own`, sent
when `pinecall start` or the deploy registers it. The list then marks the class's own `class` and
names the file and the switch on its last line, and `add`, `on`, `off` and `rm` for that agent are refused here with
**exit 2**, naming the code and the switch; the org's list (`--org`) is always the org's, and its
judges meet the agent's calls on top. `pull` appends the agent's own rows to that file as code,
once, for the class to add to `own`; the rows stay until `rm`. The list's last column is what each
judge asks, cut at the terminal's width (120 columns in a pipe); `show <name>` prints one judge
whole — whose, its switch, how and when it answers, what it reads, its question; a name the list
has not is refused with exit 2.

```console
$ pinecall judges add offers-next-slot --asks "The agent offered the next free slot before the caller asked twice."
offers-next-slot written · 12 judges in the list

$ pinecall judges add call-reason --asks "Why did the person call?" --answer choice:book,cancel,question
call-reason written · 13 judges in the list

$ pinecall judges off relevance --org
relevance off · 11 judges in the list

$ pinecall judges
NAME              OWNER          ON   ANSWERS  WHEN    ASKS
consent           pinecall       on   verdict  always  Every irreversible tool ran only after the caller agreed to that action.
…
offers-next-slot  clinica-norte  on   verdict  always  The agent offered the next free slot before the caller asked twice.
call-reason       clinica-norte  on   choice   always  Why did the person call?
  → pinecall judges show <name> reads one

$ pinecall judges try offers-next-slot --last 3
CA_8f4a2c  ✓ held  Offered Thursday at 09:30 unasked.  #14
CA_2b91d0  – n/a  The caller only asked the address.
CA_77e1aa  ✗ broken  Asked twice before a slot came.  #9 #17
3 evals · $0.0031 · nothing was written
```

`add` writes one of your own whole, and the same name again replaces it. `--answer` is how it
answers: `verdict` (held or broken, the default, and the only answer that can fail a call), `score`
(1 to 5) or `choice:a,b,c` (one of two or more). `--when` is which calls it reads: `always` (the
default), `simulations` (only a call a simulated caller played) or `trigger:'…'` — a short yes-or-no
asked first, and a no is N/A without the question. `--reads` adds what the judge reads beside the
call: `prompt` (the agent's prompt as the call ran it), `evidence` (what the call carried: the text
searched, the tool answers, the states) and `facts` (the org, the direction, the irreversible tools
and their confirmations, an opt-out, how the call ended). Any judge may answer N/A — the question
did not apply — and N/A is never billed. Each judge that answers is one **eval**; on a judge model
of your org's own key ([`judging`](#judging)) evals are not billed.

`on` and `off` switch one of Pinecall's; one of your own runs while it is written, and the gateway
refuses a switch of it with **exit 2**, naming `rm`, as it does a name nobody wrote. `rm` drops one
of your own; Pinecall's are never dropped, and the refusal names `off`. `try` asks one judge of the agent's newest finished
calls (`--last`, 1 to 50) or of the calls named (`--calls`), and writes nothing: a judge already
written, or Pinecall's, by its name alone; one not yet saved, written whole with `--asks` and
`add`'s flags. Each line is a call and what the judge answered; the last, the evals and what they
cost.

The agent is the project's one, or the one `--agent` names by its folder's name; `--org` names the
org's list instead, needs no project, and beside `--agent` is refused; `try` is always an agent's.
A name is lower-case letters and digits joined by hyphens, as a verdict names it; anything else, an
`add` without `--asks`, an `--answer`, `--when` or `--reads` that is none of its words, or a `try`
naming neither or both of `--last` and `--calls`, is refused here with **exit 2**, before it
travels. A name the org and an agent would share is the gateway's refusal. `--json` prints what the
gateway answered — `{"judges": […]}`, or the try's `{rows, evals, cost_usd}` — for every verb.

`agreement` is how far each judge can be trusted: a person who knows what a judge should have said
on a call labels it — `pinecall cases dismiss <case> --judge-was-wrong <judge>`, or the console's
Cases — and the gateway puts every label beside the verdict that judge gave on the same call. One
line per labelled judge: labelled, compared (labels whose call has a `held` or `broken` verdict from
it), agreed, the rate, and `trusted` — `?` with how many more to compare until it is judged (10),
then `yes` or `no` by whether it agreed with 80% of them at least. An untrusted judge keeps judging:
the line says so, and nothing hides it. `--org` reads every agent's calls; nobody labelled yet is
one line saying how.

```console
$ pinecall judges agreement
judge             labelled  compared  agreed  rate  trusted
offers-next-slot  12        11        8       73%   no
consent           3         2         2       100%  ? · 8 more to compare
trusted from 10 compared labels, agreeing with 80% of them at least
```

## `judging`

```
pinecall judging                                             whether calls are judged, and on what
pinecall judging [on|off] [--model <vendor/model | haiku | sonnet | opus> [--option key=value …] | --platform] [--agent <name>] [--json]
```

Every finished call of the org is judged at hang-up unless judging is `off`. The judges run on
Pinecall's judge model, and each judge that answers is one eval on the org's bill. `--model` names
a model of your own instead — `vendor/model`, or a tier, `haiku` · `sonnet` · `opus`, as `agent set` takes it — for every agent's calls (an agent's own `pinecall agent set --judge`
wins over it); the gateway tries it on the org's keys before it keeps it — one small request, and a
model its vendor turns away is refused in the vendor's words, naming the model, with nothing changed. On the org's own key for
its vendor (`pinecall providers add`) the model's bill is yours and **its evals are never billed**;
a local model is your vendor's plugin pointed at your server — `--option base_url=…`, repeated
`key=value` like `agent set`'s, run on your own key alone. On a key Pinecall lends the evals are
billed as on Pinecall's, under the platform's ceiling per call. `--platform` goes back to
Pinecall's model. The judge is asked for a tool call, so the model must call tools.

The line is the org's. `--agent <name>` adds one for that agent: the model its own settings name
for its calls (`pinecall agent set --judge`), or that its class declares, which win over the org's,
whose key that is, and whether its evals are billed.

```console
$ pinecall judging
judging on · Pinecall's judge model · evals billed · ceiling $0.05 a call

$ pinecall judging --agent front-desk
judging on · Pinecall's judge model · evals billed · ceiling $0.05 a call
  front-desk · judged on openai/gpt-5.4-mini · your own key: evals not billed

$ pinecall judging --model openai/qwen3-32b --option base_url=http://gpu.internal:8000/v1
judging on · openai/qwen3-32b · base_url="http://gpu.internal:8000/v1" · your own openai key: evals not billed
```

`on` and `off` keep the model; `--model` keeps on or off. A model with no vendor (`qwen3`), `--model`
beside `--platform`, or `--option` with no `--model` is refused with **exit 2** before anything is
asked; a model the org's keys cannot run is the gateway's refusal, **exit 2**.

## `eval`

```
pinecall eval <call-id> [--policy policy.json] [--json]
```

One finished call rebuilt from its log and answered by the runtime's six **code** checks —
`consent`, `register`, `errors`, `latency`, `talk` and `interruptions`. Nothing is re-run and no
model is asked. Each answers `held`, `broken`, `deferred` or `skipped`; exits 1 when one is `broken`.

```console
$ pinecall eval call_29d7c7b6cdd643de9c659984a0125c8c
call_29d7c7b6cdd643de9c659984a0125c8c  clinica-norte
  consent        held      no irreversible tool ran in this call; 1 tool call(s) did
  register       skipped   no banned words were declared for this call: `pinecall eval <call> --policy <file>` reads them from a file of {"banned": […]}
  errors         held      the call logged no error
  latency        broken    llm_node_ttft 1.209s > 1.000s at its worst of 1 turns; e2e_latency 2.638s > 2.000s at its worst of 1 turns
  talk           skipped   no talk_share in the budget: a policy file of {"budget": {"talk_share": 0.6}} sets the most of the talking the agent may do, 0 to 1
  interruptions  skipped   no reply of the agent's was cut off in this call
```

`--policy` is `{"banned": ["tarifa plana"], "budget": {"e2e_latency": 2.0, "llm_node_ttft": 1.0,
"tts_node_ttfb": 0.6, "talk_share": 0.6}}`: the words this business will not have its agent say,
the seconds it holds each turn's worst latency to (livekit's own names; `interruption_delay` too),
and the most of the talking the agent may do. A budget replaces the defaults — those three latencies
at those values — so a key it does not name is not checked, and a budget with no latency key it
recognises leaves `latency` `skipped`.

## `runs`

```
pinecall runs list [--limit n] [--agent <slug> | --all] | show <id> | diff <a> <b>
pinecall runs promote <call-id> [--name x] [--agent <name>] [--out <dir>] [--from-seq n]
pinecall runs drift [--agent <slug>] [--window 7d] [--baseline 30d] [--threshold 10] [--limit 200]
                … any of them with --json: what the gateway answered, for a pipe
```

```console
$ pinecall runs list --limit 3
RUN               WHEN              AGENT          STATUS  HELD
run_8a8870b59bc1  2026-09-11 12:47  clinica-norte  done    1/1
run_5c6b559d6093  2026-09-11 11:56  clinica-norte  done    2/2
  → pinecall runs show <run> reads one · --all lists every agent's
```

`list` is the agent's runs, as `sessions` is the agent's calls: the one beside you, or `--agent`
from any folder; `--all` is every agent's of the org, which a bare `runs` outside a project lists
too. `show` prints one run the way `test` printed its matrix when it happened — without the first
line, which carries the run id and belongs to a run that is still happening; `diff` says what moved between
two, golden by golden — a measurement that HELD and is new to the later run is not a change and is
left out, one that is BROKEN is printed (`not measured → broken`), and one the later run stopped
making is printed too, so a golden nobody ran is never read as a fix. **`promote`** writes one real call down as a golden **candidate** in the
agent's `agents/<agent>/test/candidates` (`--out` names another folder) — the golden the gateway derives from it (`GET /v1/calls/{call}/golden`): the
state it was in at `--from-seq`, every turn after it — the caller's lines and the facts the app gave it, in order — what memory
recalled, the day it ran, and an `expect` from its **broken** verdicts — for a person to edit
before it counts as a golden. Promote is for the call that **broke**: a verdict says what went
wrong, never what was right, so the expect says what must not happen again — the tool a broken
`consent` ran unasked in `not_tools`, `grounded: true`, the other judges that broke in `judges`,
asked again by name — and the verb prints a note for each. A judge that broke the call and no golden
field asks again — `expected-outcome`, which fits no golden — is named in a note of its own, for you to
write what the call must do instead. A call that held gives an empty
`expect`, and so does a call a golden run broke by a step (the step is the run's verdict, not a judge's;
the golden it played is the `expect` to copy from): you write what it must keep doing. The same golden is what [`cases keep`](#cases)
keeps on the gateway instead, for a case that belongs in the dataset rather than in the repository.
**`drift`** counts each judge's held-rate over two windows of finished calls and exits 1 when one
fell further than `--threshold` points: nothing is judged again, a held-rate is a count of the
verdicts `call.score` already carries. The window is the last `--window`; the baseline is the time
before it, back to `--baseline` ago, so `--baseline` must be longer than `--window` or it is refused
with exit 2. It reads the agent's newest `--limit` calls, **200** by default, which is the sessions
endpoint's own ceiling, so a window wider than that is counted over those 200.

## `cases`

```
pinecall cases [list] [--status pending|approved|dismissed] [--agent <name>] [--json]
pinecall cases groups · propose <group> · apply <group> · persona <group>
pinecall cases show <name|group> · approve <name|group> · reopen <name> · forget <name>
pinecall cases dismiss <name|group> [--judge-was-wrong <judge> [--note '…']]
pinecall cases pull <name> [--out agents/<agent>/test/goldens]
pinecall cases keep <call-id> --name x [--held-out]
pinecall cases add <file…> [--name x] [--held-out] [--agent <name>]
```

**A case joins its group.** Every case kept at hang-up — a simulation's too, with the persona that
played it — joins its agent's group for the judge that broke it, so fifty calls one judge broke on
are one thing to read. `pinecall cases groups` lists them, the pending first: the judge, how many
calls and how many were simulated, the cause, the fix proposed, and the group's id (`grp_…`), which
every group verb takes. `propose <group>` asks the judge model to read the group's newest calls with
the lines each verdict cites, the prompt, the settings and the tools, and to name the cause and the
smallest fix — a **setting** (`apply <group>` writes it as a new version of your settings, refused
for an app written as code, naming it, since its code sets it; replay it with `pinecall test --case`), **code** (the tool or prompt block and what it must do: your
assistant makes it, through `pinecall mcp`'s `cases` tool), or **knowledge**; one eval, none on your
own judge key. `persona <group>` keeps a caller like the group's as the agent's own. `approve` and
`dismiss` with a group's id decide every case in it at once; `--judge-was-wrong` then needs no
judge's name: it is the group's.

```console
$ pinecall cases groups
pending   promises           4 call(s) (1 simulated) · it promised a call back nobody will make  grp_4c81e2a07d1b

$ pinecall cases propose grp_4c81e2a07d1b
pending   promises           4 call(s) (1 simulated) · the agent promises call backs no tool books · fix: code book_callback  grp_4c81e2a07d1b
  the agent promises call backs no tool books
  proposes code · book_callback · call book_callback before promising · 82% sure
  your assistant makes it: `pinecall mcp`, the cases tool, then `pinecall test --case`
```

**Real calls are the dataset.** A call a judge broke on is kept by the gateway at hang-up as a
**pending** case — its turns (the caller's lines and the facts the app gave it), the state it
opened in, what memory recalled, the day it ran — with an `expect` that says what must not happen again: the tool
a broken `consent` ran unasked in `not_tools`, `grounded: true`, and every other judge that broke
(Pinecall's others, the org's own and the agent's own) in `judges`, asked again of
the replay by name. A person reads it, reproduces it, fixes the agent, and approves it into the
nightly or dismisses it:

```console
$ pinecall cases
clinica-norte · 1 case pending a decision, of 50 the inbox holds
STATUS    CASE                                    BROKE     ENV         AGE
pending   promises-youll-call-me-tomorrow-29d7c7  promises  production  3h
approved  thursday-afternoon                      —         sandbox     2d
  → pinecall cases show <case> reads one · approve · dismiss

$ pinecall cases show promises-youll-call-me-tomorrow-29d7c7
promises-youll-call-me-tomorrow-29d7c7 · pending · clinica-norte
  from call_29d7c7b6cdd643de9c659984a0125c8c · production · kept at hang-up · settings v4 · 2026-10-08 11:02

  broke
    promises  it promised a call back nobody will make
  turns
    ‹ You'll call me tomorrow about Thursday, then
  opens in  stage book
  today     2026-10-08
  expects   judges promises

  → pinecall test --case promises-youll-call-me-tomorrow-29d7c7     play it again through the agent this terminal serves
  → pinecall cases approve promises-youll-call-me-tomorrow-29d7c7   the nightly plays it from now on
  → pinecall cases dismiss promises-youll-call-me-tomorrow-29d7c7   nothing to fix; --judge-was-wrong <judge> when the judge was
```

The state, the memory and the expect are said in words — `stage book`, `judges promises` — and
`--json` has them as the gateway keeps them. A case a person wrote by hand — in the console's
**Cases ▸ New case**, or with `cases add` — has no call: its second line reads
`written by ana@clinica-norte.com by hand · sandbox · 2026-10-23 09:14`, and `cases forget` names no
call either; one a person kept from a call says `kept by` them, where a judge's says `kept at hang-up`.

The inbox lists the agent's cases, the pending first, newest first: status, name, the judges that
broke, the world the call ran in, its age — the status left out when every row has the same — and above them how many wait of the most that may
(past it a broken call is judged as ever and not kept until a person decides some). `--status`
lists one. A case is addressed by its **name** within the agent — the project's one, or the one
`--agent` names; a name the agent has none of is said and **exit 2**, as every name typed wrong is.

`approve` puts it in the nightly (`pinecall test --dataset`). `dismiss` takes it out:
`--judge-was-wrong <judge>` says the judge that broke should have held, which the gateway keeps as
a calibration label of the call, `--note` beside it; a judge the case did not break on is the
gateway's refusal, and `--note` without a judge is refused here, since it is kept on that label.
`reopen` makes it pending again; its group keeps the status it was given, which says what was decided for the group, not for each case after it. **`pull`** writes the case's golden as `<name>.json` in
`agents/<agent>/test/goldens/` (`--out` moves it) — the golden as the case holds it, `promoted_from` and
all — and only then marks the case as kept in the repository, so the nightly plays the file and
not the case. **`keep <call-id> --name x`** keeps a finished call as an approved case, with the
`expect` its broken verdicts give; `--held-out` plays it only when a run names it — a release's
check rather than the nightly's. **`forget`** drops the case; the call it came from stays.

**`add <file…>`** keeps a golden written by hand as an approved case — `source: person`, no call —
under its own `name`, else `--name` (one file), else the file's basename without `.json`; a file may
hold a list of goldens, each naming itself. The same name again rewrites the case; a name a call
made is the gateway's 409, said as it is. It never takes a folder. A case names only **words** —
what the caller says, what the agent must say or never say — because the gateway plays it with no
code of yours at hand: a golden that names a `state` or a tool is a code golden and belongs beside
the code, in `agents/<agent>/test/goldens/`, committed with it. `pinecall test` plays the case from
the gateway from then on, marked `case` in its matrix.

```console
$ pinecall cases add cases/no-da-precios-por-telefono.json
no-da-precios-por-telefono · clinica-norte · person · approved
```

A case is the org's, kept from either world, and played in the sandbox only. `--json` prints what
the gateway answered — the list, or the case — with the fields it leaves at their defaults written
in; `pull --json` prints `{path, case}`. A flag that is another verb's is refused with **exit 2**,
before anything travels.

---

# Running it

## `sessions`

```
pinecall sessions [call] [--agent <slug>] [--limit <1-100>] [--json]
pinecall sessions log <call> [--after <seq>] [--limit <n>] [--types <a.b,c.d>] [--verbose] [--json]
```

```console
$ pinecall sessions --limit 3
clinica-norte · 3 calls
CALL                                   VIA          LASTED   ENDED           COST     LAST SAID
call_314b0306e2a64daba6b6dbab129540c0  web inbound  16m 27s  live            —
call_df5aaa81ac7142f5a2c6f9b77033d23e  web inbound  31s      caller hung up  $0.0000  Clínica Norte, good morning…
call_29d7c7b6cdd643de9c659984a0125c8c  web inbound  3s       caller hung up  $0.0205  Perfect. On Thursday we have…
  → pinecall sessions <call> reads one whole
```

On a terminal each row is cut at the terminal's width, so a call's last words never wrap a row in two; a
pipe or a file gets every row whole. A row says `live` while somebody is on the call. A WhatsApp, SMS
or email conversation waiting for its contact says `open`: it stays so for hours between two messages,
with nobody on it, and is never live.

With a call id (`sessions <call>`): that call's **outcome**, how long it ran and why it ended, what it cost in US dollars with a
line per priced row under it (the model, the ears, the voice, the memory model at hang-up, each
phone leg in minutes begun) and a line for anything the platform has no rate for, and the **score**:
how many judges broke of how many held or broke, then the ones that broke with their reason, the
ones that held by name, a classification with what it answered, and the ones that did not apply on
one line. The judging happens at hang-up, in the gateway; this verb reads it back and runs
nothing. A call still running says so instead of reporting itself unjudged (`live`, or `open` for a
written conversation waiting for its contact), and an id this gateway
has no log for is refused by name: it does not print a summary of nothing.

```console
$ pinecall sessions call_5b1f0e9d2c7a4e8f9a1b3c5d7e9f1a2b
call_5b1f0e9d2c7a4e8f9a1b3c5d7e9f1a2b
  outcome  Understood, Ana. Your Thursday appointment at ten with Dr. Vidal stands for now.
  ended    caller hung up · 1m 24s · 4 turns
  cost     $0.0505
           claude-haiku-5-5        17,621 input tokens   $0.0018
           claude-haiku-5-5        312 output tokens     $0.0002
           sonic-3                 623 characters        $0.0312
           flux-general-multi      80.6 audio seconds    $0.0105
           twilio-inbound/+1       2 minutes             $0.0068
  score    ✗ 1 of 3 judges broke · $0.0031

  ✗ promises  promised a call back nobody will make  #47
  ✓ consent
  ✓ grounded
  – identified  did not apply
  → pinecall sessions log call_5b1f0e9d2c7a4e8f9a1b3c5d7e9f1a2b reads every entry
```

`sessions log <call>` is the call's log as the runtime keeps it, an entry a line under a head that
says how many it shows: its seq, its time in UTC, its type, and what it says, in words rather than
its JSON — the turns, each tool call with its arguments and what it
answered or why it was refused, the agent's states, how the call opened (`web · text · from web_2c0c…`)
and ended, which fields of the state moved and what moved them (`takeMessage set stage done · message.name Ana`), what the call cost,
which prompt block changed and its size, which tools became visible, a metric's times in milliseconds
and the model that took them, an error's code and sentence, the score's verdict in a word; a search's `docs.sources` is its query and where each chunk came from
(`"do you open on saturdays" → library-d/hours.md › Saturdays 0.91 · …`), the excerpts in `--json`.
Any other kind is its data in words, cut at 160 characters. **The machinery is quiet**: the agent's
state moves (`agent.state`), its prompt's rewrites (`prompt.changed`) and its waits
(`agent.waiting`) are left out and counted in the head, `--verbose` shows them, and `--types` shows
whatever it names. A page reads 200 entries (`--limit`, 1 to 500), and while
there is more after it, it ends with the line that reads on (`--after <seq>`): the last seq the
gateway read, so `--types turn.user,tool.call,tool.result`, which keeps only those, never ends the
reading early — a page it narrowed to a few entries, or to none, still says where to go on (`<call> · nothing
of these types in this page, after seq 40; the log goes on`, then the `→ … --after <seq> reads on` line); `nothing kept after seq <n>`
is the end of a sealed log.
`--json` prints the page whole, `{call, entries, next, live, open}`, as the MCP's `call` tool answers
it. What the agent declared `pii` is in the log as `***`, and so it is here: the tool's argument
and the same value wherever the agent wrote it down — the state that took it, what a tool answered,
a line it logged. What was said (`turn.user`, `turn.agent`) is not touched.

```console
$ pinecall sessions log call_5b1f0e9d2c7a4e8f9a1b3c5d7e9f1a2b --after 40
call_5b1f0e9d2c7a4e8f9a1b3c5d7e9f1a2b · 4 entries, 2 quiet left out
    41  09:14:02.310  turn.user    Thursday at ten, if Dr. Vidal has it.
    44  09:14:02.902  tool.call    free_slots(day=2026-10-15, doctor=vidal)
    45  09:14:03.120  tool.result  free_slots → slots 10:00, 11:30
    47  09:14:03.840  turn.agent   Dr. Vidal has ten o'clock free on Thursday. Shall I book it?
  → --verbose shows every entry
```

A call id the gateway has no log for is refused by name, as `sessions <call>` refuses it; no call, a `--limit`
outside 1 to 500 or an `--after` that is not a seq is refused here with **exit 2**.

## `agent`

```
pinecall agent [--agent <slug>] [--json]
pinecall agent list · stop <app>
pinecall agent set [--voice x] [--tts x] [--tts-model x] [--stt x] [--llm x] [--temperature n] [--language en|es|pt-BR…]
                   [--timezone America/Montevideo|Europe/Madrid…]
                   [--llm-builds Class] [--llm-option key=value …] [--stt-builds Class] [--stt-option key=value …]
                   [--realtime vendor/model] [--realtime-option key=value …]
                   [--tts-builds Class] [--tts-option key=value …]
                   [--judge x] [--judge-builds Class] [--judge-option key=value …]
                   [--greeting '…' | --greeting improvise[:'…']] [--greeting-interruptible on|off]
                   [--hangup '…' | --hangup any] [--end-of-turn stt|livekit|smart-turn] [--endpointing-ms n] [--min-interruption-words n]
                   [--eot-threshold 0.5-0.9] [--eager-eot-threshold 0.3-0.9] [--record on|off]
                   [--max-duration 1-60|off] [--min-interruption-ms n] [--llm-timeout s]
                   [--silence-timeout 5-3600] [--idle-say '…' …] [--idle-after 5-60] [--idle-times 1-10]
                   [--voicemail '…' | --voicemail silent] [--stt-fallback vendor …] [--tts-fallback vendor …]
                   [--remember '…' …] [--forget '…' …] [--team] [--note '…']
pinecall agent knowledge [--team] · knowledge edit [--team] [--note '…']
pinecall agent clear [--voice] [--tts] [--tts-model] [--stt] [--end-of-turn] [--llm] [--temperature] [--llm-builds] [--llm-options]
                     [--realtime] [--realtime-options] [--stt-builds] [--stt-options] [--tts-builds] [--tts-options]
                     [--judge] [--judge-builds] [--judge-options] [--language] [--timezone] [--greeting] [--hangup] [--turn] [--memory]
                     [--record] [--max-duration] [--silence-timeout] [--idle] [--voicemail] [--stt-fallbacks]
                     [--tts-fallbacks] [--llm-timeout] [--knowledge] [--bases] [--team]
pinecall agent clear --all [--team]
pinecall agent history [--team] · diff [--against team|production] [--team] · rollback <version> [--team]
pinecall agent pull [--team] · push <file> [--team]
                                        … and any of them with --prod, in production
```

**An app written as code is open field by field in the sandbox.** Whatever its class does not declare can be written
here, and what it declares is refused by the gateway naming the field. **In production an app runs what it deployed**:
every write of one agent's settings — `agent set`, `clear`, `rollback`, `push`, `knowledge edit`, `lexicon add`, `hear` and
`rm`, `pipeline melody upload`, `default`, `off` and `after`, `docs attach` and `detach`, a `memory policy` with a list,
`cases apply` — and the MCP tools over them are refused with exit 2 and one sentence naming the app: `clinica-norte is set in
its code: change it there and deploy`. Reading stays. An agent neither `GET /v1/hosted` nor `GET /v1/agents` names — a class
that is not connected now — counts as code. Pushing documents to a base is the org's and stays.

A version says what moved, so a write that changes nothing writes none: `set` with no field, or
with the values the corner holds, and `clear` of a field your corner does not set are refused with
exit 2 before anything travels. **A write puts only what it moved in your corner**: the gateway
builds a call field by field from the nearest corner that sets each, so the fields you never
touched keep following the team's. `set` and `clear` print what moved — the corner and its new
version, then `field before → after`, one a line — never the whole table. `clear` takes fields out
of your corner by the flag that set each (`--language`), so the team's hold again for them; a whole
corner is `clear --all`, never a `clear` that forgot to name a field.

Alone, the table prints a row per field some corner sets or the class declares, then the version
each written corner stands at — a corner nobody wrote is left out — and counts the rest on the hint
line at the foot, since a field set nowhere reads as the runtime's default; an agent with nothing
set anywhere says so in one line. A corner and a version are said by the person's name.

```console
$ pinecall agent
clinica-norte · sandbox

                yours           team                        production
  voice         class           class                       class
  stt           —               deepgram                    deepgram
  llm           —               anthropic/claude-haiku-5-5  anthropic/claude-haiku-5-5
  language      —               es                          es
  greeting      —               "Thanks for calling Clíni…  "Thanks for calling Clíni…
  hangup        —               when the person has what…   when the person has what…
  memory        —               remember 4 · forget 1       remember 4 · forget 1
  record        —               —                           keeps the audio
  knowledge     —               2,140 chars                 2,140 chars
  bases         —               clinica-norte (k 4)         clinica-norte (k 4)

  yours v3 · ana@clinica.test · 2026-09-19 14:32 · "flat on the phone" · team v11 · bruno@clinica.test · 2026-09-18 10:04 · production v11 · …
  → 17 more fields at the runtime's defaults · pinecall agent set --help names them

$ pinecall agent set --language es-ES
clinica-norte · sandbox · your corner v4
  language — → es-ES
```

**What an agent runs on is its settings', unless its class declares it** — per environment, per
corner, a version a row (the runtime's `docs/protocol/settings-api.md`). The class declares the
contract: its tools, its state, its `render()`. The language, the voice, the models, the opening,
how a call ends, how a turn is cut, what is remembered, what is known by heart and which bases are
searched are **settings**, kept by the gateway and laid over the class at the one place every
session is built. A class may declare any of them itself (`@voice`, `@llm`, `@stt` and its static
fields; the site's *Settings in the class*), and **what the class declares wins**: the table prints
`class` for that field in every corner — `voice` above — and a `set` or a `clear` that changes it is
refused, nothing saved, in the gateway's sentence: `voice set by the class of clinica-norte: the
class's declaration wins over these settings, so change it there, or take it out of the class to set
it here`. `--tts` and `--tts-model` are the class's `voice`; `--temperature`, `--llm-builds` and
`--llm-option` its `llm`; `--realtime-option` its `realtime` (`@realtime`); `--stt-builds`, `--stt-option` and `--end-of-turn` its `stt`; `--judge-builds` and
`--judge-option` its `judge` (`@judge`). Which fields are fixed is
what the process holding the agent in that environment declares, else what the last one declared there:
the gateway keeps it, so the table reads the same after `pinecall start` stopped.

**How a call opens and ends is words, or the model's own.** `--greeting '…'` is said as written;
`--greeting improvise` has the model open on its prompt, and `--greeting improvise:'…'` with an
instruction for the opening. The caller cannot cut the opening short unless
`--greeting-interruptible on`. `--hangup '…'` is when the model may end the call, in your words;
`--hangup any` whenever it judges the call done. `--end-of-turn` is who says the caller's turn is
over: `stt`, the ears themselves (Deepgram Flux; refused for ears that cannot), or `livekit` and
`smart-turn` (Smart Turn v3), a model on the worker that runs on any key. Unset, ears that do not
end the turn themselves run Smart Turn v3 (runtime 0.1.44), so Soniox needs no flag for it.

**A plugin's own class and options are three pairs of flags, one per stage.** `--llm-builds` names a
class of the vendor's LiveKit plugin other than its default, a dot reaching into a module of it
(`responses.LLM`); `--llm-option key=value` passes one keyword argument as the plugin names it, and
repeats — the value read as JSON when it is JSON (`true`, `1000`, `[1,2]`), as text otherwise. The
options a row sets replace the whole list it had; `clear llm-options` takes them out. Each one
replaces Pinecall's option of the same name for the vendor. A set that changes them tries the stage
once before anything is kept, so a class the plugin does not export, or an argument it does not
take, is refused in its own words. **They run only on the org's own key for the vendor**: on a key
Pinecall lends, the set is refused with `llm options and builds run on the org's own openai key, and
this agent's llm would run on the platform's: add yours with pinecall providers add openai, or take them
out` — an option can point a plugin at another server, and a lent key never goes anywhere but the
vendor. `--temperature` is the model's, in the vendor's own range, and runs on any key; a model the providers row says takes none (`takes_temperature: false`: Anthropic's Sonnet 5.5 and Haiku 5.5) is asked without it, at its own.

**A voice call can run on a realtime model while a written call keeps the LLM.** `pinecall
providers` lists, per vendor, the models that hear and speak themselves (xAI's `grok-voice-3.0`,
OpenAI's `gpt-realtime`); `--realtime xai/grok-voice-3.0` runs the agent's voice calls — SIP and
WebRTC alike — on that model alone, no ears and its own voice, with the agent's tools and prompt as
on any call, while `--llm` keeps answering its written calls (the chat, WhatsApp). A vendor alone,
`--realtime xai`, is its plugin's own realtime model. `--realtime-option key=value` passes one of its
keyword arguments as the plugin names it (`--realtime-option voice=eve`, Grok's voice); like a
plugin's own options, the realtime model runs on the org's own key for the vendor alone — on a key
Pinecall lends the set is refused with `409 a realtime model runs on the org's own xai key, …`; on a deployment where nobody holds a key for the vendor at all, with `503 xai has no key: the org brought none and the box holds none`. A set
that changes it builds it once before anything is kept, so a model or an option the vendor does not
take is refused in our words. No class is named: the runtime builds the plugin's realtime one. An
`--llm` that names a realtime model is refused, `400 xai/grok-voice-3.0 hears and speaks itself, so it
is the agent's realtime and not its llm: …`. What is said verbatim (the recording notice, a greeting
given as words, a read-back) is said by the realtime model itself when it can say given words —
xAI's Grok can, so the call has one voice, its own; a realtime model that cannot leaves them to the
agent's voice (`--voice`, `--tts`), and the call then has two. `clear realtime` gives the voice calls back to the
ears, the LLM and the voice. The console offers the same models in Configure ▸ Pipeline, under *On voice
calls*.

**The model the agent's calls are judged on is `--judge`**, named as `--llm` is — `vendor/model`, a
vendor, a model, a tier — with `--judge-builds` and `--judge-option` beside it as the `--llm` pair
is. It wins over the org's (`pinecall judging --model`), which wins over Pinecall's. On the org's
own key for the vendor its evals are never billed, and a local model is that vendor's plugin
pointed at your server: `--judge openai/qwen3-32b --judge-option base_url=http://gpu:8000/v1`. The
options run on your own key alone, as every stage's do. `clear judge` goes back to the org's.

**How a turn is decided is four numbers, and two of them are confidences.** `--endpointing-ms` is
the silence a caller is left in before the turn is called finished: ears that decide the turn
themselves (Flux) take it as their end-of-turn timeout, the longest they wait, from 500 to 60000 ms
(a value outside that is refused where it is set), and on ears that leave it open it is the
least silence before the detector on the worker (`--end-of-turn livekit` or `smart-turn`) is asked
whether the caller is done, 700 ms unless set, so a caller who pauses between sentences is not
spoken over (lower answers sooner and cuts more sentences in two; higher the other way); and
`--min-interruption-words` how many words it takes to stop the agent mid-sentence; a sound that
stops it and brings no words within a second is not an interruption, and the agent goes on where
it paused. The other two
are for a recogniser that decides the end of a turn *itself* — Deepgram Flux, which is the
runtime's own ears: `--eot-threshold` is how sure it must be before it ends one, and
`--eager-eot-threshold` the lower bar at which it says a turn MIGHT be over, which is what lets
the model start on an answer that is thrown away if the caller carries on. The two confidences are tried on
the ears before they are kept, inside the vendor's own range, and a value refused is refused
there, in the vendor's words, naming the knobs tried (`turn eot_threshold=0.95`).

**What never takes the floor**, whatever the numbers. While the agent speaks, a turn that only
agrees ("mm-hm", "sí") is dropped before it can interrupt; so is, for a second and
a half after the agent stops, a turn whose words are mostly its own of the last seconds — its
voice heard back from a visitor's speakers. On a web call (the playground, the widget) the
runtime also cancels that echo in the audio, with WebRTC's canceller fed what the agent plays,
before the ears hear it — but only while the visitor's audio is heard to carry the agent's voice
(its waveform found in theirs, up to a second late). A visitor on headphones, or whose browser
cancelled the echo already, has none, and their audio reaches the ears untouched: the canceller,
given no echo to learn, took what they said over the agent for echo and wiped a short "Bye.". The
first second and a half of an echo goes through before it is found; the words filter above
drops what of it is transcribed. A phone cancels its own.

The first of those is the knob that decides whether an agent answers half a sentence. Deepgram's
own measurement of its default, 0.7, is that as much as a fifth of the turns it ends were ended
before the person had finished speaking — on a line, an agent that replies to the first half of
"normal cleaning needed, it gets done every couple of months" and runs a tool on half the facts.
`--eot-threshold 0.85 --eager-eot-threshold 0.4` is Deepgram's own pairing for a line that must
not cut anybody off: the turn is committed only when Flux is sure, and the latency that would
cost is bought back by the eager bar. The eager one may never sit above the other, and a set that
would is refused before it is written.

**`--record on|off` says whether this agent's calls keep their audio**, and it is typed rather
than being a bare flag because the answer worth being able to give is no. A corner that sets it
decides for the copies built there; a corner that says nothing falls through to the one below, and
an agent nobody has told keeps its audio. What is kept is the whole room — the caller, the agent,
the hold music, and a supervisor who took the line — served back by the console's session screen
and by `pinecall sessions`. `pinecall agent clear record` gives the answer back to the corner below.

**`--timezone <zone>` is the clock the agent's calls open on**, an IANA zone such as
`America/Montevideo`: the model is told the day, the weekday and the hour there. Unset, it is told the
gateway's day and no hour, so it cannot say what time it is. A class that declares its own
(its `timezone`, or its app's) keeps it, and the flag is refused.

**`--max-duration 1-60|off` is the longest a voice call of this agent runs**, in minutes; unset
anywhere it is ten. A minute before it the agent is told to close and say goodbye, and at it the
call ends after the sentence being said — `timeout` by the `platform` in the call's log. `off` is
no limit. It holds on the phone and on the widget's voice, never on a written conversation, and a
supervisor on the line does not stop the clock. `pinecall agent clear max-duration` gives it back
to the corner below.

**`--silence-timeout 5-3600` ends a voice call after that many seconds of the caller saying nothing**,
`timeout` by the `platform` in the call's log. Only the time the agent is waiting on them counts: never
while it speaks, a tool runs, the call is on hold or a person has the line. Unset, silence alone never
ends a call.

**`--idle-say '…'` is what the agent says when the caller has gone quiet**, repeated for several lines,
said in turn; it replaces the list whole. `--idle-after` is the seconds before each, 7.5 unless set, and
`--idle-times` how many at most, 3 unless set; the count starts over when the caller speaks. `pinecall
agent clear idle` takes all three out.

**`--voicemail '…'` lets the model tell a machine from a person on a call the agent placed**: it leaves
those words and the call ends, `agent_hung_up` by the `agent` in the log. `--voicemail silent` hangs up
leaving nothing. It is the model that decides, from what it hears; inbound calls never get it.

**`--stt-fallback` and `--tts-fallback` name who takes over when the stage's vendor fails**, `vendor` or
`vendor/model`, repeated in order, in place of Pinecall's own for the stage. A vendor your org has no key
for is left out, and one that takes over the voice speaks the voice Pinecall has for the language.

**`--min-interruption-ms` is how long the caller must speak over the agent before it stops**, half a
second unless set. **`--llm-timeout` is how long a turn waits for the model's first word**, 12 s unless
set, before the caller is asked to say it again.

**`--language <tags>` is the languages the agent's callers speak** — `en`, `es`, `pt-BR`, or several
with commas between, `--language "es, en"`, the main one first — and what the voice, the ears and the
turn-taking are set to: with several, a caller may speak any of them and change in the middle of the
call, and the ears and the voice nobody named are ones that take them all (`pinecall pipeline` says
which, and warns when a stage does not); unset anywhere, each vendor keeps its own default. It is not a field of the class, and a class that still declares `language` is refused at
load with this verb. The prompt does not follow it: the framework's own rules are English for
every agent, one of them is to answer in the language the caller speaks, and the class's docstring
and `render()` are in whatever language the tenant wrote them. A blank tag is refused with exit 2
and nothing is written; `pinecall agent clear language` takes it out of the corner.

**A model knob takes a tier by its short name.** `--llm haiku` · `sonnet` · `opus` are expanded
here to the model id the provider answers to — the same table `pinecall test --model` reads — so
the corner never holds a name that is a 404 at the vendor. `haiku` is `claude-haiku-5-5`. `--llm <vendor>/<model>`
travels as typed. **A model alone rides the vendor the corner runs now**: `--llm claude-sonnet-5` after
`anthropic/claude-haiku-5-5` is kept as `anthropic/claude-sonnet-5`, so what is stored says it whole;
with no vendor set before, the class's vendor or the deployment's default takes it. **A vendor alone is
refused** (`openai alone names no model: name it, --llm openai/<model>`): a model has no default to think
with, where `--tts <vendor>` and `--stt <vendor>` have one. A word that names no model at all (an empty
one, half a `vendor/model`) is refused with exit 2 and nothing is written. A set a vendor refuses names
what was tried beside the vendor's words: `deepgram refused the ears this sets (endpointing_ms 400): …`.
A `--voice` is also looked up where [`voices`](#voices) looks, because a vendor may speak any name it
is given (Google's Gemini voices do): one that neither the platform's providers row nor the vendor's
own list on the key (cloned voices among them) names is refused — `google refused the voice this sets
(voice zzz): it has no voice called zzz: …` — and a vendor that lists none is left to its own answer.

**Three corners.** In the sandbox your key has a corner of its own: what you `set` is yours, and a
colleague's next call does not hear it — so two developers testing two voices never change each
other's. A corner that set nothing reads the team's (`(team's)` in your column), which is the org's
own corner, written with `--team`. Production has one corner, and **`--prod` writes it directly**:
`pinecall agent set --voice carolina --note "warmer" --prod`, by a person whose production switch
is on — the same change the production console's Settings tab makes. There is no promote between
the corners: what guards production is the goldens in CI before a deploy
([production.md](https://github.com/pinecall/pinecall/blob/main/sdk/typescript/docs/production.md)), and the history after it.

**Versions.** Every `set` that changes something is a new row; nothing is updated, nothing deleted,
and a `set` that changes nothing writes none. A write puts in your corner only the fields it moved,
and travels with the version the corner was read at, so two people saving at once never write over
each other: the second is told `this corner is at v4 now, not the version you read`. `history` prints every version
with who set it, why, and what it changed; `diff` reads this corner against the team's or
production's, and `diff --team` the team's corner against production's — what a team runs before and
after the push that makes them equal; `rollback <n>` brings one back as the next version — `rollback <n> --prod` is how a
production change that went wrong is undone, in one line.

**What is running, and where.** `list` prints every process holding the org's agents in the environment
asked — one line an app socket: its id, the agents it holds, whose corner, the machine and address
it connected from, the SDK, and since when:

```console
$ pinecall agent list --prod
app_7  clinica-norte  the org's · web-1 (34.68.177.78) · pinecall/0.5.1 · since 2026-09-19 14:02
```

`stop <app>` closes that socket with the `stopped` code (`POST /v1/apps/{app}/stop`, a key with
`app`): the process prints `stopped by <name>` and exits instead of dialling back, and its agents
are free. A supervisor that restarts whatever exits — systemd's `Restart=always`, pm2 — starts it
again, so a process kept that way is stopped where it is supervised. An app on the SDK hears it on
`pc.onStopped(why => …)`. The console's Agents screen has the same list, its Processes card, with a Stop per row.

**Git, for whoever wants it.** `pinecall agent pull > pinecall/clinica-norte.json` writes the corner's
own row as a file — the fields it sets, not what it reads from the team's; `pinecall agent push pinecall/clinica-norte.json --team` sends it back as the next
version, with no version check — it is what CI applies, and `push … --prod` is what a release
applies to production, for an agent built in Studio (`pull` reads any agent; `push` is refused for an app written as code). A corner that set nothing has nothing to pull: `pull` says so on stderr,
prints nothing and exits 1, so `pull > file` in a script fails rather than keeping an empty file. A
`push` of what the corner already holds writes nothing and exits 2.

### `agent knowledge`

```
pinecall agent knowledge [--team]
pinecall agent knowledge edit [--team] [--note '…']
```

**What the agent knows by heart** — the business as the org describes it, a page of Markdown:
hours, prices, what needs an authorisation, what to say when asked for the doctor's mobile. It
is one field of the settings, versioned like the rest, and the runtime reads it **whole** into
the prompt's static `knowledge` block on every call — so it is read once and cached, and never
searched. Alone, the verb prints the corner's text; `edit` opens it in `$VISUAL` or `$EDITOR`,
the way `git commit` does (`$VISUAL` wins over `$EDITOR`), and what you leave is the next version; for an app written as code it is refused before the editor opens. An unchanged file writes
nothing; an empty one takes the field out. It needs a terminal: piped, it is refused with exit 2
rather than left waiting on an editor nobody can type at. The console's Configure ▸ Knowledge is the same
textarea, and a **supervisor's or a manager's key opens it** (`words`) — the person who knows
the prices changes them, without a developer and without a deploy.

```console
$ pinecall agent knowledge
clinica-norte knows nothing by heart in your corner: `pinecall agent knowledge edit` writes it
$ EDITOR=vim pinecall agent knowledge edit --team --note "prices for 2027"
clinica-norte · knowledge 2,140 chars · the team's corner v12
```

It is not the RAG. The documents a turn *searches* — a catalogue, a policy manual, anything
too long to read whole — are [`pinecall docs`](#docs), attached to the same settings as `bases`.
`pinecall agent` prints the two on two rows: `knowledge` as a size, `bases` by name.

## `kill`

```
pinecall kill [agent]                    … and with --prod, in production
```

An admin's verb: the agent let go by **every** app that holds it in the environment, whoever's
process it is — a colleague's `pinecall start`, a deploy, the org's own server. Each app is sent an
`error` coded `killed` on that agent (`POST /v1/agents/{slug}/kill`, a key that opens both `team`
and `app`): a `pinecall start` holding it prints `✗ <agent> was killed by <name>`, once, and every
app keeps answering for its other agents and does not declare this one again when its socket comes
back. A `pinecall start` is two apps — the agent's process and the CLI's own socket beside it, which
answers the console — so one kill lets go of both, and the process is the one that prints. The
agent's live calls move as on a drain, to another holder or parked. From that moment it is in no
`agent list`, no console and no playground.

Nothing is erased: its settings and their versions, its calls and their logs stay, and an app that
declares it again — a `pinecall start` restarted, a save that reloads the class — holds it again.
Without `agent`, the agent beside the class; from any folder, the slug named. A key that is not an
admin's is refused with exit 2; an agent no app holds in the env is the gateway's 404, exit 2.

```console
$ pinecall kill front-desk
killed front-desk in sandbox · 2 apps let go of it and kept their other agents
  → its settings and calls stay · an app that declares it again, a pinecall start, holds it again
```

## `lexicon`

```
pinecall lexicon [--agent <slug>] [--json]
pinecall lexicon add <word> --say '…' [--agent <slug>] [--team] [--note '…']
pinecall lexicon hear <word> [<word> …] [--agent <slug>] [--team] [--note '…']
pinecall lexicon rm <word> [<word> …] [--agent <slug>] [--team]
pinecall lexicon history [--agent <slug>] [--team]
                                        … and any of them with --prod, in production
```

A write that changes nothing writes no version: `rm` of a word the lexicon has not is refused by
name, with exit 2, before anything travels.

```console
$ pinecall lexicon add DKV --say "de ka uve"
lexicon · sandbox · your corner
  says   DKV  as "de ka uve"
  yours v2 · ana@clinica.test · 2026-10-09 12:17
$ pinecall lexicon hear "Vidal Ferrán"
lexicon · sandbox · your corner
  says   DKV  as "de ka uve"
  hears  Vidal Ferrán
  yours v3 · ana@clinica.test · 2026-10-09 12:18
$ pinecall lexicon history
lexicon · sandbox · ana@clinica.test's corner
  v3 · ana@clinica.test · 2026-10-09 12:18   said 1 · heard 1
```

An agent's words: its `says` and `hears`. An app written as code declares them in its class, and every write here is refused naming it; these verbs are for an agent built in Studio. A word is said its way where it
stands as a word: `CLI` in "el CLI," but never inside "cliente"; a form of several words ("Dr. Lee") is
found across them, and the case never matters. The agent is the one of
this directory, or the one `--agent` names by its slug, as [`agent`](#agent) names it. Whole and
versioned like the settings, per corner, with the same `--team` and the same refusal when the
corner moved. A **supervisor's or a manager's key opens it** (`words`): the person who hears a word
said wrong forty times a day fixes it, without a developer and without a deploy — with `--prod`, in
production, while their switch is on; the agent's Lexicon screen in the console is the
same edit.
`history` and a word put back are the undo.

A word the voice is told to say another way is still the word written everywhere else: the
transcript, the console and the judges read `Pinecall`, never "pain-col".


`pinecall memory policy [--agent <slug>] [--remember '…' …] [--forget '…' …] [--team] [--note '…']` is the memory field of the
same settings, on its own for the person whose job it is: what the agent keeps about a caller and
what it never does.

## `pipeline`

```
pinecall pipeline [--agent <slug>] [--json]
```

```console
$ pinecall pipeline
clinica-norte · 9 calls

  hears     soniox · es
  decides   anthropic · claude-haiku-5-5
  speaks    elevenlabs · EXAVITQu4vr4xnSDxMaL · es

  greeting  "Clínica Norte, good morning. How can I help you?"

  transcription_delay 0.39s · end_of_turn_delay 0.41s · llm_node_ttft 0.86s · e2e_latency 2.36s
```

The three legs as the **next** call would be built. It reads and nothing else: the six knobs are fields of the settings now, and
`pinecall agent set` sets them with the rest — a model knob reads four ways there,
`--llm anthropic/claude-haiku-5-5`, `--llm cartesia` (a vendor, its own model), `--llm
claude-haiku-5-5` (a model, the vendor in use), and `--llm haiku` (a tier, expanded to the id its
provider answers to, exactly as `pinecall test --model haiku` expands it). `pinecall pipeline set`
and `clear` say so and exit 2. `pinecall providers` lists every vendor a stage may be moved onto.

### `pipeline melody`

```
pinecall pipeline melody [show] [--agent <slug>]
pinecall pipeline melody upload <file> [--agent <slug>]
pinecall pipeline melody default | off [--agent <slug>]
pinecall pipeline melody after <seconds | default> [--agent <slug>]
```

```console
$ pinecall pipeline melody
plays   the runtime's melody
after   2.5 s of the agent's quiet
$ pinecall pipeline melody upload espera.mp3
plays   espera.mp3 · 41.2 s, looped
after   2.5 s of the agent's quiet
$ pinecall pipeline melody after 1.5
plays   espera.mp3 · 41.2 s, looped
after   1.5 s of the agent's quiet
```

What a caller hears while a tool runs, and while the model has not said its first word. It starts
once the agent has been quiet for the wait, so a tool or a model that answers inside it plays
nothing, and it stops at the answer. It plays looped under the agent's voice, on the phone and on
the web alike, from the next call; a written call plays none.

`default` is the runtime's own melody, and what an agent nobody chose for plays. `off` is silence.
`upload` sends a wav, an mp3, an ogg, a flac or an m4a, up to 20 MB and five minutes, which the
gateway converts once; a file it cannot read is refused in a sentence. `after` sets the wait in
seconds, from 0 to 30, and `after default` gives back the runtime's 2.5. Choosing what plays keeps
the wait, and setting the wait keeps what plays. There is one choice per agent per environment,
whoever holds the agent: `--prod` sets production's. The console's Pipeline screen shows the same. An app written as code declares its melody in its class, and `upload`, `default`, `off` and `after` are refused naming it.

## `supervise`

```
pinecall supervise <call>
```

```console
$ pinecall supervise call_daab0b5d567c49968adc52e8d44c248c
call_daab0b5d567c49968adc52e8d44c248c · the audio of a live call is the console, which has a room — `pinecall start` prints its URL; this is the transcript and the desk
> s Hello from the desk, I am taking over for a moment.
> w
not a move. w · s · t · x · e · q
> q
```

The call's transcript as it happens, and one line to move on it:

```
w <text>    whisper to the agent — the caller never hears it
s <text>    say it to the caller, in the agent's voice, verbatim
t           take the line: the agent stops speaking and you are on it
x           give it back
e [reason]  end the call
q           leave the desk; the call goes on
```

Every move lands in the caller's own log as its own `supervisor.*` entry with a seq, so what a
human did to a call is read the same way as what the agent did. The **audio** of a live call is
the call's page in the console (Calls), which has a room; this is the transcript and the desk.

A desk opens on a call that is **happening**: one that has ended, and an id this gateway has no
log for, are refused before the prompt — what a finished call was is `pinecall sessions <call>`.

An assistant has the same desk as the MCP's `supervise` tool ([Supervising a live call](mcp/supervising.md)).

It takes its moves from a **pipe** too, one per line, which is how a script moves a call:
`printf 't\ns Putting you through to the front desk.\nq\n' | pinecall supervise <call>`. Through a pipe there is
no prompt drawn, and the desk leaves when the lines run out.

## `numbers`

```
pinecall numbers list
pinecall numbers available [--account <id>]
pinecall numbers import <+34…, address or Meta id> --agent <slug> [--account <id>] [--channel phone|whatsapp|sms|email|messenger|instagram] [--move] [--app <name>] [--dry-run]
pinecall numbers buy --country <XX> [--area <digits>] --agent <slug> [--channel phone|whatsapp|sms] [--dry-run]
pinecall numbers drop <+34…, address or Meta id> [--channel phone|whatsapp|sms|email|messenger|instagram]
```

**Adding a number to the org from a terminal is `numbers import`**: the number is one an account of
the org owns, and the account itself is kept first with [`carriers add`](#carriers) when the org
does not hold it yet. A Twilio number reaching an agent is these two lines, and nothing else:

```console
$ pinecall carriers add twilio --account-sid AC0123… --user SK4567…   # once, the secret on stdin
$ pinecall numbers import +34910000000 --agent clinica-norte          # the number, to the agent
$ pinecall numbers import +34910000000 --agent clinica-norte --move   # off the trunk it is on now, then here
```

**An org with several accounts names the one that owns the number**, with `--account` and the id
[`carriers list`](#carriers) prints. Without it the gateway cannot choose and answers `409 the org has
2 carrier accounts (AC0123…, AC9876…): name one of them`; the verb prints that and the flag to add.

```console
$ pinecall numbers import +34910000001 --agent clinica-norte --account AC9876…
```

**An address may be read by an app's flows instead of answered by its agent**: `--app <name>`, with
`--channel email`, sends each email to that app as the event `mail.received`, and opens no conversation
(a portal's notices, an order; `docs.pinecall.io/concepts/app-flows/`, "An email starts a flow"). The list
says `app <name> (flows)` where it would name the agent; importing the address again without `--app`
gives it back to the agent.

```console
$ pinecall numbers import avisos@acme.example --agent front-desk --channel email --app front-desk
```

**An agent gets an address of the deployment's own domain with `numbers address`**, as `buy` gets it a
number: `pinecall numbers address <word> --agent <slug> [--app <name>] [--label <name>]` makes
`<word>.<org>@<domain>` on the deployment's mail host, keeps its mailbox for the org and routes it; with
`--app` its emails go to that app's flows. `numbers drop <address>` lets it go and removes the mailbox. A
deployment whose operator set no mail host answers that it gives out no addresses.

```console
$ pinecall numbers address avisos --agent front-desk --app front-desk
  route: avisos.acme@agents.pinecall.io to front-desk in the sandbox: done
```

**One number answers on several channels**, each its own route with its own agent: the phone, WhatsApp
and SMS. `--channel` says which is being added, and what the number answers on the others stays as it
is. SMS is a number of a Twilio account: importing it has Twilio post the number's messages to
Pinecall, and the agent's replies go out from the same number through that account.

```console
$ pinecall numbers import +14155550134 --agent front-desk --channel sms --dry-run
  twilio: +14155550134's messages posted to this box: to do
  route: +14155550134 to front-desk in the sandbox: to do
  nothing written: drop --dry-run to do it
$ pinecall numbers import +14155550134 --agent front-desk --channel sms --prod
$ pinecall numbers drop +14155550134 --channel sms --prod      # the phone goes on ringing
```

A number whose messages already go to another service is refused naming where (`409 …'s messages go
to https://… now`): `--move` takes them. In the United States a number sends SMS only once its Twilio
account registered it for A2P 10DLC; until then Twilio accepts the reply and reports it `undelivered`
(error 30034), which the call's log shows as `message.status`.

**Which numbers there are to import is `numbers available`** (`GET /v1/numbers/available`): every
number the org's Twilio accounts own, every page of Twilio's, as a table: the number, its name at the
carrier when someone gave it one (Twilio's default, the number written out, is left out), the account
only when the org holds several, and `routed here`, `another org's` or `not routed here` for the
environment asked, in that order.
`--account` asks one account of several. It is per environment: a number production routes reads `not routed
here` in the sandbox, so look with `--prod` before importing one there.

**`not routed here` is not `free`.** The list knows what **this org** routes in this environment and which
numbers **another org of this deployment** routes (`another org's`: not importable here until that
org lets it go), and nothing about a number held on another trunk of the same Twilio account: that one is
found out at import, as a `409` naming the trunk and asking for `move` (`numbers import … --move` takes it
off there first). `numbers import <number> --agent <slug>
--dry-run` is the check, and a `409` is a number to leave alone. A SIP peer owns what it owns and
lists nothing; its import takes the number as typed.

```console
$ pinecall numbers available --prod
twilio · 2 numbers
NUMBER        HERE
+13158182774  routed here
+16814413619  not routed here
  → pinecall numbers import <number> --agent <slug> --dry-run checks one
```

A number is **one environment's** and reaches one agent: it is imported where it answers, and `list`
shows that environment's — the sandbox's, or production's with `--prod`. No verb here moves a number
between the two; the console's Numbers screen does (`PUT /v1/numbers/{number}/env`, which re-routes the
carrier's trunk), because a number is a route in one environment's table and a carrier call that matched
two would be refused.

`import` takes a number the org's carrier account already owns and points it here: the carrier's
trunk, the SFU's trunk, the route — `--dry-run` prints those steps and writes nothing, which is
what you read before letting the gateway touch a carrier account. `drop` forgets the route and
takes the number off the SFU trunk; the carrier account keeps it, so nobody is un-bought by a typo.
Whose corner a ring lands in, once an environment is answering it, is [`line`](#line).

**An org with no number of its own buys one with `numbers buy`** (`POST /v1/numbers/buy`): the
deployment buys a local voice number in `--country` (two letters) and, when given, `--area` on **its
own** Twilio account — never one of the org's — and points it at the agent, in the environment the
verb acts in. `--dry-run` names the number it would buy and buys nothing; read it first. A bought
number counts against the org's `numbers` limit in that environment, and an imported one never does;
the verb ends with the count:

```console
$ pinecall numbers buy --country US --area 415 --agent clinica-norte --dry-run --prod
  Twilio: buy +14155550000: to do
  …
  bought numbers in this env: 0 of 2
  nothing bought: drop --dry-run to buy +34915550000
```

A deployment that holds no Twilio account of its own sells none: `503`. A country Twilio has no local
voice number for is `404`, and a limit reached is `429` with the count. `list` marks a bought number
`bought here`, and an imported one with the account it lives in.

## `carriers`

```
pinecall carriers list
pinecall carriers show [<account>]
pinecall carriers add twilio --account-sid <AC…> --user <SK…> [--label <name>]
pinecall carriers add sip --username <user> --address <ip or network>… [--outbound-host <host>]
                      [--outbound-transport auto|udp|tcp|tls] [--outbound-username <user>] [--label <name>]
pinecall carriers add whatsapp --phone-number-id <id> [--label <name>]
pinecall carriers add messenger --page-id <id> [--instagram-id <id>] [--label <name>]
pinecall carriers add email --address <address> --imap-host <host> --smtp-host <host> [--imap-port <port>]
                      [--smtp-port <port>] [--username <login>] [--smtp-username <login>] [--name <name>]
pinecall carriers drop [<account>]
```

A carrier account is **where the org's numbers live**, and the org holds as many as it has: a
Twilio account, a SIP peer (its own PBX, or a carrier with no API here), a WhatsApp number at
Meta, a Facebook Page (its Messenger, and the Instagram account linked to it), a mailbox. An account is the org's, one for both environments; a number it owns is routed to an agent with
[`numbers import`](#numbers), in the environment it should answer in. So bringing a Twilio number to an
agent is two verbs:

```console
$ pinecall carriers add twilio --account-sid AC0123… --user SK4567… --label Clínica
Twilio secret (the API key's, or the auth token):
kept: AC0123… · twilio · Clínica
  route one of its numbers: `pinecall numbers import <+34…> --agent <slug>`
$ pinecall numbers import +34910000000 --agent clinica-norte
```

**Every secret is read on stdin, never from the command line**, where `ps` and the shell's history
would keep it: typed with nothing echoed on a terminal, or piped one per line —
`printf '%s\n' "$TWILIO_SECRET" | pinecall carriers add twilio …`. A SIP peer reads its password,
and its outbound password on a second line when `--outbound-username` is given; a WhatsApp number
reads Meta's token, and the Meta app's secret on a second line. Nothing is printed back: the gateway
seals each secret under the platform's vault key and answers the account by its id.

- **Twilio.** `--user` is an API key SID (make one at Twilio → Account → API keys, and revoke it
  there any time) or the account SID again, with the auth token as the secret. The pair is tried
  against Twilio before anything is kept, so a pair Twilio refuses is `Twilio refused these
  credentials` and exit 2. With a Twilio account the platform finds the trunk that points at it, or
  makes one, when a number is imported.
- **A SIP peer.** `--address` is each network it calls from, repeated: an IPv4 address or a network
  no wider than a `/24`, public. Each one **waits for the operator** to approve it before
  5060 opens to it; `show` prints `waiting`, `approved` or `refused` beside each. The four
  `--outbound-*` flags say where the platform dials it; unsaid, the platform dials with the pair it
  registers with.
- **WhatsApp.** `--phone-number-id` is the number's id at Meta. Two secrets are read: the access
  token, then the secret of the Meta app the number lives in (App settings ▸ Basic), which Meta signs
  the number's messages with. An empty second line keeps the app secret given before, so a token is
  renewed by typing the token alone. Meta is asked for that number with that token before anything is
  kept, so an id or a token Meta does not open is `Meta does not open WhatsApp number <id> with this
  token: …` and exit 2. `add` and `show` then print what goes in the Meta app's WhatsApp ▸
  Configuration ▸ Webhook, without which the agent replies but never hears a message:

  ```console
  $ pinecall carriers add whatsapp --phone-number-id 105512345678901 --label Clínica
  WhatsApp access token:
  Meta app secret (empty keeps the one given before):
  kept: 105512345678901 · whatsapp · Clínica
    in your Meta app, WhatsApp ▸ Configuration ▸ Webhook:
      Callback URL   https://cloud.pinecall.io/v1/whatsapp/webhook
      Verify token   org_8f2c….3f9ac01d77b24e6a8c5d1f0b9e7a6c42
      then subscribe to the webhook field `messages`
  ```

  The Meta side, step by step, is [WhatsApp](https://docs.pinecall.io/integrations/whatsapp/).
- **A Facebook Page.** `--page-id` is the Page's id at Meta. Two secrets are read: a Page access token
  of your Meta app (the dashboard's, Messenger ▸ Messenger API Settings, answers Messenger alone; one
  that answers Instagram too is made in the Graph API Explorer, step by step in
  [Messenger and Instagram](https://docs.pinecall.io/integrations/messenger-and-instagram/); a Page
  with `--instagram-id` and a token that cannot answer it is refused, naming what it lacks), then the app's secret,
  which signs every message Meta delivers for the Page and its Instagram account; an empty second line
  keeps the one given before. The token must open the Page's conversations (a refusal is `Meta does not
  open Facebook Page <id> with this token: …` and exit 2), and the Page is subscribed to the app for its
  messages. `--instagram-id` is the Instagram professional account linked to the Page (the app's
  Messenger ▸ Instagram settings show it): the token Meta's dashboard generates carries `pages_messaging`
  alone and reads nothing of the Page, so the account is said here; a token that may read the Page
  (`pages_read_engagement`) names the Page and its account by itself. Bringing the Page again with a new
  token alone keeps its secret and its Instagram account. Pinecall gives the app its webhook too, the
  same callback URL and verify token WhatsApp's are, with the message fields chosen (verifying the
  callback in Meta's dashboard alone chooses none, and then Meta delivers nothing). Its Messenger and its
  Instagram are then given to an agent:

  ```console
  $ pinecall carriers add messenger --page-id 1472943555898656 --instagram-id 17841400000000001 --label "Pinecall Prueba"
  Facebook Page access token:
  Meta app secret (empty keeps the one given before):
  kept: 1472943555898656 · messenger · Pinecall Prueba · Instagram 17841400000000001
  $ pinecall numbers import 1472943555898656 --agent front-desk --channel messenger --account 1472943555898656
  $ pinecall numbers import 17841400000000001 --agent front-desk --channel instagram --account 1472943555898656
  ```

  The agent only answers on these channels: Meta lets a Page reply within 24 hours of a contact's last
  message, and nothing writes first. The Meta side is [Messenger and
  Instagram](https://docs.pinecall.io/integrations/messenger-and-instagram/).
- **A mailbox.** `--address` is the mailbox, which the account is named by. The mailbox's password
  is read first; with `--smtp-username`, a relay's password on a second line (Amazon SES's SMTP
  credentials, say), an empty one keeping the one given before. IMAP is 993 over TLS and logs in as
  `--username`, the address when unsaid; SMTP is 465 over TLS, or STARTTLS on any other port (587).
  Both logins are tried before anything is kept, so a refusal is `<address> cannot be read and
  answered: …` and exit 2. The address is then given to an agent with `pinecall numbers import
  <address> --agent <slug> --channel email`, and the agent answers every email that arrives from
  then on, set in the org's layout ([`email`](#email)).

`add` with an account the org already holds **replaces its secret**: that is how a key is rotated.
An account's id is its own: Twilio's account SID, the peer's username, Meta's phone number id, the Page's id.
`list` is every account, oldest first, one line each with its id and how many numbers it routes in
the environment asked — and, when there are several, the reminder that `numbers import` names one
with `--account`; `show` is one, the org's only account or the one named; `drop` forgets one, and with several the id is required. **Its numbers
stay routed** until each is let go with `numbers drop`, so forgetting an account never silences a
line by surprise. The same accounts are the console's **Numbers** screen, *Add a number*, and its **WhatsApp** screen —
[the console](https://docs.pinecall.io/guides/console/) — and the REST endpoints are
[phone numbers](https://docs.pinecall.io/concepts/phone-numbers/), "Accounts and numbers".

## `limits`

```
pinecall limits [--prod]
```

**What the org may use in this environment, and what it used.** Every limit the deployment gave the
org (`GET /v1/limits`) as what is used of it; a limit with no number is no limit, and `0` refuses
everything. Minutes, messages, LLM tokens, evals, simulations and the budget (the dollars its calls
cost, sandbox and production together) are this month's and start again on the first (UTC); calls at
once, agents, seats, bought numbers, hosted apps, memory facts and knowledge chunks are what the org
holds now. A refusal past a limit is a `429` naming it, and the agent's log gets `credits.exhausted`,
whichever limit it was.

The `keys` line is **whose keys a call runs on**: the vendors the org brought keys for
([`providers add`](#providers)), and the ones the runtime lends it. A vendor in neither refuses
the call before it starts — bring a key for it.

The quotas are a table — used, the limit (`—` for none), and when a monthly one with a limit starts
again. A quota nothing was used of and no limit is set on is not a row of its own: the untouched
ones are named together on one line, so a new org reads the few numbers that mean something. On a
deployment that sells plans, the last line is where to buy more.

```console
$ pinecall limits
sandbox
QUOTA             USED    LIMIT  STARTS AGAIN
minutes           12      30     1 Nov
messages          41      —
LLM tokens        18,210  —
evals             40      100    1 Nov
simulations       3       —
budget            $1.20   —
calls at once     0       1
agents            1       —
seats             2       —
bought numbers    0       0
memory facts      14      —
knowledge chunks  226     —
nothing used, no limit: hosted apps
keys  yours: anthropic · the runtime lends google, cartesia, deepgram
```

The MCP's `usage` answers the same, keys included.

## `providers`

```
pinecall providers [catalog] [--does llm|stt|tts] [--all]   # the vendors a call runs on; --all every one
pinecall providers add <vendor>     # the key on stdin, never on the command line
pinecall providers rm <vendor>
pinecall providers list             # only the ones this org brought
```

```console
$ pinecall providers --does tts
VENDOR      DOES         STANDING
livekit     llm stt tts  ready
elevenlabs  stt tts      ready
2 run a call here · 2 have no key · 1 stand at no plugin · ours: llm livekit · stt elevenlabs · tts elevenlabs
  → pinecall providers add <vendor> brings a key · --all lists every vendor and the realtime models
```

With nothing after it: every vendor this build runs — every one LiveKit ships a plugin
for, plus `livekit` itself, which is LiveKit Inference and fronts most of them on the platform's own
project with no vendor key at all. `standing` is the one word for what each is still waiting for:
`ready` is the only one that runs a call, `no plugin` and `no key` are the operator's to fix, and
`its own` is a vendor whose credentials are a chain or a pair and never one key anybody could
bring. The table is the vendors a call runs on now (`ready`, `its own`); the rest are a count per
standing, since thirty rows of `no key` say one thing — `--all` lists every vendor with its
standing. Any of these
names — or any of its aliases — is what `agent set --stt`, `--llm` and
`--tts` take: the six knobs are the agent's settings, and `pipeline` only reads them back. Under
the table, how many run a call, how many wait and on what, and which the platform runs each job on
(`ours: …`). `--all` adds a table of the vendors whose plugin names realtime models — `xai
grok-voice-latest, grok-voice-3.0, …` — the models that hear and speak themselves, which
`agent set --realtime xai/grok-voice-3.0` runs the voice calls on.

A key added here is this org's own account with that vendor, and every call of this org runs on it
from the next one. It is tried before it is kept — the vendor is asked one small thing on it, as a
call would ask — and one the vendor turns away is refused in the vendor's words, with nothing kept. A vendor nobody brought runs on the deployment's own key **when the deployment
lends it** to the org — every vendor, some, or none, set by its operator per environment — and is
refused before the call starts when it does not; [`limits`](#limits) prints which. `add` reads the key from
**stdin** — typed with nothing echoed on a terminal, one piped line off one — and never from a
flag: argv is visible in `ps` to every user on the platform, and a key pasted as an argument is a key in
the shell history.

No endpoint a person reads ever answers with a provider key: `list` prints the vendors and nothing
else, not a value, not a prefix, not a fingerprint. The one endpoint that reads a key back is the
**worker's** — `GET /v1/agents/{slug}/provider-keys`, an org's own keys handed to the org's own
process, on that org's key — which is the whole reason the vault exists. A key that was lost is set
again. A runtime with no `PINECALL_VAULT_KEY` cannot keep somebody else's
secret and says so with a 503; the vault, and how to turn it on, is the gateway API's §6.

## `voices`

```
pinecall voices [--tts <vendor>] [--language es] [--country ES]
pinecall voices play <voice> ["the words"] [--tts <vendor>] [--model <model>] [--language es] [--save file.wav]
```

```console
$ pinecall voices --language es --country ES
VOICE                                 NAME                            GENDER     FROM
35b2cfc1-e6fb-4d69-a598-c1780612be4a  Darío - Steady Operator         masculine  ES castilian
a7beff01-8f8b-4809-bfe6-e2166e57e0c2  Iria - Thoughtful Communicator  feminine   ES castilian
de38f545-c574-44e8-9b54-a7d6fec1c6b1  Marta - Friendly Guide          feminine   ES castilian
3 voices · in es
  → pinecall voices play <id> says a line
$ pinecall voices --tts google
VOICE          GENDER  LANGUAGES
Achernar       female  de en es fr it ja nl pt
Achird         male    de en es fr it ja nl pt
…
30 voices · 8 languages
  → --language <tag> keeps one · pinecall voices play <id> says a line
$ pinecall voices --tts rime
rime lists no voices: its voice is the vendor's own id, set as it is — these list theirs: cartesia, elevenlabs, inworld, nvidia, speechify (--tts <vendor>)
$ pinecall voices play de38f545-c574-44e8-9b54-a7d6fec1c6b1 "Hi, this is Clínica Norte's assistant." --language en
de38f545-c574-44e8-9b54-a7d6fec1c6b1 · first audio 578 ms · whole sentence 915 ms · afplay
```

With nothing after it: the vendor's voices, one row a voice with every language it speaks — a
vendor that lists the same thirty voices in eight languages is thirty rows, not two hundred and
forty — by name; with `--language`, that language's alone, said once under the table. The vendor `--tts` names, else
the one your corner's `tts` runs on, else the runtime's default (`providers` says which), so `no voice matches`
with no `--tts` is that vendor listing none in the language; a vendor whose plugin lists its voices with no
language at all (ElevenLabs) cannot be narrowed by `--language`, and says so — the id the agent's
`voice` setting takes, then the name where it is not the id, the gender, where the accent is from
(a column left out when no voice of the list says) and the languages; last, how many there are and
how to hear one. The country is the column that matters for Spanish: `ES` is Spain and `MX` is
Mexico, and a language code does not tell them apart; `--country` keeps one. The vendor is `--tts`,
or **the platform's own voice** when none is named — `defaults.tts` of `GET /v1/providers`, what an
agent that names no vendor speaks with. A vendor lists its voices when its livekit plugin does —
ElevenLabs, Inworld, NVIDIA and Speechify — or when the platform's providers row lists them for it, as
data (`listed`, by vendor and language: on `cloud.pinecall.io`, Cartesia's in Spanish and English, and Google's thirty Gemini voices in each of its eight languages);
`voices_listed` in the same catalogue says which, and it is what the console's picker reads too. A
vendor listed by neither takes its voice as the id the vendor gives it: `voices` says so, names the
vendors that list theirs, and exits 1 without asking for a list. Any id plays, listed or not.

`play` says the words in that voice through the vendor's own plugin, exactly as a call would build
it (`POST /v1/voices/sample`, the wire's `VoiceSample`), and plays the WAV on this machine with
whichever of `afplay`, `ffplay`, `play`, `aplay` or `pw-play` it finds — a player that fails is
said so, with the file kept and named, and exit 1. With no words the gateway reads one line in the
language, so every client hears the same one. Beside it are the vendor's two numbers: how long
until the first audio — the wait a caller hears after they stop talking — and the whole sentence;
a dash when the gateway sent none. `--save file.wav` keeps the WAV there and plays it from there.
It runs on the org's own key for the vendor when it brought one, and on the platform's otherwise; both
endpoints ask for `pipeline`, the scope that may change the voice. The gateway refuses in one sentence
what the settings endpoint would refuse — a voice its vendor does not have, a vendor this build has no row for, a
model it does not vouch for, more than 400 characters (`422`) — and says `429` past thirty samples
a minute on one key, `503` when nobody has a key for the vendor, `409` when the vendor refused
that key, `502` when it did not answer. The voice it plays is set with `pinecall agent set --tts
cartesia --tts-model sonic-3 --voice <id>`: a model tried with `--model` is kept only when
`--tts-model` names it too.

## `walks`

```
pinecall walks [--agent <slug>]
pinecall walks play <walk> [--agent <slug>]
```

```console
$ pinecall walks
WALK  TITLE      SENTENCES  LENGTH  VOICE
tour  Site tour  5          21s     cartesia f786b574-daa5-4673-aa0c-cbe3e8534c02
$ pinecall walks play "site tour"
› Hi! I'm Pip. Let me show you around Brightside Dental. It takes about twenty seconds.
› Up here are our services. Whitening is the one most people ask about.
…
tour · 5 sentences · afplay
```

A tutor agent (a class that extends `Tutor` from `@pinecall/dot/agent`, an experiment) records each
macro of its folder in its own voice as `start` or a deployed app holds it, and publishes them as its
walks: a visitor plays one from the page with no call. `start` says so once the agent is registered,
`walk tour · 5 sentences · 0:21 · …`, and records only what changed: a sentence recorded before, in
the same voice, costs nothing. `walks` reads what the agent published in this env (`--prod` for
production's), the same document the page reads with no key (`GET /v1/agents/{slug}/public/walks`):
each walk's name, the title its button shows, its sentences, its length and the voice it was
recorded in; an agent that published none says so. `play` plays one here, named by its name or its
title, a sentence at a time on the first player this machine has, each sentence printed as its
audio starts; `no walk pricing: there are tour` names the ones there are.

## `dial`

```
pinecall dial <agent> <number> [--from <number>] [--state <json>] [--metadata <json>] [--greeting <words>] [--instruction <words>]
```

```console
$ pinecall dial reminder +14155550142 --instruction "Remind Ana of her cleaning tomorrow at 9:30 and ask her to confirm."
reminder is calling +14155550142 from +14155550134 · production
  → pinecall calls show call_5f0c2a9d41c84e1f9d2b7c1a6e3f8b20 follows it
```

The agent calls the number from one of its own, and the answer comes before anything rings.
Somebody must be holding the agent. `--state` is the state the agent's call opens in and
`--metadata` what its `call.started` carries, each a JSON object. `--greeting` is the words the call
opens with, over the agent's own greeting. `--instruction` is what the call is for: the agent reads
it for the whole call and, with no greeting given, opens on it. Every dial passes the org's guards
first (who may be called, when, how often); one that is refused rings nobody, and the refusal names
the guard.

## `text`

```
pinecall text <agent> <number> <words> [--from <number>] [--metadata <json>] [--instruction <words>]
pinecall text <agent> <address> [words] --subject <words> [--from <address>] [--metadata <json>] [--instruction <words>]
```

```console
$ pinecall text reminder +14155550142 "Ana, your cleaning is tomorrow at 9:30. Reply here to change it."
reminder wrote to +14155550142 from +14155550134 · production
  → pinecall sessions call_8c1d4e7a2b5f4c0e9a3d6b1f7e2c5a90 reads the conversation
$ pinecall text reminder ana@example.org --subject "Your visit" --instruction "Remind Ana of her cleaning."
reminder wrote to ana@example.org from front-desk@brightside.example · production
  → pinecall sessions call_2f7a9c1e4b8d4a6f9e0c3b5d7a1e8f24 reads the conversation
```

The agent sends the contact one SMS, from a number it answers SMS at (`--from` picks one of several),
and what they answer reaches it on that conversation, with these words before it. To an address it
writes the first email of a thread instead, from an address it answers email at, under `--subject`
(required): the contact's reply lands on the same conversation. An email's words may be left out,
and the agent writes the email itself, on `--instruction`, as a dialled call with no greeting opens.
`--metadata` and `--instruction` are `dial`'s: what the conversation's `call.started` carries, and
what it is for, which the agent reads throughout. Somebody must be holding the agent. A contact whose
SMS conversation is still open is written on it; any other passes the org's guards first, as a dial
does, and one that is refused is sent nothing. A contact who asked for no more messages is written
to by nobody (`pinecall data consent <number|address>` says who did).

## `template`

```
pinecall template <agent> <name> --to <number> --language <code> [--var <words>]… [--from <number>] [--text <words>] [--metadata <json>]
```

```console
$ pinecall template reminder visit_reminder --to +14155550142 --language en_US --var Ana --var "tomorrow at 9:30"
reminder would send visit_reminder to +14155550142 · sandbox · simulated: nothing was sent
  → --prod sends it: Meta charges the number's account for a template
$ pinecall template reminder visit_reminder --to +14155550142 --language en_US --var Ana --var "tomorrow at 9:30" --prod
reminder sent visit_reminder to +14155550142 from +14155550134 · production · wamid.HBgLMTQxNTU1NTAxNDIVAgARGBI4MjdBQTFFQzEyNDY5NERFQjcA
```

The agent sends the contact one WhatsApp template: the message approved at Meta that opens a
conversation there, and the one Meta charges for, on the account of whoever owns the number. `<name>`
is the template's name and `--language` the code of the language it was approved in; each `--var`
fills the body's next `{{n}}`, in order. In production it leaves from the number the agent answers
WhatsApp at (`--from` picks one of several) and the line ends with Meta's id of the message. **In the
sandbox nothing is sent**: the answer says what would have gone, and the agent needs no WhatsApp
number there. A contact who asked for no more messages is written to by nobody (`pinecall data
consent <number>` says who did). What Meta refuses (a template it does not know, a number not on
WhatsApp) is said in its own words.

`--text` is what the template says once filled, and it puts the message on the contact's
conversation: those words are the first turn of an outbound WhatsApp call, what the contact answers
reaches the agent with them before it, and a second line names the call (`pinecall sessions <call>`).
`--metadata` is what that call's `call.started` carries. Somebody must be holding the agent. A
contact whose conversation is still open is written on it, and no template is sent. With no `--text`
the template is said on no conversation: what they answer opens one as any message does.

## `email`

```
pinecall email layout [show]
pinecall email layout set <file.html>
pinecall email layout text
pinecall email layout preview "<words>" [--subject <subject>] [--file <file.html>] [--text-only] [--out <file.html>]
pinecall email layout clear
```

```console
$ pinecall email layout set acme.html
the org's own layout · 2,418 characters
  → pinecall email layout preview "<words>" shows a reply in it
$ pinecall email layout preview "Hola Ana,\n\n- **sábado** 10 a 14" --subject Horarios --out reply.html
subject  Re: Horarios

  Hola Ana,

  - sábado 10 a 14

HTML written to reply.html
```

An agent answers an email in its own words, and they are set in the org's **layout**: an HTML file
that says `{{content}}` once, where the reply goes, and `{{subject}}` wherever the subject should
show. `set` keeps one (refused here when the file says `{{content}}` nowhere or twice); `clear`
goes back to the plain one, which every org starts with: the reply on white, in nobody's brand.
`preview` sets words in the layout as a reply would be and sends nothing: `--file` tries a layout
before it is kept, and `--out` writes the HTML to open in a browser. A `\n` in the words is a new
line. The words are read for paragraphs, `-` lists, `**bold**`, `*italics*`, links and images
(`![what it shows](https://…)`); everything else is text.

An org that wants **no template** has two ways. `clear` keeps the plain layout: the words as simple
HTML, their links and images live, on white. `text` goes further: the org's emails are sent as text
alone, one `text/plain` part and no HTML, the marks taken off and each link's address beside its
words. `show` says which it is, `preview --text-only` shows an email that way before it is chosen,
and `set` or `clear` brings HTML back. The mailbox itself is a carrier account
([`carriers add email`](#carriers)).

## `callbacks`

```
pinecall callbacks [--agent <slug>] [--after <cursor>]
```

```console
$ pinecall callbacks
nobody is waiting for a call back
```

The numbers people left when every seat of the fleet was taken: a phone caller the overflow agent
answered, or a web visitor who left a number at the widget after `POST /v1/tokens` answered `503`.
One line each — when, the agent, the number, the channel, who took it — oldest first, and a
`→ --after <cursor> reads on` line when there is another page. The runtime records them
(`callback.requested`, on the agent's log); dialing back is your app's.

```
2026-09-11 19:20  clinica-norte  +34600000000  phone  via overflow on call_9f2c…
2026-09-11 19:22  clinica-norte  +34611111111  web    via the widget
```

## `data`

```
pinecall data erase call <call-id> --yes
pinecall data erase contact <number|id> --yes
pinecall data erasures [--json]
pinecall data reads [<call-id|number>] [--json]
pinecall data policy [--retention-days <n> | --keep-all] [--calling-hours <from>-<until> | --any-hours]
                     [--per-number-day <n> | --no-per-number] [--consent-everywhere | --consent-by-law]
                     [--disclosure '…' | --platform-disclosure | --no-disclosure]
                     [--recording-notice | --no-recording-notice]
                     [--sms-stop-reply '…' | --carrier-stop-reply | --no-sms-stop-reply]
                     [--sms-help-reply '…' | --carrier-help-reply]
                     [--sms-stop-words BAJA,ALTO | --standard-stop-words] [--json]
pinecall data consent <number> [--give express|written --source '…' [--text '…'] [--evidence '…'] | --opt-out]
pinecall data dnc [list [--after <cursor>] | add <number>… --source '…' | import <file> --source '…']
pinecall data export [--out <file.jsonl>]
```

```console
$ pinecall data reads
2026-10-09 12:15  log        call_92dce20e53d044dcb925c69c13db72f7  by m_berna_default  (sandbox)
2026-10-09 12:12  memory     +34600000001                            by m_berna_default  (sandbox)
$ pinecall data policy
retention:      every sealed call is kept until it is erased
calling hours:  a number is rung at any hour of its day (a +1 number: 8-21)
per number:     no limit of calls to one number a day (a +1 number: 3)
consent:        a +1 number needs a consent on file
$ pinecall data erasures
nothing erased yet
```

What the org keeps in the environment the key acts in (`--prod` for production), and taking it out.

`erase call` takes one ended call: its log, its facts, the memories it taught and its recording,
in one transaction (`DELETE /v1/calls/{call}`); a call still running is refused. `erase contact` is
a person's "delete my data": every call they were on in the environment and every fact kept of them
(`DELETE /v1/contacts/{contact}`), by the number or the id the call carried — the number that called, or
on an outbound call the number called. Neither can be undone,
so both ask for `--yes`. What the law asks the org to keep stays: a consent recorded and a place on
the do-not-call list are the org's records about the number, not facts about the person, and
`data consent <number>` reads them after the erasure as before. The dial ledger keeps the numbers and the time of a call, never what was
said: a carrier's traceback asks for it.

```
$ pinecall data erase contact +14155550142 --yes
2026-09-29 18:02  contact +14155550142  3 call(s), 212 entries, 4 memories, 3 recording(s)  by m_ana
```

`erasures` is the trail (`GET /v1/org/erasures`): what went, when, and who asked — a person, a key,
`retention` for the nightly run, `operator` for an org erased whole. It outlives the org.

`reads` is who read the org's calls (`GET /v1/org/reads`): a person reading a call's log or its
recording at the console or with their key, a server's key reading one (its key id is the reader),
the operator reading one off the platform, and a traceback the operator ran on a number — once an
hour per reader, call and kind, newest first; a call id or a number after it narrows the list to that
one. It is the environment's own, the sandbox's or, with `--prod`, production's. A visitor's page
reading its own call and the fleet serving it write nothing. It is the access log a breach
notification starts from.

`policy` is the org's compliance settings, one row at `GET`·`PUT /v1/org/policy`, read with no flag
and changed a field at a time (the row is read and written back whole, so the other fields stay):
`--retention-days <n>` is how many days a sealed call is kept before the platform's nightly run erases
it, `--keep-all` clears it; `--calling-hours 9-20` the hours of the called number's own day a call
may ring, `--any-hours` clears them; `--per-number-day <n>` how many times one number is rung in 24
hours, `--no-per-number` clears it. A US or Canadian number keeps the US floor — 8 to 21 and three
a day — whatever is set wider; the sandbox and your own verified phone are held to neither.
`--consent-everywhere` asks for a consent on file for a number of any country, `--consent-by-law`
for a `+1` number only (the default).

What a spoken call says before its greeting is the policy's too, said in the agent's voice and
logged as its first `turn.agent`. An outbound call opens with the disclosure: the platform's
sentence in the agent's language by default (*"This is an automated assistant calling on behalf of
Clínica Norte."*, `--platform-disclosure`), your own words (`--disclosure '…'`), or none
(`--no-disclosure`, and then your greeting must say it is an automated assistant). A recorded call,
either direction, then says *"This call may be recorded."*; `--no-recording-notice` turns that off.

```
$ pinecall data policy --retention-days 365 --calling-hours 9-20
retention:      a sealed call is erased 365 day(s) after it started
calling hours:  a number is rung from 9:00 to 20:00 of its own day
per number:     no limit of calls to one number a day (a +1 number: 3)
consent:        a +1 number needs a consent on file
outbound opens: the platform's sentence ("This is an automated assistant calling on behalf of …")
recording:      a recorded call says "This call may be recorded."
SMS STOP:       taken off the list; the carrier confirms it
SMS HELP:       left to the carrier and the agent
set by m_ana
```

**A contact who texts STOP is written to no more.** STOP, STOPALL, UNSUBSCRIBE, CANCEL, END, QUIT,
REVOKE and OPTOUT, as the whole message and whatever their case or punctuation, put the number on
the do-not-call list before the model reads anything, and the agent writes to it no more until the
contact texts START, UNSTOP or YES. A contact who asks in other words ("please stop texting me") is
taken off by the agent itself, which has a tool for it on every SMS conversation. The three settings:

- `--sms-stop-reply '…'` is what they are told. Left to the carrier (`--carrier-stop-reply`, the
  default) Pinecall sends nothing after a stop word, since Twilio confirms those itself and blocks
  the number for that contact; and it sends its own one sentence when the agent took them off, which
  the carrier knew nothing of. `--no-sms-stop-reply` says nothing in either case.
- `--sms-help-reply '…'` is what a contact who texts HELP or INFO is told. Unset
  (`--carrier-help-reply`), the word is the carrier's on a long code, and the agent's where it
  arrives.
- `--sms-stop-words BAJA,ALTO` adds the words your contacts stop with in their language;
  `--standard-stop-words` goes back to the standard ones.

Who stopped is on the list (`pinecall data dnc`), with the words and the conversation they said it on
(`pinecall data consent <number>`). A number on it is not called either.

`consent <number>` is what stands for a number in the environment — consented, on the do-not-call list,
or nothing on file — and every fact about it, newest first (`GET /v1/org/consents/{number}`).
`--give express|written --source '…'` records a consent, with the `--text` the person agreed to and
an `--evidence` (a URL, a document id); `--opt-out` puts the number on the list. A call to a US or
Canadian number in production needs a consent on file (or one sent with the dial), and a number on
the list is never dialled, whatever consent the dial carries: only a consent recorded here lifts it.

```
$ pinecall data consent +14155550142
+14155550142  on the do-not-call list
  2026-09-29 18:40  opt_out   the caller asked the agent  by agent:front-desk  on call_9f2c…
  2026-09-20 10:02  express   the booking form  by m_ana
```

`dnc` is the list itself (`GET /v1/org/dnc`, a page at a time), `dnc add <number>…` puts numbers on
it, and `dnc import <file>` takes a file of them, one a line — the org's own list, or the scrub of
the National Do Not Call Registry the org ran on its own account (`POST /v1/org/dnc`). Both ask for
`--source`, which the list keeps beside each number.

`export` streams the org's environment whole as JSON Lines (`GET /v1/org/export`): a header, every call
with its facts and its whole log, every memory, every version of every agent's settings and words,
every knowledge document. `--out` writes a file and says so on stderr; without it, stdout, for a
pipe. Recordings are not inlined: `pinecall sessions` names them.

## `login`

```
pinecall login [gateway-url] [--no-open]
```

`login` **prints a link and opens it**. You sign in there — in a browser, where a password belongs,
where the browser autofills it and a password manager holds it — and the page hands this terminal a
key of its **own**: minted for you, labelled as this machine, revoked on its own from the API keys
screen. Nothing types a password into a shell, and the day your org signs in with Google this verb
does not change.

```console
$ pinecall login https://pinecall.miempresa.com
open this to sign in:
https://pinecall.miempresa.com/cli?c=cli_…

waiting…
signed in to https://pinecall.miempresa.com as Ana García · org clinica

what this runtime gives your agents
  ears      openai/deepdml/faster-whisper-large-v3-turbo-ct2   served here
  thinking  openai/nemotron-3.5-lightning:30b-a3b              served here
  voice     cartesia                                           needs a key

a stage that needs a key: pinecall providers add <vendor>
```

**Once per machine and gateway, and every verb runs on it.** The key is proved at `/v1/whoami` and
kept in `~/.pinecall/session.json` with the org it acts in. It chooses no org: you may belong to
many, and each project names its own in its `pinecall.json` ([where the key comes
from](#where-the-gateway-and-the-key-come-from)). Signing in again at a gateway replaces the
sign-in there and drops the keys minted from the old one. After it, the gateway says what it gives
your agents a stage at a time (`GET /v1/providers/advice`): an open model it serves, a vendor it
lends, your org's own key, or one your org must bring; a gateway that does not say is left out.

With no URL it is `https://cloud.pinecall.io`, and it says so above the link, so a person who meant
their own platform sees the assumption before anything is kept. The key opens both environments of
that gateway; the sandbox keeps no password of its own. The word in the link dies in ten minutes
and on first collection; a terminal with no browser, or `--no-open`, prints the same link and you open it from
wherever you are. A runtime on this machine (`pinecall-runtime setup`) signs it in by itself, and a
server has no login at all: it runs on a server's token from the console's API keys screen, kept in
its secrets as `PINECALL_KEY` ([production.md](https://github.com/pinecall/pinecall/blob/main/sdk/typescript/docs/production.md)).

## `whoami`

```
pinecall whoami [--prod]
```

**Each fact said once, a label a line.** Where, on the first: the gateway every verb finds
([above](#where-the-gateway-and-the-key-come-from)) by its host, the org the key is in (its slug, or
its id when the gateway carries none) and the environment this command acts in — the sandbox, or
production with `--prod`. `key`: its id and the label it was issued under. `from`: where it came from
(the environment, the project's `.env`, or your sign-in). `opens`: a person's key both environments, the sandbox without `--prod` and production with it while
their switch is on, and the sandbox alone until an admin turns the switch on; a server's token the one
its prefix names. The exit code is 0 when the gateway said who the key is, and 2 when it refused, in
its words, when there is no key, or when it answers 404 — as every refusal of the gateway is
([exit codes](#exit-codes)). The key itself is neither printed nor sent anywhere else.

```console
$ pinecall whoami
cloud.pinecall.io · org clinica · sandbox
  key   k_4f2a1d9c66b30e17 · ana-macbook
  from  your sign-in (~/.pinecall/session.json)
  opens the sandbox, and production with --prod: a person's key
```

## `mcp`

```
pinecall mcp
pinecall mcp install [--list | --remove]
```

```console
$ pinecall mcp install --list
assistants on this machine:
  Claude Code     registered      /Users/you/.claude.json
  Claude Desktop  registered      /Users/you/Library/Application Support/Claude/claude_desktop_config.json
  Codex           registered      /Users/you/.codex/config.toml
  Cursor          not installed   /Users/you/.cursor/mcp.json
```

With nothing after it, the MCP server on stdin and stdout, for an assistant to launch. Its tools
sign this machine in, link a project and write a new one; they act in the sandbox, and in
production when a tool is asked with `prod: true` — the org's switch still decides. An agent its `start` tool holds runs in a
thread of the server itself (a Ruby or Python agent is refused there: run `pinecall start`); the
only process it starts is `pinecall-runtime`, for the `runtime` tool's `up`, `recommend` and
`down`. No answer carries a key. `install` writes `npx -y pinecall@latest mcp` into every assistant installed here, copying
each file to `.bak` first and leaving every other entry and comment as it was; `--list` changes
nothing, `--remove` takes it out. Every tool, and every assistant's file:
[the-mcp.md](the-mcp.md).

---

# What it remembers, and what it knows

## `docs`

```
pinecall docs list
pinecall docs drop <base> [--yes]
pinecall docs push [dir] [--base <name>] [--language <code>] [--replace] [--agent <name>] [--file agent.tsx]
pinecall docs pull [dir] [--base <name>] [--agent <name>] [--file agent.tsx]
pinecall docs rm <path> [--base <name>] [--agent <slug>]
pinecall docs eval [docs.json] [--base <name>] [--k <n>] [--agent <name>] [--file agent.tsx]
pinecall docs attach <base> [--k <n>] [--mode retrieved|tool] [--min-score <x>] [--agent <slug>] [--team]
pinecall docs detach <base> [--agent <slug>] [--team]
pinecall docs attached
                                        … and any of them with --prod, in production
```

`attach` names a base the env has (`pinecall docs list` lists them): one it has not is refused with
exit 2, naming the `push` that would write it. `drop` takes a base, its files and its chunks out for
good, so on a terminal it asks once, and without one it does nothing until `--yes` says so.

**The documents a turn searches** — the RAG, and only that. **The folder is a checkout of the
base.** `push` reads every `*.md` under the directory — the agent's own `agents/<name>/docs/` when
none is named, which `new` and `generate agent` write with a README and the repository tracks like
the rest of the agent's folder — and writes them into `PUT /v1/knowledge/<base>` **by path**: a file
the folder has is written, cut and embedded again only where it changed; a file the base has and the
folder has not is kept, so a document added in the console's Knowledge ▸ Docs survives the next push.
`--replace` makes the base the folder, as a push did before: what the folder has not is dropped. The
`README.md` at the folder's root is never sent — it describes the folder, not the business, and the
agent template ships one — and the push's line says so when one stayed behind. `pull` brings the
base back into the folder, one line per file: `written`, `unchanged`, or a file of the folder the
base has not, `not in the base (kept)` and never deleted — so what a manager wrote in the console
reaches the repository with the next commit. `rm <path>` takes one file out of the base, by the path
a push sent it under; a path the base has not is the gateway's 404, said as it is. At a project's root
with nothing typed, `push` and `eval` act on every agent that has documents or a golden, and name the
rest. The base is the agent's slug unless `--base` says otherwise. What the agent knows *by heart*
is not a document and is never pushed: it is [`pinecall agent knowledge`](#agent-knowledge).

**The base you push is the environment's the command runs in.** A push from a laptop writes the sandbox
base — what your own `pinecall start` answers from — and never the one the telephone answers from.
Production's is the same push with `--prod`, made in the release step of a deploy like a migration,
by the server's token or by a person whose switch is on ([production.md](https://github.com/pinecall/pinecall/blob/main/sdk/typescript/docs/production.md)). `list`
and `drop` read the same environment.

```console
$ pinecall docs push
clinica-norte · 7 files · 1 kept · 41 chunks · spanish · 812 ms      # base · files sent · base's others left as they were · chunks of the files sent · stemmed in · took
$ pinecall docs pull
agents/clinica-norte/docs/horarios.md  unchanged
agents/clinica-norte/docs/seguros.md   written
agents/clinica-norte/docs/borrador.md  not in the base (kept)
$ pinecall docs rm precios-2024.md
precios-2024.md gone from clinica-norte
```

`· 1 kept` is the file of the base the push did not touch — the one the console added — and
`· README.md skipped` closes the line when the folder's README stayed behind. The line counts what the push
sent: its files and the chunks they were cut into, so with a file kept it adds up to less than `docs list`,
which counts the whole base.

**The questions a section answers travel with it.** An HTML comment is never a chunk — a note to the
author stays the author's — but one is read: `<!-- asks … -->` under a heading, the questions that
section answers, one a line, invisible wherever the file is rendered. Each is indexed beside the
section in a caller's own words and counts as a chunk of the quota
([knowledge-bases.md](https://docs.pinecall.io/concepts/knowledge-bases/)).

**The base speaks a language.** Its words are stemmed with that language's rules, so a caller's
*sábados* finds *sábado* and an English reader's *supervise* finds *supervising*. `--language` says it
(`en`, `es`, `pt`, `fr`, `de`, `it`, `nl`, or the configuration's name); left out, the gateway counts
it from the files' own function words, and a folder that says none clearly — tables, names — is
indexed with no stemming at all: the push's line says so and how to say one (`no language counted
from the files, so no stemming: say it with --language <code>`). `list` shows each base's.

**`attach` says an agent reads a base.** It is one field of the agent's settings (`bases`),
written as the next version of the corner — yours, the team's with `--team`, production's with
`--prod` — with how a turn reads it: `--k` chunks, `--mode` (`retrieved`: the platform searches
before the turn and hands the model what it found; `tool`: the model decides when to search),
`--min-score`. A base attached twice is replaced, not doubled. `detach` takes it out, and taking
the last one out leaves an empty list rather than no field at all: this corner reads no base, and
the agent does not fall back to the team's. `attached` prints which agents read which base in the
environment asked. For an app written as code, set by its code, `attach` and `detach` are refused naming it.

```console
$ pinecall docs attach clinica-norte --k 4
clinica-norte · clinica-norte attached · your corner v4
$ pinecall docs attached
BASE           READ BY
clinica-norte  clinica-norte
```

**Several bases are one search, not several.** An agent that reads three collections has them
searched together on every turn — one query, one ranking over all of them — so a collection with
nothing to say about the question takes none of the turn's chunks. `--k` is how many chunks the
turn is handed (the most generous of the attachments), and `--min-score` is read against the base
that set it. The log's `docs.sources` names the base each chunk came from.

The class reaches the base from inside a tool, and nowhere else: `await
this.knowledge.search("horarios", { k: 3 })` asks the gateway for the best chunks of the bases the
environment attached, for these words ([writing-an-agent.md](https://github.com/pinecall/pinecall/blob/main/sdk/typescript/docs/writing-an-agent.md)). Which base is the
environment's to say, so a class that searches and registers in an environment where nothing is attached is
refused at registration, the agent's process printing the gateway's code before its words: `bad_shape: clinica-norte searches its bases, and none is attached to it in sandbox:
pinecall docs attach <base> --agent clinica-norte`. A base attached and never pushed is refused
the same way, naming `pinecall docs push`.

`eval` asks the base every question of a golden — `agents/<name>/test/goldens/docs.json`, a JSON list of
`{asks, expects}`, where `expects` is the heading path the answer should carry, or a list of paths
any of which does — and prints
`recall@k` and `nDCG@10`, computed by code with **no model in the loop**, plus every question it
missed and what came back instead. **With no `--k` it asks with the k this agent reads that base
with** — the attachment's, in this corner — because a golden asks what a turn gets: a base
attached with `--k 4` measured at the endpoint's default of eight answers a question nobody's calls
are asking. Exits 1 when anything missed, so CI can hold a base to it. A
golden is fixed and the index is the variable: never soften a question so a change can pass.

## `memory`

```
pinecall memory <contact>
pinecall memory forget <contact> [--yes]
pinecall memory policy [--agent <slug>] [--remember '…' …] [--forget '…' …] [--team] [--note '…']
pinecall memory eval [golden.json] [--k <n>] [--agent <name>] [--file agent.tsx]
```

```console
$ pinecall memory policy --team --remember alergias --remember "médico habitual" --forget pagos
clinica-norte · sandbox
  yours       v9 · nothing remembered
  team        v5
    remember  alergias
    remember  médico habitual
    forget    pagos
  production  v3 · nothing remembered
$ pinecall memory +34600000001
nothing remembered about +34600000001
```

Everything memory kept about one contact — the caller's number, or the id the app named — with the
current facts first and the ones a later call superseded dimmed, with the date they stopped
holding. `forget` erases all of it, the right to be forgotten; on a terminal it asks once, and
prints how many facts went. With nobody at a terminal — a script, CI — it erases only with
`--yes`, and exits 2 without it (`data erase` asks for `--yes` even at a terminal); `--yes` also skips the question.

`policy` alone prints what the agent remembers and forgets, corner by corner, or `set by the class` for an
agent whose class declares `memory`; with flags it writes
yours (`--team` the team's); for an app written as code, a write is refused naming it. Each category is its own flag — `--remember allergies --remember
'preferred name'` — and the policy written replaces the one before it. To take yours out so the
team's holds again: `pinecall agent clear memory`.

`eval` holds **recall** to a golden of `{holds, asks, expects}` — `agents/<name>/test/goldens/memory.json`:
each question brings its own facts, so no
contact of yours is read or written — they go to a scratch contact and are deleted again.

## `remember`

```
pinecall remember [paths] [--agent <name>] [--file agent.tsx] [--grep x] [--json]
```

```console
$ pinecall remember
clinica-norte · anthropic/claude-haiku-5-5 · 3 cases · 3 held · 5445 ms
  ✓ anota la alergia y nunca la tarjeta
  ✓ la mañana sustituye a la tarde, no convive con ella
  ✓ ni guarda un permiso ni borra lo que nadie desmintió
```

The cases are `agents/<name>/test/memory/`, one file per call written down.

The other half of memory: the **write** side. A case is one call written down — both speakers,
because nothing is re-run — the facts memory already holds, and what must come of it: which
categories got a fact, which never did, which values must not survive in any fact's text, and
which held facts the call contradicted.

Each case costs ONE model call, the very one a hang-up makes, run by the gateway against the
categories the agent's holder declared — your `pinecall start`, a colleague's, production's with
`--prod`; nothing is started here. Every answer is judged by code: a category is the class's own word, a
value is a literal, a supersession is an id — never one sentence compared to another, because two
ways of writing one fact are one fact. A fact the model files under a word the policy does not have is
written as `other`, and a case that expects the policy's word breaks, the report showing `kept` the
`add · other · …` it got.

---

## `deploy`

```console
~/acme-support $ pinecall deploy up --prod --note "reads the order's eta back"
acme-support · release 4 sent · 38 KB · 3b507661b052
  installing · the release before keeps answering meanwhile
  release 4 is live
  → pinecall deploy logs reads its lines
```

A project whose voice app (`app.ts`, `app.py` or `app.rb`, in its agents' language) names a page
(`app.page("ui/dist")`) is sent with it: the built folder rides
with the release though a `.gitignore` names it, and the answer says where Pinecall serves it. A page
that is not built is refused before anything is sent. A page the app keeps to one environment
(`app.page("site", { only: "sandbox" })`) is left out of a deploy to the other: that release is the
app alone, and the answer names no page.

```console
~/brightside-dental $ pinecall deploy up --prod
brightside-dental · release 5 sent · 212 KB · 9c1e44d07a31
  → its page: https://brightside-dental--acme.app.pinecall.io/
```

The platform runs the project for you: the same `pinecall start` you would run on a server
([production.md](https://github.com/pinecall/pinecall/blob/main/sdk/typescript/docs/production.md), "(c)"), in a container of its own on Pinecall's machines, with
nothing to keep up. **The whole guide — preparing a project, secrets, limits, CI, every refusal —
is [Deploy to Pinecall](https://docs.pinecall.io/guides/deploy/)**; what follows is the verb's reference. What it takes:

- **The project, packed.** Every file the project's `.gitignore` files leave in — each read where it
  sits, with no git asked, so a folder that is no checkout packs the same — and never
  `node_modules`, `.venv`, `__pycache__`, `.git`, `dist` or any `.env`: the key in `.env` is yours,
  and the app gets one of its own. 10 MB packed at most, 100 MB unpacked, 5 000 files; a link or a
  path out of the folder is refused.
- **Agents in TypeScript or in Python, one of the two.** A Ruby agent, or a project with agents in
  two languages, is refused before anything is sent.
- **TypeScript: a lockfile, and `@pinecall/agents` in the dependencies.** The platform installs from
  `pnpm-lock.yaml` (`pnpm install --frozen-lockfile --prod`), else `package-lock.json` (`npm ci`),
  else `package.json`; the version of `@pinecall/agents` the lockfile pins is the one that serves
  the agent.
- **Python: a `pyproject.toml`, and `pinecall` in its dependencies.** The platform installs it with
  uv on CPython 3.13 (`uv sync --frozen --no-dev` from `uv.lock`, else `uv sync --no-dev`), as
  `pinecall new --python` lays it out; the version of `pinecall` it resolves is the one that serves
  the agent.

Either install has five minutes at most, and the agent is started by the platform's own `pinecall`.
- **The app's name**: this folder's name, or `--name`. Lower-case words and dashes. The first
  upload makes the app — counted against the org's `hosted_apps` quota in that environment, and given a
  server's token of its own (`hosted app <name>` in the console's API keys); every later upload is its
  next release, numbered, never edited.

Then the platform installs the release, starts `pinecall start` (`--prod` in production) with the org's
[secrets](#secrets), its token and the gateway's address in the environment, and the verb follows
it: **live** once the release's agents have registered, which is when the release before is told to
drain — so a deploy cuts no call. A release that does not install, exits, or registers nothing in
two minutes is **failed**, printed with its last lines, and the release before keeps answering;
the verb exits 1. `--no-follow` returns once the upload is kept. Every verb below but `list` takes the
app as `--name`, this folder's name when left out; `rollback` takes `--no-follow` too.

Every agent under `agents/` runs in the one process, as `pinecall start` holds them at the root.
The sandbox's platform unless `--prod`; each environment hosts its own apps.

| | |
|---|---|
| `pinecall deploy list` | every app of the org in the environment as a table: the release live, and the newest when it is on its way or failed, with the first line it failed on |
| `pinecall deploy releases` | one app's releases, newest first: when, how big, who, and the note |
| `pinecall deploy rollback <n>` | release n's sources kept again as the next release, on the platform itself, and followed like any |
| `pinecall deploy logs [--follow]` | the last lines of the app's process, fresh: asking is what makes the platform send them, a beat or two later, so the verb waits up to fifteen seconds for lines read after it asked (older ones are printed with how old they are). `--follow` keeps printing the lines that come, until Ctrl-C |
| `pinecall deploy stop` · `start` | stopped, its process drains and nothing runs — its releases and token stay, and `list` says `stopped`; started, its newest release runs again |
| `pinecall deploy rm [--yes]` | the app no longer hosted: its releases go and its token is revoked. It cannot be undone, so on a terminal it asks once, and without one it does nothing until `--yes` says so |

The process prints no console link: a hosted app's output is a log, and a one-use code in a log is
a way in for whoever reads it (see [`start`](#start)).

## `studio`

```console
$ pinecall studio new front-desk
front-desk: made in the sandbox as release 1 — `pinecall studio pull front-desk` writes it to a file
$ pinecall studio pull front-desk
front-desk: release 1 written to front-desk.studio.json
$ pinecall studio push front-desk --note "books the visit"
front-desk: front-desk.studio.json saved as release 2 in the sandbox
$ pinecall studio try front-desk find_slot day=2026-10-21 people=2
200 · 184 ms
{
  "free": 2
}
$ pinecall studio deploy front-desk --note "first week"
front-desk: in production as release 1, answering from its next call
```

An agent built in the console's Studio is no class and no project: one **definition** — its
instructions, its greeting (`say` the words, or `reply` for an opening of the model's own), the
HTTP requests it may make as tools, and the data it collects from the caller, posted where you say
when the call ends — kept by the gateway, which holds the agent itself. A tool is its `method` and
`url`, the `params` the model fills (a string may list the values it takes, `enum`), the `fixed`
fields every request carries that the model never fills, its `headers`, and three lines the agent
says: `announce` as the request starts, `delayed` once it has run `delayed_after_s` seconds, `failed`
when it failed, before the model reads why. Nothing is started to talk
to it: `pinecall chat front-desk` reaches it in the sandbox like any agent. It is a hosted app as
[`deploy`](#deploy) uploads one, so `pinecall deploy list` shows it beside the others, counted against
the same quota, and `deploy stop`, `start`, `rm` and `rollback` take it by name. Every save is a
release, numbered, never edited.

`pull` writes the newest release as `{"release": N, "definition": {…}}` to `<name>.studio.json`
(`--out` names another file); edit it and `push` saves it as the next release **based on N**, then
writes the new number into the file, so the next push goes over it. If someone saved in between —
in the console or another terminal — the gateway refuses it (409, exit 2) and nothing is kept:
pull again and edit that. A file that is not what `pull` writes is refused before anything is sent,
naming the field; a push in which nothing changed keeps the release it was. A header's value
names a secret as `{{secrets.NAME}}`, set with [`secrets`](#secrets) — never the secret itself, in the
file or anywhere else; a definition that names a secret the environment does not have is refused, and
so is one that names a secret anywhere but a header's value — the instructions, a description, a URL.
An answer that repeats a secret back is shown with `***` in its place.

The sandbox's agents unless `--prod`. `deploy` is asked from the sandbox and lands in production: it
takes a person's key that may act there, and the secrets the definition names must be set in
production too. **A deploy carries the settings with the release**: the deployer's sandbox settings
— their own corner over the team's — are written to production and to the team's corner, knob by
knob, so what was tried is what runs and what a colleague starts from. A knob the sandbox leaves
unset keeps production's value, the lexicon's words are merged the same way, and a version is
written only where something moved. A changed stage is tried on production's keys first, so a
vendor's refusal refuses the deploy whole: no release and no settings land.

| | |
|---|---|
| `pinecall studio list` | the org's Studio agents in the environment: each one's release, who saved it, whether it is stopped |
| `pinecall studio new <name> [--note <why>]` | one made, starting from the template the gateway gives; the name is an app's: lower-case words and dashes, free among the org's apps and agents |
| `pinecall studio pull <name> [--out <file>]` | the newest release written to a file, the release beside the definition |
| `pinecall studio push <name> [--file <file>] [--note <why>]` | the file saved as the next release, over the release it was pulled at |
| `pinecall studio try <name> <tool> [key=value …]` | the saved tool's request sent once, as a call would send it, and its status, time and body printed; a value that reads as a number or as `true`/`false` is sent as one, anything else as text |
| `pinecall studio deploy <name> [--release <n>] [--note <why>]` | the sandbox's release — its newest unless `--release` — kept as production's next, answering from its next call, with the deployer's sandbox settings and lexicon carried to production and the team's corner |
| `pinecall studio code <name> [--out <dir>]` | the agent as a TypeScript project of the framework's — the class `pinecall deploy` would run — saved as `<name>.zip`, or with `--out` its files written into that folder (under `<name>/`), none over a file already there |

## `secrets`

```console
$ printf %s "$CRM_TOKEN" | pinecall secrets set CRM_TOKEN --prod
CRM_TOKEN kept · the org's hosted apps here start again with it
$ pinecall secrets --prod
NAME       SET               BY
CRM_TOKEN  2026-09-30 13:22  m_ana
```

What the org's hosted apps are started with, as environment variables: the org's, per environment, so
every app `deploy` put there starts with all of them. A name is an environment variable's
(`CRM_TOKEN`), never one starting with `PINECALL_` — the platform sets `PINECALL_KEY` and `PINECALL_URL`
itself. The value is typed without echo, or piped; it never goes on the command line, where the
shell would keep it. The gateway keeps it sealed and **nothing reads it back**: `list` shows names,
who set each and when. Setting or dropping one starts every app of the org in that environment again,
the old process answering until the new one registers. `rm <NAME>` drops one.

## `team`

```console
$ pinecall team
EMAIL              NAME  ROLE   STATUS   RUNS THE BOX
ana@clinica.com    Ana   admin  active   yes
luis@clinica.com   Luis  qa     invited  no
$ pinecall team password luis@clinica.com
password:
again:
luis@clinica.com signs in with the password typed, from their next sign-in · active
$ pinecall team reset ana@clinica.com
ana@clinica.com chooses their password here, once:
https://cloud.pinecall.io/invitations/inv_…
```

The org's people. `password <email>` sets anyone's password, an admin's verb (the key needs
`team`): typed twice without echo at a terminal, or piped (`printf %s "$NEW" | pinecall team
password luis@clinica.com`), never a flag the shell would keep. An invited person given a password
is active at once, with no link opened; a disabled one is enabled first. `reset <email>` makes a
one-use link instead, for the person to choose their own: the gateway hands it over when the box
sends no mail, and mails it otherwise. On a runtime of your own, `pinecall-runtime setup` makes the
first person with a password, and `pinecall-runtime orgs password` is the operator's way to the same.

## `telemetry`

```console
$ printf %s "$DD_API_KEY" | pinecall telemetry set https://otlp.datadoghq.eu/v1/traces --header dd-api-key
traces go to https://otlp.datadoghq.eu/v1/traces · headers dd-api-key
$ pinecall telemetry
traces go to https://otlp.datadoghq.eu/v1/traces · headers dd-api-key · words stripped
```

Where this org sends a copy of its calls' traces: an OpenTelemetry collector of its own —
Langfuse, Datadog, Grafana, or one you run. Off until set; the console's call page, Observability,
judges and monitors read the call's log, never this. Every spoken call's spans go there over OTLP
(a chat has no worker and so no spans): the model's requests (`gen_ai.*`: provider, model, tokens, time
to first token), speech in and out, every tool the agent ran, each span carrying `pinecall.org`,
`pinecall.env`, `pinecall.agent` and `pinecall.call`, so one call is one trace in your tool.
`set` takes the URL on the command line and each header's **value** from stdin, one per
`--header`, in the order named — typed without echo on a terminal, or piped one line per header —
never from a flag. `--pii` lets a span carry what was said and what a tool got; without it the
words are stripped before export and the timings, tokens and names stay. The gateway keeps the
headers sealed and never reads them back: the bare verb prints the URL and the headers' names.
`clear` stops the export; the calls' logs stay on Pinecall either way. Langfuse takes two headers,
piped one line each: [Export traces](https://docs.pinecall.io/guides/export-traces/).

## `alerts`

```console
$ pinecall alerts
when              kind               about          agent        mailed
2026-10-23 09:33  app.failed         support        —            yes
2026-10-22 18:02  monitor.fired      slow answers   front-desk   yes
2026-10-22 11:40  credits.exhausted  minutes        front-desk   no
```

What this org was told, newest first: every alert of the environment (`--prod` for production's),
kept 90 days whether or not a webhook is set. Each one is mailed to the org's admins and the
platform's operators, once an hour per monitor, app or quota, and `mailed` says whether this one
was; the webhook below is optional. `--limit` says how many, 50 unless said, 200 at most.

## `monitors`

```console
$ pinecall monitors add "slow answers" --metric e2e_median_s --above 2 --days 7
mon_3f9a1c2b4d5e · slow answers · e2e_median_s above 2 over 7 days · every agent
$ pinecall monitors add "judges slipping" --metric held_rate --below 0.9 --agent front-desk
mon_8b1d2e3f4a5c · judges slipping · held_rate below 0.9 over 7 days · front-desk
$ pinecall monitors
mon_3f9a1c2b4d5e  slow answers     e2e_median_s above 2 over 7 days   every agent  fired 2026-10-08 at 2.41
mon_8b1d2e3f4a5c  judges slipping  held_rate below 0.9 over 7 days    front-desk   never fired
$ pinecall monitors rm mon_8b1d2e3f4a5c
mon_8b1d2e3f4a5c forgotten
```

The numbers this org watches, and the line each must not cross. A monitor reads one number of
the observability series — the same the console's Observability screen draws — over a window of
1, 7 or 30 days (`--days`, 7 when left out), for every agent or one (`--agent`), and fires the
first time a call's seal finds it on the wrong side of the line: once a day, as `monitor.fired`
on the agent's log, where the console's Monitors screen, `pinecall monitors` (the FIRED column) and
`pinecall alerts` show it with the day and the value that crossed. `--above` fires over the line, `--below` under it.
The series is the org's own calls: in production every call; in the sandbox the calls of the org's servers, hosted
apps and CI, never a person's own sandbox calls (`chat` or `start` on a sign-in), which are that person's tests and
alert nobody. To try a monitor in the sandbox, make the calls with a sandbox server token.

| metric | what it is |
|---|---|
| `e2e_median_s` | the caller's wait from their last word to the agent's first, median, in seconds |
| `llm_median_s` | the model's time to its first token, median, in seconds |
| `held_rate` | the share of the judges' verdicts that held, 0 to 1 — a floor, `--below` |
| `escalated_rate` | the share of calls a person took over, 0 to 1 |
| `tool_failure_rate` | the share of tool calls that failed, 0 to 1 |
| `spend_usd` | what the calls cost, in dollars |
| `calls` | how many calls there were |

`rm <id>` forgets one. The list is the world's: `--prod` for production's monitors.

## `webhook`

```console
$ printf %s "$WEBHOOK_SECRET" | pinecall webhook set https://hooks.example.com/pinecall --secret
alerts go to https://hooks.example.com/pinecall · signed
$ pinecall webhook test
the URL took it: a webhook.test post answered 2xx
$ pinecall webhook
alerts go to https://hooks.example.com/pinecall · signed
```

Where this org's alerts are posted beyond the agent's log, the list above and the admins' mail: a URL of your own, optional — Slack, PagerDuty,
your backend. Every alert — a monitor that fired (`monitor.fired`), today's spend three times
the usual (`spend.unusual`), a quota that ran out (`credits.exhausted`), a vendor that failed a call (`vendor.failed`) — is posted as it is. The URL is on the public internet: one whose host is local, private or link-local, or resolves there (`127.0.0.1`, `10.…`, `169.254.…`, `localhost`, `*.internal`), is refused, since the deployment would post into itself on an org's word
written, as JSON `{type, org, env, agent, at, data}` with `x-pinecall-event` naming the type,
tried twice within five seconds; a URL that fails is logged and the log keeps the alert. `set`
takes the URL on the command line and, with `--secret`, the secret from stdin — typed without echo
on a terminal, or piped — never from a flag; with a secret every post carries
`x-pinecall-signature: sha256=<HMAC-SHA256 of the body>`. The gateway keeps the secret sealed and
never reads it back: the bare verb prints the URL and whether posts are signed. `test` posts one
`webhook.test` event, signed the same way, and exits 1 if the URL did not answer 2xx. `clear`
stops the posting. What the console's bell tells each person is their own choice, under
Notifications; the webhook is the org's. [Alerts](https://docs.pinecall.io/guides/alerts/) has a
verification snippet per language.

## Exit codes

| | |
|---|---|
| `0` | it did what it says |
| `1` | the thing measured did not hold: a golden broke, a check failed, a judge answered broken, a drift fell past the threshold, the run itself broke (its reason printed with the report) |
| `2` | this command could not run, and measured nothing: no key, a flag that is not a flag, a name nothing answers to, an input refused, **any refusal of the gateway** — 400, 401, 403, 404, 409, 422, 429, 503, in its own words — the network down, a verb that moved (`pipeline set` is `agent set` now) |
| `130` | stopped: Ctrl-C (or SIGTERM) on a verb, which is not a failure |

A read the gateway was only too busy for is not a refusal yet: a `503` that says when to come back
(`Retry-After`, a database with no connection free for a moment) is asked again, four times in all, and
a log a verb follows (`simulate` and `test` their calls and runs, `supervise` a live call) is opened again
the same way. Only then is it the `503` above. A `503` that names no time, and every refusal of a write,
is the answer at once.

Every refusal is two lines on stderr: what happened, `pinecall: …`, in the CLI's own words, and
under it the next step, `  → …`, when there is one — a sentence that names a command after its
colon is cut there. A line typed wrong names the verb typed, what was typed and the `--help` that
says what it takes; a word that is one of the verb's flags typed without its dashes gets the flag:

```console
$ pinecall lexicon list
pinecall: lexicon takes no argument, and "list" was typed
  → pinecall lexicon --help says what it takes
$ pinecall agent clear language
pinecall: agent clear takes no argument, and "language" was typed
  → pinecall agent clear --language
$ pinecall deploi
pinecall: no verb "deploi" (did you mean deploy?)
  → pinecall --help lists them
```

A refusal of the gateway is the gateway's sentence alone, with no status in front of it; the status
is named only when the answer carried no sentence (a proxy's page: `the gateway answered 502: …`).
An agent of the project the gateway has never met — `agent`, `judges`, `sessions`, `cases` and the
rest before the first `pinecall start` — is said as what it is: `<agent> is not on Pinecall yet,
nothing has held it`, and `→ pinecall start holds it from this terminal, pinecall deploy runs it on
Pinecall`. A path in a refusal is written as you would type it from where you are
(`agents/clinica-norte/docs`), never whole.

**On a terminal an answer is coloured and stands apart.** Every verb's lines are read for what they
are and painted in one place: what the answer is about in Pinecall's violet (`dental-front-desk ·
sandbox`), a table's header bold and each row's name cyan, a record's labels cyan, a standing that is
a cell of its own in its colour (`ready` and `live` green, `stopped` and `sandbox` yellow, `production`
magenta, `failed` red), a date and what only separates dimmed, `✓` green and `✗` red, a next step's
`→` cyan over dimmed words, a refusal's `pinecall:` red. A transcript tells its speakers apart: the
agent's `›` violet, the caller's `‹` cyan, a tool asked in yellow and its answer dimmed; what the
agent marked `**so**` is drawn bold, its marks gone. The help is
painted the same way. An empty line comes before the answer's first line and after its last, and
before its next steps. A pipe, a file or `NO_COLOR` gets the words alone, with no colour and no
empty lines added: what a script reads never changes with the terminal.

`start` and `prompt` run the agent's own process: when it leaves on its own they end with its exit code,
whatever it is — 2 when the gateway refused what the class declares.

A call **nobody judged** is not a pass: `simulate --judge` exits 2 for it, with the reason, because
"nobody looked at this" must never open a gate. A step in CI fails on either 1 or 2; 1 says the agent
is what failed, 2 says the check never ran.

## What each verb knocks at

The bridge between this document and the gateway API. Anything in the right-hand column, your own
code can call — over HTTP, in any language, with the same key.

| verb | endpoints |
|---|---|
| `start` | `GET /v1/whoami` before anything registers; `WS /v1/apps` twice: the agent's serve entry, a process it starts, and its own companion socket (`answers_dev`); `GET /v1/agents/{slug}/config` for the tools on the connected line. `--events` prints the serve entry's own lines and asks nothing more |
| `start`, once connected | `POST /v1/login/codes` (the console's URL, at the instance it registered at), `PUT /v1/line/from` (the kept phone, on every connect in the sandbox), `GET /v1/routes` (the endpoints it answers at), `GET /v1/agents/{slug}/line` (when one of them is a number) |
| `chat` · `simulate` · `personas try` | `WS /v1/chat?agent=&contact=` — no `app=`: the gateway sends the call to whoever holds the agent; a written `simulate` asks `POST /v1/evals/caller` for each caller's line, reads the persona at `GET /v1/agents/{slug}/personas` and follows `GET /v1/calls/{call}/events` (SSE) |
| `sessions` · `sessions log` · `supervise` | `GET /v1/agents/{slug}/sessions` (the list), `GET /v1/calls/{call}/events` — a JSON page for `log`, SSE for `supervise` |
| `sessions <call>` · `supervise` | `GET /v1/calls/{call}/state` — asked FIRST, because it is the one endpoint that 404s for a call this gateway has no log of |
| `supervise` | `POST /v1/calls/{call}/verbs` — with the **org key**: a desk that only reads and types needs no seat. A seat (`POST …/supervise`) is for audio, and that is the console's |
| `simulate --listen` | `POST /v1/calls/{call}/listen`, then the LiveKit room |
| `simulate --voice` · `test --voice` | `POST /v1/evals/voice`; `simulate` then follows the call's events (SSE) |
| `benchmark` · `simulate --report` | `GET /v1/simulations/compare/{comparison}`, then each call's `GET /v1/calls/{call}/events` and `GET /v1/calls/{call}/recording`; `--report` places its calls as a comparison first (`POST /v1/simulations/compare`) |
| `test` · `runs` | `POST /v1/evals/run`, `GET /v1/events` (the org's feed, `run.changed`) while `test` follows it, `GET /v1/evals/runs[/{id}]`; `runs promote` is `GET /v1/calls/{call}/golden?name=&from_seq=` |
| `cases` | `GET /v1/evals/cases?agent=&status=` (a case is found by its name there), `PATCH`·`DELETE /v1/evals/cases/{id}`, `POST /v1/evals/cases`; `add` is `PUT /v1/agents/{slug}/cases/{name}`, one per golden; the groups are `GET /v1/evals/groups?agent=`, `GET`·`PATCH /v1/evals/groups/{id}`, `POST …/{id}/propose` · `…/apply` · `…/persona` |
| `runs drift` | `GET /v1/agents/{slug}/sessions` — a held-rate is counted off the verdicts the calls already carry, so it asks the sessions endpoint and no evals endpoint at all |
| `eval` | `POST /v1/evals/replay/{call}` |
| `agent` | `GET`·`PUT /v1/agents/{slug}/settings`, `GET …/settings/history`, `GET …/settings/diff`, `POST …/settings/rollback`; `list` and `stop` are `GET /v1/apps` and `POST /v1/apps/{app}/stop`; a write first reads `GET /v1/hosted` and `GET /v1/agents` to tell a Studio agent from an app written as code |
| `agent knowledge` · `lexicon` · `memory policy` · `docs attach` · `detach` | `GET`·`PUT /v1/agents/{slug}/settings` · `GET`·`PUT /v1/agents/{slug}/lexicon`, `GET …/history` |
| `kill` | `POST /v1/agents/{slug}/kill` |
| `pipeline` | `GET /v1/agents/{slug}/pipeline`; `melody` is `GET`·`PUT /v1/agents/{slug}/pipeline/hold-audio`, `PUT …/hold-audio/played` and `…/hold-audio/after` |
| `docs` | `PUT`·`GET`·`DELETE /v1/knowledge[/{base}]` (`push` adds `?replace=true` with `--replace`), `GET`·`DELETE /v1/knowledge/{base}/files/{path}` (`pull` reads the list, then each file; `rm`), `POST /v1/knowledge/{base}/eval`, `GET /v1/knowledge/attached` |
| `memory` | `GET`·`DELETE /v1/contacts/{contact}/memory`, `POST /v1/contacts/memory/eval` |
| `remember` | `POST /v1/agents/{slug}/memory/extraction` |
| `numbers` | `GET`·`POST /v1/numbers`, `DELETE /v1/numbers/{number}`, `GET /v1/numbers/available`, `POST /v1/numbers/buy` |
| `carriers` | `GET /v1/carriers`, `GET`·`PUT`·`DELETE /v1/carrier[?account=]` |
| `providers` | `GET /v1/providers` · `PUT`·`DELETE`·`GET /v1/provider-keys[/{vendor}]` |
| `voices` | `GET /v1/voices` · `POST /v1/voices/sample`, and `GET /v1/providers` for the platform's own voice vendor |
| `dial` | `POST /v1/agents/{slug}/dial` |
| `callbacks` | `GET /v1/callbacks[?agent=&after=]` |
| `personas` | `GET /v1/agents/{slug}/personas` · `PUT`·`DELETE /v1/agents/{slug}/personas/{name}` · `POST /v1/agents/{slug}/personas/generate` — and `push` reads the agent's remaining files before sending them |
| `judges` | `GET /v1/agents/{slug}/judges` · `PUT`·`DELETE /v1/agents/{slug}/judges/{name}` · `POST /v1/agents/{slug}/judges/try`, and the same at `/v1/org/judges` with `--org`; `agreement` is `GET /v1/evals/calibration[?agent=]` |
| `judging` | `GET`·`PUT /v1/org/judging` · `GET /v1/provider-keys` to say whose key the model runs on |
| `line` | `GET`·`POST`·`DELETE /v1/agents/{slug}/line`, `PUT`·`DELETE /v1/line/from` |
| `console` | `POST /v1/login/codes` in the environment asked — the one-use code the browser spends for a key of its own. Every other endpoint the console asks, it asks for itself |
| `login` | `POST /v1/login/pairings`, `GET …/{code}/key` — then `GET /v1/whoami` to prove what it got, and `GET /v1/providers/advice` for what the gateway gives |
| `new` | on a signed-in machine, `GET /v1/login/orgs` for your orgs and `POST /v1/login/org` for this machine's key in the one picked |
| any verb in a project | `GET /v1/login/orgs` and `POST /v1/login/org` once, when its `pinecall.json` names an org this machine has no key in yet |
| `whoami` | `GET /v1/whoami` in the environment asked — the sandbox, or production with `--prod` |
| `deploy` | `POST /v1/hosted/{name}/releases` (the tarball itself, `application/gzip`), then `GET /v1/hosted` every few seconds while it follows; `list` is `GET /v1/hosted`, `releases` `GET …/{name}/releases`, `rollback <n>` `POST …/{name}/rollback {release}`, `logs` `GET …/{name}/logs` every two seconds, `stop` · `start` `POST …/{name}/stop` · `…/start`, `rm` `DELETE /v1/hosted/{name}` |
| `studio` | `list` is `GET /v1/studio/agents`, `new` `POST /v1/studio/agents {name, note}`, `pull` `GET /v1/studio/agents/{name}`, `push` `PUT …/{name} {definition, based_on, note}`, `try` `POST …/{name}/try {tool, arguments}`, `deploy` `POST …/{name}/deploy {release, note}` in the sandbox, `code` `GET …/{name}/code` (`application/zip`) |
| `secrets` | `GET /v1/secrets` · `PUT`·`DELETE /v1/secrets/{name}` |
| `telemetry` | `GET`·`PUT`·`DELETE /v1/telemetry` |
| `monitors` | `GET`·`POST /v1/monitors` · `DELETE /v1/monitors/{id}` |
| `webhook` | `GET`·`PUT`·`DELETE /v1/webhook` · `POST /v1/webhook/test` |
| `team` | `GET /v1/members` · `PUT /v1/members/{id}/password` · `POST /v1/members/{id}/reset` |
| `limits` | `GET /v1/limits` |
| `data` | `DELETE /v1/calls/{call}` · `DELETE /v1/contacts/{contact}` · `GET /v1/org/erasures` · `GET /v1/org/reads` · `GET`·`PUT /v1/org/policy` · `GET`·`DELETE /v1/org/consents/{number}`, `POST /v1/org/consents` · `GET`·`POST /v1/org/dnc` · `GET /v1/org/export` |
| every verb, without `--prod` | its own endpoints at the gateway it found, with the key it found and `pinecall-env: sandbox` on each request and socket; nothing else is asked first |
| every verb, with `--prod` | the same endpoints at the same gateway, with the same key and `pinecall-env: production` on each request and socket |
| `prompt` | none. It is the one verb that needs no gateway and no key |
