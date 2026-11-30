/** Numbers in the page's words: what a call to one does, where it comes through, and the ways to add one. */

import { prettyNumber } from "@pinecall/core/calls";
import type { IconName } from "../shell/icons";
import type { Carrier, Catalog, NumberRow, Rings } from "./door";

export const RINGS: Record<Rings, { mood: "good" | "warn" | "bad"; said: string }> = {
  ok: { mood: "good", said: "Rings the agent" },
  waiting: { mood: "warn", said: "Not reaching us yet" },
  broken: { mood: "bad", said: "Not answered" },
};

// What reaches a number on each channel, said in the page's own word: a call, a message, an email.
const ARRIVING: Record<string, string> = { whatsapp: "message", sms: "text", email: "email", messenger: "message", instagram: "message" };

const MANY: Record<string, string> = { whatsapp: "Messages", sms: "Texts", email: "Emails", messenger: "Messages", instagram: "Messages" };

/** What arrives on the channel, several of them: Calls, Messages, Texts, Emails. */
export function arrivingMany(channel: string | null): string {
  return MANY[channel ?? ""] ?? "Calls";
}

/** What arrives on the channel, with its article: a call, a message, an email. */
export function anArriving(channel: string | null): string {
  return channel === "email" ? "an email" : `a ${arrivingOn(channel)}`;
}

/** What arrives on the channel, in one word. */
export function arrivingOn(channel: string | null): string {
  return ARRIVING[channel ?? ""] ?? "call";
}

/** What a number does now; a mailbox the box reads itself is said as that, never as a number ringing. */
export function ringsSaid(rings: Rings, channel: string | null): string {
  if (rings !== "ok" || channel === "phone" || channel === null) return RINGS[rings].said;
  return channel === "email" ? "Read and answered" : "Answered by the agent";
}

/** A number as a person reads it; a WhatsApp or odd one as it is. */
export function shown(number: string | null): string {
  return number === null ? "No number" : prettyNumber(number);
}

/** A number as it is typed, made E.164: spaces, dashes and brackets out. */
export function e164(typed: string): string {
  return typed.replace(/[\s().-]/g, "");
}

/** A channel as a person reads it. */
export const CHANNEL_NAMES: Record<NumberRow["route"]["channel"], string> = { phone: "Phone", web: "Web", whatsapp: "WhatsApp", sms: "SMS", email: "Email", messenger: "Messenger", instagram: "Instagram" };

const KINDS: Record<Carrier["kind"], string> = { twilio: "Twilio", sip: "Your PBX", whatsapp: "WhatsApp", email: "Mailbox", messenger: "Facebook Page" };

/** The channels a Facebook Page answers on: its Messenger, and the Instagram account linked to it. */
export const ON_A_PAGE: ReadonlySet<string> = new Set(["messenger", "instagram"]);

/** What a route answers at, as a person reads it: a number, a mailbox, or the Page (and its Instagram) by the name the Page was given. */
export function addressSaid(row: NumberRow, carriers: readonly Carrier[]): string {
  if (!ON_A_PAGE.has(row.route.channel)) return shown(row.route.number);
  const page = carriers.find((one) => one.kind === "messenger" && one.account === row.account);
  const name = page === undefined || page.label === "" ? `Page ${row.account ?? ""}` : page.label;
  return row.route.channel === "instagram" ? `${name} · Instagram` : `${name} · Messenger`;
}

/** A carrier account in a line: what it is, and the name it was given. */
export function accountName(carrier: Carrier): string {
  return carrier.label === "" ? `${KINDS[carrier.kind]} ${carrier.account.slice(0, 8)}…` : `${carrier.label} (${KINDS[carrier.kind]})`;
}

/** Where a number comes through, in a few words. */
export function comesThrough(row: NumberRow, carriers: readonly Carrier[], catalog: Catalog | null): string {
  if (row.route.managed || row.origin === "bought") return "Bought from Pinecall";
  const account = carriers.find((one) => one.account === row.account);
  if (account !== undefined) return accountName(account);
  if (row.via != null) return `${catalog?.carriers.find((one) => one.kind === row.via)?.name ?? row.via}, pointed here by you`;
  if (row.origin === "typed") return "Added by the operator";
  return row.origin === "hooked" ? "Your carrier, pointed here by you" : "An account since removed";
}

/** A way to add a number: what it is called, what it takes, and its form. */
export interface Way {
  id: "buy" | "twilio" | "guided" | "pbx" | "whatsapp" | "sms" | "email" | "messenger" | "address";
  name: string;
  says: string;
  icon: IconName;
  /** The catalog carrier a guided way points numbers through. */
  via?: string;
}

/** What the add panel is opened for: one channel, Numbers' own (the phone's ways and SMS), or every way (`null`, a new agent's number). */
export type AddChannel = "phone" | "numbers" | "whatsapp" | "sms" | "email" | "messenger" | "instagram" | null;

/** The ways this deployment offers for a channel, quickest first: buying where it sells, each carrier it admits, an own PBX, WhatsApp. */
export function waysOffered(catalog: Catalog, channel: AddChannel, addressDomain: string | null = null): Way[] {
  const phone: Way[] = [
    ...(catalog.sells ? [{ id: "buy" as const, name: "Buy a number", says: "Pick a country and it rings in seconds, on Pinecall's account.", icon: "coins" as const }] : []),
    ...catalog.carriers.map((carrier): Way => (carrier.how === "automatic" ? { id: "twilio", name: `Bring one from ${carrier.name}`, says: "Connect your account once. We list its numbers and point the one you pick here.", icon: "numbers" } : { id: "guided", name: `Point one from ${carrier.name}`, says: `Paste one address in ${carrier.name}'s portal. Its calls are already trusted here.`, icon: "route", via: carrier.kind })),
    { id: "pbx", name: "Your own PBX or carrier", says: "Asterisk, FreePBX, 3CX, a local carrier. Its addresses are approved once.", icon: "server" },
  ];
  const whatsapp: Way = { id: "whatsapp", name: "WhatsApp", says: "A WhatsApp Business number. Messages reach the agent and it replies from it.", icon: "chat" };
  const sms: Way = { id: "sms", name: "SMS", says: "Text messages on a number of your Twilio account, answered from the same number as its calls.", icon: "chat" };
  const email: Way = { id: "email", name: "Email", says: "A mailbox of yours. The agent reads what is written to it and answers in your layout.", icon: "chat" };
  if (channel === "whatsapp") return [whatsapp];
  if (channel === "sms") return [sms];
  // An address of the platform's own domain, where it gives them: no mailbox of the org's is needed.
  const address: Way[] = addressDomain === null ? [] : [{ id: "address", name: "Get an address", says: `An address on ${addressDomain}, made in a second: no mailbox of yours needed.`, icon: "chat" }];
  if (channel === "email") return [...address, email];
  // A Page is no number either: it is connected on Messenger or Instagram, or in an agent's Channels.
  if (channel === "messenger" || channel === "instagram") return [{ id: "messenger", name: "Messenger & Instagram", says: "A Facebook Page of yours, and the Instagram account linked to it. Messages to either reach the agent, and it replies from them.", icon: "chat" }];
  // A mailbox is no number, and WhatsApp has its own page: Numbers adds the phone's ways and SMS; a new agent's number may be any.
  return channel === "phone" ? phone : channel === "numbers" ? [...phone, sms] : [...phone, whatsapp, sms];
}
