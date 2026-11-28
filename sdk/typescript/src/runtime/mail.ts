// An email as a flow reads it: who sent it, what it says, how old it was when its run started, and which ones a flow takes.

import { flow, secondsOf, type Flow, type RunFacts, type Step } from "./flows.js";

/** The event an address routed to an app sends for each email. */
export const MAIL_RECEIVED = "mail.received";

/** One email to an address the app reads. */
export interface Mail {
  /** The address it came to. */
  to: string;
  /** Who sent it, lowercased, and the name beside it when there is one. */
  from: string;
  fromName?: string;
  subject: string;
  /** What it says: its plain part, or its HTML as lines of text; 12,000 characters at most. */
  text: string;
  messageId: string;
  /** When it was sent, by its own Date header; absent when it carries none. */
  date?: Date;
  /** Whether it was sent longer ago than this when its run started: `mail.olderThan("24h")`. The same answer on every wake. */
  olderThan(howLong: string): boolean;
}

/** Which emails a flow takes: each given part must match. A string is the whole address, or a piece of the subject, in any case; a RegExp is tested. */
export interface MailFilter {
  to?: string | RegExp;
  from?: string | RegExp;
  subject?: string | RegExp;
}

/** The body of a flow an email starts: the email, its steps, its run. What it returns is kept on the run. */
export type MailBody = (mail: Mail, step: Step, run: RunFacts) => unknown;

const said = (entry: Record<string, unknown>, name: string): string => (typeof entry[name] === "string" ? entry[name] : "");

function passes(wanted: string | RegExp | undefined, given: string, whole: boolean): boolean {
  if (wanted === undefined) return true;
  if (wanted instanceof RegExp) return wanted.test(given);
  const [a, b] = [given.toLowerCase(), wanted.toLowerCase()];
  return whole ? a === b : a.includes(b);
}

/** The email an event carries, as a flow reads it. */
export function mailOf(entry: Record<string, unknown>, startedAt: Date): Mail {
  const sent = new Date(said(entry, "date"));
  const fromName = said(entry, "from_name");
  return {
    to: said(entry, "to"),
    from: said(entry, "from"),
    ...(fromName === "" ? {} : { fromName }),
    subject: said(entry, "subject"),
    text: said(entry, "text"),
    messageId: said(entry, "message_id"),
    ...(Number.isNaN(sent.getTime()) ? {} : { date: sent }),
    olderThan: (howLong) => !Number.isNaN(sent.getTime()) && startedAt.getTime() - sent.getTime() > secondsOf(howLong) * 1000,
  };
}

/** A flow an email starts, for the emails `only` takes. */
export function mailFlow(name: string, only: MailFilter, body: MailBody): Flow {
  const started = flow(name, (entry, step, run) => body(mailOf(entry, run.startedAt), step, run));
  if (only.to === undefined && only.from === undefined && only.subject === undefined) return started;
  return started.when((entry) => passes(only.to, said(entry, "to"), true) && passes(only.from, said(entry, "from"), true) && passes(only.subject, said(entry, "subject"), false));
}
