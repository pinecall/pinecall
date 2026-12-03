// pinecall: the public entry point — the Agent class, the JSX prompt runtime, the call and the bridge.
// test/index.test.ts pins this list. The bare socket client is exported separately as `@pinecall/agents/client`.

export * from "./agent/agent.js";
export type { Serve } from "./agent/served.js";
export * from "./agent/knowledge.js";
// The tool call an author wrote in stays the bridge's: only who is writing is for a test to read or set.
export { UnauthoredWrite, currentAuthor, withAuthor, withAuthorAsync } from "./agent/authors.js";
export * from "./agent/state.js";
export * from "./agent/tools.js";
// The zod `params` is checked against: a tenant imports it from here, and gets the instance the SDK reads.
export { z } from "zod";
export * from "./agent/decorators.js";
export { agent, type AgentDeclaration } from "./agent/declaring.js";
export * from "./agent/opening.js";
export type { HoldDeclaration } from "./agent/melody.js";
// Only the type; stage readers are internal.
export type { Stages } from "./agent/stages.js";
// `typesKnown` stays the bridge's: only run-tool.ts asks it.
export { classDoc, describe, docsOf, docsVersion, methodDoc, methodParams, parseClassSource, type ClassDocs, type ParamDoc } from "./agent/docstrings.js";
export * from "./agent/view.js";
export * from "./agent/lifecycle.js";
export { ExtractRefused, type ExtractOptions } from "./agent/schemas.js";
export * from "./views/jsx-runtime.js";
export * from "./views/components.js";
// `layout` is exposed as `promptOf`.
export { CHANNEL_RULES, type ChannelName, type ChannelRules } from "./views/built-in-rules.js";
export { PROMPT_BLOCKS, type Block, type Blocks } from "./views/layout.js";
export * from "./views/render.js";
// The panel tags themselves are exported from `@pinecall/agents/panels`.
export { renderToNodes, said, type Panels, type Tone, type ViewNode } from "./views/nodes.js";
// `runTool` lets a tenant's unit tests run a tool as the bridge would; the rest of run-tool.ts is internal.

export { ToolFailed, runTool } from "./runtime/run-tool.js";
export * from "./runtime/connect.js";
export { GetEmail, GetName, GetPhone, task, type Task, type TaskSpec } from "./agent/tasks.js";
export { part, screenOf, type Asked, type Part, type Screen, type ScreenNode } from "./agent/screen.js";
export { Flow, flow, type Called, type FlowBody, type Opening, type RunFacts, type Step, type Templated, type TemplateOptions, type Texted, type TextOptions } from "./runtime/flows.js";
export type { Mail, MailBody, MailFilter } from "./runtime/mail.js";
export { VoiceApp, voiceApp, type AppOptions, type Heard, type Hearing, type Line, type LineOptions, type Page, type Silence } from "./runtime/app.js";
export type { Answering, Team } from "./runtime/handoff.js";
export * from "./agent/visibility.js";
export * from "./agent/accepts.js";
export { ownJudge, ownPersona, type JudgeInput, type OwnJudge, type OwnPersona } from "./agent/harness.js";
export * from "./call/room.js";
export * from "./call/history.js";
export * from "./call/call.js";
