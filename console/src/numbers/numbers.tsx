/** Numbers, Mailboxes, WhatsApp, Messenger and Instagram, the same page as Apps: what the org is reached at on one of them, in a list, and beside it the one open; a new one is added in the side panel. */

import { useCallback, useEffect, useMemo, useState, type ReactNode } from "react";
import { Navigate, NavLink, useNavigate, useParams } from "react-router";

import { saidBy } from "@pinecall/core/api";
import { useCredentials } from "@pinecall/core/credentials";
import { useOrg } from "../lib/org";
import { WORLD } from "../lib/world";
import { usePhone } from "../lib/phone";
import { Icon } from "../shell/icons";
import { PageHead } from "../shell/page-head";
import { AddNumberPanel } from "./add-number";
import { readCarriers, readCatalog, readNumbers, type Carrier, type Catalog, type NumberRow } from "./door";
import { NumberView } from "./number-view";
import { OutboundCard } from "./outbound";
import { TestLine } from "./test-line";
import { addressSaid, CHANNEL_NAMES, RINGS, ringsSaid } from "./words";
import "../dashboard/dashboard.css";
import "../apps/apps.css";
import "../configure/configure.css";
import "./numbers.css";
import { MailboxInbox } from "../channels/inbox";

/** Which book a route is listed in, each a tab of Channels: a phone or SMS number, a mailbox, a WhatsApp number, a Page's Messenger, its Instagram. */
export type Book = "numbers" | "mailboxes" | "whatsapp" | "messenger" | "instagram";
export const bookOf = (channel: string): Book => (channel === "email" ? "mailboxes" : channel === "whatsapp" || channel === "messenger" || channel === "instagram" ? channel : "numbers");
/** The tabs of Channels, in the order they read. */
const BOOKS: readonly Book[] = ["numbers", "mailboxes", "whatsapp", "messenger", "instagram"];
const TITLES: Record<Book, string> = { numbers: "Numbers", mailboxes: "Mailboxes", whatsapp: "WhatsApp", messenger: "Messenger", instagram: "Instagram" };
// A book of one channel names a route by its address alone; Numbers adds the channel past the phone's.
const ONE_CHANNEL: Record<Book, string | null> = { numbers: null, mailboxes: "email", whatsapp: "whatsapp", messenger: "messenger", instagram: "instagram" };

/** Where a route opens: its book's page, then its address, and the channel where the book holds more than one. */
export function pathOf(number: string, channel: string): string {
  const book = bookOf(channel);
  return `/channels/${book}/${encodeURIComponent(number)}${book === "numbers" && channel !== "phone" ? `/${channel}` : ""}`;
}

// What each book says with nothing in it, and the button that adds the first.
const EMPTY: Record<Book, { search: string; none: string; title: string; about: string; add: string }> = {
  numbers: { search: "Search numbers", none: "Nothing by that number.", title: "No number", about: "A number is how a caller reaches an agent by phone, and how a text reaches it by SMS. Buy one here, or bring one from Twilio or your own carrier.", add: "Add a number" },
  mailboxes: { search: "Search mailboxes", none: "Nothing by that address.", title: "No mailbox", about: "A mailbox is how a contact reaches an agent by email. Connect one of yours: the agent reads what is written to it and answers from it, in your template.", add: "Connect a mailbox" },
  whatsapp: { search: "Search WhatsApp numbers", none: "Nothing by that number.", title: "No WhatsApp number", about: "A WhatsApp Business number is how a contact reaches an agent on WhatsApp. Connect one: the agent answers what is written to it, from it.", add: "Connect WhatsApp" },
  messenger: { search: "Search Pages", none: "No Page by that name.", title: "No Facebook Page", about: "A Facebook Page is how a contact reaches an agent on Messenger. Connect one of yours: the agent answers what is written to it, as the Page. Its linked Instagram account is connected with it.", add: "Connect a Page" },
  instagram: { search: "Search Instagram accounts", none: "No account by that name.", title: "No Instagram account", about: "An Instagram account is reached through the Facebook Page it is linked to. Connect the Page: the agent answers what is written to the account, from it, and the Page's Messenger with it.", add: "Connect a Page" },
};

/** What the org's numbers are read with, shared by this page and an agent's Channels. */
export function useNumbers(): { rows: NumberRow[] | null; carriers: Carrier[]; catalog: Catalog | null; refused: string | null; reread: () => void } {
  const credentials = useCredentials();
  const [rows, setRows] = useState<NumberRow[] | null>(null);
  const [carriers, setCarriers] = useState<Carrier[]>([]);
  const [catalog, setCatalog] = useState<Catalog | null>(null);
  const [refused, setRefused] = useState<string | null>(null);
  const reread = useCallback((): void => {
    readNumbers(credentials).then(
      (read) => (setRows(read.filter((one) => one.route.number !== null)), setRefused(null)),
      (failed: unknown) => (setRows((was) => was ?? []), setRefused(saidBy(failed))),
    );
    readCarriers(credentials).then(setCarriers, () => undefined);
  }, [credentials]);
  useEffect(() => {
    reread();
    readCatalog(credentials).then(setCatalog, () => undefined);
  }, [credentials, reread]);
  return { rows, carriers, catalog, refused, reread };
}

/** One book of the menu: a mailbox, a WhatsApp number or a Page is never listed with the phone's numbers. */
export function NumbersPage({ book = "numbers", setup = false }: { book?: Book; /** A mailbox's setup, where its inbox opens by default. */ setup?: boolean }): ReactNode {
  const HOME = `/channels/${book}`;
  const said = EMPTY[book];
  // A phone opens on the list, a tap away from each one; a desk opens the first beside it.
  const phone = usePhone();
  const navigate = useNavigate();
  const { number: asked, channel: on = ONE_CHANNEL[book] ?? "phone" } = useParams();
  const { agents } = useOrg();
  const slugs = useMemo(() => agents.map((one) => one.slug), [agents]);
  const { rows: every, carriers, catalog, refused, reread } = useNumbers();
  const rows = useMemo(() => (every === null ? null : every.filter((one) => bookOf(one.route.channel) === book)), [every, book]);
  const [adding, setAdding] = useState(false);
  const [filter, setFilter] = useState("");
  const stopAdding = useCallback(() => setAdding(false), []);

  // A number answers once a channel: the address names both, and the phone's is the number alone.
  const open = rows?.find((one) => one.route.number === asked && one.route.channel === on) ?? rows?.find((one) => one.route.number === asked);
  const wanted = filter.trim().toLowerCase();
  const shownRows = (rows ?? []).filter((one) => wanted === "" || `${one.route.number ?? ""} ${addressSaid(one, carriers)} ${one.route.agent}`.toLowerCase().includes(wanted));

  // The tab names the page, and the page opens on the first of its list, in the address like any other.
  if (!phone && rows !== null && asked === undefined && rows[0]?.route.number != null) return <Navigate to={pathOf(rows[0].route.number, rows[0].route.channel)} replace />;
  // A channel another book holds, named in this one's address (`/numbers/<n>/whatsapp`, written before WhatsApp had a page), opens there.
  if (asked !== undefined && bookOf(on) !== book) return <Navigate to={pathOf(asked, on)} replace />;
  // An address of another book (a WhatsApp number or a Page, written under Numbers or Messenger & Instagram before each had a page of its own) opens in its own.
  const elsewhere = open === undefined && asked !== undefined ? every?.find((one) => one.route.number === asked && (one.route.channel === on || on === "phone") && bookOf(one.route.channel) !== book) : undefined;
  if (elsewhere !== undefined) return <Navigate to={pathOf(asked ?? "", elsewhere.route.channel)} replace />;
  if (rows !== null && asked !== undefined && open === undefined) return <Navigate to={HOME} replace />;

  // An open mailbox fills the page with its inbox, or its setup, under tabs of its own.
  const inbox = book === "mailboxes" && open?.route.number != null;

  const add = (
    <button type="button" className="app-button num-add" onClick={() => setAdding(true)}>
      <Icon name="plus" size={12} />
      Add
    </button>
  );

  return (
    <>
      <PageHead open={open === undefined ? undefined : addressSaid(open, carriers)} />
      <nav className="app-tabs" aria-label="Channels">
        {BOOKS.map((one) => (
          <NavLink key={one} to={`/channels/${one}`} className={({ isActive }) => (isActive ? "app-tab app-tab-on" : "app-tab")}>
            {TITLES[one]}
          </NavLink>
        ))}
      </nav>
      <div className="app-layout">
        <aside className="app-list" aria-label={TITLES[book]}>
          <div className="app-list-head">
            <span className="app-list-title">{TITLES[book]}</span>
            <span className="dash-quiet">{rows === null ? "" : rows.length}</span>
            <span className="num-list-add">{add}</span>
          </div>
          <input className="app-input app-search" aria-label={said.search} placeholder={said.search} value={filter} onChange={(event) => setFilter(event.target.value)} />
          <div className="app-rows">
            {shownRows.map((one) => (
              <NavLink key={`${one.route.number}:${one.route.channel}`} end to={pathOf(one.route.number ?? "", one.route.channel)} className={({ isActive }) => (isActive ? "app-row app-row-on" : "app-row")}>
                <span className="app-row-top">
                  <span className="dash-clip">{addressSaid(one, carriers)}</span>
                  <span className={`app-dot app-dot-${RINGS[one.rings].mood}`} title={ringsSaid(one.rings, one.route.channel)} aria-hidden="true" />
                </span>
                <span className="app-row-under dash-clip">
                  {one.route.agent}
                  {book !== "numbers" || one.route.channel === "phone" ? "" : ` · ${CHANNEL_NAMES[one.route.channel]}`}
                </span>
              </NavLink>
            ))}
            {rows !== null && rows.length > 0 && shownRows.length === 0 && <p className="dash-quiet app-none">{said.none}</p>}
          </div>
        </aside>
        {inbox && open?.route.number != null && (
          <div className="app-open inbox-open">
            <nav className="app-tabs" aria-label="The mailbox">
              <NavLink end to={pathOf(open.route.number, "email")} className={({ isActive }) => (isActive ? "app-tab app-tab-on" : "app-tab")}>
                Inbox
              </NavLink>
              <NavLink end to={`${pathOf(open.route.number, "email")}/setup`} className={({ isActive }) => (isActive ? "app-tab app-tab-on" : "app-tab")}>
                Setup
              </NavLink>
            </nav>
            {!setup && <MailboxInbox address={open.route.number} />}
            {setup && (
              <div className="app-main">
                <NumberView key={`${open.route.number}:${open.route.channel}`} row={open} carriers={carriers} catalog={catalog} agents={slugs} onChanged={reread} onGone={() => (reread(), void navigate(HOME, { replace: true }))} />
              </div>
            )}
          </div>
        )}
        {!inbox && (
        <div className="app-open">
          <div className="app-main">
            {refused !== null && <p className="app-refused">{refused}</p>}
            {rows === null && <p className="dash-quiet">Reading…</p>}
            {rows !== null && rows.length === 0 && (
              <div className="app-empty">
                <h2 className="app-name">{`${said.title} in ${WORLD} yet`}</h2>
                <p className="dash-quiet">{said.about}</p>
                <div>
                  <button type="button" className="cfg-save" onClick={() => setAdding(true)}>
                    {said.add}
                  </button>
                </div>
              </div>
            )}
            {open !== undefined && <NumberView key={`${open.route.number}:${open.route.channel}`} row={open} carriers={carriers} catalog={catalog} agents={slugs} onChanged={reread} onGone={() => (reread(), void navigate(HOME, { replace: true }))} />}
            {/* The test line is a phone number to call: it has no place under a mailbox or a number that is written to. */}
            {book === "numbers" && WORLD === "sandbox" && (open === undefined || open.route.channel === "phone") && <TestLine agents={slugs} />}
            {book === "numbers" && rows !== null && rows.length > 0 && <OutboundCard />}
          </div>
        </div>
        )}
      </div>
      {adding && <AddNumberPanel agents={slugs} channel={book === "numbers" ? "numbers" : book === "mailboxes" ? "email" : book} onAdded={reread} onClose={stopAdding} />}
    </>
  );
}
