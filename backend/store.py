"""Transactional schema shared by the API and queue consumer."""

import os
import time
from pathlib import Path
from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    Float,
    ForeignKey,
    Integer,
    MetaData,
    String,
    Table,
    Text,
    UniqueConstraint,
    Index,
    create_engine,
    event,
    insert,
    select,
)
from .curriculum import MISSIONS, WORLDS

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.getenv("CODEVERSE_DATA", str(ROOT / "var")))
DATA.mkdir(parents=True, exist_ok=True)
url = os.getenv("DATABASE_URL", f"sqlite:///{(DATA / 'codeverse.db').as_posix()}")
engine = create_engine(
    url,
    connect_args={"check_same_thread": False, "timeout": 15}
    if url.startswith("sqlite")
    else {},
    pool_pre_ping=True,
)
if engine.dialect.name == "sqlite":

    @event.listens_for(engine, "connect")
    def sqlite_settings(db, record):
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA journal_mode=WAL")


meta = MetaData()


def pk():
    return Column("id", String(96), primary_key=True)


def ref(name, foreign, primary=False):
    return Column(
        name,
        String(96),
        ForeignKey(foreign, ondelete="CASCADE"),
        primary_key=primary,
        nullable=False,
    )


def required(name, kind):
    return Column(name, kind, nullable=False)


schema = Table(
    "schema_revisions",
    meta,
    Column("version", Integer, primary_key=True),
    required("applied", Float),
)
users = Table(
    "users",
    meta,
    pk(),
    Column("handle", String(40), unique=True),
    Column("password", Text),
    required("nickname", String(40)),
    required("admin", Boolean),
    required("preferences", JSON),
    required("created", Float),
)
sessions = Table(
    "sessions", meta, pk(), ref("user_id", "users.id"), required("expires", Float)
)
worlds = Table("worlds", meta, pk(), required("data", JSON))
missions = Table(
    "missions",
    meta,
    pk(),
    ref("world", "worlds.id"),
    required("number", Integer),
    required("version", Integer),
    required("published", Boolean),
    required("data", JSON),
    UniqueConstraint("world", "number"),
)
revisions = Table(
    "mission_revisions",
    meta,
    ref("mission", "missions.id", True),
    Column("version", Integer, primary_key=True),
    required("data", JSON),
    required("created", Float),
)
jobs = Table(
    "execution_jobs",
    meta,
    pk(),
    ref("user_id", "users.id"),
    ref("mission", "missions.id"),
    required("version", Integer),
    required("code", Text),
    required("submit", Boolean),
    required("state", String(16)),
    required("created", Float),
    Column("started", Float),
    Column("result", JSON),
)
Index("ix_jobs_queue", jobs.c.state, jobs.c.created)
Index("ix_jobs_history", jobs.c.user_id, jobs.c.created)
previews = Table(
    "studio_preview_jobs",
    meta,
    pk(),
    ref("user_id", "users.id"),
    required("payload", JSON),
    required("state", String(16)),
    required("created", Float),
    Column("started", Float),
    Column("result", JSON),
)
awards = Table(
    "mission_completions",
    meta,
    ref("user_id", "users.id", True),
    ref("mission", "missions.id", True),
    required("xp", Integer),
    required("created", Float),
    required("review_due", Float),
    required("reviews", Integer),
)
drafts = Table(
    "saved_programs",
    meta,
    ref("user_id", "users.id", True),
    ref("mission", "missions.id", True),
    required("code", Text),
    required("updated", Float),
)
hints = Table(
    "hint_usage",
    meta,
    ref("user_id", "users.id", True),
    ref("mission", "missions.id", True),
    required("count", Integer),
)
audit = Table(
    "admin_audit",
    meta,
    Column("id", Integer, primary_key=True),
    required("actor", String(96)),
    required("action", Text),
    required("created", Float),
)
limits = Table(
    "rate_windows", meta, pk(), required("count", Integer), required("expires", Float)
)
recovery = Table(
    "account_recovery",
    meta,
    ref("user_id", "users.id", True),
    required("digest", String(128)),
)
tutorials = Table(
    "topic_tutorials",
    meta,
    ref("user_id", "users.id", True),
    Column("mission", String(96), primary_key=True, nullable=False),
    required("url", Text),
    required("label", String(120)),
    required("updated", Float),
)


def initialize():
    # Revision 1 is an idempotent bootstrap migration. Content revisions are immutable.
    meta.create_all(engine)
    with engine.begin() as c:
        if c.scalar(select(schema.c.version).where(schema.c.version == 4)):
            return
        now = time.time()
        if not c.scalar(select(schema.c.version).where(schema.c.version == 1)):
            for w in WORLDS:
                c.execute(insert(worlds).values(id=w["id"], data=w))
            c.execute(insert(schema).values(version=1, applied=now))
        for m in MISSIONS.values():
            if c.scalar(select(missions.c.id).where(missions.c.id == m["id"])):
                continue
            if c.scalar(
                select(missions.c.id).filter_by(world=m["world"], number=m["number"])
            ):
                # Preserve the position of any locally authored levels.
                from sqlalchemy import func

                m = {
                    **m,
                    "number": 1
                    + c.scalar(
                        select(func.max(missions.c.number)).filter_by(world=m["world"])
                    ),
                }
            c.execute(
                insert(missions).values(
                    id=m["id"],
                    world=m["world"],
                    number=m["number"],
                    version=1,
                    published=True,
                    data=m,
                )
            )
            c.execute(
                insert(revisions).values(
                    mission=m["id"], version=1, data=m, created=now
                )
            )
        if not c.scalar(select(schema.c.version).where(schema.c.version == 2)):
            c.execute(insert(schema).values(version=2, applied=now))
        if not c.scalar(select(schema.c.version).where(schema.c.version == 3)):
            c.execute(insert(schema).values(version=3, applied=now))
        c.execute(insert(schema).values(version=4, applied=now))


def upsert(c, table, keys, values):
    if engine.dialect.name == "sqlite":
        from sqlalchemy.dialects.sqlite import insert as dialect_insert
    else:
        from sqlalchemy.dialects.postgresql import insert as dialect_insert
    stmt = dialect_insert(table).values(**keys, **values)
    c.execute(stmt.on_conflict_do_update(index_elements=list(keys), set_=values))


if __name__ == "__main__":
    initialize()
