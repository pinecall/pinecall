// A written call opens where the contact's last conversation with the agent left it, and onEnd reads the whole conversation.

import { afterEach, beforeEach, expect, it } from "vitest";
import { z } from "zod";

import { Pinecall } from "../../src/client/index.js";
import { FakeGateway } from "../../src/client/testing/index.js";
import { Agent, mount, type Conversation } from "../../src/index.js";

const KEY = "pk_test";
const SLUG = "desk";
const CALL = "CA_1";

const Interest = z.object({ interested: z.boolean(), property: z.string().optional() });

class Desk extends Agent {
  passed: string[] = [];
  interest: string | null = null;

  override onCall(): void {
    this.log("onCall.saw", { passed: this.passed });
  }

  override async onEnd(conversation: Conversation): Promise<void> {
    const read = await conversation.extract(Interest, { instructions: "Interest in one property." });
    if (read.interested) this.interest = read.property ?? "some property";
  }
}

let gateway: FakeGateway;
let pc: Pinecall;

beforeEach(async () => {
  gateway = await FakeGateway.start({ apiKey: KEY });
  pc = new Pinecall({ url: gateway.url, apiKey: KEY });
  pc.onErrors(() => {});
  mount(Desk, { pc, slug: SLUG });
  await pc.connect();
  await settled();
});

afterEach(async () => {
  pc.close();
  await gateway.close();
});

async function settled(): Promise<void> {
  for (let turn = 0; turn < 40; turn++) await new Promise((resolve) => setTimeout(resolve, 1));
}

function started(medium: "text" | "voice"): void {
  gateway.emit(SLUG, CALL, "call.started", { channel: "whatsapp", direction: "inbound", from: "+5491100000000", to: SLUG, caller: null, started_at: Date.now() / 1000, medium });
}

function ended(): void {
  gateway.emit(SLUG, CALL, "call.ended", { reason: "timeout", ended_by: "platform", ended_at: Date.now() / 1000, duration_s: 300 });
}

function logged(name: string): unknown[] {
  return gateway.commandsOf("call.log").filter((command) => command.data["name"] === name).map((command) => command.data["data"]);
}

it("opens a written call on the state its last conversation left, before onCall reads it", async () => {
  gateway.carries(CALL, { passed: ["Nicolás"] });
  started("text");
  await settled();

  expect(logged("onCall.saw")).toEqual([{ passed: ["Nicolás"] }]);
  expect(gateway.commandsOf("state.set")[0]?.data["state"]).toMatchObject({ passed: ["Nicolás"] });
});

// A class that changed since the last conversation may not take its state: the call opens all the same.
it("opens on its own state when the class no longer takes the one carried, and says so", async () => {
  const warned: string[] = [];
  const warn = console.warn;
  console.warn = (line: string) => void warned.push(line);
  const refusing = Desk.prototype.startIn;
  Desk.prototype.startIn = () => {
    throw new Error("no stage named closed");
  };
  try {
    gateway.carries(CALL, { passed: ["Nicolás"] });
    started("text");
    await settled();
  } finally {
    Desk.prototype.startIn = refusing;
    console.warn = warn;
  }

  expect(logged("onCall.saw")).toEqual([{ passed: [] }]);
  expect(warned).toEqual([`pinecall: ${CALL}: opens without the state of the conversation it carries on: no stage named closed`]);
});

it("opens a spoken call on its own state, asking for none", async () => {
  gateway.carries(CALL, { passed: ["Nicolás"] });
  started("voice");
  await settled();

  expect(logged("onCall.saw")).toEqual([{ passed: [] }]);
});

it("hands onEnd the conversation to read, the schema sent as a JSON Schema and the answer parsed", async () => {
  gateway.reads({ data: { interested: true, property: "Quinquela Martín 1200" } });
  started("text");
  await settled();
  ended();
  await settled();

  expect(gateway.read).toEqual([{ call: CALL, asked: { schema: z.toJSONSchema(Interest), instructions: "Interest in one property." } }]);
  expect(gateway.commandsOf("state.set").at(-1)?.data["state"]).toMatchObject({ interest: "Quinquela Martín 1200" });
});

// The gateway seals the call once it is told the hook ran: what the hook wrote has to reach it first.
it("sends what onEnd wrote before it says call.done", async () => {
  gateway.reads({ data: { interested: true } });
  started("text");
  await settled();
  ended();
  await settled();

  const last = gateway.received.filter((command) => command.type === "state.set" || command.type === "call.done").slice(-2);
  expect(last.map((command) => command.type)).toEqual(["state.set", "call.done"]);
});

it("fails onEnd as a hook that threw when the model read nothing, and still says call.done", async () => {
  gateway.reads({ data: null, refused: "QuotaExceeded", message: "the org's messages ran out" });
  started("text");
  await settled();
  ended();
  await settled();

  expect(logged("hook.failed")).toEqual([{ hook: "onEnd", error: "ExtractRefused", message: "the org's messages ran out" }]);
  expect(gateway.commandsOf("call.done")).toHaveLength(1);
});
