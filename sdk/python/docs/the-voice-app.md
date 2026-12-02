# The voice app, tasks and the caller's screen

What a project adds around its agents: the numbers it answers and who answers each (the voice app),
what a tool asks the caller for in the middle of it (tasks), and what the caller sees on a page of
yours (the screen). Each is optional. The TypeScript package has the same three, word for word.

## A tool that asks: tasks

```python
from pinecall import Agent, GetEmail, tool


class FrontDesk(Agent):
    """You answer the phone for Brightside Dental."""

    tasks = [GetEmail]

    @tool
    async def book(self, slot: str) -> dict:
        """Book a time, once the caller said yes to it."""
        email = await self.ask(GetEmail)
        return clinic.book(slot, email)
```

A task is one thing a tool needs from the caller before it can finish. `await self.ask(GetEmail)`
stops the tool there: the model is told what is missing and how to ask for it, asks the caller, and
gives the answer with a tool of the task's own (`give_email`), the only tool open meanwhile. The task
checks what it was given, and one that does not pass is asked for again. Then your tool goes on with
the value, and what it returns is what the model reads, as `{"finished": "book", "result": …}`. A
tool may ask more than once, one question at a time. In a `def` tool, which runs on a thread, the
same is `self.ask(GetEmail).result()`.

Three come with the package: `GetEmail` (an address, lowercased), `GetPhone` (the digits, with the
`+` of a country code) and `GetName` (`{"first": …, "last": …}`). One of your own is `task`:

```python
import re

from pinecall import task


def plate_of(given: dict[str, str]) -> str:
    if not re.fullmatch(r"[A-Z0-9]{5,8}", given["plate"], re.I):
        raise ValueError(f'"{given["plate"]}" is not a plate. Ask for it again.')
    return given["plate"].upper()


GetPlate = task(
    "plate",
    asks="the plate of the car",
    how="Read it back letter by letter.",
    fields={"plate": "The plate, letters and digits, no spaces."},
    check=plate_of,
)
```

`fields` is what the model gives, each a string with what it is; `check` returns what your tool is
handed, and what it raises is told to the model. A class names the tasks its tools ask for in
`tasks`: each one's tool is declared with the agent, and `self.ask` of one that is not named is
refused. A call that ends with a question open makes the `await` raise, so the tool does not go on.

## The voice app: the project's lines

A project may have an `app.py` beside `agents/`: its voice app. It says which agent answers each of
the project's numbers, the words a call on that line opens with, and what every agent of the app says
to a caller who went quiet.

```python
# app.py
from pinecall import voice_app

app = voice_app("brightside", timezone="America/Los_Angeles")

app.line("+1 415 555 0134", "front-desk", greeting="Brightside Dental. How can I help?")
app.silence(after="8s", say="Are you still there?", times=2)
```

An agent is named by its **slug**, its folder's name under `agents/`: a folder with a dash cannot be
imported, so `app.py` imports none of them. `pinecall start` serves the agents first and then loads
`app.py`, and a slug no agent is served as is refused there, by name. Wherever this page names an
agent — a line's `answers`, `team` and `fallback`, a page's `answers`, what a line's function
returns, `self.call.handoff` and a flow's `step.call` — the slug and the class are the same thing;
the class is for a project whose agents import as modules. The project's own modules import by name
from its root (`from lib.clinic import clinic`), in an agent, a flow and `app.py` alike. The file
holds one `voice_app(…)` at its top level. `timezone` is the zone every agent of the app reads its day
and its clock in, the same setting as a class's `timezone`. The greeting is said as written, before
any model runs: it is that agent's `greeting`, declared by the app, and `silence` is its `idle`. A
class that declares `greeting` or `idle` itself and gets one from the app too is refused when the app
loads, naming both.

### The app's page

```python
app.page("ui/dist")
```

An app may have a page of its own: the folder its build writes, inside the project. `pinecall deploy`
sends the folder with the release, and Pinecall serves it at `https://<app>--<org>.app.pinecall.io`
(`--sandbox` after the org in the sandbox). A visitor of it reaches the agent of the app's first
line, or the one `app.page(dir, answers="billing")` names. `app.page(dir, only="sandbox")` keeps the
page to one environment (`"sandbox"` or `"production"`): a deploy to the other sends the app alone,
with no page. The page asks its own name for its ticket
(`POST /pinecall/token`), for a visitor's code (`POST /pinecall/code`) and for a dictation into one of
its fields (`POST /pinecall/dictation`); while you write it,
`pinecall start` serves the same folder and routes on `http://localhost:4747`
(`PINECALL_PAGE_PORT` names another port), with your own key.

### What the app hears

```python
async def booked(call, visit):
    await reminders.schedule(visit)


app.on("visit.booked", booked)
```

`app.on(name, handler)` runs the handler on every entry of that name on a call of the app's agents:
an entry of the call's log by its type (`call.started`, `call.ended`, `call.score`, `handoff` for a
pass and `routed` for a line's choice), or a line an agent logs by its own name
(`self.log("visit.booked", visit)` in a tool). The handler is told the call (`id`, `agent`) and what
the entry carries; a `def` or an `async def`. One that raises is said in the terminal, and the others
run. The handlers run in the process that serves the agents: what must outlive it is a flow.

### A flow: what outlives a call

An agent only a flow uses (one it calls, texts or sends a template with, and that answers no line) is held with
`app.agent(Reminder)`: it is served by the app like a line's agent. Reading words into an object needs no agent:
`step.extract(text, Schema, model=...)` asks a model.

```python
from pinecall import flow


@flow("remind-visit")
async def remind_visit(visit, step):
    await step.sleep_until(visit["at"], before="24h")
    called = await step.call(
        visit["phone"], "reminder", instruction=f"Remind {visit['patient']} of the visit."
    )
    if not called.answered:
        await step.sleep("2h")
        called = await step.call(visit["phone"], "reminder")
    await step.run(lambda: db.visits.update(visit["id"], reminded=called.answered))


remind_visit.cancel_on("visit.cancelled", lambda gone, visit: gone["id"] == visit["id"])
app.on("visit.booked", remind_visit)
```

A flow is a name and an `async def` of what started it and its steps. `app.on(name, flow)` starts a
run of it on every entry of that name, with what the entry carries as its input, once per entry
however many processes hear it. The function runs in the process that serves the agents; the gateway
keeps the run (a journal of its steps, and the time, the event or the call that wakes it), so a run
outlives a deploy, a crash and a night with nothing running.

| step | what it does |
|---|---|
| `await step.sleep("2h")` | the run sleeps: a number and `s`, `m`, `h` or `d` |
| `await step.sleep_until(at, before="24h")` | until a time (a `datetime` with its zone, or an ISO string), or that long before it |
| `await step.call(to, Agent, state=, metadata=, greeting=, instruction=, from_=)` | the agent calls the number, and the step answers how the call ended: `Called(answered, reason, call)`, or at once `Called(answered=False, refused=, message=)` when the org's guards refused it |
| `await step.text(to, Agent, words, from_=, subject=, metadata=, instruction=, channel=)` | the agent sends the contact one SMS first, or, to an address, the first email of a thread under `subject` (its `words` left out, the agent writes it on `instruction`), and the step answers at once: `Texted(sent, call, from_)`, or `Texted(sent=False, refused, message)`. `channel="whatsapp"` sends the words on WhatsApp, only within Meta's 24 hours since the contact last wrote: past them nothing is sent, and only a template reaches them; in the sandbox it is answered `simulated=True` and nothing leaves |
| `await step.template(to, Agent, name, language=, variables=, from_=, text=, metadata=)` | the agent sends the contact one WhatsApp template, approved at Meta in `language`, its body filled by `variables` in order; `text`, what it says once filled, opens the contact's conversation as its first turn, with `metadata`; the step answers at once: `Templated(sent, simulated, message_id, from_, call)`, or `refused` and `message`. In the sandbox it is answered `simulated` and never sent |
| `await step.extract(text, Schema, instructions=, model=)` | a model reads `text` into the pydantic model `Schema` (or a JSON Schema of an object, answered as a dict): no agent is involved, no call is opened and nothing is listed among the calls; `model` is `vendor/model` (unsaid, the platform's own); the request is one written turn of the org, on its own key or one the platform lends, and what it spent is listed in the org's usage under the app. Raises `ExtractRefused` (`refused`) when no key runs the model, the messages ran out, or it would not answer by the schema |
| `await step.wait_for(event, match=, within=)` | waits for an event sent to the app whose data has what `match` names; its data, or `None` once `within` passed |
| `await step.seen(key, within="30d")` | whether another run of the app passed here with this key already; the first to ask marks it, and a mark of a run that failed does not count |
| `await step.note(to, key, data, for_="30d")` | leaves a note for whoever writes or calls from `to` (a number, an address), 90 days at most: their next conversation opens with it as `self.call.notes[key]`, and one going on now is told it at once; the same key written again replaces it |
| `await step.run(effect)` | runs your own code once and keeps what it returned |
| `await step.emit(name, data)` | sends an event to the app |

`step.template(…, retry=(3, "10m"))` tries again while what refused the send may pass (`transient` in its
answer), sleeping between tries. What the function returns is kept on the run as what came of it: a sentence,
or a few facts.

`app.cron("*/15 * * * *", follow_up)` starts a run of the flow on a schedule: five fields (minute hour day month
weekday, of digits, `*`, commas, dashes and slashes), read in the app's `timezone`, UTC without one. Each run's input
is `{"at": <the tick, ISO in UTC>, "cron": <the expression>}`. Only the latest tick missed runs, never a burst, and a
tick waits while the run of the one before was never taken. The process declares the app's whole set of schedules
when its flow loop starts, so a release that dropped a cron drops it; one flow on one cron twice is refused.

Each time a run is woken its function is called again from the top, and every step already in the
journal answers what it came to without doing it again. What must happen once goes inside
`step.run`, and the function reaches its steps in the same order every time: a run whose function
asks for another step than its journal holds fails, saying which. A run sleeps or waits 90 days at
most, an org has 10000 runs waiting at most, and an input or an event is 16 KB of JSON at most.

### A rule every agent keeps

```python
app.rule("Never quote a price that is not in the price list.")
```

A rule is read into the prompt of every agent of the app, and a judge asks of each call whether it
was kept, named `app-rule-1`, `app-rule-2`, in order. A rule's judge reads the call and its evidence (the
documents searched, the tools' answers, the state). A class's own `judges` stay beside them.

### A team: the call passed from one agent to another

```python
class Billing(Agent):
    """You handle charges, invoices and refunds for Brightside Dental."""

    takes = "a question about a charge, an invoice or a refund"


app.line("+1 415 555 0134", "front-desk", greeting="Brightside Dental.", team=["billing"])
```

The agent on the call is offered one tool per teammate, named by its class (`transfer_to_billing`),
and the model calls it when the caller asks for that. A tool can pass the call itself:
`return await self.call.handoff("billing", {"invoice": invoice})`. From the pass on, the call is the
teammate's: its instructions, tools, state and `on_call`, where `self.call.handed` is what it was
handed and `self.call.shared` is a dict the agents of one call share. A call is passed three times at
most. The agents of a team give each tool a name of its own, or the app is refused when it loads. A
spoken call takes the teammate's model and voice from its next sentence; the ears stay the first's.

### A line that chooses who answers

```python
def who(call):
    return "after-hours" if clinic.is_closed(call.today) else "front-desk"


app.line("+1 415 555 0134", who, fallback="front-desk", team=["after-hours", "billing"])
```

`answers` may be a function (a `def` or an `async def`) of the call as a hook sees it. `fallback` is
the agent the number is pointed at; it answers when the function returns `None`, raises, takes more
than a second or names an agent outside the team, and the call's log has a `routed` line saying why.

## The caller's page: `screen()`

```python
from pinecall import Agent, part, tool

Agenda = part("agenda")
Form = part("form")


class FrontDesk(Agent):
    """You answer the phone for Brightside Dental."""

    scenes = {"agenda": "the open times you last read"}
    slots: list[str] = []

    @tool(shows="agenda")
    def free_slots(self, day: str) -> list[str]:
        """Reads the open times of a day."""
        self.slots = clinic.free(day)
        return self.slots

    def screen(self):
        asked = self.call.asking
        if asked is not None:
            return Form(task=asked.task, asks=asked.asks, fields=dict(asked.fields))
        if self.call.scene == "agenda":
            return Agenda(slots=self.slots)
        return None
```

`screen()` is what the caller's page shows now: parts (`part("agenda")(slots=…)`, which nest as
`Agenda(Slot(at="9:00"), day="lunes")`), words, and lists of them. What a part is given crosses to a
browser as JSON. It is drawn again whenever the state moves, a tool ends or a task is asked for, and
sent only when it changed. `self.call.show(Part(...))` puts a part over the screen from a tool or a
hook, and `self.call.show(None)` takes it away.

A tool with `shows` puts its scene up once it ran, and `self.call.scene` is the one up now. A turn
the caller opened in which nothing showed or kept the scene takes it away. The model is told which
scene is up and is given `show_screen`, a quiet tool it calls in the same turn as its words to keep
the scene, put another up, or take it away with `none`.

The screen travels in the call's state as the field `screen`, public to that call's own page.
`@pinecall/room` draws it. A page that shows a task's form gives the answer with the event
`task.give` (`{"task": "phone", "given": {"number": "+14155550142"}}`), in the model's place; a
value the check refuses comes back on `self.call.asking.refused`.
