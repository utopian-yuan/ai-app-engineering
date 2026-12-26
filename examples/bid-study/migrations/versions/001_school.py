"""可从空库建立第一个版本。迁移不导入以后可能改变的应用表定义。"""

from alembic import op
import sqlalchemy as sa

revision = "001_school"
down_revision = None


def upgrade():
    op.create_table("spaces", sa.Column("project", sa.String(48), primary_key=True))
    op.create_table(
        "ledger",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column(
            "project", sa.String(48), sa.ForeignKey("spaces.project"), nullable=False
        ),
        sa.Column("key", sa.String(65), nullable=False),
        sa.Column("command", sa.JSON, nullable=False),
        sa.Column("result", sa.JSON, nullable=False),
        sa.UniqueConstraint("project", "key"),
    )
    op.execute("""INSERT INTO spaces (project) VALUES ('school')""")
    from datetime import datetime, timezone

    data = dict(
        kind="decision",
        request_id="initial",
        item="R2",
        material="M0",
        revision=1,
        action="adopt",
        source="A1",
        deadline="2026-06-12T17:00:00+08:00",
        actor="个人试用",
        reason="已核原公告 A1",
        at=datetime.now(timezone.utc).isoformat(),
    )
    op.bulk_insert(
        sa.table(
            "ledger",
            sa.column("project", sa.String),
            sa.column("key", sa.String),
            sa.column("command", sa.JSON),
            sa.column("result", sa.JSON),
        ),
        [dict(project="school", key="initial", command={}, result=data)],
    )


def downgrade():
    raise RuntimeError("请用演练备份另库恢复，避免直接丢弃学习记录")
