// What an agent's process reads of a conversation it serves: the state the call it carries on left, and a model's reading of the whole of it.

import { CarriedStateSchema, ExtractedSchema, type Extracted } from "../wire/rest-conversation.js";
import { detailOf } from "./answered.js";
import { carriedUrl, extractUrl } from "./endpoints.js";
import { PinecallError } from "./frames.js";
import type { Door } from "./published.js";
import { signed } from "./signed.js";

/** What a model is asked to read a conversation into: a JSON Schema of an object, what to look for, and the model. */
export interface ConversationExtract {
  schema: Record<string, unknown>;
  instructions?: string;
  model?: string;
}

/** The agent's state as the call this one carries on ended; empty for a call of its own. */
export async function carriedState(door: Door, call: string): Promise<Record<string, unknown>> {
  const answered = await fetch(carriedUrl(door.url, call), { headers: signed(door.apiKey, door.env) });
  const text = await answered.text();
  if (!answered.ok) throw new PinecallError(`carried state of ${call}: the gateway answered ${answered.status}: ${detailOf(text)}`);
  return CarriedStateSchema.parse(JSON.parse(text)).state;
}

/** A model's reading of the call's conversation, the calls it carried on included; a refusal is the answer, `data` null. */
export async function extractConversation(door: Door, call: string, asked: ConversationExtract): Promise<Extracted> {
  const answered = await fetch(extractUrl(door.url, call), {
    method: "POST",
    headers: { ...signed(door.apiKey, door.env), "content-type": "application/json" },
    body: JSON.stringify(asked),
  });
  const text = await answered.text();
  if (!answered.ok) throw new PinecallError(`extract of ${call}: the gateway answered ${answered.status}: ${detailOf(text)}`);
  return ExtractedSchema.parse(JSON.parse(text));
}
