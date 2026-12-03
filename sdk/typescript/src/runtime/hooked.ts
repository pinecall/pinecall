/** A call's hook, run so that one that throws fails its own call and never the process. */

import type { Call as SdkCall } from "../client/index.js";

const HOOK_FAILED = "hook.failed";

/** Wait for a hook: one that throws is said on the call's log and in the process, and the call goes on with what it wrote. For `onEvent`, `event` is the name it was handling. */
export async function hooked(call: SdkCall, hook: string, running: Promise<unknown>, event?: string): Promise<void> {
  try {
    await running;
  } catch (failed) {
    const error = failed instanceof Error ? failed : new Error(String(failed));
    call.log(HOOK_FAILED, { hook, ...(event === undefined ? {} : { event }), error: error.name, message: error.message });
    console.warn(`pinecall: ${call.id}: ${hook} threw and the call goes on: ${error.message}`);
  }
}
