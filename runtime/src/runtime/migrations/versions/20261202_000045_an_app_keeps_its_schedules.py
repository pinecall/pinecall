"""flow_schedules: the crons an app's flows run on, ticked by the box.

Revision: 000045
Revises: 000044
Date: 2026-12-02

A flow ran when an event or a request started it, and an app that wanted one every fifteen minutes kept a
timer in its own process, lost with every restart and run twice by two processes. An app says its whole set
of schedules when its flow loop starts (a flow, a cron, the zone the cron is read in), each kept as a row
with the hour it was set and the last tick dealt with, and the gateways' loop starts the run of each tick,
held by one gateway at a time. A row goes with its org, and with its hosted app.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "000045"
down_revision: str | None = "000044"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None

SCOPED = "coalesce(current_setting('pinecall.org', true), '') = '' OR org = current_setting('pinecall.org', true)"


def upgrade() -> None:
    """An app's schedules, one per flow and cron, seen by their org alone."""
    op.create_table(
        "flow_schedules",
        sa.Column("org", sa.Text(), sa.ForeignKey("orgs.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("env", sa.Text(), primary_key=True),
        sa.Column("app", sa.Text(), primary_key=True),
        sa.Column("flow", sa.Text(), primary_key=True),
        sa.Column("cron", sa.Text(), primary_key=True),
        sa.Column("timezone", sa.Text(), nullable=True),
        sa.Column("set_at", sa.TIMESTAMP(timezone=True), nullable=False),
        sa.Column("last_tick", sa.TIMESTAMP(timezone=True), nullable=True),
    )
    op.execute(sa.text("ALTER TABLE flow_schedules ENABLE ROW LEVEL SECURITY"))
    op.execute(sa.text(f"CREATE POLICY org_scoped ON flow_schedules USING ({SCOPED}) WITH CHECK ({SCOPED})"))


def downgrade() -> None:
    """Undo: the schedules go with their table, and no flow runs on a clock."""
    op.drop_table("flow_schedules")
