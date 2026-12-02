/** A flow: a function that outlives a call. It runs in this process; the gateway keeps its journal, its clock and what wakes it. */

import { cancelRun, endRun, readRun, runsOf, startRun, writeStep, type AppDoor, type JournalStep, type KeptRun } from "../client/app-work.js";

import type { Agent } from "../agent/agent.js";
import { jsonSchemaOf } from "../agent/schemas.js";
import { DeclarationRefused } from "../agent/tools.js";

type Ctor = new () => Agent;
type Data = Record<string, unknown>;

/** What a call a flow placed came to. `refused` names why nothing rang: a dial guard, or nobody holding the agent. */
export interface Called {
  answered: boolean;
  reason?: string;
  call?: string;
  refused?: string;
  message?: string;
}

/** What a text a flow sent came to. `refused` names why nothing was sent: a dial guard, a contact who stopped, a closed WhatsApp window, nobody holding the agent. */
export interface Texted {
  sent: boolean;
  /** True in the sandbox on WhatsApp: nothing left, and nobody was written to. */
  simulated?: boolean;
  /** The conversation the words were said on. */
  call?: string;
  /** The number they left from. */
  from?: string;
  refused?: string;
  message?: string;
}

/** What a WhatsApp template a flow sent came to. `simulated`: the sandbox, where it is answered and never sent. `refused` names why nothing was sent. */
export interface Templated {
  sent: boolean;
  /** True in the sandbox: Meta was not asked, nobody was written to, and there is no `messageId`. */
  simulated?: boolean;
  /** Meta's id of the message. */
  messageId?: string;
  /** The number it left from. */
  from?: string;
  /** The conversation its words were said on, when `text` was given. */
  call?: string;
  refused?: string;
  message?: string;
  /** With `sent: false`: true when asking again later may send it (nobody held the agent yet, a limit of the moment, Meta not answering); false when Meta refused the message itself. */
  transient?: boolean;
}

/** What a template is sent with: the language it was approved in, and what fills its body. */
export interface TemplateOptions {
  /** Meta's code of the language the template was approved in: `"en_US"`, `"es_AR"`. */
  language: string;
  /** What fills the body's {{1}}, {{2}}…, in order. */
  variables?: string[];
  /** Which of the agent's WhatsApp numbers it leaves from. */
  from?: string;
  /** What the template says once filled: given, it is the first turn of the contact's conversation, so what they answer reaches the agent with those words before it. */
  text?: string;
  /** What that conversation's call.started carries, as a text's does. */
  metadata?: Data;
  /** Try again when nothing was sent for a reason that may pass: `{ times: 3, every: "10m" }` is three tries, ten minutes apart. What comes back is the last try's answer. */
  retry?: { times: number; every: string };
}

/** A schema the answer is read by: a zod object, or anything that parses. */
export interface Parses<T> {
  parse(data: unknown): T;
}

/** What a model is asked to read with: what to look for, beside the schema, and the model. */
export interface ExtractOptions {
  /** What to look for, beside the schema: `"The person who asked, never the agency."` */
  instructions?: string;
  /** The model that reads, as `vendor/model`: `"google/gemini-3.5-flash-lite"`. Unsaid, the platform's own for written words. */
  model?: string;
}

/** Thrown when a model could not read the words into the schema: no key runs it, the org's messages ran out, or it would not answer by the schema. */
export class ExtractRefused extends Error {
  override readonly name = "ExtractRefused";
  constructor(
    readonly refused: string,
    message: string,
  ) {
    super(message);
  }
}

/** What a call a flow places opens with. */
export interface Opening {
  state?: Data;
  metadata?: Data;
  /** The words the call opens with, over the agent's own greeting. */
  greeting?: string;
  /** What the call is for: the agent reads it for the whole call and, with no greeting, opens on it. */
  instruction?: string;
  /** Which of the agent's numbers the far end sees. */
  from?: string;
}

/** What a text a flow sends carries beside its words. An email (`to` an address) needs `subject`. */
export interface TextOptions {
  /** Which of the agent's SMS numbers, or email addresses, it leaves from. */
  from?: string;
  /**
   * `"whatsapp"` sends the words on WhatsApp, only within Meta's 24 hours since the contact last wrote: past them
   * nothing is sent and the step answers `{ sent: false, refused, message }`, as only a template reaches them then.
   * SMS when left out.
   */
  channel?: "sms" | "whatsapp";
  /** An email's subject: the thread's, and every reply's after it. */
  subject?: string;
  /** What the conversation's call.started carries, as a call's does. */
  metadata?: Data;
  /** What the conversation is for: the agent reads it throughout and, with no words, writes its email on it. */
  instruction?: string;
}

/** The steps of a flow. Each is written to the run's journal: on the next run of the function it answers what it came to. */
export interface Step {
  /** Sleep for a while: `"2h"`, `"30m"`, `"45s"`, `"1d"`. */
  sleep(howLong: string): Promise<void>;
  /** Sleep until a time, or until `before` it: `step.sleepUntil(visit.at, { before: "24h" })`. */
  sleepUntil(at: Date | string, options?: { before?: string }): Promise<void>;
  /** Have an agent call a number, and wait for how the call ended. */
  call(to: string, agent: Ctor, opening?: Opening): Promise<Called>;
  /** Have an agent send a contact one SMS first (one WhatsApp message with `{ channel: "whatsapp" }`), or an address the first email of a thread: `step.text(visit.phone, Reminder, "Your cleaning is tomorrow at 9:30.")`. */
  text(to: string, agent: Ctor, words: string, options?: TextOptions): Promise<Texted>;
  /** Have an agent write an address the first email of a thread itself, on `instruction`: `step.text(visit.email, Reminder, { subject: "Your visit", instruction: "Remind Ana of her cleaning." })`. */
  text(to: string, agent: Ctor, options: TextOptions & { subject: string }): Promise<Texted>;
  /** Have an agent send a contact one WhatsApp template, the one message that opens a conversation there: `step.template(visit.phone, Reminder, "visit_reminder", { language: "en_US", variables: ["Ana", "9:30"] })`. In the sandbox it is answered `simulated` and never sent. */
  template(to: string, agent: Ctor, template: string, options: TemplateOptions): Promise<Templated>;
  /**
   * Have a model read words into an object, outside any call: `step.extract(mail.text, NoticeData, { model: "google/gemini-3.5-flash-lite" })`.
   * The schema is a zod object (the answer is parsed by it) or a JSON Schema of an object. No agent is involved and
   * nothing is listed among the calls; the request counts as one written turn of the org, and what it spent is
   * listed in the org's usage under the app. Throws ExtractRefused when nothing could read it.
   */
  extract<T extends Data>(text: string, schema: Parses<T> | Data, options?: ExtractOptions): Promise<T>;
  /** Wait for an event of the app whose data has what `match` names, for `within` at most; null when it gave up. */
  waitFor(event: string, options?: { match?: Data; within?: string }): Promise<Data | null>;
  /**
   * Whether another run of the app passed here with this key already: `if (await step.seen(`${phone} ${property}`, { within: "30d" })) return "written to already"`.
   * The first run to ask marks the key and is told false. A mark of a run that failed or was cancelled does not count.
   */
  seen(key: string, options?: { within?: string }): Promise<boolean>;
  /**
   * Leave a note for whoever writes or calls from a number or an address, until it ends:
   * `await step.note(phone, "aviso", notice, { for: "30d" })`. Their next conversation opens with it as
   * `this.call.notes["aviso"]`, and one going on now is told it at once. The same key written again replaces it;
   * `for` is 90 days at most, and the data any JSON of 16 KB at most.
   */
  note(to: string, key: string, data: unknown, options: { for: string }): Promise<void>;
  /** Run something once: what it returned is kept, and read back instead of run again. */
  run<T>(effect: () => T | Promise<T>): Promise<T>;
  /** Send an event to the app. */
  emit(name: string, data?: Data): Promise<void>;
}

/** What a flow's function is told of its own run: its id, and when it started (the same on every wake, where the clock is not). */
export interface RunFacts {
  id: string;
  startedAt: Date;
}

/** The body of a flow: what started it, its steps, and its run. What it returns is kept on the run as what came of it: a sentence, or a few facts. */
export type FlowBody = (input: Data, step: Step, run: RunFacts) => unknown;

/** A flow by its name, which is how the gateway knows its runs. */
export class Flow {
  readonly cancels: { event: string; when: (event: Data, input: Data) => boolean }[] = [];
  /** What an entry must pass to start a run; unset, every entry `app.on` gave the flow starts one. */
  starts: ((entry: Data) => boolean) | undefined;

  constructor(
    readonly name: string,
    readonly body: FlowBody,
  ) {}

  /** Cancel the runs still waiting when an event says so: `remind.cancelOn("visit.cancelled", (gone, visit) => gone.id === visit.id)`. */
  cancelOn(event: string, when: (event: Data, input: Data) => boolean): this {
    this.cancels.push({ event, when });
    return this;
  }

  /** Start a run only for the entries `test` says yes to: `app.on("order.placed", review.when((order) => order.total > 500))`. */
  when(test: (entry: Data) => boolean): this {
    this.starts = test;
    return this;
  }
}

const A_NAME = /^[a-z0-9][a-z0-9-]*$/;
// What a run's result may weigh, as the gateway keeps it; under its 16,384 so a few bytes of escaping fit.
const MOST_KEPT = 16000;
const A_WHILE = /^(\d+)(s|m|h|d)$/;
const SECONDS = { s: 1, m: 60, h: 3600, d: 86400 } as const;
// What a run still waiting is in: the ones an event may cancel.
const WAITING = ["ready", "sleeping", "waiting", "calling"];

/** A flow named once: `export const remindVisit = flow("remind-visit", async (visit, step) => { … })`. */
export function flow(name: string, body: FlowBody): Flow {
  if (typeof name !== "string" || !A_NAME.test(name)) throw new DeclarationRefused("a flow's name is lowercase letters, digits and dashes: its runs are kept by it");
  if (typeof body !== "function") throw new DeclarationRefused(`${name}: a flow is its name and a function of what started it and its steps`);
  return new Flow(name, body);
}

/** Whether something handed to `app.on` is a flow, and not a plain handler. */
export function isFlow(given: unknown): given is Flow {
  return given instanceof Flow;
}

/** Seconds in `"2h"`, `"30m"`, `"45s"`, `"1d"`. */
export function secondsOf(howLong: string): number {
  const found = A_WHILE.exec(typeof howLong === "string" ? howLong.trim() : "");
  if (found === null) throw new DeclarationRefused(`"${String(howLong)}" is no length of time: a number and s, m, h or d, like 2h`);
  return Number(found[1]) * SECONDS[found[2] as keyof typeof SECONDS];
}

// Thrown to leave the function where it stands: the step is written and the run waits at the gateway.
class Parked extends Error {}

/** Thrown when a step could not be written: the run is left as it was, and the gateway hands it out again. */
export class StepUnwritten extends Error {
  override readonly name = "StepUnwritten";
}

// A gateway that did not answer is no failure of the flow: the run is not ended over it.
async function kept<T>(writing: Promise<T>): Promise<T> {
  try {
    return await writing;
  } catch (failed) {
    throw new StepUnwritten(failed instanceof Error ? failed.message : String(failed));
  }
}

/** Thrown when the function asks for another step than its journal holds at that place: its code changed under the run. */
export class FlowChanged extends Error {
  override readonly name = "FlowChanged";
}

/** Start a run of the flow; the same key is the same run. */
export function started(door: AppDoor, of: Flow, key: string, input: Data): Promise<KeptRun> {
  return startRun(door, of.name, key, input);
}

/** Cancel the flow's waiting runs an event names. */
export async function cancelled(door: AppDoor, of: Flow, event: string, data: Data): Promise<number> {
  const asking = of.cancels.filter((one) => one.event === event);
  if (asking.length === 0) return 0;
  let stopped = 0;
  for (const status of WAITING) {
    for (const run of await runsOf(door, of.name, status)) {
      if (!asking.some((one) => one.when(data, run.input))) continue;
      await cancelRun(door, run.id);
      stopped++;
    }
  }
  return stopped;
}

// What a run keeps of what its function returned: JSON, and small. One too large to keep says so in its place.
function keepable(returned: unknown): unknown {
  const written = returned === undefined ? undefined : JSON.stringify(returned);
  if (written === undefined) return undefined;
  return written.length > MOST_KEPT ? "what the flow returned was over 16 KB and was not kept" : (JSON.parse(written) as unknown);
}

/** Where a stretch of a run left it; a failed one says what its function threw. */
export type Advanced = { status: "parked" | "done" } | { status: "failed"; error: string };

/**
 * Run the flow's function against the run's journal: a step already written answers what it came
 * to, and the first one that is not is written and, when it waits, leaves the function there. The
 * run is ended when the function returns or throws, and left as it was when the gateway could not
 * be written to; `slugOf` names the agent a call step dials as.
 */
export async function advance(door: AppDoor, of: Flow, run: KeptRun, slugOf: (agent: Ctor) => string | undefined): Promise<Advanced> {
  const journal = new Map(run.steps.map((step) => [step.seq, step]));
  let seq = 0;
  const written = (kind: JournalStep["kind"]): JournalStep | undefined => {
    const before = journal.get(++seq);
    if (before !== undefined && before.kind !== kind) throw new FlowChanged(`${of.name}: step ${seq} was a ${before.kind} and is now a ${kind}: the flow's code changed under run ${run.id}`);
    return before;
  };
  // A step that waits: written, and the function left there unless the gateway answered it at once.
  const waited = async (kind: "sleep" | "wait" | "call" | "text" | "template" | "extract" | "seen" | "note", asked: Data): Promise<unknown> => {
    const before = written(kind);
    if (before?.over === true) return before.result;
    if (before !== undefined) throw new Parked();
    const after = await kept(writeStep(door, run.id, { seq, kind, asked }));
    if (after.status !== "ready") throw new Parked();
    return (await kept(readRun(door, run.id))).steps.find((step) => step.seq === seq)?.result;
  };
  const sleep = async (howLong: string): Promise<void> => void (await waited("sleep", { until: new Date(Date.now() + secondsOf(howLong) * 1000).toISOString() }));
  const step: Step = {
    sleep,
    sleepUntil: async (at, options = {}) => {
      const until = new Date(at).getTime() - (options.before === undefined ? 0 : secondsOf(options.before) * 1000);
      if (Number.isNaN(until)) throw new DeclarationRefused(`${of.name}: sleepUntil takes a time, a Date or an ISO string`);
      await waited("sleep", { until: new Date(until).toISOString() });
    },
    call: async (to, agent, opening = {}) => {
      const slug = slugOf(agent);
      if (slug === undefined) throw new DeclarationRefused(`${of.name}: ${agent.name} is no agent this process serves`);
      return (await waited("call", { agent: slug, to, ...opening })) as Called;
    },
    // Over as it is written: what the gateway answered is read back, and the words are never sent twice.
    text: async (to: string, agent: Ctor, words?: string | TextOptions, more: TextOptions = {}) => {
      const slug = slugOf(agent);
      if (slug === undefined) throw new DeclarationRefused(`${of.name}: ${agent.name} is no agent this process serves`);
      const [text, options] = typeof words === "string" ? [{ text: words }, more] : [{}, words ?? {}];
      const given = Object.fromEntries(Object.entries(options).filter(([, value]) => value !== undefined)) as Data;
      return (await waited("text", { agent: slug, to, ...text, ...given })) as Texted;
    },
    // Over as it is answered: the gateway's `message_id` is read as `messageId`, and the template is never sent twice.
    // Each try is a step of the journal, and the wait between two a sleep: a run that wakes goes on from the try it reached.
    template: async (to, agent, template, { retry, ...options }) => {
      const slug = slugOf(agent);
      if (slug === undefined) throw new DeclarationRefused(`${of.name}: ${agent.name} is no agent this process serves`);
      const given = Object.fromEntries(Object.entries(options).filter(([, value]) => value !== undefined)) as Data;
      for (let tried = 1; ; tried += 1) {
        const { message_id: messageId, ...answered } = ((await waited("template", { agent: slug, to, template, ...given })) ?? {}) as Data;
        // What the sandbox has none of (an id, a number) comes as null: left out, as a field not there.
        const said = Object.fromEntries(Object.entries(answered).filter(([, value]) => value !== null));
        const sent = { ...said, ...(typeof messageId === "string" ? { messageId } : {}) } as unknown as Templated;
        if (sent.sent || sent.transient !== true || retry === undefined || tried >= retry.times) return sent;
        await sleep(retry.every);
      }
    },
    // Over as it is answered: the model is asked once, and what it read is the journal's from then on.
    extract: async <T extends Data>(text: string, schema: Parses<T> | Data, options: ExtractOptions = {}): Promise<T> => {
      const parser = typeof (schema as Partial<Parses<T>>).parse === "function" ? (schema as Parses<T>) : undefined;
      const shape = jsonSchemaOf(schema);
      const told = Object.fromEntries(Object.entries({ instructions: options.instructions, model: options.model }).filter(([, value]) => value !== undefined));
      const answered = ((await waited("extract", { text, schema: shape, ...told })) ?? {}) as Data;
      if (answered["data"] === null || typeof answered["data"] !== "object") throw new ExtractRefused(String(answered["refused"] ?? "unanswered"), String(answered["message"] ?? "the model read nothing"));
      return (parser === undefined ? answered["data"] : parser.parse(answered["data"])) as T;
    },
    waitFor: async (event, options = {}) => {
      const until = options.within === undefined ? {} : { until: new Date(Date.now() + secondsOf(options.within) * 1000).toISOString() };
      return ((await waited("wait", { event, ...(options.match === undefined ? {} : { match: options.match }), ...until })) ?? null) as Data | null;
    },
    // Over as it is answered: the gateway marks the key as it is asked of, so of two runs one is told nobody passed.
    seen: async (key, options = {}) => {
      const within = options.within === undefined ? {} : { within_s: secondsOf(options.within) };
      const answered = ((await waited("seen", { key, ...within })) ?? {}) as Data;
      return answered["seen"] === true;
    },
    // Over as it is answered: the note is kept, and a call going on with the contact is told it at once.
    note: async (to, key, data, options) => {
      await waited("note", { to, key, data, for_s: secondsOf(options.for) });
    },
    run: async <T>(effect: () => T | Promise<T>): Promise<T> => {
      const before = written("run");
      if (before !== undefined) return before.result as T;
      const result = await effect();
      await kept(writeStep(door, run.id, { seq, kind: "run", result: result ?? null }));
      return result;
    },
    emit: async (name, data = {}) => {
      if (written("emit") === undefined) await kept(writeStep(door, run.id, { seq, kind: "emit", asked: { name, data } }));
    },
  };
  let returned: unknown;
  try {
    returned = await of.body(run.input, step, { id: run.id, startedAt: new Date(run.started_at ?? Date.now()) });
  } catch (thrown) {
    if (thrown instanceof Parked) return { status: "parked" };
    if (thrown instanceof StepUnwritten) throw thrown;
    const error = thrown instanceof Error ? `${thrown.name}: ${thrown.message}` : String(thrown);
    await endRun(door, run.id, "failed", error);
    return { status: "failed", error };
  }
  await endRun(door, run.id, "done", undefined, keepable(returned));
  return { status: "done" };
}
