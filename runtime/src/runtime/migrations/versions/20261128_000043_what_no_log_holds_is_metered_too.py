"""metered_entries: what an org spent outside every log is metered beside the logs, in the feed's own order.

Revision: 000043
Revises: 000042
Date: 2026-11-28

An extract step's request was written as `model.spent` on an agent's log (000040), so a flow had to name an
agent that read nothing for the spend to have somewhere to go. What is of no call and of no agent is kept
here now, an entry as a log's is (its stamp, its type, its data) with the org and the env it was spent in.
Its position is the next of `call_log`'s own sequence, taken under the feed's lock, so the usage feed reads
the two tables as one, in commit order, by one cursor. A trigger counts it as it is written, with the fold
000040 gave the type. A row goes with its org and never before, and the month's totals outlive it as they
outlive a log: nothing is taken back. The entries 000040 wrote on agents' logs stay where they are.

`flow_marks` (000042) names an org and was left out of row-level security: it is held to it here, as every
table with an `org` column is.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "000043"
down_revision: str | None = "000042"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None

SCOPED = "coalesce(current_setting('pinecall.org', true), '') = '' OR org = current_setting('pinecall.org', true)"
SCOPED_NOW = ("metered_entries", "flow_marks")

COUNTED = """
CREATE OR REPLACE FUNCTION usage_of_a_metered_entry() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
begin
    perform usage_counted(jsonb_build_array(jsonb_build_object(
        'org', new.org, 'env', new.env, 'ts', new.ts,
        'type', new.type, 'data', new.data, 'opened_by', null)), 1);
    return null;
end;
$$
"""

TRIGGER = """
CREATE TRIGGER usage_of_a_metered_entry AFTER INSERT ON metered_entries
    FOR EACH ROW EXECUTE FUNCTION usage_of_a_metered_entry()
"""


def upgrade() -> None:
    """What no log holds is kept, counted as it is written, and seen by its org alone."""
    op.create_table(
        "metered_entries",
        sa.Column("position", sa.BigInteger(), primary_key=True, autoincrement=False),
        sa.Column("org", sa.Text(), sa.ForeignKey("orgs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("env", sa.Text(), nullable=False),
        sa.Column("ts", sa.Float(), nullable=False),
        sa.Column("type", sa.Text(), nullable=False),
        sa.Column("data", postgresql.JSONB(), nullable=False),
    )
    op.execute(sa.text(COUNTED))
    op.execute(sa.text(TRIGGER))
    for table in SCOPED_NOW:
        op.execute(sa.text(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY"))
        op.execute(sa.text(f"CREATE POLICY org_scoped ON {table} USING ({SCOPED}) WITH CHECK ({SCOPED})"))


def downgrade() -> None:
    """Undo: the table and its trigger go, what it counted stays in the totals, and flow_marks is anybody's again."""
    op.execute(sa.text("DROP POLICY IF EXISTS org_scoped ON flow_marks"))
    op.execute(sa.text("ALTER TABLE flow_marks DISABLE ROW LEVEL SECURITY"))
    op.drop_table("metered_entries")
    op.execute(sa.text("DROP FUNCTION IF EXISTS usage_of_a_metered_entry()"))
