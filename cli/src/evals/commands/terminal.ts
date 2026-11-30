/** The evals verbs that hold a terminal: a suite drawn as it goes, watched for changes, and a simulation printed as it happens. */

import { existsSync, watch } from "node:fs";

import { listenTo } from "../../calls/service/listening.js";
import { lineFor, metricsLine } from "../../calls/render/index.js";
import type { Context } from "../../context.js";
import type * as api from "../../api/evals.js";
import { errorMessage, PinecallError, UsageError } from "../../errors.js";
import { count } from "../../kit/format.js";
import { isDirectory } from "../../project/layout.js";
import * as render from "../render/index.js";
import * as service from "../service/index.js";

// Debounce for --watch; each run costs real calls.
const SETTLE_MS = 150;

/** How one agent's suite ended: every golden held, or the run itself broke before it could say. */
interface Ended {
  held: boolean;
  broke: boolean;
}

// The run's own error was printed with its report; the exit says which of the two it was.
function refuseUnlessHeld(ended: Ended[]): void {
  if (ended.some((one) => one.broke)) throw new PinecallError("the run broke");
  if (ended.some((one) => !one.held)) throw new PinecallError("a golden broke");
}

// Every agent of the project with goldens, or the one named; with paths, those goldens of one agent.
export async function test(ctx: Context, paths: string[], choice: { file?: string | undefined; agent?: string | undefined; grep?: string | undefined; watch: boolean }, input: service.SuiteInput): Promise<void> {
  // Cases alone: `--dataset` or `--case` with no paths and no `--files`.
  const onlyCases = !input.files;
  if (onlyCases && choice.watch) throw new UsageError("--watch runs again when a golden file changes, and a run of cases alone reads none: name the goldens to watch beside --case or --dataset");
  const homes = ctx.agents({ file: choice.file, agent: choice.agent });
  if (homes.length > 1) {
    if (paths.length > 0 || choice.watch || input.cases !== undefined || input.version !== undefined) {
      throw new UsageError(`paths, --watch, --case and --version are for one agent: add --agent ${homes.map((home) => home.name).join(" or --agent ")}`);
    }
    const ended: Ended[] = [];
    for (const home of homes) {
      // An agent with no goldens folder still plays its approved cases when the dataset is on.
      const read = !onlyCases && isDirectory(home.goldens) ? [home.goldens] : [];
      if (read.length === 0 && !service.playsCases(input)) {
        ctx.io.print(`${home.name} · no goldens at ${home.goldens}`);
        continue;
      }
      ended.push(await suiteAtTheTerminal(ctx, home.name, read, choice.grep, input));
    }
    refuseUnlessHeld(ended);
    return;
  }
  const home = homes[0]!;
  const read = paths.length > 0 ? paths.map((path) => service.goldenPath(path, home.goldens)) : onlyCases ? [] : [home.goldens];
  if (paths.length === 0 && !onlyCases && !existsSync(home.goldens)) throw new UsageError(`no goldens at ${home.goldens}: write one, or name the file or directory to run; --dataset plays the approved cases alone`);
  const one = await suiteAtTheTerminal(ctx, home.name, read, choice.grep, input);
  if (!choice.watch) {
    refuseUnlessHeld([one]);
    return;
  }
  // Re-runs on golden changes; a change to the class is the holder's to pick up (`start` reloads on save).
  ctx.io.info(`watching ${read.join(" ")}`);
  let running = false;
  let pending: NodeJS.Timeout | undefined;
  for (const path of read) {
    watch(path, { recursive: true }, () => {
      clearTimeout(pending);
      pending = setTimeout(() => {
        if (running) return;
        running = true;
        void suiteAtTheTerminal(ctx, home.name, read, choice.grep, input).catch((failed: unknown) => ctx.io.warn(errorMessage(failed))).finally(() => (running = false));
      }, SETTLE_MS);
    });
  }
  // Runs until Ctrl-C.
  await new Promise<void>((stopped) => ctx.signal.addEventListener("abort", () => stopped(), { once: true }));
}

// The suite drawn as it goes on a terminal, its header alone otherwise; the report or its JSON at the end.
async function suiteAtTheTerminal(ctx: Context, agent: string, paths: string[], grep: string | undefined, input: service.SuiteInput): Promise<Ended> {
  // No paths is no goldens: reading test/goldens is the caller's choice, made above. Paths that
  // matched nothing are refused even when cases play: the files were asked for.
  const goldens = paths.length === 0 ? [] : service.matching(await service.goldensIn(paths), grep);
  if (goldens.length === 0 && (paths.length > 0 || !service.playsCases(input))) throw new UsageError(`no golden matched${grep === undefined ? "" : ` --grep ${grep}`}`);
  const watched: render.Watched = {
    agent,
    goldens: goldens.length,
    cases: input.dataset ? "dataset" : input.cases?.length,
    models: input.models.length > 0 ? input.models : [service.DECLARED_AS],
    declaredAs: service.DECLARED_AS,
    files: new Set(goldens.map((one) => one.name)),
  };
  const startedAt = Date.now();
  const live = ctx.io.tty && !ctx.io.json;
  const block = new render.BottomBlock(ctx.io.stdout);
  if (live) block.own([ctx.io.stderr]);
  let told = false;
  let soFar: service.EvalRun | undefined;
  // The bar's seconds are the terminal's clock, not a read of the gateway.
  const clock = live ? setInterval(() => soFar !== undefined && block.draw(render.progress(soFar, watched, startedAt)), 1000) : undefined;
  try {
    const report = await service.runSuite(ctx, agent, goldens, input, undefined, {
      onStarted: (id) => {
        if (!told && !ctx.io.json) ctx.io.print(render.header(watched, id));
        told = true;
      },
      onChanged: (run) => {
        soFar = run;
        if (live) block.draw(render.progress(run, watched, startedAt));
      },
    });
    block.erase();
    // The header went out as the run started, and a matrix heads itself with the same line; a run
    // that broke before its matrix has only the line that says so.
    const headed = told && report.run.matrix !== null;
    ctx.io.result(report, (one) => render.suite(one, service.DECLARED_AS).slice(headed ? 1 : 0));
    return { held: report.held, broke: report.run.status === "failed" };
  } finally {
    clearInterval(clock);
    block.giveBack();
  }
}

// The call printed as it happens, the ending under it; on a spoken call with --listen, played here too.
// With `against`, the gateway plays the caller and the agent runs on those values, followed through its log.
export async function simulateAtTheTerminal(ctx: Context, agent: string, input: service.SimulateInput, listen: boolean, against?: api.AgentValues): Promise<service.Simulated> {
  const persona = await service.getPersona(ctx, agent, input.persona);
  // What the caller phones about, where it is known here: the goal given, or a persona's own. A library caller the
  // gateway briefs says it when briefed (`onBriefed`); one the gateway plays whole is briefed out of sight.
  const about = input.goal ?? (service.isPinecalls(persona) ? null : persona.goal);
  ctx.io.print(`${persona.name}${about === null ? "" : ` · ${about}`}${against === undefined ? "" : ` · the agent on ${render.against(against)}`}`);
  // Listening is best effort: no player or room library must not fail the simulation.
  let ear: Promise<{ leave(): Promise<void> } | null> = Promise.resolve(null);
  let joined = false;
  // The seat is left however the call ended: a refusal included, or a listener still joined holds the process.
  const listeners: service.SimulationListeners = {
    onBriefed: (goal) => {
      if (goal !== about) ctx.io.print(`calls about · ${goal}`);
    },
    onOpened: (call) => {
      if (!listen || joined) return;
      joined = true;
      ear = listenTo(ctx, call).then(
        (seat) => {
          ctx.io.info(`  listening as ${seat.identity} · ${seat.player}`);
          return seat;
        },
        (failed: unknown) => {
          ctx.io.info(`  not listening: ${errorMessage(failed)}`);
          return null;
        },
      );
    },
    onEntry: (entry) => {
      // Printed from the log, not from what was sent: on a spoken call the caller's turn is the STT output.
      const line = lineFor({ type: entry.type, data: entry.data } as Parameters<typeof lineFor>[0]);
      if (line === null) return;
      // A turn's latencies are the debug lines' (PINECALL_DEBUG): the end says the call's.
      if (entry.type === "turn.agent") ctx.io.debug(metricsLine(entry.data["metrics"] as Record<string, unknown> | undefined));
      ctx.io.print(`${line.mark} ${line.text}`);
    },
  };
  const played = against === undefined ? service.simulate(ctx, { slug: agent }, persona, input, listeners) : service.simulateAgainst(ctx, agent, persona, input, against, listeners);
  const said = await played.finally(async () => {
    await (await ear)?.leave();
  });
  ctx.io.result(said, render.simulated);
  return said;
}

// Nothing of the calls is printed as they happen, several run at once: what was placed, then the table.
export async function compareAtTheTerminal(ctx: Context, agent: string, input: service.SimulateInput, against: readonly api.AgentValues[]): Promise<service.Compared> {
  const done = await placeComparison(ctx, agent, input, against);
  ctx.io.result(done, render.comparison);
  return done;
}

/** The comparison placed and followed to its table, each caller and what was placed said as it happens; the table is the caller's to print. */
export async function placeComparison(ctx: Context, agent: string, input: service.SimulateInput, against: readonly api.AgentValues[]): Promise<service.Compared> {
  const persona = await service.getPersona(ctx, agent, input.persona);
  ctx.io.print(`${persona.name} · ${input.goal ?? persona.goal}`);
  // Every other caller is read before anything is placed: a name the agent has not is refused here, with no call made.
  for (const name of input.morePersonas) {
    const other = await service.getPersona(ctx, agent, name);
    ctx.io.print(`${other.name} · ${other.goal}`);
  }
  return await service.compare(
    ctx,
    agent,
    persona,
    input,
    against,
    (started) => {
      const waiting = (started.waiting ?? 0) === 0 ? "" : ` · ${String(started.waiting)} waiting their turn`;
      ctx.io.print(`${started.comparison} · ${count(started.calls.length, "call")} placed${waiting}${started.refused.length === 0 ? "" : ` · ${count(started.refused.length, "refusal")}`} · judged as each one ends`);
    },
    (stopped) => ctx.io.print(`no more calls on ${render.against(stopped.against)}: ${stopped.why}`),
  );
}
