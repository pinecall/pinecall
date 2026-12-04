/** Boots the console: the key this browser keeps, the sign-in when there is none, and the pages. */

import { StrictMode, useCallback, useMemo, useState, type ReactNode } from "react";
import { createRoot } from "react-dom/client";
import { createBrowserRouter, Navigate, RouterProvider, useLocation, useParams } from "react-router";

import { onUnauthorized } from "@pinecall/core/api";
import { CredentialsProvider } from "@pinecall/core/credentials";
import { loginWithCode } from "@pinecall/core/login";
import { chooseTheme, chosenTheme, wearTheChosenTheme } from "@pinecall/core/theme";
import { AccountPage } from "./account/account";
import { AgentsPage, AppsPage } from "./apps/apps";
import { markNewborn } from "./apps/first-agent";
import { OrgsPage } from "./box/orgs";
import { CasesPage } from "./cases/cases";
import { Dashboard } from "./dashboard/dashboard";
import { GoldensPage } from "./goldens/goldens";
import { JudgesPage } from "./judges/judges";
import { CallsPage } from "./calls/calls";
import { KnowledgePage } from "./knowledge/knowledge";
import { ObservabilityPage } from "./observability/observability";
import { API_BASE, DEVICE, forgetKey, keepKey, keptKey } from "./lib/key";
import { forgetThisBrowser } from "./lib/notifier";
import { OrgProvider } from "./lib/org";
import { inWorld, pageHere, WORLD, WORLD_BASE } from "./lib/world";
import { RowMenus } from "./ui/row-menu";
import { Accept, Connect, keepWhatWasAsked, Login, SignUp, Terminal, Verify, VERIFY, whatWasAsked } from "./login";
import { MonitorsPage } from "./monitors/monitors";
import { BillingPage } from "./billing/billing";
import { CarriersPage } from "./box/carriers";
import { FleetPage } from "./box/fleet";
import { RoutesPage } from "./box/routes";
import { BoxSettingsPage } from "./box/settings";
import { TracebackPage } from "./box/traceback";
import { BoxUsagePage } from "./box/usage";
import { NotificationsPage } from "./notifications/notifications";
import { NumbersPage } from "./numbers/numbers";
import { PrivacyPage } from "./privacy/privacy";
import { PersonasPage } from "./personas/personas";
import { QualityPage } from "./quality/quality";
import { Settings } from "./settings/settings";
import { TeamPage } from "./team/team";
import { UsagePage } from "./usage/usage";
import { SimulationsPage } from "./simulations/simulations";
import { PageHead } from "./shell/page-head";
import { NotYet, Shell } from "./shell/shell";
import "./base.css";

// Dark until a person picks otherwise: it is a tool people sit in front of all day.
wearTheChosenTheme();
if (chosenTheme() === "auto") chooseTheme("dark");

// A one-use code in the address (`pinecall console`), taken off it before anything is drawn.
const LOGIN = "login";
const INVITATIONS = /^\/invitations\/([^/]+)\/?$/;
const SIGNUP = /^\/signup\/?$/;
const VERIFYING = new RegExp(`^${VERIFY}/?$`);

function theInvitationInTheAddress(): string | null {
  const found = INVITATIONS.exec(window.location.pathname);
  return found === null ? null : decodeURIComponent(found[1] ?? "");
}

async function theKeyToStartWith(): Promise<string | null> {
  const address = new URL(window.location.href);
  const code = address.searchParams.get(LOGIN);
  if (code !== null) {
    address.searchParams.delete(LOGIN);
    window.history.replaceState(null, "", address.toString());
    try {
      const signed = await loginWithCode(API_BASE, code, DEVICE);
      await keepKey(signed.key);
      return signed.key;
    } catch {
      // Spent or expired: the sign-in asks.
    }
  }
  return keptKey();
}

const PAGES: readonly string[] = [];

// The address the CLI opens an agent at (`pinecall console`, `pinecall start`): the agent's page.
// Messages and Emails were pages of their own until 2026-11-19: a link kept to one of their conversations still opens it.
function ToCalls(): ReactNode {
  const { call = "" } = useParams();
  return <Navigate to={`/calls/${encodeURIComponent(call)}`} replace />;
}

// A Page's address under Messenger & Instagram, the one page both had before each had its own.
function FromSocial(): ReactNode {
  const { number = "", channel = "messenger" } = useParams();
  return <Navigate to={`/channels/${channel === "instagram" ? "instagram" : "messenger"}/${encodeURIComponent(number)}`} replace />;
}

// A channel's address from before Channels was one row (`/whatsapp/<n>`): the same page, under /channels.
function ToChannels(): ReactNode {
  const { pathname, search } = useLocation();
  return <Navigate to={`/channels${pathname}${search}`} replace />;
}

function TheAgentNamed(): ReactNode {
  const { app = "" } = useParams();
  return <Navigate to={`/agents/${encodeURIComponent(app)}`} replace />;
}

function Console({ startingWith }: { startingWith: string | null }): ReactNode {
  const [key, setKey] = useState(startingWith);
  const leave = useCallback((): void => {
    // Unregister this browser's push while the key still exists.
    if (key !== null) void forgetThisBrowser({ base: API_BASE, key });
    void forgetKey();
    setKey(null);
  }, [key]);
  // A key the gateway no longer takes is forgotten, and the sign-in asks again.
  onUnauthorized(leave);

  const credentials = useMemo(() => ({ base: API_BASE, key: key ?? "", world: WORLD }), [key]);
  const router = useMemo(
    () =>
      createBrowserRouter(
        [
          // A terminal's `pinecall login` is approved here, production's page as the CLI builds it, outside the shell.
          // An app asking to act as a person (an assistant's connector) is approved here: the gateway's OAuth authorization endpoint.
          ...(WORLD === "production" ? [{ path: "cli", element: <Terminal /> }, { path: "connect", element: <Connect /> }] : []),
          {
            path: "/",
            element: <Shell onLeave={leave} />,
            children: [{ index: true, element: <Dashboard /> }, ...PAGES.map((path) => ({ path, element: <NotYet /> })), { path: "apps", element: <AppsPage /> }, { path: "apps/:app", element: <AppsPage /> }, { path: "apps/:app/:tab", element: <AppsPage /> }, { path: "agents", element: <AgentsPage /> }, { path: "agents/:app", element: <AgentsPage /> }, { path: "agents/:app/:tab", element: <AgentsPage /> }, { path: "monitors", element: <MonitorsPage /> }, { path: "team", element: <TeamPage /> }, { path: "usage", element: <UsagePage /> }, { path: "billing", element: <BillingPage /> }, { path: "privacy", element: <PrivacyPage /> }, { path: "box/fleet", element: <FleetPage /> }, { path: "box/carriers", element: <CarriersPage /> }, { path: "box/routes", element: <RoutesPage /> }, { path: "box/traceback", element: <TracebackPage /> }, { path: "box/usage", element: <BoxUsagePage /> }, { path: "box/settings", element: <BoxSettingsPage /> }, { path: "notifications", element: <NotificationsPage /> }, { path: "account", element: <AccountPage /> }, { path: "channels", element: <Navigate to="/channels/numbers" replace /> }, { path: "channels/numbers", element: <NumbersPage /> }, { path: "channels/numbers/:number", element: <NumbersPage /> }, { path: "channels/numbers/:number/:channel", element: <NumbersPage /> }, { path: "channels/mailboxes", element: <NumbersPage book="mailboxes" /> }, { path: "channels/mailboxes/:number", element: <NumbersPage book="mailboxes" /> }, { path: "channels/mailboxes/:number/setup", element: <NumbersPage book="mailboxes" setup /> }, { path: "channels/whatsapp", element: <NumbersPage book="whatsapp" /> }, { path: "channels/whatsapp/:number", element: <NumbersPage book="whatsapp" /> }, { path: "channels/messenger", element: <NumbersPage book="messenger" /> }, { path: "channels/messenger/:number", element: <NumbersPage book="messenger" /> }, { path: "channels/instagram", element: <NumbersPage book="instagram" /> }, { path: "channels/instagram/:number", element: <NumbersPage book="instagram" /> }, ...["numbers", "numbers/:number", "numbers/:number/:channel", "mailboxes", "mailboxes/:number", "whatsapp", "whatsapp/:number", "messenger", "messenger/:number", "instagram", "instagram/:number"].map((path) => ({ path, element: <ToChannels /> })), { path: "social", element: <Navigate to="/channels/messenger" replace /> }, { path: "social/:number/:channel", element: <FromSocial /> }, { path: "observability", element: <ObservabilityPage /> }, { path: "knowledge", element: <KnowledgePage /> }, { path: "knowledge/memory", element: <KnowledgePage memory /> }, { path: "knowledge/bases/:base", element: <KnowledgePage /> }, { path: "box/orgs", element: <OrgsPage /> }, { path: "box/orgs/:org", element: <OrgsPage /> }, { path: "personas", element: <PersonasPage /> }, { path: "simulations", element: <SimulationsPage /> }, { path: "simulations/:call", element: <SimulationsPage /> }, { path: "simulations/compare/:comparison", element: <SimulationsPage /> }, { path: "quality", element: <QualityPage /> }, { path: "goldens", element: <GoldensPage /> }, { path: "goldens/:agent/:golden", element: <GoldensPage /> },{ path: "judges", element: <JudgesPage /> }, { path: "cases", element: <CasesPage /> }, { path: "calls", element: <CallsPage /> }, { path: "calls/:call", element: <CallsPage /> }, { path: "messages", element: <Navigate to="/calls" replace /> }, { path: "emails", element: <Navigate to="/calls?type=email" replace /> }, { path: "emails/:call", element: <ToCalls /> }, { path: "messages/:call", element: <ToCalls /> },{ path: "settings", element: <><PageHead /><Settings /></> }, { path: "a/:app", element: <TheAgentNamed /> }, { path: "a/:app/*", element: <TheAgentNamed /> }, { path: "settings/alerts", element: <Navigate to="/monitors" replace /> }, { path: "*", element: <Navigate to="/" replace /> }],
          },
        ],
        { basename: WORLD_BASE },
      ),
    [leave],
  );

  if (key === null) {
    const signed = (proof: { key: string }): void => {
      void keepKey(proof.key);
      setKey(proof.key);
    };
    // A new org opens in the sandbox, whichever world's page it was made on.
    const toTheSandbox = (proof: { key: string }): void => {
      markNewborn();
      void keepKey(proof.key).then(() => window.location.assign(inWorld("sandbox", "/")));
    };
    const page = pageHere();
    if (SIGNUP.test(page)) return <SignUp base={API_BASE} onMade={toTheSandbox} />;
    if (VERIFYING.test(page)) return <Verify base={API_BASE} onSigned={toTheSandbox} />;
    const token = theInvitationInTheAddress();
    if (token !== null) {
      return (
        <Accept
          base={API_BASE}
          token={token}
          onSigned={(proof) => {
            window.history.replaceState(null, "", WORLD_BASE);
            signed(proof);
          }}
        />
      );
    }
    return <Login base={API_BASE} onSigned={signed} />;
  }
  return (
    <CredentialsProvider value={credentials}>
      <OrgProvider>
        <RowMenus>
          <RouterProvider router={router} />
        </RowMenus>
      </OrgProvider>
    </CredentialsProvider>
  );
}

const root = document.getElementById("root");
if (root === null) throw new Error("the page has no #root");
const mount = root;

void theKeyToStartWith().then((start) => {
  // An app waiting for its answer survives a sign-in that left the page: kept before it, gone back to after.
  if (start === null) keepWhatWasAsked();
  const waiting = start === null ? null : whatWasAsked();
  if (waiting !== null) return void window.location.replace(waiting);
  createRoot(mount).render(
    <StrictMode>
      <Console startingWith={start} />
    </StrictMode>,
  );
});
