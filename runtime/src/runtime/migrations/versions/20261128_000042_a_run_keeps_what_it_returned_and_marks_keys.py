"""flow_runs.result and flow_marks: what a run's function returned, and the keys runs mark as passed.

Revision: 000042
Revises: 000041
Date: 2026-11-28

A run said how it ended (done, failed, its error) and nothing of what came of it: a flow that reads a notice
and decides not to write kept its reason by sending itself an event. What the function returns is kept on
the run now. And a flow had no memory between runs: "was this person written to about this property this
month" was the app's own database, emptied with its process. A run marks a key (`flow_marks`), and the step
`seen` answers whether another run that did not fail holds it.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "000042"
down_revision: str | None = "000041"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    """A run keeps what it returned, and an app's runs mark keys."""
    op.add_column("flow_runs", sa.Column("result", postgresql.JSONB(), nullable=True))
    op.create_table(
        "flow_marks",
        sa.Column("org", sa.Text(), sa.ForeignKey("orgs.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("env", sa.Text(), primary_key=True),
        sa.Column("app", sa.Text(), primary_key=True),
        sa.Column("key", sa.Text(), primary_key=True),
        sa.Column("run", sa.Text(), sa.ForeignKey("flow_runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("marked_at", sa.TIMESTAMP(timezone=True), nullable=False),
    )


def downgrade() -> None:
    """Undo: no key is marked, and a run says only how it ended."""
    op.drop_table("flow_marks")
    op.drop_column("flow_runs", "result")
