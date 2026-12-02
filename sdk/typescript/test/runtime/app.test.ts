// A voice app: the lines it answers, what it adds to its agents' declarations, and what it refuses.

import { describe, expect, it } from "vitest";

import { Agent } from "../../src/agent/agent.js";
import { agent } from "../../src/agent/declaring.js";
import { ownJudge } from "../../src/agent/harness.js";
import { DeclarationRefused } from "../../src/agent/tools.js";
import { isVoiceApp, voiceApp } from "../../src/runtime/app.js";
import { flow } from "../../src/runtime/flows.js";

class FrontDesk extends Agent {}
class Billing extends Agent {}
@agent({ takes: "a question about a charge" })
class Takes extends Agent {}
@agent({ judges: ["grounded", ownJudge({ name: "offers-a-time", asks: "Did the agent offer a time?" })] })
class Judged extends Agent {}
@agent({ greeting: "Hello." })
class Greets extends Agent {}

describe("an agent with no line", () => {
  it("is held by the app for its flows, once, and a class that is no agent is refused", () => {
    const app = voiceApp("brightside").line("+1 415 555 0134", FrontDesk).agent(Billing).agent(Billing);
    expect(app.agents()).toEqual([FrontDesk, Billing]);
    expect(() => app.agent(class NotAnAgent {} as never)).toThrow(DeclarationRefused);
  });
});

describe("a line", () => {
  it("is a number and the agent that answers it, the number kept as the gateway writes it", () => {
    const app = voiceApp("brightside").line("+1 (415) 555-0134", FrontDesk);
    expect(app.lines).toEqual([{ number: "+14155550134", answers: FrontDesk, team: [] }]);
    expect(app.numbersOf(FrontDesk)).toEqual(["+14155550134"]);
    expect(app.agents()).toEqual([FrontDesk]);
  });

  it("opens the call with its greeting, said by the agent that answers it", () => {
    const app = voiceApp("brightside").line("+14155550134", { answers: FrontDesk, greeting: "Brightside Dental. How can I help?" });
    expect(app.declares(FrontDesk)).toEqual({ greeting: { say: "Brightside Dental. How can I help?" } });
    expect(app.declares(Billing)).toEqual({});
  });

  it("is refused when it is no phone number, no agent, or a line of the app already", () => {
    const app = voiceApp("brightside").line("+14155550134", FrontDesk);
    expect(() => app.line("415 555 0134", FrontDesk)).toThrow(DeclarationRefused);
    expect(() => app.line("+14155550135", {} as never)).toThrow(/answered by an agent class/);
    expect(() => app.line("+1 415 555 0134", Billing)).toThrow(/is a line of brightside already/);
  });

  it("is refused when its agent already opens another line with other words", () => {
    const app = voiceApp("brightside").line("+14155550134", { answers: FrontDesk, greeting: "Brightside Dental." });
    expect(() => app.line("+14155550135", FrontDesk)).toThrow(/both lines open with the same greeting/);
  });

  it("is refused a greeting when the class declares its own", () => {
    const app = voiceApp("brightside").line("+14155550134", { answers: Greets, greeting: "Brightside Dental." });
    expect(() => app.declares(Greets)).toThrow(/keep one of the two/);
  });
});

describe("a line's team", () => {
  it("is the agents its call may pass between, the one that answers first", () => {
    const app = voiceApp("brightside").line("+14155550134", { answers: FrontDesk, team: [Takes] });
    expect(app.teamOf(FrontDesk)).toEqual([FrontDesk, Takes]);
    expect(app.teamOf(Takes)).toEqual([FrontDesk, Takes]);
    expect(app.agents()).toEqual([FrontDesk, Takes]);
    expect(app.teamOf(Billing)).toEqual([]);
  });

  it("is refused a member that says nothing of what it takes", () => {
    expect(() => voiceApp("brightside").line("+14155550134", { answers: FrontDesk, team: [Billing] })).toThrow(/says nothing of what it takes/);
  });
});

describe("a line that chooses", () => {
  it("is bound to its fallback and hands its function to the mount of that agent", () => {
    const choose = (): typeof Takes => Takes;
    const app = voiceApp("brightside").line("+14155550134", { answers: choose, fallback: FrontDesk, team: [Takes] });
    expect(app.lines[0]?.answers).toBe(FrontDesk);
    expect(app.choosing(FrontDesk)).toBe(choose);
    expect(app.choosing(Takes)).toBeUndefined();
  });

  it("is refused without a fallback, or without a team to choose among", () => {
    expect(() => voiceApp("brightside").line("+14155550134", { answers: () => Takes, team: [Takes] })).toThrow(/names its fallback/);
    expect(() => voiceApp("brightside").line("+14155550134", { answers: () => Takes, fallback: FrontDesk })).toThrow(/names none/);
  });
});

describe("what the app hears", () => {
  const entry = { seq: 1, ts: 0, ephemeral: false, call: "CA_1", agent: "front-desk" };

  it("is an entry of a call by its type, and a line an agent logged by its name", async () => {
    const heard: unknown[] = [];
    const app = voiceApp("brightside")
      .on("call.ended", (call, data) => void heard.push(["ended", call.id, data["reason"]]))
      .on("visit.booked", (call, data) => void heard.push(["booked", call.agent, data["id"]]));
    await app.heard({ ...entry, type: "call.ended", data: { reason: "caller_hung_up" } });
    await app.heard({ ...entry, type: "custom", data: { name: "visit.booked", data: { id: "v-1" } } });
    await app.heard({ ...entry, type: "turn.user", data: { text: "hello" } });
    expect(heard).toEqual([["ended", "CA_1", "caller_hung_up"], ["booked", "front-desk", "v-1"]]);
  });

  it("goes on to the next handler when one throws, and says which", async () => {
    const failed: string[] = [];
    let ran = false;
    const app = voiceApp("brightside")
      .on("call.ended", () => { throw new Error("the database is down"); })
      .on("call.ended", () => void (ran = true));
    await app.heard({ ...entry, type: "call.ended", data: {} }, (name, error) => failed.push(`${name}: ${error.message}`));
    expect(failed).toEqual(["call.ended: the database is down"]);
    expect(ran).toBe(true);
  });
});

describe("a rule", () => {
  it("is every agent's, with a judge that asks of each call whether it was kept", () => {
    const app = voiceApp("brightside").line("+14155550134", FrontDesk).rule("Never quote a price that is not in the price list.");
    expect(app.rules).toEqual(["Never quote a price that is not in the price list."]);
    expect(app.declares(FrontDesk).judges).toEqual({
      on: [],
      // It reads what the call carried: a price a document gave is not a price the agent made up.
      own: [expect.objectContaining({ name: "app-rule-1", question: expect.stringContaining("Never quote a price"), reads: ["evidence"] })],
    });
    expect(app.declares(Billing)).toEqual({});
  });

  it("keeps the judges the class declares beside its own", () => {
    const app = voiceApp("brightside").line("+14155550134", Judged).rule("Read a time back before booking it.");
    const declared = app.declares(Judged).judges;
    expect(declared?.on).toEqual(["grounded"]);
    expect(declared?.own?.map((judge) => judge.name)).toEqual(["offers-a-time", "app-rule-1"]);
  });
});

describe("silence", () => {
  it("is what every agent of the app says to a caller who went quiet", () => {
    const app = voiceApp("brightside").line("+14155550134", FrontDesk).silence({ after: "8s", say: "Are you still there?", times: 2 });
    expect(app.declares(FrontDesk)).toEqual({ idle: { says: ["Are you still there?"], afterS: 8, times: 2 } });
    expect(app.declares(Billing)).toEqual({});
  });

  it("is refused without the words, or with a wait that is no number of seconds", () => {
    const app = voiceApp("brightside");
    expect(() => app.silence({ after: "soon", say: "Hello?" })).toThrow(DeclarationRefused);
    expect(() => app.silence({ after: 8, say: " " })).toThrow(DeclarationRefused);
  });
});

describe("its timezone", () => {
  it("is the zone every agent of the app reads its day and its clock in", () => {
    const app = voiceApp("brightside", { timezone: "America/Los_Angeles" }).line("+14155550134", FrontDesk);
    expect(app.declares(FrontDesk)).toEqual({ timezone: "America/Los_Angeles" });
    expect(app.declares(Billing)).toEqual({});
  });

  it("is refused where it was typed when it is no IANA zone", () => {
    expect(() => voiceApp("brightside", { timezone: "Pacific Time" })).toThrow(/an IANA zone/);
  });
});

describe("a voice app", () => {
  it("is named like its project's folder", () => {
    expect(() => voiceApp("Brightside Dental")).toThrow(/lowercase letters, digits and dashes/);
  });

  it("is known by its brand, whichever copy of the package made it", () => {
    expect(isVoiceApp(voiceApp("brightside"))).toBe(true);
    expect(isVoiceApp({ name: "brightside" })).toBe(false);
  });
});

describe("a page", () => {
  it("is the folder its build writes, and its visitors reach the agent of the first line", () => {
    const app = voiceApp("brightside").line("+14155550134", FrontDesk).page("./ui/dist/");
    expect(app.paged).toEqual({ dir: "ui/dist", answers: FrontDesk });
  });

  it("names its own agent, who is then one of the app's", () => {
    const app = voiceApp("brightside").page("ui/dist", { answers: Billing });
    expect(app.paged?.answers).toBe(Billing);
    expect(app.agents()).toEqual([Billing]);
  });

  it("may be kept to one environment, and no other word names one", () => {
    const app = voiceApp("brightside").line("+14155550134", FrontDesk).page("site", { only: "sandbox" });
    expect(app.paged).toEqual({ dir: "site", answers: FrontDesk, only: "sandbox" });
    // @ts-expect-error an environment is sandbox or production
    expect(() => voiceApp("brightside").line("+14155550134", FrontDesk).page("site", { only: "staging" })).toThrow(/in one/);
  });

  it("is refused outside the project, with no agent to reach, and twice", () => {
    expect(() => voiceApp("brightside").line("+14155550134", FrontDesk).page("../site")).toThrow(DeclarationRefused);
    expect(() => voiceApp("brightside").line("+14155550134", FrontDesk).page("/var/www")).toThrow(DeclarationRefused);
    expect(() => voiceApp("brightside").page("ui/dist")).toThrow(/reach an agent/);
    expect(() => voiceApp("brightside").line("+14155550134", FrontDesk).page("ui/dist").page("site")).toThrow(/has its page already/);
  });
});

describe("a schedule", () => {
  const follow = flow("follow-up", async () => {});

  it("is a cron and the flow it starts, which joins the app's flows", () => {
    const app = voiceApp("brightside").cron(" */15  * * * * ", follow).cron("30 9 * * 1-5", follow);
    expect(app.schedules()).toEqual([
      { flow: "follow-up", cron: "*/15 * * * *" },
      { flow: "follow-up", cron: "30 9 * * 1-5" },
    ]);
    expect(app.flows()).toEqual([follow]);
  });

  it("is refused when its cron is not five fields of digits, *, commas, dashes and slashes", () => {
    expect(() => voiceApp("brightside").cron("*/15 * * *", follow)).toThrow(/is no cron: five fields/);
    expect(() => voiceApp("brightside").cron("0 9 * * MON", follow)).toThrow(DeclarationRefused);
    expect(() => voiceApp("brightside").cron("@daily", follow)).toThrow(DeclarationRefused);
    expect(() => voiceApp("brightside").cron("0 9 * * *", (async () => {}) as never)).toThrow(/the flow it starts/);
  });

  it("is refused twice for one flow, and for a flow named as another of the app", () => {
    expect(() => voiceApp("brightside").cron("0 9 * * *", follow).cron("0  9 * * *", follow)).toThrow(/follow-up runs on "0 9 \* \* \*" already/);
    const app = voiceApp("brightside").on("visit.booked", flow("follow-up", async () => {}));
    expect(() => app.cron("0 9 * * *", follow)).toThrow(/two flows of brightside are named follow-up/);
  });
});
