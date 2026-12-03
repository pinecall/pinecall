/** Lifecycle hooks: call start, call end, memory writes and external events. */

import { type Camel } from "../wire/codec.js";
import { type Medium, type MemoryOp as WireMemoryOp } from "../wire/defs.js";

import { hookAuthor, withAuthorAsync } from "./authors.js";
import type { EventMeta } from "./accepts.js";
import type { ExtractOptions, Parses } from "./schemas.js";

/** The call passed to lifecycle hooks. */
export interface Call {
  id: string;
  contact: string;
  from?: string;
  channel?: string;
  /** Spoken or written, when the gateway says. */
  medium?: Medium;
}

/** The conversation `onEnd` is handed: the call, and a model's reading of the whole of it. */
export interface Conversation extends Call {
  /**
   * Have a model read the conversation, the earlier ones it carried on included, into an object:
   * `await conversation.extract(Interest, { instructions: "Interest in one property, never a greeting." })`.
   * The schema is a zod object (the answer is parsed by it) or a JSON Schema of an object; the request counts
   * as one written turn of the org. Throws ExtractRefused when nothing could read it.
   */
  extract<T extends Record<string, unknown>>(schema: Parses<T> | Record<string, unknown>, options?: ExtractOptions): Promise<T>;
}

/** One operation against the contact's memory, as `memory.ops` carries it: a recall, a remember or a forget. */
export type MemoryOp = Camel<WireMemoryOp>;

/** Hooks an agent may override; all default to no-ops. */
export interface Lifecycle {
  onCall(call: Call): unknown;
  onEnd(conversation: Conversation): unknown;
  onMemory(ops: MemoryOp[], call: Call): unknown;
  onEvent(name: string, data: Record<string, unknown>, meta: EventMeta): unknown;
}

export type HookName = keyof Lifecycle;

/** Run a hook with its state writes authored as `hook:<name>`; hooks and tools are the only writers. */

export function runHook<K extends HookName>(
  agent: Lifecycle,
  hook: K,
  ...args: Parameters<Lifecycle[K]>
): Promise<unknown> {
  const method = agent[hook] as (...rest: unknown[]) => unknown;
  return withAuthorAsync(hookAuthor(hook), () => method.apply(agent, args));
}
