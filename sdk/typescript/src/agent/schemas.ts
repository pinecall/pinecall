/** What a model reads words into: the schema it answers by, what it is told beside it, and its refusal. */

import { z } from "zod";

/** The JSON Schema a model answers by: a zod schema's, or the JSON Schema given as it is. */
export function jsonSchemaOf(schema: unknown): Record<string, unknown> {
  return schema instanceof z.ZodType ? (z.toJSONSchema(schema) as Record<string, unknown>) : (schema as Record<string, unknown>);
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

/** What the gateway answered a reading: the object, or, as `data` null, why none was read. */
export interface Answered {
  data?: unknown;
  refused?: string | null | undefined;
  message?: string | null | undefined;
}

/** The object read, parsed by the schema when it parses; ExtractRefused when the model read none. */
export function readAnswer<T>(answered: Answered, schema: unknown): T {
  const { data } = answered;
  if (data === null || data === undefined || typeof data !== "object") throw new ExtractRefused(answered.refused ?? "unanswered", answered.message ?? "the model read nothing");
  const parser = typeof (schema as Partial<Parses<T>>).parse === "function" ? (schema as Parses<T>) : undefined;
  return parser === undefined ? (data as T) : parser.parse(data);
}
