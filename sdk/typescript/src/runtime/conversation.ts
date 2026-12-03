/** What the bridge hands a call's hooks of its conversation: the state it carries on, and a model's reading of it. */

import type { Call as SdkCall, Pinecall } from "../client/index.js";

import type { Conversation } from "../agent/lifecycle.js";
import { jsonSchemaOf, readAnswer } from "../agent/schemas.js";
import type { Agent } from "../agent/agent.js";
import { restore, snapshot, type Snapshot } from "../agent/state.js";
import { hookCall } from "./call-line.js";

/** The conversation `onEnd` is handed: the call, and `extract`, which the gateway answers with the whole conversation read. */
export function conversationOf(pc: Pinecall, call: SdkCall): Conversation {
  return {
    ...hookCall(call),
    extract: async (schema, options = {}) => {
      const told = Object.fromEntries(Object.entries({ instructions: options.instructions, model: options.model }).filter(([, value]) => value !== undefined));
      return readAnswer(await pc.extractConversation(call.id, { schema: jsonSchemaOf(schema), ...told }), schema);
    },
  };
}

/**
 * The agent's state as the contact's last conversation with it ended, which a written call carries on:
 * none for a spoken call, which carries nothing on, and none, said, when the gateway could not answer.
 */
export async function carriedOf(pc: Pinecall, call: SdkCall): Promise<Snapshot | undefined> {
  if (call.medium !== "text") return undefined;
  try {
    const state = await pc.carriedState(call.id);
    return Object.keys(state).length === 0 ? undefined : state;
  } catch (failed) {
    console.warn(`pinecall: ${call.id}: opens without the state of the conversation it carries on: ${failed instanceof Error ? failed.message : String(failed)}`);
    return undefined;
  }
}

/** Open the agent on the state its last conversation left; a class that no longer takes it (a stage it lost) opens on its own, said. */
export function openOn(agent: Agent, carried: Snapshot, call: string): void {
  const own = snapshot(agent);
  try {
    agent.startIn(carried);
  } catch (failed) {
    restore(agent, own);
    console.warn(`pinecall: ${call}: opens without the state of the conversation it carries on: ${failed instanceof Error ? failed.message : String(failed)}`);
  }
}
