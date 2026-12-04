/** A mailbox's inbox, as a mail client reads one: the emails it received listed beside the one open. */

import { useCallback, useEffect, useState, type ReactNode } from "react";
import { Link } from "react-router";

import { useCredentials } from "@pinecall/core/credentials";
import { Face } from "../calls/face";
import { lettersFor } from "../calls/format";
import { Icon } from "../shell/icons";
import { readReceived, type Received } from "./inbox-door";
import "./inbox.css";

// New mail is looked for this often while the inbox is open.
const LOOK_EVERY_MS = 30_000;

/** `Ana <ana@x.com>` read as who wrote: the name when the email gave one, else the address. */
function senderOf(mail: Received): string {
  return mail.sender_name !== null && mail.sender_name !== undefined && mail.sender_name.trim() !== "" ? mail.sender_name : mail.sender;
}

/** An email's words as read: an HTML email's text keeps a blank line for every block it had, folded to one. */
function readable(text: string): string {
  const lines = text.replace(/\r/g, "").split("\n").map((line) => line.replace(/[\s\u00a0]+/g, " ").trim());
  return lines.join("\n").replace(/\n{3,}/g, "\n\n").trim();
}

/** Today's mail by its hour, older mail by its day. */
function whenOf(at: number): string {
  const date = new Date(at * 1000);
  const today = new Date().toDateString() === date.toDateString();
  return today ? date.toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" }) : date.toLocaleDateString(undefined, { day: "numeric", month: "short" });
}

function Reader({ mail }: { mail: Received }): ReactNode {
  const sender = senderOf(mail);
  return (
    <section className="inbox-read">
      <div className="inbox-body">
        <h2>{mail.subject === "" ? "No subject" : mail.subject}</h2>
        <div className="inbox-who">
          <Face name={sender} letters={lettersFor(sender, mail.sender)} on={null} />
          <div>
            <strong className="dash-clip">{sender}</strong>
            <small className="dash-clip">{mail.sender}</small>
          </div>
          <span className="inbox-when">{new Date(mail.at * 1000).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" })}</span>
        </div>
        <pre className="inbox-text">{readable(mail.text)}</pre>
        {mail.call !== null && mail.call !== undefined && (
          <Link className="inbox-answer" to={`/calls/${encodeURIComponent(mail.call)}`}>
            <Icon name="calls" size={14} />
            Open the conversation
          </Link>
        )}
      </div>
    </section>
  );
}

/** The emails an address received, newest first, and the one picked read beside them. */
export function MailboxInbox({ address }: { address: string }): ReactNode {
  const credentials = useCredentials();
  const [mail, setMail] = useState<Received[] | null>(null);
  const [refused, setRefused] = useState<string | null>(null);
  const [open, setOpen] = useState<string | null>(null);
  const look = useCallback(() => {
    readReceived(credentials, address).then(
      (read) => (setMail(read), setRefused(null)),
      (failed: unknown) => setRefused(failed instanceof Error ? failed.message : String(failed)),
    );
  }, [credentials, address]);
  useEffect(() => {
    look();
    const looking = window.setInterval(look, LOOK_EVERY_MS);
    return () => window.clearInterval(looking);
  }, [look]);
  const picked = mail?.find((one) => one.id === open);
  return (
    <div className="inbox">
      <div className="inbox-list">
        <header>
          <strong>Inbox</strong>
          <span className="dash-quiet">{mail === null ? "" : mail.length}</span>
          <button type="button" className="inbox-tool" aria-label="Look for new mail" title="Look for new mail" onClick={look}>
            <Icon name="refresh" size={15} />
          </button>
        </header>
        <div className="inbox-rows">
          {refused !== null && <p className="app-refused inbox-none">{refused}</p>}
          {mail === null && refused === null && <p className="dash-quiet inbox-none">Reading…</p>}
          {mail?.length === 0 && <p className="dash-quiet inbox-none">No email has reached this address yet.</p>}
          {(mail ?? []).map((one) => (
            <button key={one.id} type="button" className="inbox-row" aria-pressed={one.id === open} onClick={() => setOpen(one.id)}>
              <Face name={senderOf(one)} letters={lettersFor(senderOf(one), one.sender)} on={null} />
              <span className="inbox-top">
                <span className="inbox-from dash-clip">{senderOf(one)}</span>
                <span className="inbox-when">{whenOf(one.at)}</span>
              </span>
              <span className="inbox-subject dash-clip">{one.subject === "" ? "No subject" : one.subject}</span>
              <span className="inbox-more">{one.text.replace(/\s+/g, " ").trim().slice(0, 180)}</span>
            </button>
          ))}
        </div>
      </div>
      {picked === undefined ? (
        <div className="inbox-read inbox-empty">
          <Icon name="inbox" size={36} />
          <p>Pick an email to read it.</p>
        </div>
      ) : (
        <Reader mail={picked} />
      )}
    </div>
  );
}
