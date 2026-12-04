/** An address's received mail as the gateway lists it: who sent each email, when, its subject and its words. */

import { z } from "zod";

import { read, type Credentials } from "@pinecall/core/api";

const ReceivedSchema = z.looseObject({
  id: z.string(),
  at: z.number(),
  sender: z.string(),
  sender_name: z.string().nullish(),
  subject: z.string(),
  text: z.string(),
  /** The conversation the email opened or went on, when the address's agent answered it; none when an app reads it. */
  call: z.string().nullish(),
});
export type Received = z.infer<typeof ReceivedSchema>;

const ListSchema = z.looseObject({ address: z.string(), mail: z.array(ReceivedSchema) });

/** The address's received emails, newest first. */
export async function readReceived(credentials: Credentials, address: string): Promise<Received[]> {
  return ListSchema.parse(await read(credentials, `/v1/numbers/${encodeURIComponent(address)}/mail`, { limit: 100 })).mail;
}
