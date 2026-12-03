/** What an agent's process reads of a conversation it serves: the state it carries on, and a model's reading of it. */

import { z } from "zod";

/** GET /v1/calls/{call}/carried: the agent's state as the call this one carries on ended; empty for a call of its own. */
export const CarriedStateSchema = z.object({
  state: z.record(z.string(), z.unknown()),
});

/** POST /v1/calls/{call}/extract: the object the model read, or, as `data` null, the refusal that kept it from reading one. */
export const ExtractedSchema = z.object({
  data: z.record(z.string(), z.unknown()).nullable(),
  refused: z.string().nullish(),
  message: z.string().nullish(),
});

export type CarriedState = z.infer<typeof CarriedStateSchema>;
export type Extracted = z.infer<typeof ExtractedSchema>;
