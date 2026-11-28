// An email read by a flow: the event as a Mail, its age by its run's start, and the emails a flow takes.

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { Agent } from "../../src/agent/agent.js";
import { voiceApp } from "../../src/runtime/app.js";
import { workedOnce, type Working } from "../../src/runtime/flow-loop.js";
import { mailOf, type Mail } from "../../src/runtime/mail.js";

import { KeptApp } from "./kept/gateway.js";

class FrontDesk extends Agent {}

const NOTICE = {
  to: "leads@agents.example",
  from: "notifier@portal.example",
  from_name: "Portal",
  subject: "Nueva consulta Alquiler Olazabal 437",
  text: "Cliente\nSoledad\nTeléfono\n+5491131258777",
  message_id: "<n1@portal.example>",
  date: "2026-11-10T08:00:00+00:00",
};

let kept: KeptApp;

const workingWith = (app: ReturnType<typeof voiceApp>): Working => ({ app, door: kept.door, slugOf: () => "brightside-front-desk", report: () => {} });

beforeEach(() => {
  kept = new KeptApp();
  vi.stubGlobal("fetch", kept.fetch);
  vi.useFakeTimers({ now: new Date("2026-11-11T10:00:00Z"), toFake: ["Date"] });
});

afterEach(() => {
  vi.unstubAllGlobals();
  vi.useRealTimers();
});

describe("an email", () => {
  it("is read by its fields, and its age is counted to when its run started", () => {
    const mail = mailOf(NOTICE, new Date("2026-11-11T10:00:00Z"));
    expect(mail).toMatchObject({ to: "leads@agents.example", from: "notifier@portal.example", fromName: "Portal", subject: NOTICE.subject, text: NOTICE.text, messageId: "<n1@portal.example>" });
    expect([mail.olderThan("24h"), mail.olderThan("2d")]).toEqual([true, false]);
    const undated = mailOf({ ...NOTICE, date: null, from_name: null }, new Date("2026-11-11T10:00:00Z"));
    expect([undated.date, undated.fromName, undated.olderThan("1s")]).toEqual([undefined, undefined, false]);
  });

  it("starts a run of the flow app.onMail named, which keeps what the function returned", async () => {
    const read: Mail[] = [];
    const app = voiceApp("brightside").line("+14155550134", FrontDesk).onMail("notice", (mail) => {
      read.push(mail);
      return mail.olderThan("24h") ? "the notice came over a day ago" : "written to";
    });
    kept.send("mail.received", NOTICE);

    await workedOnce(workingWith(app), 0);
    await workedOnce(workingWith(app), 0);

    expect(read.map((mail) => mail.subject)).toEqual([NOTICE.subject]);
    expect([...kept.runs.values()]).toMatchObject([{ flow: "notice", status: "done", result: "the notice came over a day ago" }]);
  });

  it("starts a run only of the flows whose filter takes it", async () => {
    const app = voiceApp("brightside")
      .line("+14155550134", FrontDesk)
      .onMail("notice", { from: "Notifier@Portal.example", subject: "nueva consulta" }, () => "a notice")
      .onMail("order", { subject: /^order #/i }, () => "an order")
      .onMail("other-inbox", { to: "orders@agents.example" }, () => "another address");
    kept.send("mail.received", NOTICE);

    await workedOnce(workingWith(app), 0);

    expect([...kept.runs.values()].map((run) => run.flow)).toEqual(["notice"]);
    expect(() => voiceApp("brightside").onMail("notice", {} as never, undefined as never)).toThrow(/the function that reads each email/);
  });
});
