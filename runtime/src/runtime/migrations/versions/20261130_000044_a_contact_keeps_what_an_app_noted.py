"""contact_notes: what an app left for whoever writes or calls from a number or an address, until it ends.

Revision: 000044
Revises: 000043
Date: 2026-11-30

A flow that reads a notice (a portal's lead) knows something the agent will need when that person writes:
the property they asked about. Until now it had nowhere to leave it but the app's own file, emptied with its
process. A note is kept by org, env and holder, under the contact (a number in E.164, an address lowercased,
Meta's id of a sender) and a key of the app's, with any JSON as its data and the hour it ends. A call opened
with that contact carries the notes that stand in its call.started; one written while the contact is on a
call reaches it at once. An erasure of the contact takes its notes, as it takes its facts.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "000044"
down_revision: str | None = "000043"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None

SCOPED = "coalesce(current_setting('pinecall.org', true), '') = '' OR org = current_setting('pinecall.org', true)"


def upgrade() -> None:
    """A contact's notes, one per key, seen by their org alone."""
    op.create_table(
        "contact_notes",
        sa.Column("org", sa.Text(), sa.ForeignKey("orgs.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("env", sa.Text(), primary_key=True),
        sa.Column("holder", sa.Text(), primary_key=True),
        sa.Column("contact", sa.Text(), primary_key=True),
        sa.Column("key", sa.Text(), primary_key=True),
        sa.Column("data", postgresql.JSONB(), nullable=False),
        sa.Column("written_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("until", sa.TIMESTAMP(timezone=True), nullable=False),
    )
    op.execute(sa.text("ALTER TABLE contact_notes ENABLE ROW LEVEL SECURITY"))
    op.execute(sa.text(f"CREATE POLICY org_scoped ON contact_notes USING ({SCOPED}) WITH CHECK ({SCOPED})"))


def downgrade() -> None:
    """Undo: the notes go with their table."""
    op.drop_table("contact_notes")
