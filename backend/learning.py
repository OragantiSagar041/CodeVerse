"""Deterministic practice scheduling from the learner's own attempts and checkpoints."""

from datetime import datetime, timezone
import time
from fastapi import APIRouter, Depends
from sqlalchemy import select
from . import store as db
from .api import user

router = APIRouter(prefix="/api/learning")


@router.get("/practice")
def practice(u=Depends(user)):
    with db.engine.connect() as c:
        ms = c.scalars(
            select(db.missions.c.data)
            .filter_by(published=True)
            .order_by(db.missions.c.world, db.missions.c.number)
        ).all()
        wins = {
            r["mission"]: r
            for r in c.execute(select(db.awards).filter_by(user_id=u["id"])).mappings()
        }
        recent = c.execute(
            select(db.jobs.c.mission, db.jobs.c.result)
            .filter_by(user_id=u["id"], state="done")
            .order_by(db.jobs.c.created.desc())
            .limit(100)
        ).mappings()
        latest = {}
        for r in recent:
            latest.setdefault(r["mission"], (r["result"] or {}).get("passed", False))
        usages = {
            r.mission: r.count
            for r in c.execute(
                select(db.hints.c.mission, db.hints.c.count).filter_by(user_id=u["id"])
            )
        }
    known = {m["id"] for m in ms}
    unlocked = [
        m["id"] for m in ms if not m["prerequisite"] or m["prerequisite"] in wins
    ]
    retry = [mid for mid, passed in latest.items() if not passed and mid in known]
    revisits = [
        mid
        for mid, win in wins.items()
        if win["review_due"] <= time.time() and mid in known
    ]
    hint_practice = [
        mid
        for mid, n in sorted(usages.items(), key=lambda pair: -pair[1])
        if n >= 2 and mid in known and mid not in wins
    ]
    recommended = list(
        dict.fromkeys(
            retry
            + revisits
            + hint_practice
            + [mid for mid in unlocked if mid not in wins]
        )
    )
    day = datetime.now(timezone.utc).date().toordinal()
    return {
        "daily": unlocked[day % len(unlocked)] if unlocked else None,
        "retry": retry,
        "due": revisits,
        "recommendations": recommended[:6],
    }
