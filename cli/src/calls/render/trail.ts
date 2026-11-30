/** The org's trail as a terminal reads it: what was erased, when and by whom, and who read which call. */

import { count, date } from "../../kit/format.js";
import type { Erasure, ErasureTrail, Reads } from "../service/index.js";

export const NOBODY_READ = "nobody read a call of this org yet";
export const NOTHING_ERASED = "nothing erased yet";

export function erased(one: Erasure): string {
  const took = `${count(one.calls, "call")}, ${count(one.entries, "entry", "entries")}, ${count(one.memories, "memory", "memories")}, ${count(one.recordings, "recording")}`;
  return `${date(one.at)}  ${one.what} ${one.subject}  ${took}  by ${one.asked_by}`;
}

export function erasures(trail: ErasureTrail): string[] {
  return trail.erasures.length === 0 ? [NOTHING_ERASED] : trail.erasures.map(erased);
}

export function reads(found: Reads): string[] {
  if (found.reads.length === 0) return [NOBODY_READ];
  return found.reads.map((read) => `${date(read.at)}  ${read.what.padEnd(9)}  ${read.subject}  by ${read.reader}${read.env === null ? "" : `  (${read.env})`}`);
}
